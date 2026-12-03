"""RQ3 experiment: RL agent vs static policies in the district simulator (docs/preregistration_rq3.md).

For every study year a (training year):
  1. tune each static family on a (mean return over rl.evaluation.tune_episodes, seeds apart from the evaluation)
  2. train the agent on a, one model per seed (models/ppo_<a>_s<seed>.zip)
Then every policy (all static grid members, every agent) is evaluated on every year b with common random numbers:
episode k of year b draws the same behaviour parameters and noise for every policy, so comparisons are paired.
Daily design (rl.temporal = daily; docs/preregistration_rq3_daily.md): one step = one day; the agent sees the day's
weather (rl.daily.weather_features of the frozen daily model's dataset) and the exposure term is weighted by the day's
observed pollution severity (city mean of the daily NO2 relative to the year's mean; days without a retrieval take the
mean of their month).
Residual design (agent.residual; docs/design_rq3_residual.md, experiment rq3_daily_residual_v1, the final RQ3 design):
the agent corrects the best tuned static policy of the training year (ResidualEnv), here only its daily intensity, and
is trained with a potential-based budget price (BudgetShaping); evaluation uses the unshaped reward.
Outputs: preds/returns_<a>to<b>.npz (names, returns (P, K), components (P, K, 4), mean levers of every step),
tuned.json (tuned static policy per family and training year), metrics.json (mean returns).
"""
from __future__ import annotations

import time

import numpy as np

from ..config import Config
from ..rl.city import CityTransport
from ..rl.env import BudgetShaping, CarbonPolicyEnv, Exposure, ResidualEnv
from ..rl.policies import AgentPolicy, ResidualPolicy, StaticPolicy
from .response import FrozenResponseModel

COMPONENTS = ["co2_saved_t", "hours_lost", "energy_MJ", "dPEX_rel"]


