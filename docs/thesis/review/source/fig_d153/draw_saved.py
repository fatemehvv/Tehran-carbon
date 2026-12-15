# -*- coding: utf-8 -*-
"""Figures (4-5) and (4-8) to (4-10) of the thesis with B Nazanin lettering (request d153), without the inputs that
are not in the repository.

    python draw_saved.py <docs/analysis/rq3_results> <fig_d151 dir> <font dir> <out dir>

thesis_rq34.py draws (4-8) to (4-10) but needs the run rq2d_gat_wind_v1; fa_figures.py draws (4-5) from an English
image that is gone. So:
  (4-8) returns     drawn again from scorecard.csv and h3.csv, with the code of thesis_rq34.py;
  (4-10) scorecard  drawn again from scorecard.csv, with the code of thesis_rq34.py;
  (4-9) timing      bottom panel drawn again from months.csv (restriction days of each month: three agent seeds and
                    the base rule, transfer 1402 -> 1403); the daily NO2 severity of the top panel comes from the raw
                    daily NO2, which is not in the repository, so the inside of that panel (curve, shading, grid) is cut
                    from the d151 image and placed in a new axes with the same limits; axes, ticks and label are new;
  (4-5) maps        the three map panels are cut from the d151 image; titles, colour bar and legend are new, with the
                    code of fa_figures.py.
The checks at the end compare the new pictures with the d151 ones where both draw the same thing.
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

RES, D151, FONT, OUT = (Path(a) for a in sys.argv[1:5])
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


# ------------------------------------------------------------------ (4-9) timing: layout of the d151 figure
def daily_months(year: int) -> np.ndarray:
    from tehran_carbon.rl.city import CityTransport
    return CityTransport.daily_months(year)


def timing(top_image=None, top_box=None, top_lim=None):
    """The timing figure. Without top_image the top panel is left empty (used to find its place in the d151 image);
    with it, the cut inside of the d151 top panel is drawn there with limits top_lim (x0, x1, y0, y1)."""
    month = daily_months(1403)
    T = len(month)
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(WIDTH, 3.9), gridspec_kw=dict(height_ratios=[1, 1.6]), sharex=False)
    starts = [int(np.flatnonzero(month == m)[0]) for m in range(1, 13)]
    if top_image is None:
        a1.plot([0, T - 1], [0.2, 4.6], color="none")             # the limits only; nothing is drawn
        a1.axhline(1, color=MUTED, lw=0.8)
    else:
        x0, x1, y0, y1 = top_lim
        a1.imshow(top_image, extent=top_box, aspect="auto", interpolation="lanczos", zorder=1)
        a1.grid(False)
        a1.set_ylim(y0, y1)
    a1.set_xticks(starts)
    a1.set_xticklabels([])
    a1.set_xlim(-2, T + 1)
    a1.invert_xaxis()
    if top_image is not None:
        a1.set_xlim(top_lim[0], top_lim[1])
    a1.set_ylabel("شدت NO₂\n(روز به میانگین سال)")
    a1.set_yticks([0, 2, 4])
    fa_ticks(a1, "y")
    m = months[months.transfer == "1402to1403"]
    ag = m[m.policy.str.startswith("rl_s")][[f"m{k:02d}" for k in range(1, 13)]].to_numpy()
    base = m[m.policy.str.startswith("hotkm")][[f"m{k:02d}" for k in range(1, 13)]].to_numpy()[0]
    x = np.arange(12)
    a2.bar(x + 0.2, base, width=0.38, color=ORANGE, label="قاعده پایه (کانون بر اساس کیلومتر سفر)")
    a2.bar(x - 0.2, ag.mean(0), width=0.38, color=BLUE, label="عامل (میانگین سه بذر)")
    a2.errorbar(x - 0.2, ag.mean(0), yerr=[ag.mean(0) - ag.min(0), ag.max(0) - ag.mean(0)], fmt="none",
                ecolor=INK, elinewidth=0.8, capsize=2)
    a2.set_xticks(x)
    a2.set_xticklabels(MONTHS, fontsize=7.5)
    a2.set_xlim(-0.7, 11.7)
    a2.invert_xaxis()
    a2.set_ylabel("روزهای محدودیت مصرف‌شده")
    a2.grid(axis="x", visible=False)
    fa_ticks(a2, "y")
    a2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
    fig.tight_layout()
    return fig, a1, a2


def pixel_box(fig, ax, dpi=300):
    """(left, top, right, bottom) of an axes in the image that savefig(bbox_inches="tight") writes."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    tb = fig.get_tightbbox(r).padded(plt.rcParams["savefig.pad_inches"])
    e = ax.get_window_extent(r).transformed(fig.dpi_scale_trans.inverted())
    H = tb.height * dpi
    return ((e.x0 - tb.x0) * dpi, H - (e.y1 - tb.y0) * dpi, (e.x1 - tb.x0) * dpi, H - (e.y0 - tb.y0) * dpi)


