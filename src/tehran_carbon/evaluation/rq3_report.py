"""Reports of the final RQ3 experiment fixed in docs/design_rq3_residual.md (python main.py analyze rq3 --exp ...).

For every transfer a -> b of the latest finished run of the experiment:
  seeds        mean return of every agent seed, its delta vs the H3 reference (best tuned static family on the test
               year, families in exclude_families left out), vs the agent's base rule and vs calm
  timing       restriction days spent per month, share spent in months 8-11 and on days above the median severity of
               the test year, budget left at the end of the year (mean levers over the evaluation episodes)
  adaptivity   every agent's mean restriction of each district over the year applied as a fixed daily rule, on the same
               evaluation episodes: delta agent - fixed rule (> 0 = the gain comes from adapting day by day)
  components   CO2 saved, person-hours lost and mean relative PEX change per episode of the agents, base and reference
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import yaml

from ..config import ROOT
from ..rl.city import CityTransport
from ..tracking import RunRegistry


class FixedRule:
    """The same restriction r (D,) every day (the adaptivity check)."""

    def __init__(self, name: str, r: np.ndarray):
        self.name, self.family, self.r = name, "fixed", np.asarray(r, float)

    def act(self, obs, env) -> np.ndarray:
        return env.action_of(self.r, np.zeros_like(self.r))


class RQ3Report:
    def __init__(self, base_cfg: dict, experiment: str, exclude_families=("calm",)):
        rows = RunRegistry(base_cfg).find(experiment).sort_values("finished")
        if rows.empty:
            raise ValueError(f"no finished run of {experiment}")
        self.run_id, self.folder = rows.iloc[-1].run_id, ROOT / rows.iloc[-1].path
        self.cfg = yaml.safe_load((self.folder / "config.yaml").read_text(encoding="utf-8"))
        self.tuned = json.loads((self.folder / "tuned.json").read_text(encoding="utf-8"))
        base = self.folder / "residual_base.json"
        self.base = json.loads(base.read_text(encoding="utf-8")) if base.exists() else {}
        self.skip = set(exclude_families)

    def run(self, run) -> dict:
        from ..experiments.policy_search import PolicySearch
        from ..experiments.response import FrozenResponseModel
        r = self.cfg["rl"]
        search = PolicySearch(self.cfg, run)
        search.frozen, search.inputs = FrozenResponseModel(self.cfg, r["response_experiment"], run.log), {}
        r_max, budget = float(r["levers"]["restriction_max"]), float(r["restriction_budget_days"])
        years = sorted(self.tuned)
        seeds_rows, timing_rows, adapt_rows, comp_rows, month_rows = [], [], [], [], []
        for a in years:
            for b in years:
                d = np.load(self.folder / "preds" / f"returns_{a}to{b}.npz")
                names, fam, R, C, A = list(d["names"]), d["families"], d["returns"], d["components"], d["actions"]
                D = len(d["districts"])
                rl = [i for i, f in enumerate(fam) if f == "rl"]
                refs = [names.index(n) for f, n in self.tuned[a].items() if f not in self.skip]
                ref = refs[int(np.argmax(R[refs].mean(1)))]
                base = names.index(self.base[a]) if a in self.base else None
                calm = names.index(self.tuned[a]["calm"]) if "calm" in self.tuned[a] else None
                tr = f"{a}to{b}"
                for i in rl:
                    seeds_rows.append(dict(transfer=tr, agent=names[i], ret=R[i].mean(), reference=names[ref],
                                           minus_reference=R[i].mean() - R[ref].mean(),
                                           minus_base=None if base is None else R[i].mean() - R[base].mean(),
                                           minus_calm=None if calm is None else R[i].mean() - R[calm].mean()))
                seeds_rows.append(dict(transfer=tr, agent="rl (mean of seeds)", ret=R[rl].mean(), reference=names[ref],
                                       minus_reference=R[rl].mean() - R[ref].mean(),
                                       minus_base=None if base is None else R[rl].mean() - R[base].mean(),
                                       minus_calm=None if calm is None else R[rl].mean() - R[calm].mean()))

                env = search.env(int(b))
                month = CityTransport.daily_months(int(b))
                sev = env.severity
                high = sev > np.median(sev)
                show = rl + [j for j in (base, ref) if j is not None and j not in rl]
                for i in dict.fromkeys(show):
                    days = A[i][:, :D].mean(1) / r_max * env.city.days          # restriction days of every day
                    timing_rows.append(dict(transfer=tr, policy=names[i], used_days=days.sum(),
                                            left_days=budget - days.sum(),
                                            share_months_8_11=days[np.isin(month, [8, 9, 10, 11])].sum() / days.sum(),
                                            share_high_severity=days[high].sum() / days.sum(),
                                            share_districts_top3=np.sort(A[i][:, :D].mean(0))[-3:].sum()
                                            / max(A[i][:, :D].mean(0).sum(), 1e-12)))
                    month_rows.append(dict(transfer=tr, policy=names[i],
                                           **{f"m{m:02d}": days[month == m].sum() for m in range(1, 13)}))
                    comp_rows.append(dict(transfer=tr, policy=names[i], ret=R[i].mean(),
                                          co2_saved_kt=C[i, :, 0].mean() / 1e3, hours_lost_M=C[i, :, 1].mean() / 1e6,
                                          mean_dPEX_rel=C[i, :, 3].mean() / env.T))
                fixed = [FixedRule(f"fixed mean of {names[i]}", A[i][:, :D].mean(0)) for i in rl]
                Rf, _, _ = search.evaluate(env, fixed, d["seeds"])
                for k, i in enumerate(rl):
                    adapt_rows.append(dict(transfer=tr, agent=names[i], ret=R[i].mean(), fixed_rule=Rf[k].mean(),
                                           minus_fixed=R[i].mean() - Rf[k].mean()))
        out = {}
        for name, rows in [("seeds", seeds_rows), ("timing", timing_rows), ("months", month_rows),
                           ("adaptivity", adapt_rows), ("components", comp_rows)]:
            df = pd.DataFrame(rows)
            run.save_table(f"rq3_{name}.csv", df)
            run.log(f"{name}:\n{df.round(4).to_string(index=False)}")
            out[name] = len(df)
        return {"run": self.run_id, **out}