class PolicySearch:
    def __init__(self, cfg: dict, run):
        self.cfg, self.run, self.r = cfg, run, cfg["rl"]

    def env(self, year: int) -> CarbonPolicyEnv:
        """A new environment of a year (its inputs are built once and shared)."""
        if year not in self.inputs:
            ex = Exposure(self.frozen, year, self.r["exposure"], float(self.frozen.cfg["data"]["target"]["hotspot_quantile"]),
                          Config.path(self.cfg, "interim") / "rl_emulator")
            city = CityTransport.from_config(self.cfg, year, self.frozen.F, self.frozen.ids)
            weather = severity = None
            if self.r.get("temporal") == "daily":
                city = city.daily()
                weather, severity = self.daily_inputs(year)
            self.inputs[year] = (city, ex, weather, severity)
            if ex.linear:
                n = int(ex.linear["check_samples"])
                err, size = ex.check(np.random.default_rng(0), n)
                self.run.log(f"  {year}: exposure emulator vs full model on {n} random scenarios: mean |error| of the "
                             f"PEX change {err:.5f}, mean |PEX change| {size:.5f}")
            self.run.log(f"  {year}: car EF {city.ef * 1e6:.1f} g/vkm, car trips {city.C.sum():,.0f}/day, "
                         f"road CO2 {city.road_co2.sum() / 1e6:.2f} Mt (22 districts), baseline PEX {ex.pex0.mean():.3f}, "
                         f"{city.T} steps")
        city, ex, weather, severity = self.inputs[year]
        return CarbonPolicyEnv(city, self.r, ex, weather, severity)

    def daily_inputs(self, year: int) -> tuple[np.ndarray, np.ndarray]:
        """(T, k) standardised weather seen by the agent and the (T,) pollution severity of every day."""
        from ..data.sources import SOURCES
        d, fr = self.r["daily"], self.frozen
        X = fr.data.X[year]
        w = np.stack([X[:, 0, 0, fr.data.features.index(n)] for n in d["weather_features"]], 1)   # city-wide values
        w = (w - w.mean(0)) / np.maximum(w.std(0), 1e-12)
        sv = d["severity"]
        no2 = SOURCES.get(sv["source"])(fr.cfg, fr.grid).load(year)[sv["layer"]]
        dom = fr.data.label_domain
        day = np.array([np.nanmean(no2[t][dom]) if np.isfinite(no2[t][dom]).any() else np.nan for t in range(len(no2))])
        month = CityTransport.daily_months(year)
        for m in range(1, 13):
            sel = month == m
            day[sel & ~np.isfinite(day)] = np.nanmean(day[sel]) if np.isfinite(day[sel]).any() else np.nan
        day = np.where(np.isfinite(day), day, np.nanmean(day))
        return w, day / day.mean()

    @staticmethod
    def rollout(env: CarbonPolicyEnv, policy, seed: int) -> tuple[float, np.ndarray, np.ndarray]:
        """Return, summed components (4,) and the levers of every step (T, 2 D) of one episode."""
        obs, _ = env.reset(seed=seed)
        total, comp, acts = 0.0, np.zeros(len(COMPONENTS)), []
        for _ in range(env.T):
            obs, reward, done, _, out = env.step(policy.act(obs, env))
            total += reward
            comp += [out[k] for k in COMPONENTS]
            acts.append(np.concatenate([out["restriction"], out["bus_boost"]]))
        return total, comp, np.array(acts)

    def evaluate(self, env, policies, seeds) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        R = np.zeros((len(policies), len(seeds)))
        C = np.zeros((len(policies), len(seeds), len(COMPONENTS)))
        A = np.zeros((len(policies), env.T, 2 * env.city.D))
        for i, p in enumerate(policies):
            for k, s in enumerate(seeds):
                R[i, k], C[i, k], a = self.rollout(env, p, int(s))
                A[i] += a / len(seeds)
        return R, C, A

    def train_agent(self, year: int, seed: int, timesteps: int, base: StaticPolicy | None = None,
                    price: float | None = None):
        from stable_baselines3 import PPO
        a = self.r["agent"]
        env = self.env(year)
        if base is not None:
            env = ResidualEnv(env, base, float(a["residual"]["scale"]), a["residual"].get("mode", "full"))
        if price:
            env = BudgetShaping(env, price)
        model = PPO("MlpPolicy", env, seed=seed, device=a["device"], verbose=0, **a["params"])
        model.learn(total_timesteps=timesteps)
        model.save(self.run.path("models", f"ppo_{year}_s{seed}.zip"))
        return model

    def train_all(self, jobs: list, workers: int) -> dict:
        """Train every (year, seed, timesteps, base, budget price) job; workers > 1 trains in forked processes (one CPU thread
        each, the simulator inputs already built and shared) and reloads the saved models. Same seeds, same agents."""
        from stable_baselines3 import PPO
        global _SEARCH
        models = {}
        if workers <= 1:
            for a, s, steps, base, price in jobs:
                self.run.log(f"training agent on {a}, seed {s} ({steps} steps)")
                t0 = time.time()
                models[a, s] = self.train_agent(a, s, steps, base, price)
                self.run.log(f"  trained in {(time.time() - t0) / 60:.1f} min")
            return models
        import multiprocessing as mp
        for a in {j[0] for j in jobs}:
            self.env(a)                                          # build the inputs once, before the fork
        _SEARCH = self
        self.run.log(f"training {len(jobs)} agents in {workers} processes ({jobs[0][2]} steps each)")
        with mp.get_context("fork").Pool(min(workers, len(jobs))) as pool:
            for a, s, minutes in pool.imap_unordered(_train_job, jobs):
                self.run.log(f"  agent {a}, seed {s}: trained in {minutes:.1f} min")
        for a, s, *_ in jobs:
            models[a, s] = PPO.load(self.run.path("models", f"ppo_{a}_s{s}.zip"), device=self.r["agent"]["device"])
        return models

    def run_all(self, smoke: bool = False) -> dict:
        r, years = self.r, [int(y) for y in self.cfg["years"]]
        ev, ag = dict(r["evaluation"]), dict(r["agent"])
        if smoke:
            ev.update(r["smoke"]["evaluation"])
            ag.update(r["smoke"]["agent"])
        self.frozen = FrozenResponseModel(self.cfg, r["response_experiment"], self.run.log)
        self.run.log(f"frozen response model: {self.frozen.run_id}")
        self.inputs = {}
        statics = StaticPolicy.grid(r["static"], (r.get("daily") or {}).get("weather_features", ()))
        eval_seeds = int(ev["seed"]) + np.arange(int(ev["episodes"]))
        tune_seeds = int(ev["tune_seed"]) + np.arange(int(ev["tune_episodes"]))

        static_eval = {}
        for y in years:
            env, t0 = self.env(y), time.time()
            static_eval[y] = self.evaluate(env, statics, eval_seeds)
            self.run.log(f"static policies on {y}: {len(statics)} x {len(eval_seeds)} episodes, "
                         f"{(time.time() - t0) / (env.T * len(statics) * len(eval_seeds)) * 1e3:.1f} ms per step")

        tuned, agents, metrics, bases, prices = {}, {}, {}, {}, {}
        for a in years:
            R, _, _ = self.evaluate(self.env(a), statics, tune_seeds)
            best = {}
            for i, p in enumerate(statics):
                if p.family not in best or R[i].mean() > best[p.family][1]:
                    best[p.family] = (p.name, float(R[i].mean()))
            tuned[a] = {f: n for f, (n, _) in best.items()}
            self.run.log(f"tuned on {a}: " + "; ".join(f"{n} ({v:.4f})" for n, v in best.values()))
            if ag.get("residual"):
                # residual agent: it corrects the best static policy of the training year (tuning episodes only)
                bases[a] = statics[int(np.argmax(R.mean(1)))]
                self.run.log(f"residual agent on {a}: base policy {bases[a].name}, "
                             f"correction scale {ag['residual']['scale']}, mode {ag['residual'].get('mode', 'full')}")
            if ag.get("budget_shaping") and r.get("restriction_budget_days"):
                # training-only price of a restriction day: the best static return on the tuning episodes per budget day
                prices[a] = float(R.mean(1).max()) / float(r["restriction_budget_days"])
                self.run.log(f"budget shaping on {a}: {prices[a]:.4f} per restriction day")

        jobs = [(a, int(s), int(ag["timesteps"]), bases.get(a), prices.get(a)) for a in years for s in ag["seeds"]]
        models = self.train_all(jobs, int(ag.get("workers", 1)))
        for a in years:
            agents[a] = [AgentPolicy(f"rl_s{s}", models[a, s]) if a not in bases
                         else ResidualPolicy(f"rl_s{s}", models[a, s], bases[a], float(ag["residual"]["scale"]),
                                             ag["residual"].get("mode", "full"))
                         for s in (int(s) for s in ag["seeds"])]

        for a in years:
            for b in years:
                Ra, Ca, Aa = self.evaluate(self.env(b), agents[a], eval_seeds)
                Rs, Cs, As = static_eval[b]
                names = [p.name for p in statics] + [p.name for p in agents[a]]
                np.savez_compressed(self.run.path("preds", f"returns_{a}to{b}.npz"), names=np.array(names),
                                    families=np.array([p.family for p in statics] + ["rl"] * len(agents[a])),
                                    returns=np.concatenate([Rs, Ra]), components=np.concatenate([Cs, Ca]),
                                    actions=np.concatenate([As, Aa]), seeds=eval_seeds, districts=np.array(self.frozen.ids))
                means = dict(zip(names, np.concatenate([Rs, Ra]).mean(1)))
                metrics[f"{a}to{b}"] = {"rl": float(Ra.mean()), **{f: means[n] for f, n in tuned[a].items()}}
                self.run.log(f"{a} -> {b}: " + ", ".join(f"{k} {v:.4f}" for k, v in metrics[f"{a}to{b}"].items()))
        self.run.save_json("tuned.json", {str(a): t for a, t in tuned.items()})
        if bases:
            self.run.save_json("residual_base.json", {str(a): p.name for a, p in bases.items()})
        if prices:
            self.run.save_json("budget_price.json", {str(a): v for a, v in prices.items()})
        self.run.save_json("metrics.json", {"mean_return": metrics})
        return {k: {p: round(v, 4) for p, v in m.items()} for k, m in metrics.items()}


_SEARCH: PolicySearch | None = None          # the search a forked training worker inherits


def _train_job(job) -> tuple[int, int, float]:
    import torch
    torch.set_num_threads(1)
    a, s, steps, base, price = job
    t0 = time.time()
    _SEARCH.train_agent(a, s, steps, base, price)
    return a, s, (time.time() - t0) / 60
