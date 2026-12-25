"""Data of the decision-support dashboard (python main.py dashboard -> docs/dashboard/data.js).

The page docs/dashboard/index.html is static and opens offline (double-click); it reads window.DASHBOARD from data.js,
the district outlines from map.js (viz/dashboard_map.py) and the font from font.css.
Every number comes from finished runs; nothing is trained:
  policies   every static policy of the daily grid and the residual RL agent of the final RQ3 run (rq3_daily_residual_v1,
             thesis 3-4-17), on both transfers: the agent as the mean of its three seeds and each seed apart; return,
             CVaR10, CO2, travel time, exposure, mean restriction per district, budget used per day
  base       the static rule the agent starts from, per training year
  districts  the 22 districts on the analysis grid (cropped), for the restriction map
  severity   the day's NO2 severity of each test year
  hotspots   observed and predicted mean z of the held-out year 1404 (c1404_sage5_v1); not shown on the page (d342)
  inventory  L1 sector totals
hotspots and inventory do not depend on RQ3: when their runs are registered but not on this machine, the current
data.js keeps them.
"""
from __future__ import annotations

import json
import re

import numpy as np
import pandas as pd
import yaml

from ..config import ROOT
from .figures import ThesisFigures

TRANSFERS = [("1402", "1403"), ("1403", "1402")]
RUN = "rq3_daily_residual_v1"            # the final RQ3 experiment: static grid and residual agent, same episodes
DROP = ("calm",)                        # the low-wind rule is not in the thesis (requests d205, d227)
PATH = ROOT / "docs" / "dashboard" / "data.js"


def _params(name: str) -> dict:
    """'hotkm r=0.2 b=0 k=3 rank=trip_km' -> {'r': 0.2, 'k': 3}; the family is the first word."""
    p = dict(re.findall(r"(\w+)=([-\w.]+)", name))
    out = {}
    if "r" in p:
        out["r"] = float(p["r"])
    if "k" in p:
        out["k"] = int(p["k"])
    return out


def _n(v, n):
    """rounded number without a negative zero (the page would show "-0")"""
    return round(float(v), n) + 0.0


def _r(x, n=3):
    return [None if not np.isfinite(v) else round(float(v), n) for v in np.asarray(x, float).ravel()]


