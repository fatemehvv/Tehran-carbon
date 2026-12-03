# RQ3 final design: a residual agent on the daily simulator

Written and committed **before** the run of `rq3_daily_residual_v1` (config.yaml). It fixes the agent, the decision
rule and the reports; nothing in it is changed after the test-year results are seen.

## Why the agent changes

The daily design (docs/preregistration_rq3_daily.md, H3d) and its robustness checks (docs/robustness_rq3_daily.md)
showed two weaknesses of the agent, not of the simulator:

1. **It did not pace the budget.** The H3d agent spent the whole 30-day restriction budget in months 1-4 and had
   nothing left for the polluted months 8-11. With gamma 0.99 a reward 100 days ahead counts 37 %, and the agent did
   not see how much of the year was left.
2. **It learned from scratch.** A random initial policy has to rediscover what a simple rule already does well
   (restrict the districts with the most car-km), which is hard in a 365-step episode with a budget.

## What changes (agent only)

The simulator, the reward and its weights, the restriction budget, the behaviour ranges, the static grids (all five
families, `hotkm` included), the evaluation episodes and the decision rule are those of `rq3_daily_robust_v1`.

| Setting | H3d agent | Final agent |
|---|---|---|
| Policy | PPO from scratch | **residual PPO**: action = base action + scale x correction (clipped), scale 1.0 |
| Starting point | random | the **best static rule of the training year** (highest mean return on the tuning episodes, seeds 50000+; the test year is not used) |
| Discount gamma | 0.99 | **1.0** (the evaluation return is undiscounted) |
| Observation | weather, season, budget left, ... | the same **+ share of the year still to come** (`observe_time_left`) |
| Exploration | log std 0 | log std -1 (explores close to the base rule) |
| Training | 2,000,000 steps | 1,000,000 steps, 3 seeds per training year, 4 parallel processes |

A correction of 0 is the base rule itself, so the agent starts where the best static rule is and only has to learn
*when* and *where* to restrict more or less. This is residual policy learning (Silver et al. 2018, *Residual Policy
Learning*; Johannink et al. 2019, *Residual Reinforcement Learning for Robot Control*). The agent sees only what a
city operator sees on the morning of the day: the day's weather (forecast), the season, the budget left and the
share of the year left. It does **not** see the day's pollution severity.

## Is there anything to learn? (training year 1402 only)

Before fixing this design, the room above the best static rule was measured on the **training year 1402, tuning
episodes only** (seeds 50000-50007), with hand-made diagnostic rules that are not reported as policies:

| Diagnostic rule (3 districts by car-km) | Return | vs hotkm r 0.2 |
|---|---|---|
| hotkm k 3, r 0.20 every day (best static) | 30.81 | 0 |
| r 0.18 every day (budget pacing only) | 30.80 | 0.00 |
| oracle: r 0.27 / 0.09 on days above / below the median severity | 32.15 | +1.35 |
| predicted severity from weather + season (fit on 1402): r 0.30 / 0.12 on the top third of days | 32.07 | +1.26 |
| the same, r 0.27 / 0.09 around the median | 31.68 | +0.88 |

So the gain available to an adaptive policy is in the **timing**: concentrate the budget on the days whose weather
predicts high pollution. About three quarters of the oracle gain is reachable from the weather and season the agent
already observes, so no new observation and no change of the exposure measure are needed. Pacing alone gives
nothing. (Descriptive statistics of the severity series of both years, such as its autocorrelation and its R2 on
weather + season, 0.49 and 0.54, were also looked at; no policy was evaluated on 1403.)

## Decision rule H3r (unchanged from H3d)

Transfers 1402 -> 1403 and 1403 -> 1402. Delta = mean return of the agent (mean over the 3 seeds) - mean return of
the best tuned static policy on the test year, among the tuned families none, uniform, winter, hotspot and hotkm
(calm, the reactive weather rule, is reported as a secondary comparison, as in H3d). Paired bootstrap over the 30
evaluation episodes (common random numbers), 2,000 resamples, 95 %. **Supported** if delta > 0 and the lower bound
> 0 in both transfers; **partial** if delta > 0 in both; otherwise **not supported**. H4r is H4 (CVaR 10 %) on the
same run.

## Reported whatever the outcome

1. Every seed separately (delta of each seed vs the reference); no seed is dropped or chosen.
2. The agent vs its own base rule, and vs calm.
3. Budget timing: restriction days spent per month, share spent in months 8-11 and on days above the median
   severity of the test year, and the budget left at the end of the year.
4. Adaptivity check: the agent's mean restriction of every district over the year applied as a fixed daily rule. If
   the agent beats this rule, its gain comes from adapting day by day, not from a better fixed allocation.
5. The reward split into its CO2, travel-time and exposure terms.

## Earlier versions

The monthly design (H3), the first daily design (H3d) and its robustness checks are reported briefly in an appendix
of the thesis, with their results, as earlier versions of the agent.
