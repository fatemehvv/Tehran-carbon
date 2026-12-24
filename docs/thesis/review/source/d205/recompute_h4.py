# -*- coding: utf-8 -*-
"""H4 (table 4-12) with and without the low-wind rule (request d205), from the saved returns of the final run.

    python3 recompute_h4.py runs/20261203-105445_rq3_daily_residual_v1_5782ec

Same statistic as evaluation/policy_tests.py (test: risk; cvar 0.10; bootstrap n 2000, seed 0, level 0.95): CVaR of
the policy screened on the training year minus the mean CVaR of the whole set (the agent seeds merged into one row).
With the calm family the numbers of runs/..._hypothesis_H4r_6b2e82/H4r_decision.csv come out (13.16, 12.01).
"""
import sys

import numpy as np

F = sys.argv[1] + "/preds"


def load(a, b, drop):
    d = np.load(f"{F}/returns_{a}to{b}.npz")
    fam, R = d["families"], d["returns"]
    keep = (fam != "rl") & ~np.isin(fam, drop)
    names = [n for n, k in zip(d["names"], keep) if k] + ["rl"]
    return names, np.vstack([R[keep], R[fam == "rl"].mean(0)])


def cvar(R):
    k = max(1, int(np.ceil(0.1 * R.shape[-1])))
    return np.sort(R, -1)[..., :k].mean(-1)


for drop in ([], ["calm"]):
    rng = np.random.default_rng(0)
    for a, b in (("1402", "1403"), ("1403", "1402")):
        _, Ra = load(a, a, drop)
        names, Rb = load(a, b, drop)
        s = int(np.argmax(Ra.mean(1)))
        stat = lambda idx: cvar(Rb[s, idx]) - cvar(Rb[:, idx]).mean()  # noqa: E731
        K = Rb.shape[1]
        boot = np.array([stat(rng.integers(0, K, K)) for _ in range(2000)])
        lo, hi = np.quantile(boot, [0.025, 0.975])
        print(f"without {drop or 'nothing'}: {a}->{b}: {len(names)} policies, screened {names[s]}, CVaR {cvar(Rb[s]):.2f}, "
              f"set mean {cvar(Rb).mean():.2f}, delta {stat(np.arange(K)):+.2f} [{lo:+.2f}, {hi:+.2f}], "
              f"worse than none somewhere: {int(((Rb - Rb[names.index('none')]) < 0).any(1).sum())}")
