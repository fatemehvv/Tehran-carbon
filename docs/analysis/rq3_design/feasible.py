"""Training year 1402 only (tuning episodes): how much of the oracle timing gain can a rule get from what the agent
could observe? s_hat = least-squares prediction of the day's severity from (a) weather + season, (b) + yesterday's s."""
import sys, time, numpy as np
sys.path.insert(0, "src")
from tehran_carbon.config import Config
from tehran_carbon.experiments.policy_search import PolicySearch
from tehran_carbon.experiments.response import FrozenResponseModel
class Log:
    def log(self, m): pass
class Fn:
    def __init__(self, name, f): self.name, self.f, self.family = name, f, "diag"
    def act(self, obs, env):
        r = self.f(env); return env.action_of(r, np.zeros_like(r))
cfg = Config().resolve("rq3_daily_robust_v1")[0]
ps = PolicySearch(cfg, Log()); r = cfg["rl"]
ps.frozen = FrozenResponseModel(cfg, r["response_experiment"], lambda m: None); ps.inputs = {}
env = ps.env(1402)
s, w, T = env.severity, env.weather, env.T
ang = 2 * np.pi * np.arange(T) / T
Xa = np.column_stack([np.ones(T), w, np.sin(ang), np.cos(ang), env.city.hdd / env.city.hdd.max()])
Xb = np.column_stack([Xa, np.r_[1.0, s[:-1]]])
fit = lambda X: X @ np.linalg.lstsq(X, s, rcond=None)[0]
sa, sb = fit(Xa), fit(Xb)
D = env.city.D
def on(k, val):
    v = np.zeros(D); v[env.trip_km_rank[:k]] = val; return v
def two(sig, q, hi, lo):
    thr = np.quantile(sig, q); return lambda e: on(3, hi if sig[e.t] > thr else lo)
pols = [Fn("base hotkm k3 r0.20", lambda e: on(3, 0.2))]
for name, sig in [("oracle s", s), ("s_hat weather+season", sa), ("s_hat + yesterday", sb), ("yesterday's s only", np.r_[1.0, s[:-1]])]:
    for q, hi, lo in [(0.5, 0.27, 0.09), (0.67, 0.3, 0.12), (0.75, 0.3, 0.14)]:
        pols.append(Fn(f"{name}: q{q} {hi}/{lo}", two(sig, q, hi, lo)))
seeds = 50000 + np.arange(8)
R, C, A = ps.evaluate(env, pols, seeds)
for i, p in enumerate(pols):
    print(f"{p.name:42s} {R[i].mean():7.3f}  diff vs base {R[i].mean() - R[0].mean():+.3f}  budget used {A[i][:, :D].mean(1).sum() / 0.3:.1f} d")
