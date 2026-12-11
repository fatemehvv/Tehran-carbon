"""Numbers and Persian figures of chapter 4 (questions 3 and 4) from the final RQ3 run (rq3_daily_residual_v1).

    python docs/analysis/rq3_results/thesis_rq34.py <run folder> <Vazirmatn ttf dir> <output dir>

Run from the repository root. Everything comes from the saved run (preds/returns_*.npz, models/, tuned.json,
residual_base.json); only the reward split re-runs the same 30 evaluation episodes (same seeds, same agents), and the
script checks that the re-run returns equal the saved ones. Outputs (<output dir>):
  h3.csv          agent (mean of seeds, every seed) vs the best tuned static policy of the test year, calm
  hindsight.csv   best of all 37 static policies on the test year itself (chosen with hindsight; descriptive only)
  scorecard.csv   tuned static policies and the agent: return, CVaR 10 %, CO2 saved, person-hours, exposure change
  timing.csv      share of the budget in Aban-Bahman, on days above the median severity, budget left, per month
  adapt.csv       agent vs its own mean restriction applied as a fixed daily rule
  terms.csv       reward split (CO2, travel time, severity-weighted exposure) of the agent seeds and the base rule
  fa_rq3_returns.png, fa_rq3_timing.png, fa_rq4_scorecard.png
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

RUN, FONT, OUT = (Path(a) for a in sys.argv[1:4])
OUT.mkdir(parents=True, exist_ok=True)

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

for f in FONT.glob("Vazirmatn-*.ttf"):
    font_manager.fontManager.addfont(str(f))

from tehran_carbon.experiments.policy_search import PolicySearch  # noqa: E402
from tehran_carbon.experiments.response import FrozenResponseModel  # noqa: E402
from tehran_carbon.rl.city import CityTransport  # noqa: E402
from tehran_carbon.rl.policies import ResidualPolicy, StaticPolicy  # noqa: E402

cfg = yaml.safe_load((RUN / "config.yaml").read_text(encoding="utf-8"))
tuned = json.loads((RUN / "tuned.json").read_text(encoding="utf-8"))
bases = json.loads((RUN / "residual_base.json").read_text(encoding="utf-8"))
r = cfg["rl"]
ag = r["agent"]
R_MAX, BUDGET = float(r["levers"]["restriction_max"]), float(r["restriction_budget_days"])
w = r["reward"]
LAM, KAPPA = float(w["lambda_mobility"]), float(w["kappa_exposure"])
YEARS = sorted(tuned)
TRANSFERS = [(a, b) for a in YEARS for b in YEARS if a != b]
CVAR = 0.10


class Log:
    @staticmethod
    def log(*a):
        print(*a)


search = PolicySearch(cfg, Log())
search.frozen, search.inputs = FrozenResponseModel(cfg, r["response_experiment"], print), {}
statics = {p.name: p for p in StaticPolicy.grid(r["static"], (r.get("daily") or {}).get("weather_features", ()))}


def cvar(x):
    k = max(1, int(np.ceil(CVAR * len(x))))
    return float(np.sort(x)[:k].mean())


def load(a, b):
    d = np.load(RUN / "preds" / f"returns_{a}to{b}.npz")
    return list(d["names"]), d["families"], d["returns"], d["components"], d["actions"], d["seeds"], list(d["districts"])


def agents(a):
    from stable_baselines3 import PPO
    base = statics[bases[a]]
    return [ResidualPolicy(f"rl_s{s}", PPO.load(RUN / "models" / f"ppo_{a}_s{s}.zip", device="cpu"), base,
                           float(ag["residual"]["scale"]), ag["residual"].get("mode", "full")) for s in ag["seeds"]]


def terms(env, policy, seeds):
    """Mean over episodes of the return and of its CO2, travel-time and exposure terms (reward units)."""
    out = np.zeros(4)
    for s in seeds:
        obs, _ = env.reset(seed=int(s))
        for _ in range(env.T):
            obs, reward, done, _, o = env.step(policy.act(obs, env))
            t = env.t - 1
            out += [reward, o["dC_rel"], -LAM * o["dT_rel"], -KAPPA * env.severity[t] * o["dPEX_rel"]]
    return out / len(seeds)


h3, hind, score, timing, months, adapt, term_rows = [], [], [], [], [], [], []
fig_data = {}
for a, b in TRANSFERS:
    names, fam, R, C, A, seeds, districts = load(a, b)
    D = len(districts)
    tr = f"{a}to{b}"
    rl = [i for i, f in enumerate(fam) if f == "rl"]
    refs = {f: names.index(n) for f, n in tuned[a].items()}
    main_refs = [i for f, i in refs.items() if f != "calm"]
    ref = main_refs[int(np.argmax(R[main_refs].mean(1)))]
    agent = R[rl].mean(0)
    h3.append(dict(transfer=tr, who="agent (mean of seeds)", ret=agent.mean(), reference=names[ref], ref_ret=R[ref].mean(),
                   delta=agent.mean() - R[ref].mean(), delta_pct=100 * (agent.mean() / R[ref].mean() - 1),
                   minus_calm=agent.mean() - R[refs["calm"]].mean()))
    for i in rl:
        h3.append(dict(transfer=tr, who=names[i], ret=R[i].mean(), reference=names[ref], ref_ret=R[ref].mean(),
                       delta=R[i].mean() - R[ref].mean(), delta_pct=100 * (R[i].mean() / R[ref].mean() - 1),
                       minus_calm=R[i].mean() - R[refs["calm"]].mean()))
    st = [i for i, f in enumerate(fam) if f != "rl"]
    best = st[int(np.argmax(R[st].mean(1)))]
    hind.append(dict(transfer=tr, n_static=len(st), best_in_hindsight=names[best], ret=R[best].mean(),
                     agent_minus_it=agent.mean() - R[best].mean()))

    env = search.env(int(b))
    month = CityTransport.daily_months(int(b))
    sev = env.severity
    high = sev > np.median(sev)
    base_i = names.index(bases[a])
    restricted = [districts[d] for d in np.flatnonzero(A[base_i][:, :D].mean(0) > 0)]
    for i in rl + [base_i]:
        days = A[i][:, :D].mean(1) / R_MAX                       # restriction days used on every day
        timing.append(dict(transfer=tr, policy=names[i], used=days.sum(), left=BUDGET - days.sum(),
                           share_aban_bahman=days[np.isin(month, [8, 9, 10, 11])].sum() / days.sum(),
                           share_high=days[high].sum() / days.sum(), districts=" ".join(map(str, restricted)),
                           last_day_with_restriction=int(np.flatnonzero(days > 1e-9)[-1]) + 1, T=env.T))
        months.append(dict(transfer=tr, policy=names[i], **{f"m{m:02d}": days[month == m].sum() for m in range(1, 13)}))
    fig_data[tr] = dict(sev=sev, month=month, agent_days=[A[i][:, :D].mean(1) / R_MAX for i in rl],
                        base_days=A[base_i][:, :D].mean(1) / R_MAX)

    # scorecard: the tuned policy of every family and the agent (mean of seeds)
    rows = {f: dict(ret=R[i].mean(), cvar=cvar(R[i]), co2=C[i, :, 0].mean() / 1e3, hours=C[i, :, 1].mean() / 1e6,
                    pex=100 * C[i, :, 3].mean() / env.T) for f, i in refs.items()}
    rows["rl"] = dict(ret=agent.mean(), cvar=cvar(agent), co2=C[rl, :, 0].mean() / 1e3, hours=C[rl, :, 1].mean() / 1e6,
                      pex=100 * C[rl, :, 3].mean() / env.T)
    for f, v in rows.items():
        score.append(dict(transfer=tr, family=f, policy=tuned[a].get(f, "rl (mean of seeds)"), **v))

    # adaptivity: the agent's mean restriction of every district as a fixed daily rule (same episodes)
    from tehran_carbon.evaluation.rq3_report import FixedRule
    fixed = [FixedRule(f"fixed {names[i]}", A[i][:, :D].mean(0)) for i in rl]
    Rf, _, _ = search.evaluate(env, fixed, seeds)
    for k, i in enumerate(rl):
        adapt.append(dict(transfer=tr, agent=names[i], ret=R[i].mean(), fixed=Rf[k].mean(), minus_fixed=R[i].mean() - Rf[k].mean(),
                          base=R[base_i].mean(), fixed_minus_base=Rf[k].mean() - R[base_i].mean()))

    # reward split, re-running the evaluation episodes
    for pol, i in list(zip(agents(a), rl)) + [(statics[bases[a]], base_i)]:
        ret, co2, tt, ex = terms(env, pol, seeds)
        assert abs(ret - R[i].mean()) < 1e-6, (pol.name, ret, R[i].mean())
        term_rows.append(dict(transfer=tr, policy=pol.name, ret=ret, co2=co2, travel_time=tt, exposure=ex))

tabs = {"h3": h3, "hindsight": hind, "scorecard": score, "timing": timing, "months": months, "adapt": adapt,
        "terms": term_rows}
for k, v in tabs.items():
    df = pd.DataFrame(v)
    df.to_csv(OUT / f"{k}.csv", index=False)
    print(f"\n{k}:\n{df.round(4).to_string(index=False)}")

# ================================================================================================ Persian figures
INK, INK2, MUTED, GRID = "#0b0b0b", "#52514e", "#8a8984", "#e6e5e0"
BLUE, ORANGE, GREEN, RED = "#0a7396", "#e0a526", "#3fa79c", "#b84a62"
WIDTH = 6.3
plt.rcParams.update({
    "font.family": ["Vazirmatn", "DejaVu Sans"], "font.size": 8.5, "axes.titlesize": 9, "axes.labelsize": 8.5,
    "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8, "legend.frameon": False,
    "axes.edgecolor": MUTED, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
    "axes.titlecolor": INK, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True, "lines.linewidth": 2, "figure.dpi": 100,
    "savefig.dpi": 300, "savefig.bbox": "tight", "figure.facecolor": "white", "axes.unicode_minus": True})
sys.path.insert(0, str(ROOT / "docs/thesis/v2_source"))
import fa_font  # noqa: E402  (B Nazanin lettering, request d153)
fa_font.setup(FONT)
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa(x, nd=None):
    if isinstance(x, str):
        return x.translate(FA)
    s = f"{x:.{nd}f}" if nd is not None else f"{x:g}"
    return s.replace("-", "−").replace(".", "٫").translate(FA)


def fa_ticks(ax, axis="both", nd=None):
    f = FuncFormatter(lambda v, p: fa(v, nd))
    if axis in ("x", "both"):
        ax.xaxis.set_major_formatter(f)
    if axis in ("y", "both"):
        ax.yaxis.set_major_formatter(f)


FAM = {"rl": "عامل یادگیری تقویتی", "hotkm": "کانون بر اساس کیلومتر سفر", "hotspot": "کانون بر اساس آلودگی",
       "winter": "فقط فصل سرد", "uniform": "یکنواخت", "calm": "روزهای کم‌باد", "none": "بدون اقدام"}
TRF = {"1402to1403": "انتقال ۱۴۰۲ به ۱۴۰۳", "1403to1402": "انتقال ۱۴۰۳ به ۱۴۰۲"}
MONTHS = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور", "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]
sc = pd.DataFrame(score)

# ---- returns of the tuned policies and the agent
fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 2.6), sharey=True)
order = ["rl", "hotkm", "hotspot", "winter", "uniform", "calm", "none"]
for ax, (a, b) in zip(axes[::-1], TRANSFERS):                    # right-to-left: the first transfer on the right
    tr = f"{a}to{b}"
    s = sc[sc.transfer == tr].set_index("family").reindex(order)
    y = np.arange(len(order))[::-1]
    ax.barh(y, s.ret, color=[BLUE if f == "rl" else ORANGE if f == "hotkm" else MUTED for f in order], height=0.62)
    seeds_ret = [h["ret"] for h in h3 if h["transfer"] == tr and h["who"].startswith("rl_s")]
    ax.scatter(seeds_ret, [y[0]] * len(seeds_ret), s=9, color=INK, zorder=3)
    for yy, v, f in zip(y, s.ret, order):
        v = 0.0 if abs(v) < 0.05 else v
        end = max([v] + (seeds_ret if f == "rl" else []))
        ax.text(end + 0.5, yy, fa(v, 1), va="center", ha="left", fontsize=7, color=INK2)
    ax.set_title(TRF[tr])
    ax.set_xlim(0, 36)
    ax.set_xlabel("میانگین بازده سالانه")
    ax.grid(axis="y", visible=False)
    fa_ticks(ax, "x")
axes[0].set_yticks(np.arange(len(order))[::-1])
axes[0].set_yticklabels([FAM[f] for f in order])
axes[0].yaxis.tick_right()
axes[1].tick_params(axis="y", length=0)
fig.tight_layout()
fig.savefig(OUT / "fa_rq3_returns.png")
plt.close(fig)

# ---- budget timing on the test year 1403 (transfer 1402 -> 1403)
d = fig_data["1402to1403"]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(WIDTH, 3.9), gridspec_kw=dict(height_ratios=[1, 1.6]), sharex=False)
t = np.arange(len(d["sev"]))
a1.plot(t, d["sev"], color=INK2, lw=0.8)
a1.axhline(1, color=MUTED, lw=0.8)
a1.fill_between(t, 1, d["sev"], where=d["sev"] > 1, color=RED, alpha=0.3, lw=0)
starts = [int(np.flatnonzero(d["month"] == m)[0]) for m in range(1, 13)]
a1.set_xticks(starts)
a1.set_xticklabels([])
a1.set_xlim(-2, len(t) + 1)
a1.invert_xaxis()                                                     # Persian calendar from right to left
a1.set_ylabel("شدت NO₂\n(روز به میانگین سال)")
fa_ticks(a1, "y")
m = np.arange(1, 13)
ag_m = np.array([[x[d["month"] == k].sum() for k in m] for x in d["agent_days"]])
base_m = np.array([d["base_days"][d["month"] == k].sum() for k in m])
x = np.arange(12)
a2.bar(x + 0.2, base_m, width=0.38, color=ORANGE, label="قاعده پایه (کانون بر اساس کیلومتر سفر)")
a2.bar(x - 0.2, ag_m.mean(0), width=0.38, color=BLUE, label="عامل (میانگین سه بذر)")
a2.errorbar(x - 0.2, ag_m.mean(0), yerr=[ag_m.mean(0) - ag_m.min(0), ag_m.max(0) - ag_m.mean(0)], fmt="none",
            ecolor=INK, elinewidth=0.8, capsize=2)
a2.set_xticks(x)
a2.set_xticklabels(MONTHS, fontsize=7.5)
a2.set_xlim(-0.7, 11.7)
a2.invert_xaxis()
a2.set_ylabel("روزهای محدودیت خرج‌شده")
a2.grid(axis="x", visible=False)
fa_ticks(a2, "y")
a2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
fig.tight_layout()
fig.savefig(OUT / "fa_rq3_timing.png")
plt.close(fig)

# ---- scorecard: CO2 saved vs travel time (mean of the two transfers)
s = sc.groupby("family")[["ret", "cvar", "co2", "hours", "pex"]].mean()
fig, ax = plt.subplots(figsize=(WIDTH * 0.8, 3.0))
for f, v in s.iterrows():
    c = BLUE if f == "rl" else ORANGE if f == "hotkm" else MUTED
    ax.scatter(v.hours, v.co2, s=36, color=c, zorder=3)
    dx, dy, ha = {"rl": (0, 50, "center"), "hotkm": (0.3, 0, "left"), "winter": (0, 38, "center"),
                  "calm": (0, -38, "center")}.get(f, (-0.25, 0, "right"))
    ax.annotate(FAM[f], (v.hours, v.co2), xytext=(v.hours + dx, v.co2 + dy), ha=ha, va="center", fontsize=7.5,
                color=INK2)
ax.axvline(0, color=MUTED, lw=0.8)
ax.set_xlabel("تغییر زمان سفر (میلیون نفر–ساعت در سال؛ منفی یعنی صرفه‌جویی)")
ax.set_ylabel("کاهش CO₂ (هزار تن در سال)")
lo = min(s.hours.min(), 0)
ax.set_xlim(lo - 3.5, 1.5)
ax.set_ylim(-40, 700)
fa_ticks(ax)
fig.tight_layout()
fig.savefig(OUT / "fa_rq4_scorecard.png")
plt.close(fig)
print("\nfigures written to", OUT)
