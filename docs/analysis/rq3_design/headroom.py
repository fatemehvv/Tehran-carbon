"""Diagnostics on the TRAINING year only (tuning episodes): how much room is there above the best static rule?
Not reported as policies; they only say whether a residual agent has anything to learn."""
import sys, time, numpy as np
sys.path.insert(0, "src")
from tehran_carbon.config import Config
from tehran_carbon.experiments.policy_search import PolicySearch
from tehran_carbon.experiments.response import FrozenResponseModel

class Log:
    def log(self, m): print(m, flush=True)

class Fn:
    def __init__(self, name, f): self.name, self.f, self.family = name, f, "diag"
    def act(self, obs, env):
        r = self.f(env)
        return env.action_of(r, np.zeros_like(r))

cfg = Config().resolve("rq3_daily_robust_v1")[0]
ps = PolicySearch(cfg, Log()); r = cfg["rl"]
ps.frozen = FrozenResponseModel(cfg, r["response_experiment"], print); ps.inputs = {}
year = int(sys.argv[1]) if len(sys.argv) > 1 else 1402
env = ps.env(year)
if len(sys.argv) > 2 and sys.argv[2] == "excess":
    # diagnostic only: population-weighted excess of predicted z above the baseline hotspot threshold
    ex = env.exposure
    def pex(t, z):
        exc = np.maximum(np.nan_to_num(z - ex.thr[t], nan=0.0), 0.0)
        return float((ex.pop[ex.dom] * exc[ex.dom]).sum() / ex.pop[ex.dom].sum())
    ex.pex = pex
    ex.pex0 = np.array([pex(t, ex.base[t]) for t in range(len(ex.thr))])
    print("measure: excess")
D = env.city.D
top = lambda env, k: env.trip_km_rank[:k]
def on(env, k, val):
    v = np.zeros(D); v[top(env, k)] = val; return v
sev = env.severity
med = np.median(sev)
w = env.weather   # wind_d, wind_u, wind_v, t2m_d (standardised)
pols = [
    Fn("hotkm k3 r0.20 (base)", lambda e: on(e, 3, 0.2)),
    Fn("hotkm k3 r0.18 (pace)", lambda e: on(e, 3, 0.18)),
    Fn("hotkm k4 r0.15", lambda e: on(e, 4, 0.15)),
    Fn("hotkm k2 r0.27", lambda e: on(e, 2, 0.27)),
    Fn("oracle: k3 r0.27 if s>med else 0.09", lambda e: on(e, 3, 0.27 if sev[e.t] > med else 0.09)),
    Fn("oracle: k3 r prop s (mean .18)", lambda e: on(e, 3, min(0.3, 0.18 * sev[e.t]))),
    Fn("weather: k3 r0.27 if calm&cold else 0.12", lambda e: on(e, 3, 0.27 if (w[e.t, 0] < 0 and w[e.t, 3] < 0) else 0.12)),
]
seeds = 50000 + np.arange(8)
t0 = time.time()
R, C, A = ps.evaluate(env, pols, seeds)
print(f"{time.time()-t0:.0f}s for {len(pols)} policies x {len(seeds)} episodes")
# reward parts: re-run one episode per policy and split the reward
for i, p in enumerate(pols):
    parts = np.zeros(3)
    for s in seeds[:2]:
        obs, _ = env.reset(seed=int(s))
        for _ in range(env.T):
            rr, b = env.levers(p.act(obs, env))
            out = env.outcome(env.t, rr, b)
            R_t = env.city.road_co2[env.t].sum()
            parts += [out["dC_rel"], -env.lam * out["dT_rel"], -env.kappa * env.severity[env.t] * out["dPEX_rel"]]
            obs, *_ = env.step(p.act(obs, env))
    parts /= 2
    print(f"{p.name:45s} return {R[i].mean():7.3f}  co2 {parts[0]:6.2f}  time {parts[1]:6.2f}  exposure {parts[2]:6.2f}")
