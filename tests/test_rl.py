import copy

import numpy as np
import pytest

from tehran_carbon.config import Config
from tehran_carbon.rl.city import CityTransport
from tehran_carbon.rl.env import CarbonPolicyEnv
from tehran_carbon.rl.policies import StaticPolicy

RL = Config().resolve("rq3_policy_v1")[0]["rl"]
D = 3


def tiny_city(congested_kmh: float = 40.0) -> CityTransport:
    """3 districts, free flow 50 km/h, mild congestion; car faster than transit."""
    C = np.array([[1000.0, 400.0, 200.0], [300.0, 800.0, 100.0], [200.0, 100.0, 600.0]])
    L = np.array([[2.0, 8.0, 12.0], [8.0, 2.5, 6.0], [12.0, 6.0, 3.0]])
    days = np.array([31.0] * 6 + [30.0] * 5 + [29.0])
    share = np.full(12, 1 / 12)
    road = np.array([[5000.0, 3000.0, 2000.0]] * 12)
    return CityTransport([f"D{i}" for i in range(D)], C, L, share * days.sum(), days, np.linspace(0, 400, 12),
                         ef=2e-4, bus_co2=1200.0, bus_mj=1.6e7, bus_share=[0.5, 0.3, 0.2],
                         bus_riders=[3000.0, 2000.0, 1000.0], road_co2=road, road_mj=np.full(12, 1e8), speed=25.0,
                         h_free=np.full(D, 1 / 50), h0=np.full(D, 1 / congested_kmh))


def env(congested_kmh: float = 40.0, **reward) -> CarbonPolicyEnv:
    r = copy.deepcopy(RL)
    r["reward"].update(reward)
    e = CarbonPolicyEnv(tiny_city(congested_kmh), r)
    e.reset(seed=0)
    return e


def test_no_action_changes_nothing():
    e = env()
    out = e.outcome(0, np.zeros(D), np.zeros(D))
    assert out["reward"] == pytest.approx(0.0, abs=1e-12)
    assert out["co2_saved_t"] == pytest.approx(0.0, abs=1e-9) and out["hours_lost"] == pytest.approx(0.0, abs=1e-6)


def test_restriction_cuts_co2_and_costs_time():
    e = env()
    out = e.outcome(0, np.array([0.3, 0.0, 0.0]), np.zeros(D))
    assert out["co2_saved_t"] > 0 and out["hours_lost"] > 0
    assert 0 < out["shift_share"] <= 1 and out["energy_MJ"] == 0
    # a larger travel-time weight lowers the reward of the same action
    assert env(lambda_mobility=4.0).outcome(0, np.array([0.3, 0, 0]), np.zeros(D))["reward"] < out["reward"]


def test_a_trip_not_made_is_a_loss():
    e = env(congested_kmh=50.0)                                        # no congestion, so no time saved
    e.theta.update(shift=0.0, shift_boost=0.0)                         # every removed trip is suppressed
    out = e.outcome(0, np.array([0.3, 0.0, 0.0]), np.zeros(D))
    removed_hours = 0.3 * (e.city.C[:, 0] * e.noise[0] * e.city.L[:, 0]).sum() * e.city.m[0] * RL["occupancy"] / e.city.speed
    assert out["hours_lost"] == pytest.approx(removed_hours, rel=1e-9)


def test_bus_boost_costs_energy_and_respects_the_budget():
    e = env()
    used, total_energy = 0.0, 0.0
    for _ in range(12):
        _, _, done, _, out = e.step(np.ones(2 * D, np.float32))
        used += out["bus_used"]
        total_energy += out["energy_MJ"]
    assert done and total_energy > 0
    assert used == pytest.approx(RL["bus_budget"], rel=1e-6)          # max boost every month exhausts the budget


def test_delay_elasticity():
    c = tiny_city(25.0)                                                # delay = half of the time per km
    assert np.allclose(c.time_ratio(np.ones(D), 1.7), 1.0)
    assert np.allclose(c.time_ratio(np.full(D, 0.8), 1.0), 0.9)        # -20 % volume, eta 1 -> -20 % delay


def test_common_random_numbers():
    a, b = env(), env()
    a.reset(seed=7)
    b.reset(seed=7)
    assert a.theta == b.theta and np.array_equal(a.noise, b.noise)


def test_static_policies():
    policies = StaticPolicy.grid(RL["static"])
    assert len(policies) == 1 + 9 + 9 + 18 and len({p.name for p in policies}) == len(policies)
    e = env()
    hot = StaticPolicy("hotspot", 0.2, 0.5, districts=1)
    r, b = e.levers(hot.act(None, e))
    assert (r > 0).sum() == 1 and r[e.hot_rank[0]] == pytest.approx(0.2)
    km = StaticPolicy("hotkm", 0.2, 0.0, districts=1, rank="trip_km")
    assert km.name == "hotkm r=0.2 b=0 k=1 rank=trip_km" and e.levers(km.act(None, e))[0][e.trip_km_rank[0]] > 0
    winter = StaticPolicy("winter", 0.2, 0.0, months=[8])
    assert np.allclose(e.levers(winter.act(None, e))[0], 0.0)           # month 1: off


