# -*- coding: utf-8 -*-
"""The six figures of appendix P (deep learning and graph networks, request d322).

    python3 draw_appendix_p.py <font dir> <out dir>

<font dir> holds the B Nazanin .ttf (request d153) and Vazirmatn-*.ttf. Colours of the figures of chapters 3 and 4: blue for
the network, mustard for the output, crimson for the emphasis, grey for the input. The worked numbers are those of the text of
the appendix (appendix_p_text.md). Figures 2 and 5 are schematic. Figure 6 is the real validation design: the blocks of
src/tehran_carbon/data/splits.py (22 km, buffer 2 km) on the label domain of draw_study_area.py (OSM county boundaries, so the
domain differs from the thesis's own by a few cells at the edge; no count is printed).
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402

FONT, OUT = sys.argv[1], Path(sys.argv[2])
HERE = Path(__file__).resolve()
REPO = HERE.parents[5]
INK, INK2, MUTED, LINE = "#0b0b0b", "#52514e", "#8a8984", "#d9d8d3"
BLUE, BLUE_L, ORANGE, ORANGE_L = "#0a7396", "#e3f0f5", "#e0a526", "#fbf3df"
RED, RED_L, GRAY_L = "#b84a62", "#f8e6ea", "#f2f1ed"
W = 6.3
plt.rcParams.update({"font.size": 8.5, "text.color": INK, "savefig.dpi": 300, "savefig.bbox": "tight",
                     "savefig.pad_inches": 0.04, "figure.facecolor": "white"})
sys.path.insert(0, str(HERE.parents[3] / "v2_source"))
import fa_font  # noqa: E402
fa_font.setup(FONT)
FA = str.maketrans("0123456789.", "۰۱۲۳۴۵۶۷۸۹٫")


def fa(s):
    return str(s).translate(FA)


def canvas(h, x=100.0):
    """Axes in units of 1/100 of the width, equal aspect."""
    fig = plt.figure(figsize=(W, W * h / x))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, x)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def node(ax, x, y, r=2.6, fc=BLUE_L, ec=BLUE, t=None, size=8.5, lw=1.1, weight="normal", z=3):
    ax.add_patch(Circle((x, y), r, fc=fc, ec=ec, lw=lw, zorder=z))
    if t is not None:
        ax.text(x, y, t, ha="center", va="center", fontsize=size, weight=weight, zorder=z + 1)


def arrow(ax, p, q, color=BLUE, lw=1.1, head=8, z=2, dashed=False, **k):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=head, lw=lw, color=color, zorder=z,
                                 linestyle=(0, (3, 2)) if dashed else "-", shrinkA=0, shrinkB=0, **k))


def between(ax, p, q, ra, rb, **k):
    """Arrow between two circles, from edge to edge."""
    p, q = np.array(p, float), np.array(q, float)
    u = (q - p) / np.linalg.norm(q - p)
    arrow(ax, p + u * (ra + .5), q - u * (rb + .5), **k)


def box(ax, x, y, w, h, t, fc=BLUE_L, ec=BLUE, size=8, weight="bold", lw=0.9):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=1.1", fc=fc, ec=ec,
                                lw=lw, zorder=2))
    ax.text(x, y, t, ha="center", va="center", fontsize=size, weight=weight, zorder=3, linespacing=1.25)


def label(ax, x, y, t, size=8, color=INK2, **k):
    k.setdefault("ha", "center")
    ax.text(x, y, t, va="center", fontsize=size, color=color, zorder=5, **k)


def save(fig, n, name):
    fig.savefig(OUT / f"fig_p-{n}_{name}.png")
    plt.close(fig)


# ------------------------------------------------------------------------------------------ 1: multilayer perceptron
def mlp():
    fig, ax = canvas(74)
    label(ax, 98, 71.5, "الف) شبکه با دو لایه پنهان", 9, INK, ha="right", weight="bold")
    X, N = [88, 63, 38, 13], [4, 5, 5, 1]
    Y = [[53 + (k - (n - 1) / 2) * 6.6 for k in range(n)] for n in N]
    sty = [(GRAY_L, MUTED), (BLUE_L, BLUE), (BLUE_L, BLUE), (ORANGE_L, ORANGE)]
    for l in range(3):
        for a in Y[l]:
            for b in Y[l + 1]:
                ax.plot([X[l] - 2.5, X[l + 1] + 2.5], [a, b], color=MUTED, lw=0.45, alpha=.75, zorder=1)
    for x, ys, (f, e) in zip(X, Y, sty):
        for y in ys:
            node(ax, x, y, 2.5, f, e)
    for x, t in zip(X, ["لایه ورودی", "لایه پنهان ۱", "لایه پنهان ۲", "لایه خروجی"]):
        label(ax, x, 33.5, t, 8, INK)
    ax.plot([2, 98], [29.5, 29.5], color=LINE, lw=.8)
    label(ax, 98, 26.3, "ب) محاسبه درون یک نورون", 9, INK, ha="right", weight="bold")
    for y, v, w in ((18.5, "۲", "وزن ۰٫۵"), (6.5, "۳", "وزن ۰٫۲")):
        node(ax, 88, y, 3, GRAY_L, MUTED, v, 9.5)
        between(ax, (88, y), (59, 12.5), 3, 6.2, color=MUTED)
        label(ax, 75, y + (.9 if y > 12 else -.9), w, 7.8, INK)
    box(ax, 57, 12.5, 15, 9.5, "جمع وزن‌دار\nو اریبی ۰٫۱", weight="normal", size=7.8)
    arrow(ax, (49, 12.5), (39.3, 12.5))
    label(ax, 44, 15.2, "۱٫۷", 8.8, INK)
    box(ax, 32, 12.5, 13.6, 9.5, "تابع\nSiLU", weight="normal", size=7.8)
    arrow(ax, (24.7, 12.5), (16.8, 12.5))
    node(ax, 12, 12.5, 4.1, ORANGE_L, ORANGE, "۱٫۴۴", 8.8)
    label(ax, 88, 1.4, "ورودی‌ها", 7.8)
    label(ax, 12, 5.6, "خروجی", 7.8)
    save(fig, 1, "mlp")


# ------------------------------------------------------------------------------------------ 2: overfitting (schematic)
def overfitting():
    fig = plt.figure(figsize=(W * .8, 2.75))
    ax = fig.add_axes([.06, .1, .92, .88])
    x = np.linspace(0, 1, 300)
    tr = .17 + .76 * np.exp(-4.2 * x)
    va = tr + .05 + .44 * x ** 2.2
    k = int(va.argmin())
    ax.axvspan(x[k], 1, color=RED_L, alpha=.55, lw=0, zorder=0)
    ax.plot(x, tr, color=BLUE, lw=2)
    ax.plot(x, va, color=RED, lw=2)
    ax.plot([x[k]] * 2, [0, 1.02], color=ORANGE, lw=1.5, ls=(0, (4, 3)), zorder=1)
    ax.plot(x[k], va[k], "o", color=ORANGE, ms=6.5, mec="white", mew=1.2, zorder=4)
    ax.text(.985, va[-1] + .035, "خطای داده تازه", ha="right", va="bottom", fontsize=8.5)
    ax.text(.985, tr[-1] - .04, "خطای آموزش", ha="right", va="top", fontsize=8.5)
    ax.text((x[k] + 1) / 2, .95, "بیش‌برازش", ha="center", fontsize=9, weight="bold")
    ax.text(x[k] / 2 + .05, .95, "یادگیری الگوی کلی", ha="center", fontsize=9, weight="bold")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.02)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("تعداد دورهای کامل آموزش", fontsize=8.5, color=INK2)
    ax.set_ylabel("خطا", fontsize=8.5, color=INK2)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    save(fig, 2, "overfitting")


# ------------------------------------------------------------------------------------------ 3: early, late, gated fusion
def fusion():
    fig, ax = canvas(83)
    names = ["ترافیک", "انرژی", "آلودگی", "زمینه"]
    for x in (33.3, 66.7):
        ax.plot([x, x], [1, 82], color=LINE, lw=.8)
    P = [("زودهنگام", 83.6), ("دیرهنگام", 50), ("دروازه‌ای", 16.4)]
    for t, c in P:
        label(ax, c, 80, "همجوشی " + t, 9.2, INK, weight="bold")
        for k, n in enumerate(names):
            box(ax, c + 11.4 - 7.6 * k, 71, 7, 5.6, n, GRAY_L, MUTED, 6.9, "normal")
    # early
    c = P[0][1]
    for k in range(4):
        arrow(ax, (c + 11.4 - 7.6 * k, 67.7), (c + 11.4 - 7.6 * k, 61.2), MUTED)
    box(ax, c, 57, 30, 7.2, "کنار هم گذاشتن ویژگی‌ها", weight="normal", size=7.6)
    arrow(ax, (c, 52.9), (c, 41.2))
    box(ax, c, 36.8, 30, 7.6, "یک رمزگذار مشترک")
    arrow(ax, (c, 32.5), (c, 10.7))
    # late
    c = P[1][1]
    for k in range(4):
        x = c + 11.4 - 7.6 * k
        arrow(ax, (x, 67.7), (x, 60.7), MUTED)
        box(ax, x, 57, 7, 6.4, "رمزگذار", weight="normal", size=6.5)
        arrow(ax, (x, 53.3), (x, 46.7))
        box(ax, x, 43, 7, 6.4, "پیش‌بینی", ORANGE_L, ORANGE, 6.5, "normal")
        arrow(ax, (x, 39.3), (x * .55 + c * .45, 29.8))
    box(ax, c, 24.6, 30, 9.4, "میانگین وزنی\nوزن یکسان برای همه سلول‌ها", RED_L, RED, 7.3, "normal")
    arrow(ax, (c, 19.4), (c, 10.7))
    # gated
    c = P[2][1]
    for k in range(4):
        x = c + 11.4 - 7.6 * k
        arrow(ax, (x, 67.7), (x, 60.7), MUTED)
        box(ax, x, 57, 7, 6.4, "رمزگذار", weight="normal", size=6.5)
        w = (.53, .20, .20, .07)[k]
        arrow(ax, (x, 53.3), (x * .55 + c * .45, 39.8), lw=.7 + 4.2 * w, head=7 + 7 * w)
        label(ax, x + (1.6 if k < 2 else -1.6), 49.5, fa(f"{w:.2f}"), 6.8, INK, ha="left" if k < 2 else "right")
    box(ax, c, 34.6, 30, 9.4, "دروازه (سافت‌مکس)\nوزن جدا برای هر سلول و ماه", RED_L, RED, 7.3, "normal")
    arrow(ax, (c, 29.4), (c, 24.4))
    box(ax, c, 20.6, 30, 7, "نمایش ترکیب‌شده", weight="normal", size=7.6)
    arrow(ax, (c, 16.7), (c, 10.7))
    for _, c in P:
        box(ax, c, 6.6, 30, 7.4, "پیش‌بینی نهایی", ORANGE_L, ORANGE)
    save(fig, 3, "fusion")


# ------------------------------------------------------------------------------------------ 4: message passing
def aggregation():
    fig, ax = canvas(56)
    ax.plot([44.5, 44.5], [1, 55], color=LINE, lw=.8)
    label(ax, 98, 53, "الف) یک لایه گراف", 9, INK, ha="right", weight="bold")
    c = (74, 32)
    for ang, v in ((68, "۴"), (0, "۶"), (-68, "۸")):
        q = (c[0] + 15 * np.cos(np.radians(ang)), c[1] + 14 * np.sin(np.radians(ang)))
        node(ax, *q, 3.2, t=v, size=10)
        between(ax, q, c, 3.2, 4, lw=1.4)
    node(ax, *c, 4, ORANGE_L, ORANGE, "۲", 11, 1.5, "bold")
    node(ax, 52, 32, 4, ORANGE, ORANGE, "۴", 11, 1.5, "bold")
    between(ax, c, (52, 32), 4, 4, color=INK2, lw=1.3)
    label(ax, 52, 25.2, "مقدار تازه", 7.8)
    box(ax, 72, 7.6, 51, 11.6, "میانگین همسایه‌ها: ۶\nنیمی از ۲ و نیمی از ۶ می‌شود ۴", "white", LINE, 7.9, "normal")
    # (b) the 24 neighbours: eight directions at 1, 3 and 9 cells
    label(ax, 42, 53, "ب) همسایه‌های یک سلول", 9, INK, ha="right", weight="bold")
    s, x0, y0 = 1.92, 3.2, 12.2
    col = {1: BLUE, 3: ORANGE, 9: RED}
    for i in range(19):
        for j in range(19):
            dy, dx = i - 9, j - 9
            d = max(abs(dy), abs(dx))
            hit = d in col and (dy == 0 or dx == 0 or abs(dx) == abs(dy))
            ax.add_patch(Rectangle((x0 + j * s, y0 + i * s), s, s, fc=INK if d == 0 else col[d] if hit else GRAY_L,
                                   ec="white", lw=.7, zorder=2))
    for k, (d, t) in enumerate(((1, "۱ سلول"), (3, "۳ سلول"), (9, "۹ سلول"))):
        x = 38.6 - 12.6 * k
        ax.add_patch(Rectangle((x - 1, 6.6), 2, 2, fc=col[d], ec="none"))
        label(ax, x - 1.8, 7.5, t, 7.6, INK, ha="right")
    ax.add_patch(Rectangle((37.6, 1.8), 2, 2, fc=INK, ec="none"))
    label(ax, 36.8, 2.7, "سلول موردنظر", 7.6, INK, ha="right")
    save(fig, 4, "aggregation")


# ------------------------------------------------------------------------------------------ 5: attention (schematic)
def attention():
    fig, ax = canvas(52)
    ax.plot([50, 50], [1, 51], color=LINE, lw=.8)
    ang = [90, 162, 234, 306, 18]
    att = [.10, .45, .20, .10, .15]
    for cx, t, w in ((76, "میانگین: سهم برابر", [.2] * 5), (24, "توجه: سهم آموخته‌شده", att)):
        label(ax, cx, 49.5, t, 9.2, INK, weight="bold")
        c = np.array([cx, 24.0])
        for a, v in zip(ang, w):
            u = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))])
            q = c + 17 * u
            hot = v > .3
            node(ax, *q, 3, RED_L if hot else BLUE_L, RED if hot else BLUE)
            between(ax, q, c, 3, 3.9, color=RED if hot else BLUE, lw=.6 + 8 * v, head=7 + 14 * v)
            n = np.array([-u[1], u[0]]) * (3.1 if a in (90, 234, 18) else -3.1)
            label(ax, *(c + 9.8 * u + n), fa(f"{v:.2f}"), 7.8, INK)
        node(ax, *c, 3.9, ORANGE_L, ORANGE, lw=1.5)
    arrow(ax, (2, 45), (9.5, 41.6), INK2, 1.6, 10)
    label(ax, 3.4, 40.6, "باد", 8.2, INK)
    save(fig, 5, "attention")


# ------------------------------------------------------------------------------------------ 6: spatial block validation
def blocks():
    import pandas as pd
    from scipy.ndimage import distance_transform_edt
    from shapely import contains_xy, wkt
    from shapely.ops import unary_union

    H, Wd, LON0, LAT0, D = 72, 126, 50.85, 35.95, 1 / 120
    ky = KM_DEG * D
    kx = ky * np.cos(np.radians(LAT0 - H * D / 2))
    lon, lat = np.meshgrid(LON0 + (np.arange(Wd) + .5) * D, LAT0 - (np.arange(H) + .5) * D)
    b = json.load(open(HERE.parents[1] / "fig_study_area" / "osm_bounds.json", encoding="utf-8"))
    dom = contains_xy(unary_union([wkt.loads(v) for v in b["counties"].values()]), lon, lat)
    cols = ["road_transport", "buildings_residential", "buildings_commercial", "industry", "power_plants_CORE",
            "power_plants_METRO"]
    for y in (1402, 1403):
        inv = pd.read_csv(REPO / f"legacy/rq1_v2/outputs/v2/{y}/L2/L2_grid_1km_{y}.csv", encoding="utf-8-sig")
        dom &= (inv.sort_values("cell_id")[cols].sum(axis=1).values > 0).reshape(H, Wd)
    rr, cc = np.where(dom)
    code = (rr * ky // 22).astype(int) * 1000 + (cc * kx // 22).astype(int)
    ids = np.unique(code)
    fold = np.full(dom.shape, -1)
    fold[dom] = np.searchsorted(ids, code)
    n = np.bincount(fold[dom])
    print("domain", dom.sum(), "blocks", len(ids), n.tolist())
    k = TEST if TEST is not None else int(n.argmax())
    te = fold == k
    near = dom & ~te & (distance_transform_edt(~te, sampling=(ky, kx)) <= 2)

    fig, axs = plt.subplots(1, 2, figsize=(W, 2.75))
    ext = [0, Wd * kx, H * ky, 0]
    cl = np.zeros(dom.shape)
    cl[dom] = 1
    cl[near] = 2
    cl[te] = 3
    rnd = np.zeros(dom.shape)
    rnd[dom] = np.where(np.random.default_rng(1).random(dom.sum()) < te.sum() / dom.sum(), 3, 1)
    r0, r1, c0, c1 = rr.min() * ky, (rr.max() + 1) * ky, cc.min() * kx, (cc.max() + 1) * kx
    cm = ListedColormap(["white", "#a6cddd", ORANGE, RED])
    for ax, m, t in ((axs[1], rnd, "الف) تقسیم تصادفی"), (axs[0], cl, "ب) تقسیم بلوکی این پژوهش")):
        ax.imshow(m, extent=ext, cmap=cm, vmin=0, vmax=3, interpolation="nearest")
        ax.set_xlim(c0 - 1.5, c1 + 1.5)
        ax.set_ylim(r1 + 1.5, r0 - 1.5)
        ax.set_title(t, fontsize=9, weight="bold", pad=5)
        ax.axis("off")
    ax = axs[0]
    for v in np.arange(0, Wd * kx + 22, 22):
        if c0 < v < c1:
            ax.plot([v, v], [r0, r1], color=INK2, lw=.6, ls=(0, (3, 2)))
    for v in np.arange(0, H * ky + 22, 22):
        if r0 < v < r1:
            ax.plot([c0, c1], [v, v], color=INK2, lw=.6, ls=(0, (3, 2)))
    axs[1].plot([c1 - 21, c1 - 1], [r1 - 3, r1 - 3], color=INK, lw=1.6, solid_capstyle="butt")
    axs[1].text(c1 - 11, r1 - 4.2, "۲۰ کیلومتر", ha="center", va="bottom", fontsize=7.3)
    fig.subplots_adjust(0, .13, 1, .9, .04)
    X = [.97, .72, .43]
    for x, c, t in zip(X, ("#a6cddd", RED, ORANGE), ("سلول آموزش", "سلول آزمون", "حذف‌شده (تا ۲ کیلومتر)")):
        fig.patches.append(Rectangle((x - .017, .035), .017, .038, transform=fig.transFigure, fc=c, ec=MUTED, lw=.5))
        fig.text(x - .025, .054, t, ha="right", va="center", fontsize=8)
    save(fig, 6, "block_cv")


KM_DEG, TEST = 111.32, None
OUT.mkdir(parents=True, exist_ok=True)
for f in (mlp, overfitting, fusion, aggregation, attention, blocks):
    f()
