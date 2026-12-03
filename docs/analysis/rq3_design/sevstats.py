"""Diagnostics: how predictable is the day's pollution severity from what the agent can see (both years)?"""
import sys, numpy as np
sys.path.insert(0, "src")
from tehran_carbon.config import Config
from tehran_carbon.experiments.policy_search import PolicySearch
from tehran_carbon.experiments.response import FrozenResponseModel
class Log:
    def log(self, m): pass
cfg = Config().resolve("rq3_daily_robust_v1")[0]
ps = PolicySearch(cfg, Log()); r = cfg["rl"]
ps.frozen = FrozenResponseModel(cfg, r["response_experiment"], lambda m: None); ps.inputs = {}
print("weather features", r["daily"]["weather_features"], "r_max", r["levers"]["restriction_max"], "budget", r.get("restriction_budget_days"))
for y in (1402, 1403):
    env = ps.env(y)
    s, w, zb = env.severity, env.weather, env.zbar
    lag = lambda x, k: np.corrcoef(x[k:], x[:-k])[0, 1]
    print(f"\n{y}: severity mean {s.mean():.2f} sd {s.std():.2f} min {s.min():.2f} max {s.max():.2f}; autocorr lag1 {lag(s,1):.2f} lag2 {lag(s,2):.2f} lag7 {lag(s,7):.2f}")
    X = np.column_stack([np.ones(len(s)), w, zb.mean(1), np.sin(2*np.pi*np.arange(len(s))/len(s)), np.cos(2*np.pi*np.arange(len(s))/len(s))])
    def r2(X, y):
        b = np.linalg.lstsq(X, y, rcond=None)[0]; return 1 - ((y - X @ b)**2).sum() / ((y - y.mean())**2).sum()
    print(f"  R2 of s on (weather, mean zbar, season): {r2(X, s):.2f}; + yesterday's s: {r2(np.column_stack([X[1:], s[:-1]]), s[1:]):.2f}; yesterday's s alone: {r2(np.column_stack([np.ones(len(s)-1), s[:-1]]), s[1:]):.2f}")
    print("  corr(s, mean zbar)", round(np.corrcoef(s, zb.mean(1))[0,1], 2), " corr(s, weather):", np.round([np.corrcoef(s, w[:, j])[0,1] for j in range(w.shape[1])], 2))
    month = env.city.month
    print("  monthly mean severity:", np.round([s[month == m].mean() for m in range(1, 13)], 2))
    hi = s > np.median(s)
    print(f"  P(s_t > med | s_t-1 > med) = {hi[1:][hi[:-1]].mean():.2f}")
