# -*- coding: utf-8 -*-
"""Request d205 (4 Dey 1405): figures (4-7) returns and (4-9) CO2 against travel time without the low-wind rule.

    python draw_d205.py <docs/analysis/rq3_results> <font dir> <out dir> [family to leave out ...]

The code of fig_d153/draw_saved.py for these two figures (same size, colours, B Nazanin lettering), with the families
given on the command line left out. With no family left out, the pictures are the ones now in the thesis
(fig_d153/fig_4-8_rq3_returns.png and fig_4-10_rq4_scorecard.png): the check at the end compares them.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402
from PIL import Image  # noqa: E402

RES, FONT, OUT = (Path(a) for a in sys.argv[1:4])
DROP = sys.argv[4:]            # families left out (d205: calm)
OUT.mkdir(parents=True, exist_ok=True)
ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "docs/thesis/v2_source"))

INK, INK2, MUTED, GRID = "#0b0b0b", "#52514e", "#8a8984", "#e6e5e0"
BLUE, ORANGE, GREEN, RED = "#0a7396", "#e0a526", "#3fa79c", "#b84a62"
DIV = ["#043e4f", "#0a7396", "#f0efec", "#e0a526", "#8c6a14"]
SERIES = ["#0a7396", "#e0a526", "#b84a62"]
WIDTH = 6.3
RC = {
    "font.family": ["Vazirmatn", "DejaVu Sans"], "font.size": 8.5, "axes.titlesize": 9, "axes.labelsize": 8.5,
    "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8, "legend.frameon": False,
    "axes.edgecolor": MUTED, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
    "axes.titlecolor": INK, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True, "lines.linewidth": 2, "figure.dpi": 100,
    "savefig.dpi": 300, "savefig.bbox": "tight", "figure.facecolor": "white", "axes.unicode_minus": True}
for f in FONT.glob("Vazirmatn-*.ttf"):
    matplotlib.font_manager.fontManager.addfont(str(f))
plt.rcParams.update(RC)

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
TRANSFERS = [(1402, 1403), (1403, 1402)]
sc = pd.read_csv(RES / "scorecard.csv")
h3 = pd.read_csv(RES / "h3.csv")
months = pd.read_csv(RES / "months.csv")


# ------------------------------------------------------------------ (4-8) returns
import fa_font  # noqa: E402

fa_font.setup(FONT)
fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 2.6), sharey=True)
order = [f for f in ["rl", "hotkm", "hotspot", "winter", "uniform", "calm", "none"] if f not in DROP]
for ax, (a, b) in zip(axes[::-1], TRANSFERS):
    tr = f"{a}to{b}"
    s = sc[sc.transfer == tr].set_index("family").reindex(order)
    y = np.arange(len(order))[::-1]
    ax.barh(y, s.ret, color=[BLUE if f == "rl" else ORANGE if f == "hotkm" else MUTED for f in order], height=0.62)
    seeds_ret = list(h3[(h3.transfer == tr) & h3.who.str.startswith("rl_s")].ret)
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

# ------------------------------------------------------------------ (4-10) scorecard
s = sc[~sc.family.isin(DROP)].groupby("family")[["ret", "cvar", "co2", "hours", "pex"]].mean()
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


if not DROP:
    here = Path(__file__).resolve().parents[1] / "fig_d153"
    for a, b in (("fa_rq3_returns.png", "fig_4-8_rq3_returns.png"), ("fa_rq4_scorecard.png", "fig_4-10_rq4_scorecard.png")):
        p, q = np.asarray(Image.open(OUT / a).convert("L"), float), np.asarray(Image.open(here / b).convert("L"), float)
        print(a, "size", p.shape, q.shape, "mean abs difference", round(float(np.abs(p - q).mean()), 3) if p.shape == q.shape else "-")
print("written to", OUT)
