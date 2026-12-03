# RQ3 final design: a residual agent on the daily simulator

Written and committed **before** the run of `rq3_daily_residual_v1` (config.yaml). It fixes the agent, the decision
rule and the reports; nothing in it is changed after the test-year results are seen. Everything used to choose the
design comes from the training year 1402 (tuning episodes).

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
| Policy | PPO from scratch, 44 levers a day | **residual PPO, one value a day**: the restriction of the day = base restriction x (1 + 0.5 c), c in [-1, 1] (so 0.5 to 1.5 times the base rule, capped at r_max) |
| Starting point | random | the **best static rule of the training year** (highest mean return on the tuning episodes, seeds 50000+; the test year is not used). c = 0 is the base rule itself |
| Where to restrict | learned | the base rule's districts (in both years: the 3 districts with the most car-km) |
| Discount gamma | 0.99 | **1.0** (the evaluation return is undiscounted) |
| Observation | weather, season, budget left, ... | the same **+ share of the year still to come** (`observe_time_left`) |
| Budget in training | hard limit only | the same limit **+ a policy-invariant price** (below) |
| PPO | n_steps 3650, batch 365, GAE lambda 0.95, log std 0 | n_steps 7300, batch 730, GAE lambda 0.99, log std -1 |
| Training | 2,000,000 steps | 800,000 steps, 3 seeds per training year |

This is residual policy learning (Silver et al. 2018, *Residual Policy Learning*; Johannink et al. 2019, *Residual
Reinforcement Learning for Robot Control*): the agent starts where the best static rule is and learns *when* to
restrict more and when less. The agent sees only what a city operator sees on the morning of the day: the day's
weather (forecast), the season, the budget left and the share of the year left. It does **not** see the day's
pollution severity.

**Budget price (training only).** Using the budget today costs nothing until the budget runs out months later, so
PPO, which credits an action mostly with the rewards of the next few weeks, learns to spend too early (the H3d
failure). In training, the reward is shaped with the potential price x restriction days left, 0 at the end of the
episode (potential-based shaping, Ng, Harada & Russell 1999): every day pays the price of the restriction days it
uses and the last day also pays for the days left unused. Over an episode the shaping sums to -price x budget for
every policy, so the optimal policy is unchanged (tests/test_rl.py checks the sum); only the timing of the signal
changes. Price = mean return of the base rule on the tuning episodes / 30 days (1.03 on 1402). Evaluation and every
reported number use the plain reward.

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

## Pilot (training year 1402 only, one seed, tuning episodes)

The agent settings were chosen in a pilot on 1402 alone (deterministic return on the 8 tuning episodes, base rule
30.81). Every variant tried is listed:

| Variant | 150-200k steps | 300-400k steps | Kept? |
|---|---|---|---|
| 44 levers, scale 1.0 / 0.5, log std -1 / -1.5, n_steps 3650 / 7300 (4 variants) | 27.4-29.0 | 26.0-29.0 (falling) | no |
| one value a day, scale 0.5, no price (4 variants: log std, learning rate, GAE lambda) | 26.2-30.7 | stopped (falling or flat) | no |
| 44 levers + budget price (scale 0.5; scale 1.0 with lambda 0.99) | 29.3-30.2 | 29.3-30.6 | no |
| one value a day + budget price, lambda 0.95 | 28.3 (budget left unused) | 28.6-30.4 (unstable) | no |
| **one value a day + budget price, lambda 0.99, n_steps 7300** | 31.25 | **31.41-31.42** | **yes** |

Learning curve of the kept variant (return on the 1402 tuning episodes every 100,000 steps): 30.96, 31.25, 31.41,
31.42, 31.62, 31.92, 32.00, 31.97; it levels off after 700,000 steps, so the final agents train for 800,000 steps.
The pilot agent itself is not used; the final agents are trained afresh with seeds 0, 1, 2.

The first two rows show why the earlier agent failed: without a price on the budget, PPO drifts towards spending
early, and with 44 levers it does not find the timing gain at all.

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

Scripts and logs of the diagnostics and of the pilot: docs/analysis/rq3_design/ (run from the repository root).

## Earlier versions

The monthly design (H3), the first daily design (H3d) and its robustness checks are reported briefly in an appendix
of the thesis, with their results, as earlier versions of the agent.