def test_gymnasium_api():
    from gymnasium.utils.env_checker import check_env
    check_env(env(), skip_render_check=True)


def test_daily_city_keeps_the_annual_totals():
    c = tiny_city()
    d = c.daily()
    assert d.T == int(c.days.sum()) and d.month[0] == 1 and d.month[-1] == 12
    assert np.isclose(d.m.sum(), c.m.sum()) and np.isclose(d.road_co2.sum(), c.road_co2.sum())


def test_daily_restriction_budget_weather_and_calm_rule():
    r = copy.deepcopy(RL)
    r.update(restriction_budget_days=5.0, bus_budget=0.0)
    city = tiny_city().daily()
    weather = np.zeros((city.T, 1))
    weather[::2, 0] = -2.0                                              # every second day is calm
    e = CarbonPolicyEnv(city, r, None, weather, np.ones(city.T))
    obs, _ = e.reset(seed=0)
    assert obs.shape == (8 + 2 * D + 2,)                                # + weather + remaining budget
    used = 0.0
    for _ in range(city.T):
        _, _, done, _, out = e.step(np.ones(2 * D, np.float32))
        used += out["restriction"].mean() / r["levers"]["restriction_max"]
        assert np.all(out["bus_boost"] == 0)
    assert done and used == pytest.approx(5.0, rel=1e-6)
    calm = StaticPolicy("calm", 0.3, 0.0, feature=0, below=-1.0)
    e.reset(seed=0)
    assert e.levers(calm.act(None, e))[0].max() > 0                    # day 0 is calm
    e.t = 1
    assert e.levers(calm.act(None, e))[0].max() == 0                   # day 1 is not


def test_residual_agent_starts_from_its_base_policy():
    from tehran_carbon.rl.env import ResidualEnv
    from tehran_carbon.rl.policies import residual_action
    base = StaticPolicy("hotkm", 0.2, 0.0, districts=1, rank="trip_km")
    a, b = env(), env()
    plain = a.step(base.act(None, a))
    wrapped = ResidualEnv(b, base, 0.5).step(np.zeros(2 * D, np.float32))   # a correction of 0 is the base rule
    assert wrapped[1] == pytest.approx(plain[1]) and np.allclose(wrapped[4]["restriction"], plain[4]["restriction"])
    big = residual_action(base.act(None, a), np.full(2 * D, 5.0), 0.5)        # the correction is bounded
    assert np.all(big <= 1) and np.allclose(big, np.clip(base.act(None, a) + 0.5, -1, 1))


def test_intensity_residual_scales_the_base_restriction():
    from tehran_carbon.rl.env import ResidualEnv
    base = StaticPolicy("hotkm", 0.2, 0.0, districts=1, rank="trip_km")
    a, b, c = env(), env(), env()
    plain = a.step(base.act(None, a))
    w = ResidualEnv(b, base, 0.5, "intensity")
    assert w.action_space.shape == (1,)
    same = w.step(np.zeros(1, np.float32))                                     # 0 = the base rule
    assert same[1] == pytest.approx(plain[1]) and np.allclose(same[4]["restriction"], plain[4]["restriction"])
    more = ResidualEnv(c, base, 0.5, "intensity").step(np.ones(1, np.float32))  # 0.2 * 1.5, every other district 0
    assert np.allclose(more[4]["restriction"], plain[4]["restriction"] * 1.5)


def test_budget_shaping_sums_to_a_constant():
    from tehran_carbon.rl.env import BudgetShaping
    r = copy.deepcopy(RL)
    r["restriction_budget_days"] = 1.0
    totals = []
    for level in (-1.0, 0.0, 1.0):                                  # no restriction, half, full (budget runs out)
        plain, shaped = CarbonPolicyEnv(tiny_city(), r), BudgetShaping(CarbonPolicyEnv(tiny_city(), r), 2.0)
        plain.reset(seed=0), shaped.reset(seed=0)
        a = np.r_[np.full(D, level), np.full(D, -1.0)].astype(np.float32)
        diff = 0.0
        for _ in range(plain.T):
            diff += shaped.step(a)[1] - plain.step(a)[1]
        totals.append(diff)
    assert np.allclose(totals, -2.0 * 1.0)                          # -price x budget, whatever the policy


def test_time_left_observation():
    r = copy.deepcopy(RL)
    r["observe_time_left"] = True
    e = CarbonPolicyEnv(tiny_city(), r)
    obs, _ = e.reset(seed=0)
    assert obs.shape == (8 + 2 * D + 1,) and obs[-1] == pytest.approx(1.0)
    obs, *_ = e.step(np.zeros(2 * D, np.float32))
    assert obs[-1] == pytest.approx(11 / 12)


def test_loss_share_ignores_rounding_of_no_action():
    from tehran_carbon.evaluation.policy_tests import loss_shares
    R = np.array([[1e-15, -2e-15, -4e-15, 3e-16],      # no action: rounding noise around zero, never a loss
                  [0.5, -0.1, 0.2, -0.3],               # a policy that loses in two episodes of four
                  [1.0, 2.0, 3.0, 4.0]])
    assert loss_shares(R).tolist() == [0.0, 0.5, 0.0]
