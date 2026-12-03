# Final RQ3 run (rq3_daily_residual_v1), run in a cloud session

`runs/` is not versioned, so the four run folders of the final RQ3 experiment are committed here explicitly
(`git add -f`): the experiment itself and its three analyses.

| Run | What |
|---|---|
| runs/20261203-105445_rq3_daily_residual_v1_5782ec | agents (models/), returns of every policy (preds/), tuned.json, residual_base.json, budget_price.json |
| runs/20261203-113103_hypothesis_H3r_6b2e82 | decision rule H3r |
| runs/20261203-113104_hypothesis_H4r_6b2e82 | decision rule H4r |
| runs/20261203-113108_rq3_report_6b2e82 | per-seed deltas, budget timing, adaptivity check, components |

To register them on another machine (e.g. the laptop), append the rows of `registry_rows_rq3_residual.csv` (without
its header) to `runs/registry.csv`.
