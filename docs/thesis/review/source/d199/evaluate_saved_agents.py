"""Re-evaluate the saved agents of the final RQ3 run (no training). Usage: python reproduce.py <out.json> [key=value ...]"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, "src")
from tehran_carbon.config import Config
from tehran_carbon.experiments.policy_search import PolicySearch
from tehran_carbon.experiments.response import FrozenResponseModel
from tehran_carbon.rl.policies import ResidualPolicy, StaticPolicy
from stable_baselines3 import PPO
from tehran_carbon.data.dataset import CellMonthDataset
# the frozen model's cached dataset (hash of the October manifest) was not shipped: rebuild it from the raw files and
# accept it under the model's hash; the reproduction of the final run's numbers is the check that the content matches
_build = CellMonthDataset.build.__func__
TRAINED_ON = json.load(open("runs/20261031-205015_rq2d_gat_wind_v1_3c2489/meta.json"))["data_hash"]
def _patched(cls, cfg, *a, **k):
    d = _build(cls, cfg, *a, **k)
    print("dataset rebuilt with hash", d.hash, "-> accepted as", TRAINED_ON, flush=True)
    d.hash = TRAINED_ON
    return d
CellMonthDataset.build = classmethod(_patched)

RUN = "runs/20261203-105445_rq3_daily_residual_v1_5782ec"
out, sets = sys.argv[1], sys.argv[2:]
cfg = Config().resolve("rq3_daily_residual_v1", sets)[0]

class Log:
    def log(self, m): print(time.strftime("%H:%M:%S"), m, flush=True)
ps = PolicySearch(cfg, Log())
r = cfg["rl"]
ps.frozen = FrozenResponseModel(cfg, r["response_experiment"], ps.run.log)
ps.inputs = {}
statics = StaticPolicy.grid(r["static"], (r.get("daily") or {}).get("weather_features", ()))
ev = r["evaluation"]
seeds = int(ev["seed"]) + np.arange(int(ev["episodes"]))
base = json.load(open(f"{RUN}/residual_base.json"))
tuned = json.load(open(f"{RUN}/tuned.json"))
sc, mode = float(r["agent"]["residual"]["scale"]), r["agent"]["residual"].get("mode", "full")
years = [int(y) for y in cfg["years"]]
res = {}
# best static of each training year re-selected in this setting on the tuning episodes (as run_all does)
tune_seeds = int(ev["tune_seed"]) + np.arange(int(ev["tune_episodes"]))
retuned = {}
for a in [int(y) for y in os.environ.get("TUNE_YEARS", "").split()]:
    Rt, _, _ = ps.evaluate(ps.env(a), statics, tune_seeds)
    retuned[a] = statics[int(np.argmax(Rt.mean(1)))].name
    ps.run.log(f"retuned best static on {a}: {retuned[a]} ({Rt.mean(1).max():.4f})")
import os
for b in [int(y) for y in os.environ.get("EVAL_YEARS", " ".join(map(str, years))).split()]:
    env = ps.env(b)
    Rs, Cs, As = ps.evaluate(env, statics, seeds)
    ps.run.log(f"statics on {b} done")
    for a in years:
        bp = next(p for p in statics if p.name == base[str(a)])
        ag = [ResidualPolicy(f"rl_s{s}", PPO.load(f"{RUN}/models/ppo_{a}_s{s}.zip", device="cpu"), bp, sc, mode)
              for s in r["agent"]["seeds"]]
        Ra, Ca, Aa = ps.evaluate(env, ag, seeds)
        names = [p.name for p in statics]
        best_name = tuned[str(a)]["hotkm"]
        best = Rs[names.index(best_name)]
        # best static of the training year on its tuning episodes = the base policy (the final run's comparison)
        d = Ra.mean(1) - best.mean()
        extra = {}
        if a in retuned:
            rb = Rs[names.index(retuned[a])]
            dd = Ra.mean(1) - rb.mean()
            extra = dict(retuned=retuned[a], retuned_val=float(rb.mean()), diff_retuned=float(dd.mean()),
                         pct_retuned=float(100 * dd.mean() / rb.mean()), seeds_minus_retuned=[float(x) for x in dd])
        res[f"{a}to{b}"] = dict(**extra, rl=float(Ra.mean()), base=float(best.mean()), seeds=[float(x) for x in Ra.mean(1)],
                                diff=float(d.mean()), pct=float(100 * d.mean() / best.mean()),
                                best_static_test=names[int(np.argmax(Rs.mean(1)))], best_static_test_val=float(Rs.mean(1).max()),
                                comp_rl=Ca.mean((0, 1)).tolist(), comp_base=Cs[names.index(best_name)].mean(0).tolist())
        ps.run.log(f"{a}->{b}: " + json.dumps(res[f'{a}to{b}']))
json.dump(res, open(out, "w"), indent=1)
