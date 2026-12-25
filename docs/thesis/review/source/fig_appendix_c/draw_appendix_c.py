# -*- coding: utf-8 -*-
"""The five figures of the carbon appendix (letter ث, request d322).

    python3 draw_appendix_c.py <font dir> <out dir>

Same fonts, colours and helpers as appendices P and T. General definitions only, no numbers or data of this study (author, d335):
figures 4 and 5 are schematic, drawn from made-up numbers.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
src = (HERE.parents[1] / "fig_appendix_p" / "draw_appendix_p.py").read_text(encoding="utf-8")
src = src[:src.index("# ------------------------------------------------------------------------------------------ 1:")]
__file__ = str(HERE)
exec(src)                                                           # fonts, colours, box / arrow / label helpers


def save(fig, n, name):
    fig.savefig(OUT / f"fig_c-{n}_{name}.png")
    plt.close(fig)


# ------------------------------------------------------------------------------------------ 1: scopes
def scopes():
    fig, ax = canvas(50)
    ax.add_patch(FancyBboxPatch((33, 3), 34, 41, boxstyle="round,pad=0,rounding_size=2", fc="#fbfbf9", ec=INK2, lw=1.3,
                                ls=(0, (5, 3)), zorder=1))
    label(ax, 50, 47.3, "مرز شهر", 9.5, INK, weight="bold")
    label(ax, 50, 40, "دامنه یک: انتشار مستقیم", 9.3, BLUE, weight="bold")
    for y, t in ((31.5, "خودروها"), (21, "گرمایش ساختمان‌ها"), (10.5, "صنعت")):
        box(ax, 50, y, 26, 7.5, t, BLUE_L, BLUE, 9)
    label(ax, 85, 40, "دامنه دو: انرژی شبکه", 9.3, "#9a6d0c", weight="bold")
    box(ax, 85, 26, 25, 9, "نیروگاه\nبیرون از شهر", ORANGE_L, ORANGE, 9)
    arrow(ax, (72.2, 26), (67.6, 26), ORANGE, 1.6, 11)
    label(ax, 85, 17.5, "برق مصرفی شهر", 8.6)
    label(ax, 15, 40, "دامنه سه: دیگر انتشارها", 9.3, RED, weight="bold")
    box(ax, 15, 29, 25, 9, "تولید کالاهای\nمصرفی شهر", RED_L, RED, 9)
    box(ax, 15, 14, 25, 9, "حمل کالا و سفر\nبیرون از شهر", RED_L, RED, 9)
    for y in (29, 14):
        arrow(ax, (27.8, y), (32.4, y), RED, 1.6, 11)
    save(fig, 1, "scopes")


# ------------------------------------------------------------------------------------------ 2: tiers
def tiers():
    fig, ax = canvas(47)
    rows = ((84, 18, BLUE_L, BLUE, "سطح یک", r"$\mathrm{Tier\ 1}$", "ضریب انتشار\nپیش‌فرض راهنما"),
            (53, 27, ORANGE_L, ORANGE, "سطح دو", r"$\mathrm{Tier\ 2}$", "ضریب انتشار\nویژه کشور"),
            (22, 36, RED_L, RED, "سطح سه", r"$\mathrm{Tier\ 3}$", "داده هر فناوری،\nمدل یا اندازه‌گیری"))
    for x, h, fc, ec, t, e, s in rows:
        ax.add_patch(Rectangle((x - 14.5, 6), 29, h, fc=fc, ec=ec, lw=1.1, zorder=2))
        label(ax, x, 6 + h - 3.6, t, 10.5, INK, weight="bold")
        label(ax, x, 6 + h - 7.4, e, 8.5)
        label(ax, x, 6 + h - 13, s, 8.8, INK, linespacing=1.3)
    arrow(ax, (98, 2.2), (8, 2.2), INK2, 1.3, 11)
    ax.text(53, 2.2, "داده بیشتر و محاسبه دقیق‌تر", ha="center", va="center", fontsize=8.8, color=INK2, zorder=6,
            bbox=dict(fc="white", ec="none", pad=2.5))
    save(fig, 2, "tiers")


# ------------------------------------------------------------------------------------------ 3: from litres to CO2
def chain():
    fig, ax = canvas(27)
    xs = (89.5, 63, 36.5, 10)
    for x, t, u, fc, ec in zip(xs, ("حجم سوخت", "جرم سوخت", "انرژی", ""), ("لیتر", "کیلوگرم", "گیگاژول", "کیلوگرم"),
                               (GRAY_L, BLUE_L, BLUE_L, ORANGE_L), (MUTED, BLUE, BLUE, ORANGE)):
        box(ax, x, 11, 17, 10, "", fc, ec)
        if t:
            label(ax, x, 13, t, 9.6, INK, weight="bold")
        else:                                                       # the Persian font has no Latin letters
            label(ax, x + 1.2, 13, "جرم", 9.6, INK, weight="bold", ha="left")
            label(ax, x + .2, 12.7, r"$\mathrm{CO_2}$", 9.4, INK, ha="right")
        label(ax, x, 8.6, u, 8.6)
    for a, b, t, s in zip(xs, xs[1:], ("چگالی", "ارزش حرارتی", "ضریب انتشار"), (r"$\rho$", "NCV", "EF")):
        arrow(ax, (a - 9, 11), (b + 9, 11), INK2, 1.4, 10)
        m = (a + b) / 2
        label(ax, m, 23.5, "ضرب در " + t, 8.6, INK)
        label(ax, m, 19.6, s, 9)
        ax.plot([m, m], [17.8, 12], color=LINE, lw=.9, zorder=1)
    save(fig, 3, "chain")


# ------------------------------------------------------------------------------------------ 4: allocation (schematic)
def allocation():
    n = 8
    X, Y = np.meshgrid(np.arange(n) + .5, np.arange(n) + .5)
    point = np.zeros((n, n))
    point[5, 2] = 1
    pts = [np.linspace((0, 1.4), (8, 4.6), 4000), np.linspace((5.4, 0), (3.2, 8), 4000)]
    line = np.zeros((n, n))
    for p, w in zip(pts, (1, .55)):
        for x, y in p[:-1]:
            line[min(int(y), 7), min(int(x), 7)] += w
    area = np.exp(-((X - 4.6) ** 2 + (Y - 3.6) ** 2) / 7) + .5 * np.exp(-((X - 1.6) ** 2 + (Y - 6.2) ** 2) / 2)
    cols = plt.matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#ffffff", "#bcdbe6", BLUE, "#064a61"])
    fig, axs = plt.subplots(1, 3, figsize=(W, 2.45))
    for ax, z, t, s in zip(axs[::-1], (point, line, area), ("الف) منبع نقطه‌ای", "ب) منبع خطی", "پ) منبع سطحی"),
                           ("نیروگاه", "ترافیک خیابان‌ها", "ساختمان‌ها")):
        ax.pcolormesh(z / z.max(), cmap=cols, vmin=0, vmax=1, edgecolors=LINE, lw=.6)
        if z is point:
            ax.plot(2.5, 5.5, "^", color=RED, ms=7, mec="white", mew=.8)
        if z is line:
            for p, w in zip(pts, (2, 1.4)):
                ax.plot(p[:, 0], p[:, 1], color=RED, lw=w)
        ax.set(xlim=(0, n), ylim=(0, n), aspect="equal", xticks=[], yticks=[])
        for q in ax.spines.values():
            q.set_color(MUTED)
        ax.set_title(t, fontsize=9.3, weight="bold", pad=6)
        ax.set_xlabel(s, fontsize=8.8, color=INK2)
    fig.subplots_adjust(.01, .2, .99, .9, .08)
    c = fig.add_axes([.38, .055, .24, .035])
    c.imshow(np.linspace(1, 0, 200)[None], aspect="auto", cmap=cols, vmin=0, vmax=1)
    c.set(xticks=[], yticks=[])
    for q in c.spines.values():
        q.set_color(LINE)
    fig.text(.635, .072, "انتشار کم", fontsize=8.3, va="center", ha="left", color=INK2)
    fig.text(.365, .072, "انتشار زیاد", fontsize=8.3, va="center", ha="right", color=INK2)
    save(fig, 4, "allocation")


# ------------------------------------------------------------------------------------------ 5: Monte Carlo (schematic)
def monte_carlo():
    fig = plt.figure(figsize=(W, 2.75))
    bg = fig.add_axes([0, 0, 1, 1])
    bg.set(xlim=(0, 100), ylim=(0, 43.65))
    bg.axis("off")
    for k, (t, c) in enumerate((("مصرف سوخت", .35), ("ارزش حرارتی", .6), ("ضریب انتشار", .45))):
        a = fig.add_axes([.8, .70 - .3 * k, .19, .17])
        a.fill([0, c, 1], [0, 1, 0], color=BLUE_L)
        a.plot([0, c, 1], [0, 1, 0], color=BLUE, lw=1.7)
        a.set(xlim=(-.08, 1.08), ylim=(0, 1.1), xticks=[], yticks=[])
        for s in ("top", "right", "left"):
            a.spines[s].set_visible(False)
        a.spines["bottom"].set_color(MUTED)
        a.set_title(t, fontsize=8.8, pad=3)
        arrow(bg, (78.5, 33.5 - 13.1 * k), (71.5, 24.5 - 3 * k), MUTED, 1.2, 9)
    box(bg, 60, 21.8, 21, 15, "یک مقدار تصادفی\nاز هر ورودی و\nمحاسبه انتشار", GRAY_L, MUTED, 8.8)
    label(bg, 60, 11, "تکرار: هزاران بار", 8.5)
    arrow(bg, (49, 21.8), (43.5, 21.8), MUTED, 1.4, 10)
    r = np.random.default_rng(3)
    v = np.prod([r.triangular(.8, .8 + .5 * c, 1.3, 200000) for c in (.35, .6, .45)], axis=0)
    lo, md, hi = np.percentile(v, [5, 50, 95])
    a = fig.add_axes([.02, .16, .4, .68])
    h, e = np.histogram(v, 44)
    m = (e[1:] + e[:-1]) / 2
    a.bar(m, h, np.diff(e) * .86, color=[BLUE if lo <= x <= hi else "#b9b8b2" for x in m])
    top = h.max()
    a.plot([md, md], [0, 1.1 * top], color=ORANGE, lw=1.9)
    a.text(md, 1.12 * top, "میانه", ha="center", va="bottom", fontsize=8.8)
    for x, t, ha in ((lo, "صدک ۵", "right"), (hi, "صدک ۹۵", "left")):
        a.plot([x, x], [0, .62 * top], color=RED, lw=1.4, ls=(0, (4, 2)))
        a.text(x, .65 * top, t, ha=ha, va="bottom", fontsize=8.5)
    a.set(ylim=(0, 1.3 * top), xticks=[], yticks=[])
    for s in ("top", "right", "left"):
        a.spines[s].set_visible(False)
    a.spines["bottom"].set_color(MUTED)
    a.set_xlabel("انتشار کل", fontsize=8.8, color=INK2)
    save(fig, 5, "monte_carlo")


OUT.mkdir(parents=True, exist_ok=True)
for f in (scopes, tiers, chain, allocation, monte_carlo):
    f()
