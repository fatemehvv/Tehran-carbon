"""One-day announcement lag of the RQ3 residual agent (defence question: the daily restriction must be announced the
evening before, not on the morning of the day).

    python docs/analysis/rq3_lag/lag_test.py <run folder> <output dir> [eval|train]

Run from the repository root, with the final RQ3 run (rq3_daily_residual_v1) and its frozen response model in runs/.
Two observation variants of the decision for day t, made on the evening of day t-1:
  A  realistic: the forecasts for day t (weather, the graph model's baseline prediction) are as in the main run; only
     the previous-day outcomes are one day older (those of day t-2), since day t-1 is not over yet
  B  no forecast: every day-t input is replaced by its day t-1 value (persistence: tomorrow is like today), and the
     outcomes are those of day t-2
The remaining budget is known (day t-1's restriction was set the evening before). The base rule (hotkm, districts 2,
3, 6, 20 % every day) does not use the observation and is unchanged.
eval:  the six trained agents of the run, unchanged, with the lagged observation (a stress test; they were trained
       with the day-t observation). First checks that the plain environment reproduces the saved returns.
train: six new agents per variant, trained with the lagged observation (same settings, seeds and budget price).
Outputs (<output dir>): lag_<mode>.csv (per transfer, variant and seed: return, base rule, difference, CI of the
difference over the 30 paired episodes), log printed.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

RUN, OUT = Path(sys.argv[1]), Path(sys.argv[2])
MODE = sys.argv[3] if len(sys.argv) > 3 else "eval"
OUT.mkdir(parents=True, exist_ok=True)

from tehran_carbon.experiments.policy_search import PolicySearch  # noqa: E402
from tehran_carbon.experiments.response import FrozenResponseModel  # noqa: E402
from tehran_carbon.rl.env import BudgetShaping, CarbonPolicyEnv, ResidualEnv  # noqa: E402
from tehran_carbon.rl.policies import ResidualPolicy, StaticPolicy  # noqa: E402

cfg = yaml.safe_load((RUN / "config.yaml").read_text(encoding="utf-8"))
bases = json.loads((RUN / "residual_base.json").read_text(encoding="utf-8"))
prices = json.loads((RUN / "budget_price.json").read_text(encoding="utf-8"))
r = cfg["rl"]
ag, ev = r["agent"], r["evaluation"]
YEARS = sorted(bases)
TRANSFERS = [(a, b) for a in YEARS for b in YEARS if a != b]
SEEDS = int(ev["seed"]) + np.arange(int(ev["episodes"]))
SCALE, RMODE = float(ag["residual"]["scale"]), ag["residual"].get("mode", "full")


class LaggedEnv(CarbonPolicyEnv):
    """The decision for day t is made on the evening of day t-1 (variant A or B, see the module docstring)."""

    def __init__(self, env: CarbonPolicyEnv, variant: str):
        super().__init__(env.city, env.r, env.exposure, env.weather, env.severity)
        self.variant = variant

    def reset(self, seed=None, options=None):
        self.prev = np.zeros(4)                       # outcomes of day t-2 (the agent's "last")
        return super().reset(seed=seed, options=options)

    def step(self, action):
        before = self.last.copy()
        out = super().step(action)
        self.prev = before
        if out[2]:
            return out
        return (self._obs(), *out[1:])

    def _obs(self) -> np.ndarray:
        t = self.t
        lag = 1 if (self.variant == "B" and t > 0) else 0
        c, s = self.city, t - lag
        ang = 2 * np.pi * t / self.T                   # the calendar is known in advance
        head = [np.sin(ang), np.cos(ang), c.hdd[s] / max(c.hdd.max(), 1e-12),
                self.budget / max(float(self.r["bus_budget"]), 1e-12)]
        share = c.road_co2[s] / max(c.road_co2[s].sum(), 1e-12)
        tail = [self.weather[s]] + ([[self.r_left / float(self.r_budget)]] if self.r_budget is not None else [])
        tail += [[1 - t / self.T]] if self.time_left else []
        return np.concatenate([head, self.prev, self.zbar[s], share, *tail]).astype(np.float32)


class Log:
    @staticmethod
    def log(*a):
        print(*a, flush=True)

    @staticmethod
    def path(*parts):
        p = OUT.joinpath(*parts)
        p.parent.mkdir(parents=True, exist_ok=True)
        return p


search = PolicySearch(cfg, Log())
search.frozen, search.inputs = FrozenResponseModel(cfg, r["response_experiment"], print), {}
statics = {p.name: p for p in StaticPolicy.grid(r["static"], (r.get("daily") or {}).get("weather_features", ()))}


def ci(d):
    """Mean and 95 % t-interval of paired differences."""
    from scipy import stats
    m, se = d.mean(), d.std(ddof=1) / np.sqrt(len(d))
    h = stats.t.ppf(0.975, len(d) - 1) * se
    return m, m - h, m + h


def evaluate(env, pols):
    return search.evaluate(env, pols, SEEDS)[0]


def load_agents(a, folder):
    from stable_baselines3 import PPO
    return [ResidualPolicy(f"rl_s{s}", PPO.load(folder / f"ppo_{a}_s{s}.zip", device="cpu"), statics[bases[a]],
                           SCALE, RMODE) for s in ag["seeds"]]


def train(a, s, variant, steps):
    from stable_baselines3 import PPO
    import torch
    torch.set_num_threads(1)
    env = BudgetShaping(ResidualEnv(LaggedEnv(search.env(int(a)), variant), statics[bases[a]], SCALE, RMODE),
                        float(prices[a]))
    t0 = time.time()
    model = PPO("MlpPolicy", env, seed=int(s), device="cpu", verbose=0, **ag["params"])
    model.learn(total_timesteps=steps)
    model.save(Log.path("models", variant, f"ppo_{a}_s{s}.zip"))
    return a, s, variant, (time.time() - t0) / 60


def _job(j):
    return train(*j)


rows = []
if MODE == "eval":
    # 1. the plain environment must reproduce the saved returns of the main run
    for a, b in TRANSFERS:
        saved = np.load(RUN / "preds" / f"returns_{a}to{b}.npz")
        names = list(saved["names"])
        pols = load_agents(a, RUN / "models")
        R = evaluate(search.env(int(b)), pols)
        want = saved["returns"][[names.index(p.name) for p in pols]]
        print(f"check {a}->{b}: max |re-run - saved| = {np.abs(R - want).max():.2e}", flush=True)
        assert np.abs(R - want).max() < 1e-6
    # 2. the same agents with the lagged observation
    for a, b in TRANSFERS:
        base = statics[bases[a]]
        Rb = evaluate(search.env(int(b)), [base])[0]
        pols = load_agents(a, RUN / "models")
        for variant in ["none", "A", "B"]:
            env = search.env(int(b)) if variant == "none" else LaggedEnv(search.env(int(b)), variant)
            R = evaluate(env, pols)
            for p, x in zip(pols, R):
                m, lo, hi = ci(x - Rb)
                rows.append(dict(transfer=f"{a}to{b}", variant=variant, agent=p.name, ret=x.mean(), base=Rb.mean(),
                                 delta=m, lo=lo, hi=hi))
            x = R.mean(0)
            m, lo, hi = ci(x - Rb)
            rows.append(dict(transfer=f"{a}to{b}", variant=variant, agent="mean of seeds", ret=x.mean(), base=Rb.mean(),
                             delta=m, lo=lo, hi=hi))
            print(f"{a}->{b} variant {variant}: agent {x.mean():.4f}, base {Rb.mean():.4f}, diff {m:+.4f} "
                  f"[{lo:+.4f}, {hi:+.4f}]", flush=True)
else:
    import multiprocessing as mp
    variants = sys.argv[4].split(",") if len(sys.argv) > 4 else ["A", "B"]
    steps = int(ag["timesteps"])
    for y in YEARS:
        search.env(int(y))                          # build the inputs once, before the fork
    jobs = [(a, int(s), v, steps) for v in variants for a in YEARS for s in ag["seeds"]]
    print(f"training {len(jobs)} agents ({steps} steps each) in {mp.cpu_count()} processes", flush=True)
    with mp.get_context("fork").Pool(mp.cpu_count()) as pool:
        for a, s, v, minutes in pool.imap_unordered(_job, jobs):
            print(f"  variant {v}, agent {a}, seed {s}: trained in {minutes:.1f} min", flush=True)
    for a, b in TRANSFERS:
        Rb = evaluate(search.env(int(b)), [statics[bases[a]]])[0]
        for v in variants:
            pols = load_agents(a, OUT / "models" / v)
            R = evaluate(LaggedEnv(search.env(int(b)), v), pols)
            for p, x in zip(pols, R):
                m, lo, hi = ci(x - Rb)
                rows.append(dict(transfer=f"{a}to{b}", variant=v, agent=p.name, ret=x.mean(), base=Rb.mean(),
                                 delta=m, lo=lo, hi=hi))
            x = R.mean(0)
            m, lo, hi = ci(x - Rb)
            rows.append(dict(transfer=f"{a}to{b}", variant=v, agent="mean of seeds", ret=x.mean(), base=Rb.mean(),
                             delta=m, lo=lo, hi=hi))
            print(f"{a}->{b} variant {v} (retrained): agent {x.mean():.4f}, base {Rb.mean():.4f}, diff {m:+.4f} "
                  f"[{lo:+.4f}, {hi:+.4f}]", flush=True)

df = pd.DataFrame(rows)
df.to_csv(OUT / f"lag_{MODE}.csv", index=False)
print(df.round(4).to_string(index=False))
