# RQ3 and RQ4 numbers and figures of thesis chapter 4

`thesis_rq34.py` reads the final RQ3 run (`runs/20261203-105445_rq3_daily_residual_v1_5782ec`) and writes every number
and the three Persian figures that `docs/thesis/review/source/apply_rq34_ch4.py` puts into chapter 4:

| File | What |
|---|---|
| h3.csv | agent (mean of seeds and every seed) vs the best tuned static policy of the test year, and vs calm |
| hindsight.csv | best of all 37 static policies on the test year itself (chosen with hindsight; descriptive) |
| scorecard.csv | tuned static policies and the agent: return, CVaR 10 %, CO2 saved, person-hours, mean exposure change |
| timing.csv, months.csv | share of the budget in Aban-Bahman and on days above the median severity, budget left, per month |
| adapt.csv | agent vs its own mean restriction applied as a fixed daily rule |
| terms.csv | reward split (CO2, travel time, severity-weighted exposure); re-runs the same 30 evaluation episodes and checks the returns |
| fa_rq3_returns.png, fa_rq3_timing.png, fa_rq4_scorecard.png | Figures 10-12 of the thesis |

    python docs/analysis/rq3_results/thesis_rq34.py <run folder> <Vazirmatn ttf dir> docs/analysis/rq3_results

Vazirmatn: `npm install vazirmatn` (fonts in `node_modules/vazirmatn/fonts/ttf`). About two minutes on a CPU.