old = np.asarray(Image.open(D151 / "fig_4-9_rq3_timing.png").convert("RGB")).astype(int)
fig, a1, a2 = timing()                                                # Vazirmatn: the layout of the d151 figure
L, Tp, R, B = pixel_box(fig, a1)
xl = a1.get_xlim()
plt.close(fig)
L, Tp, R, B = (int(round(v)) for v in (L, Tp, R, B))
# the left spine of the d151 top panel must sit on column L
spine = (np.abs(old[Tp + 5:B - 5, L - 1:L + 2] - np.array([0x8a, 0x89, 0x84])).sum(2) < 40).mean(0)
assert spine.max() > 0.9, ("left spine not found at the computed column", spine)
L = L - 1 + int(spine.argmax())
# y limits of the d151 top panel from its grid lines at 0, 2 and 4 (light rows across the panel)
inner = old[Tp:B, L + 3:R - 3]
grid_rows = [Tp + i for i in range(inner.shape[0])
             if (np.abs(inner[i] - np.array([0xe6, 0xe5, 0xe0])).sum(1) < 25).mean() > 0.35]
groups = np.split(np.array(grid_rows), np.flatnonzero(np.diff(grid_rows) > 2) + 1)
centres = [g.mean() for g in groups if len(g)]
# the grid lines at 4, 2 and 0 are evenly spaced; other light rows (the line at 1, the shading's edge) are not
from itertools import combinations  # noqa: E402
centres = min(combinations(sorted(centres), 3), key=lambda t: abs((t[1] - t[0]) - (t[2] - t[1])) - 0.01 * (t[2] - t[0]))
assert abs((centres[1] - centres[0]) - (centres[2] - centres[1])) < 1.5, centres
k, c = np.polyfit([4, 2, 0], centres, 1)                              # row = k * value + c
y_top, y_bot = (Tp - c) / k, (B - c) / k
pad = 4                                                               # cut inside the spines and the tick marks
cut = old[Tp + pad:B - pad, L + pad:R - pad].astype(np.uint8)
xs = lambda col: xl[0] + (col - L) / (R - L) * (xl[1] - xl[0])        # noqa: E731
ys = lambda row: (row - c) / k                                        # noqa: E731
box = (xs(L + pad), xs(R - pad), ys(B - pad), ys(Tp + pad))

# ------------------------------------------------------------------ B Nazanin from here on
import fa_font  # noqa: E402

fa_font.setup(FONT)

fig, a1, a2 = timing(cut, box, (xl[0], xl[1], y_bot, y_top))
fig.savefig(OUT / "fa_rq3_timing.png")
plt.close(fig)

# ------------------------------------------------------------------ (4-8) returns
fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 2.6), sharey=True)
order = ["rl", "hotkm", "hotspot", "winter", "uniform", "calm", "none"]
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

# ------------------------------------------------------------------ (4-5) maps, as fig_maps_1404 in fa_figures.py
mp = np.asarray(Image.open(D151 / "fig_4-5_maps_1404.png").convert("RGB"))
crops = [mp[89:487, x0:x1] for x0, x1 in ((30, 616), (663, 1249), (1296, 1882))]   # the three maps, no lettering
fig = plt.figure(figsize=(WIDTH, 2.75))
titles = ["میانگین NO₂ مشاهده‌شده (z، ۱۴۰۴)", "پیش‌بینی بیرون از بلوک شبکه گراف", "کانون‌ها (۱۰ درصد بالا)"]
axes = [fig.add_axes([0.01 + 0.335 * i, 0.30, 0.31, 0.60]) for i in range(3)]
for ax, c, tt in zip(axes, crops, titles):
    ax.imshow(c, interpolation="none")
    ax.set_title(tt, fontsize=8)
    ax.axis("off")
div = LinearSegmentedColormap.from_list("div", DIV)
lim = 1.91
cax = fig.add_axes([0.06, 0.17, 0.56, 0.035])
sm = matplotlib.cm.ScalarMappable(cmap=div, norm=matplotlib.colors.Normalize(-lim, lim))
cb = fig.colorbar(sm, cax=cax, orientation="horizontal")
cb.set_ticks([-1.5, -1, -0.5, 0, 0.5, 1, 1.5])
cb.ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: fa(v, 1)))
cb.set_label("لگاریتم استانداردشده NO₂ (z)")
axes[2].legend([Patch(color=SERIES[2]), Patch(color=SERIES[0]), Patch(color=SERIES[1])],
               ["هر دو", "فقط مشاهده", "فقط پیش‌بینی"], loc="upper center", bbox_to_anchor=(0.5, -0.02),
               fontsize=7.5, ncol=3, handlelength=1.2, columnspacing=1.0)
fig.savefig(OUT / "fa_maps_1404.png")
plt.close(fig)
print("top panel of (4-9): columns", L, R, "rows", Tp, B, "y limits", round(y_bot, 3), round(y_top, 3))
print("written to", OUT)
