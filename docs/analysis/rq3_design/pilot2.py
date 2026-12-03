"""Pilot on the TRAINING year 1402 only (tuning episodes, seeds 50000+): learning curves of the residual agent under a
few settings, to fix the training budget and exploration before the final run. The test year is not touched."""
import sys, time, json, numpy as np
sys.path.insert(0, "src")
import multiprocessing as mp
from tehran_carbon.config import Config
from tehran_carbon.experiments.policy_search import PolicySearch
from tehran_carbon.experiments.response import FrozenResponseModel
from tehran_carbon.rl.env import ResidualEnv
from tehran_carbon.rl.policies import ResidualPolicy, StaticPolicy

class Log:
    def log(self, m): pass
cfg = Config().resolve("rq3_daily_residual_v1")[0]
ps = PolicySearch(cfg, Log()); r = cfg["rl"]
ps.frozen = FrozenResponseModel(cfg, r["response_experiment"], lambda m: None); ps.inputs = {}
ps.env(1402)
base = StaticPolicy("hotkm", 0.2, 0.0, None, 3, None, None, "trip_km")
seeds = 50000 + np.arange(8)
VARIANTS = {
    "E intensity0.5": dict(scale=0.5, mode="intensity", params={}),
    "F intensity0.5 logstd-0.5": dict(scale=0.5, mode="intensity", params={"policy_kwargs": {"log_std_init": -0.5}}),
    "G intensity0.5 lr1e-4": dict(scale=0.5, mode="intensity", params={"learning_rate": 1.0e-4}),
    "H intensity0.5 lam0.99 n7300": dict(scale=0.5, mode="intensity", params={"gae_lambda": 0.99, "n_steps": 7300, "batch_size": 730}),
    "A scale1 logstd-1": dict(scale=1.0, params={}),
    "B scale0.5 logstd-1": dict(scale=0.5, params={}),
    "C scale1 logstd-1.5": dict(scale=1.0, params={"policy_kwargs": {"log_std_init": -1.5}}),
    "D scale1 n_steps7300": dict(scale=1.0, params={"n_steps": 7300, "batch_size": 730}),
}
TOTAL, EVERY = int(sys.argv[1]), int(sys.argv[2])

def job(name):
    import torch; torch.set_num_threads(1)
    from stable_baselines3 import PPO
    from stable_baselines3.common.callbacks import BaseCallback
    v = VARIANTS[name]; a = r["agent"]
    params = {**a["params"], **v["params"]}
    env = ResidualEnv(ps.env(1402), base, v["scale"], v.get("mode", "full"))
    model = PPO("MlpPolicy", env, seed=0, device="cpu", verbose=0, **params)
    ev = ps.env(1402)
    out = []
    class CB(BaseCallback):
        def __init__(self): super().__init__(); self.next = EVERY
        def _on_step(self):
            if self.num_timesteps >= self.next:
                self.next += EVERY
                R, C, A = ps.evaluate(ev, [ResidualPolicy("rl", self.model, base, v["scale"], v.get("mode", "full"))], seeds)
                out.append((self.num_timesteps, float(R.mean()), C[0].mean(0).tolist(), float(A[0][:, :22].mean(1).sum() / 0.3)))
                print(f"{name:24s} {self.num_timesteps:>8d}  return {R.mean():7.3f}  budget {out[-1][3]:5.1f} d", flush=True)
            return True
    t0 = time.time()
    model.learn(total_timesteps=TOTAL, callback=CB())
    model.save(f"{sys.argv[3]}/pilot_{name.split()[0]}.zip")
    return name, out, (time.time() - t0) / 60

if __name__ == "__main__":
    R, _, _ = ps.evaluate(ps.env(1402), [base], seeds)
    print(f"base {base.name}: {R.mean():.3f}", flush=True)
    with mp.get_context("fork").Pool(4) as pool:
        res = pool.map(job, sys.argv[4].split(","))
    json.dump({n: o for n, o, _ in res}, open(f"{sys.argv[3]}/pilot_{sys.argv[4]}.json", "w"))
    for n, o, m in res:
        print(n, f"{m:.0f} min", [round(x[1], 2) for x in o])
