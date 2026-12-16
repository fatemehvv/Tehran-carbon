# One-day announcement lag of the RQ3 agent

Defence question: the daily restriction has to be announced the evening before, not on the morning of the day.
`lag_test.py` (see its docstring) re-evaluates the six trained residual agents of the final RQ3 run
(`runs/20261203-105445_rq3_daily_residual_v1_5782ec`) on the same 30 paired evaluation episodes, with the
observation of day t built on the evening of day t-1:

- **A, realistic:** the forecasts for day t as in the main run; the previous-day outcomes are one day older (day t-2).
- **B, no forecast:** every day-t input replaced by its day t-1 value (tomorrow is like today); outcomes of day t-2.

The agents were not retrained (stress test: they were trained with the day-t observation). Before the lagged runs the
script re-runs the plain environment and checks that it reproduces the saved returns (max difference 0.00 in both
transfers). Difference = agent minus the base rule (hotkm, districts 2, 3, 6, 20 % every day), 95 % t-interval over the
30 paired episodes (`lag_eval.csv`):

| Transfer | No lag (thesis) | A: realistic | B: no forecast |
|---|---|---|---|
| 1402 -> 1403 | +1.42 [+1.40, +1.44] | +1.42 [+1.40, +1.44] | +1.33 [+1.31, +1.34] |
| 1403 -> 1402 | +0.77 [+0.75, +0.79] | +0.77 [+0.75, +0.79] | +0.66 [+0.64, +0.68] |

Every seed stays above the base rule in every case (B: +1.08 to +1.54 and +0.52 to +0.91). The lag of the outcomes
alone (A) changes nothing; with no weather forecast at all (B) the agent keeps 94 % and 86 % of its gain. Run here with
the uploaded raw data (all 149 files match `data/raw/MANIFEST.csv`); the frozen model's dataset hash a73ab7e18195 is
that of the manifest at training time (three 1404 files were added to the manifest later).

    python docs/analysis/rq3_lag/lag_test.py runs/20261203-105445_rq3_daily_residual_v1_5782ec docs/analysis/rq3_lag eval