class DashboardData:
    def __init__(self, cfg: dict, log=print):
        self.f, self.log = ThesisFigures(cfg, log), log

    def policies(self, folder, rmax: float) -> list[dict]:
        """static policies, the agent (mean of seeds, seed -1) and every seed; tuned marks what the comparison table lists"""
        out = []
        tuned = json.loads((folder / "tuned.json").read_text())
        for a, b in TRANSFERS:
            z = np.load(folder / "preds" / f"returns_{a}to{b}.npz")
            rl = z["families"] == "rl"
            assert rl.sum() == 3, "three agent seeds"
            entries = [(str(n), str(fam), z["returns"][i], z["components"][i], z["actions"][i], None)
                       for i, (n, fam) in enumerate(zip(z["names"], z["families"])) if fam not in ("rl", *DROP)]
            # the agent: per-episode mean over seeds (paired episodes), as in the thesis scorecard; then every seed
            entries.append(("rl", "rl", z["returns"][rl].mean(0), z["components"][rl].mean(0), z["actions"][rl].mean(0), -1))
            entries += [(str(z["names"][i]), "rl", z["returns"][i], z["components"][i], z["actions"][i], s)
                        for s, i in enumerate(np.flatnonzero(rl))]
            T = 366 if b == "1403" else 365
            for name, fam, R, C, A, seed in entries:
                k = max(1, int(np.ceil(0.1 * len(R))))
                c = C.mean(0)
                r = A[:T, :A.shape[1] // 2]
                out.append(dict(transfer=f"{a}-{b}", family=fam, name=name, params=_params(name),
                                tuned=name in tuned[a].values() or seed == -1, **({} if seed is None else {"seed": seed}),
                                ret=_n(R.mean(), 3), cvar=_n(np.sort(R)[:k].mean(), 3),
                                co2_kt=_n(c[0] / 1e3, 1), hours_m=_n(c[1] / 1e6, 2), exposure_pct=_n(c[3] / T * 100, 2),
                                district=_r(r.mean(0), 4), budget_day=_r(r.mean(1) / rmax, 4)))
        return out

    @staticmethod
    def previous() -> dict | None:
        """the data of the current data.js, if any"""
        if not PATH.exists():
            return None
        t = PATH.read_text(encoding="utf-8")
        return json.loads(t[t.index("{"):t.rindex("}") + 1])

    def kept(self, prev: dict | None, key: str, experiment: str, build):
        """build a part from its run; a run that is registered but not on this machine keeps the part of the current
        data.js (it does not depend on the RQ3 runs)"""
        try:
            folder = self.f.folder(experiment)
        except FileNotFoundError:
            folder = None
        if folder is not None and folder.exists():
            return build(folder)
        if prev is None or key not in prev:
            raise FileNotFoundError(f"{experiment}: no run folder on this machine and no previous {PATH.name} to keep")
        self.log(f"  {key}: run {experiment} not on this machine; kept from the current {PATH.name}")
        return prev[key]

    @staticmethod
    def hotspots(hf) -> dict:
        """observed and predicted mean z of 1404 (held-out year), cropped to the label domain"""
        from ..data.dataset import CellMonthDataset
        from ..data.grid import Grid
        hcfg = yaml.safe_load((hf / "config.yaml").read_text(encoding="utf-8"))
        data, hgrid = CellMonthDataset.build(hcfg, log=lambda *a: None), Grid(hcfg)
        p = np.load(hf / "preds" / "cv_1404.npz")
        obs, pred = np.full(hgrid.n, np.nan), np.full(hgrid.n, np.nan)
        obs[p["cells"]] = np.nanmean(data.z[1404].reshape(data.z[1404].shape[0], -1)[:, p["cells"]], 0)
        pred[p["cells"]] = np.nanmean(p["pred"], 0)
        obs, pred = obs.reshape(hgrid.H, hgrid.W), pred.reshape(hgrid.H, hgrid.W)
        hr, hc = np.nonzero(np.isfinite(obs))
        sl = (slice(hr.min(), hr.max() + 1), slice(hc.min(), hc.max() + 1))
        return dict(H=int(obs[sl].shape[0]), W=int(obs[sl].shape[1]), obs=_r(obs[sl], 2), pred=_r(pred[sl], 2))

    @staticmethod
    def inventory(f) -> list[dict]:
        """L1 sector totals (central, 5th and 95th percentile)"""
        inv = []
        for y in ("1402", "1403"):
            s = pd.read_csv(f / f"L1_summary_{y}.csv", encoding="utf-8-sig").set_index("group")
            for g, key in [("Buildings (CORE)", "buildings"), ("Road transport (CORE)", "road"),
                           ("Industry gas incl. refinery fuel (CORE)", "industry"), ("Power plants inside CORE", "power")]:
                inv.append(dict(year=y, sector=key, mt=round(float(s.MtCO2_central[g]), 2),
                                p05=round(float(s.MtCO2_p05[g]), 2), p95=round(float(s.MtCO2_p95[g]), 2)))
        return inv

    def run(self) -> dict:
        from ..data.graphs import ODOperator
        from ..data.grid import Grid
        from ..experiments.policy_search import PolicySearch
        from ..experiments.response import FrozenResponseModel
        from ..rl.city import CityTransport

        folder = self.f.folder(RUN)
        dcfg = yaml.safe_load((folder / "config.yaml").read_text(encoding="utf-8"))
        rmax = float(dcfg["rl"]["levers"]["restriction_max"])
        ps = PolicySearch(dcfg, None)
        ps.frozen = FrozenResponseModel(dcfg, dcfg["rl"]["response_experiment"], lambda *a: None)
        severity = {y: _r(ps.daily_inputs(int(y))[1], 3) for y in ("1402", "1403")}
        months = {y: CityTransport.daily_months(int(y)).tolist() for y in ("1402", "1403")}

        rcfg = ps.frozen.cfg
        grid = Grid(rcfg)
        F, ids = ODOperator.district_fractions(rcfg, grid.n)
        owner = np.where(F.sum(1) > 0, F.argmax(1), -1).reshape(grid.H, grid.W)
        rr, cc = np.nonzero(owner >= 0)
        owner = owner[rr.min():rr.max() + 1, cc.min():cc.max() + 1]

        prev = self.previous()
        hot = self.kept(prev, "hotspots", "c1404_sage5_v1", self.hotspots)
        inv = self.kept(prev, "inventory", "inv_l1_v1", self.inventory)

        out = dict(
            generated=pd.Timestamp.now().strftime("%Y-%m-%d"),
            budget_days=float(dcfg["rl"]["restriction_budget_days"]), rmax=rmax,
            districts=dict(ids=ids, H=int(owner.shape[0]), W=int(owner.shape[1]), owner=owner.ravel().tolist()),
            policies=self.policies(folder, rmax), severity=severity, months=months, run=folder.name,
            base=json.loads((folder / "residual_base.json").read_text()),
            hotspots=hot, inventory=inv)
        path = PATH
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("window.DASHBOARD = " + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n",
                        encoding="utf-8")
        self.log(f"  {path.relative_to(ROOT)}: {len(out['policies'])} policies, {path.stat().st_size / 1e3:.0f} kB")
        return {"policies": len(out["policies"])}
