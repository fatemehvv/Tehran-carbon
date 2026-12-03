# Final RQ3 run (rq3_daily_residual_v1), run in a cloud session

`runs/` is not versioned, so the run folders of the final RQ3 experiment are committed here explicitly
(`git add -f`): the experiment itself and its analyses.

**H4r recomputed (12 Azar 1405).** The first H4r run counted a policy as harmful when its return was below zero in
more than half of the episodes, with a plain `R < 0`. "No action" returns floating-point noise of about 1e-15 around
zero, so it counted as the one harmful policy of the 1402->1403 transfer. `policy_tests.loss_shares` now treats a
return within 1e-9 of zero as no loss (commit 7e2f2e9, with a test). Recomputed from the same returns: delta, intervals
and verdict are identical (+13.16 [+12.88, +13.59] and +12.01 [+11.71, +12.48]); harmful policies 0 and 0 (was 1 and
0), and no policy has a negative return in any episode (loss share of the set 0, was 0.014 and 0.013, all from no
action).

| Run | What |
|---|---|
| runs/20261203-105445_rq3_daily_residual_v1_5782ec | agents (models/), returns of every policy (preds/), tuned.json, residual_base.json, budget_price.json |
| runs/20261203-113103_hypothesis_H3r_6b2e82 | decision rule H3r |
| runs/20261203-113104_hypothesis_H4r_6b2e82 | decision rule H4r, first computation (read by thesis steps 10 and 11) |
| runs/20261203-141259_hypothesis_H4r_6b2e82 | decision rule H4r, recomputed after the loss-share fix (current; thesis step 15) |
| runs/20261203-113108_rq3_report_6b2e82 | per-seed deltas, budget timing, adaptivity check, components |

To register them on another machine (e.g. the laptop), append the rows of `registry_rows_rq3_residual.csv` (without
its header) to `runs/registry.csv`.
