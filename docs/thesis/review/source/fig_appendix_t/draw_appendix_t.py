# -*- coding: utf-8 -*-
"""The six figures of appendix T (reinforcement learning and policy simulation, request d322).

    python3 draw_appendix_t.py <font dir> <out dir>

Same fonts, colours and helpers as appendix P (fig_appendix_p/draw_appendix_p.py). General definitions only, no numbers or data of
this study (author, d335): figures 4, 5 and 6 are schematic; figure 3 uses epsilon 0.2.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
src = (HERE.parents[1] / "fig_appendix_p" / "draw_appendix_p.py").read_text(encoding="utf-8")
src = src[:src.index("# ------------------------------------------------------------------------------------------ 1:")]
__file__ = str(HERE)
exec(src)                                                           # fonts, colours, box / arrow / label helpers


def save(fig, n, name):
    fig.savefig(OUT / f"fig_t-{n}_{name}.png")
    plt.close(fig)


def clean(ax, left=True):
    for s in ("top", "right") + (() if left else ("left",)):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=INK2, labelsize=8, length=2.5)


def fticks(ax, xs=None, ys=None, f="{:g}"):
    neg = lambda v: "\u200e" + fa(f.format(v)).replace("-", "−")
    if xs is not None:
        ax.set_xticks(xs, [neg(v) for v in xs])
    if ys is not None:
        ax.set_yticks(ys, [neg(v) for v in ys])


# ------------------------------------------------------------------------------------------ 1: agent and environment
def loop():
    fig, ax = canvas(46)
    box(ax, 50, 39, 34, 11, "عامل", BLUE_L, BLUE, 11)
    box(ax, 50, 7, 34, 11, "محیط", ORANGE_L, ORANGE, 11)
    for x, c, ys in ((20, BLUE, (39, 7)), (76, INK2, (10, 36)), (84, RED, (4, 42))):
        side = 32.4 if x < 50 else 67.6
        ax.plot([side, x], [ys[0]] * 2, color=c, lw=1.6)
        ax.plot([x, x], ys, color=c, lw=1.6)
        arrow(ax, (x, ys[1]), (side, ys[1]), c, 1.6, 11)
    for x, t, s in ((17.6, "عمل", "Action"), (74, "مشاهده گام بعد", "Observation"), (97.5, "پاداش", "Reward")):
        label(ax, x, 25.5, t, 9.8, INK, ha="right", weight="bold")
        label(ax, x, 20, s, 8.3, ha="right")
    save(fig, 1, "loop")


# ------------------------------------------------------------------------------------------ 2: triangular distribution, delay
def assumptions():
    fig = plt.figure(figsize=(W, 2.6))
    a, b = fig.add_axes([.63, .16, .365, .7]), fig.add_axes([.075, .16, .4, .7])
    lo, c, hi = 0, .42, 1
    a.fill([lo, c, hi], [0, 1, 0], color=BLUE_L, lw=0)
    a.plot([lo, c, hi], [0, 1, 0], color=BLUE, lw=2)
    a.plot([c, c], [0, 1], color=ORANGE, lw=1.4, ls=(0, (4, 3)))
    a.set_xlim(-.16, 1.16)
    a.set_ylim(0, 1.12)
    a.set_xticks([lo, c, hi], ["کمترین\n(a)", "محتمل‌ترین\n(c)", "بیشترین\n(b)"])
    a.set_yticks([])
    a.set_ylabel("احتمال", fontsize=8.5, color=INK2)
    a.set_title("الف) توزیع مثلثی", fontsize=9, weight="bold", pad=7)
    x = np.linspace(0, 40, 200)
    for eta, col, t in ((2.5, RED, "کشش ۲٫۵"), (1.5, BLUE, "کشش ۱٫۵"), (1, MUTED, "کشش ۱")):
        y = 100 * (1 - (1 - x / 100) ** eta)
        b.plot(x, y, color=col, lw=2)
        b.text(40.8, y[-1], t, va="center", ha="left", fontsize=8)
    b.set_xlim(0, 40)
    b.set_ylim(0, 80)
    fticks(b, [0, 10, 20, 30, 40], [0, 20, 40, 60, 80])
    b.set_xlabel("کاهش ترافیک (درصد)", fontsize=8.5, color=INK2)
    b.set_ylabel("کاهش تاخیر (درصد)", fontsize=8.5, color=INK2)
    b.set_title("ب) اثر کاهش ترافیک بر تاخیر", fontsize=9, weight="bold", pad=7)
    clean(a, False)
    clean(b)
    a.tick_params(axis="x", colors=INK)
    save(fig, 2, "assumptions")


# ------------------------------------------------------------------------------------------ 3: clipped objective
def ppo():
    fig, axs = plt.subplots(1, 2, figsize=(W, 2.6))
    r, e = np.linspace(.4, 1.6, 400), .2
    for ax, A, t in ((axs[1], 1, "الف) عمل بهتر از انتظار (مزیت ۱)"), (axs[0], -1, "ب) عمل بدتر از انتظار (مزیت ‎−۱)")):
        L = np.minimum(r * A, np.clip(r, 1 - e, 1 + e) * A)
        flat = (1 + e, 1.6) if A > 0 else (.4, 1 - e)
        ax.axvspan(*flat, color=RED_L, alpha=.6, lw=0)
        ax.plot(r, r * A, color=MUTED, lw=1.4, ls=(0, (4, 3)))
        ax.plot(r, L, color=BLUE, lw=2.2)
        ax.plot(1, A, "o", color=ORANGE, ms=6.5, mec="white", mew=1.2, zorder=4)
        ax.set_xlim(.4, 1.6)
        lim = (.3, 1.75) if A > 0 else (-1.75, -.3)
        ax.set_ylim(*lim)
        fticks(ax, [.6, .8, 1, 1.2, 1.4], [A * v for v in (.4, .8, 1.2, 1.6)])
        ax.set_title(t, fontsize=9, weight="bold", pad=7)
        ax.set_xlabel("نسبت احتمال عمل، سیاست تازه به قبلی", fontsize=8.3, color=INK2)
        ax.text(np.mean(flat), lim[0] + .07, "بدون سود بیشتر", ha="center", va="bottom", fontsize=8)
        clean(ax)
    axs[1].set_ylabel("تابع هدف", fontsize=8.5, color=INK2)
    axs[1].text(1.18, 1.5, "بریده‌نشده", ha="right", fontsize=8, color=INK2)
    axs[1].text(1.4, 1.13, "بریده‌شده", ha="center", va="top", fontsize=8)
    fig.subplots_adjust(.06, .17, .995, .88, .17)
    save(fig, 3, "ppo_clip")


# ------------------------------------------------------------------------------------------ 4: residual policy (schematic)
def residual():
    fig, ax = canvas(44)
    box(ax, 87, 34, 24, 11, "قاعده پایه", GRAY_L, MUTED, 9.3)
    box(ax, 87, 10, 24, 11, "اصلاح عامل", BLUE_L, BLUE, 9.3)
    box(ax, 57, 22, 20, 11, "عمل نهایی", ORANGE_L, ORANGE, 9.3)
    arrow(ax, (74.4, 33), (67.8, 26), MUTED, 1.5, 10)
    arrow(ax, (74.4, 11), (67.8, 18), BLUE, 1.5, 10)
    x = np.linspace(4, 42, 300)
    u = (x - 4) / 38
    y = 22 + 9.5 * np.sin(2 * np.pi * (1.35 * u + .55)) * (.75 + .25 * np.sin(9 * u))
    ax.fill_between(x, 22, y, color=BLUE_L, lw=0, zorder=1)
    ax.plot(x, np.full_like(x, 22), color=MUTED, lw=1.6, ls=(0, (4, 3)), zorder=2)
    ax.plot(x, y, color=ORANGE, lw=2.2, zorder=3)
    ax.plot([4, 4, 42], [38, 5, 5], color=MUTED, lw=.9)
    label(ax, 23, 1.8, "زمان", 8.5)
    label(ax, 2, 21.5, "عمل", 8.5, rotation=90)
    for k, (c, t) in enumerate(((MUTED, "قاعده پایه"), (ORANGE, "عمل نهایی"))):
        ax.plot([40.5 - 19 * k, 37 - 19 * k], [41.5] * 2, color=c, lw=2, ls=(0, (3, 2)) if k == 0 else "-")
        label(ax, 35.8 - 19 * k, 41.5, t, 8.3, INK, ha="right")
    save(fig, 4, "residual")


# ------------------------------------------------------------------------------------------ 5: price of the budget (schematic)
def price():
    fig = plt.figure(figsize=(W * .8, 2.5))
    ax = fig.add_axes([.02, .1, .96, .88])
    cost = 1
    for x, r, t in ((1.0, .68, "روز با سود کم"), (0.0, 1.45, "روز با سود زیاد")):
        for dx, v, c in ((.26, r, BLUE), (0, -cost, MUTED), (-.26, r - cost, RED)):
            ax.bar(x + dx, v, .22, color=c, zorder=2)
        ax.text(x, 1.78, t, ha="center", va="center", fontsize=9.2, weight="bold")
    ax.axhline(0, color=INK2, lw=.9, zorder=3)
    ax.plot([.5, .5], [-1.1, 1.9], color=LINE, lw=.8)
    ax.text(1.44, .07, "صفر", ha="right", va="bottom", fontsize=8, color=INK2)
    ax.set_xlim(-.45, 1.45)
    ax.set_ylim(-1.1, 1.95)
    ax.axis("off")
    for x, c, t in ((.97, BLUE, "پاداش پیش از قیمت"), (.62, MUTED, "هزینه بودجه"), (.36, RED, "پاداش پس از قیمت")):
        fig.patches.append(Rectangle((x - .02, .015), .02, .042, transform=fig.transFigure, fc=c, ec="none"))
        fig.text(x - .03, .035, t, ha="right", va="center", fontsize=8.5)
    save(fig, 5, "budget_price")


# ------------------------------------------------------------------------------------------ 6: VaR and CVaR (schematic)
def cvar():
    x = np.linspace(-4.6, 3, 4000)
    f = np.exp(-x ** 2 / 2) / (1 + np.exp(2.2 * x)) + .55 * np.exp(-(x - .3) ** 2 / .9)      # longer lower tail
    F = np.cumsum(f) / f.sum()
    k = int(np.searchsorted(F, .1))
    var, cv, mean = x[k], (x[:k] * f[:k]).sum() / f[:k].sum(), (x * f).sum() / f.sum()
    fig = plt.figure(figsize=(W * .85, 2.55))
    ax = fig.add_axes([.05, .11, .93, .87])
    ax.fill_between(x, 0, f, color=BLUE_L, lw=0)
    ax.fill_between(x[:k + 1], 0, f[:k + 1], color=RED_L, lw=0)
    ax.plot(x, f, color=BLUE, lw=2)
    top = f.max()
    for v, c, h, t in ((cv, RED, .56, "CVaR: میانگین ده درصد بدترین"), (var, ORANGE, .82, "VaR: مرز ده درصد بدترین"),
                       (mean, INK2, 1.08, "میانگین بازده")):
        ax.plot([v, v], [0, h * top], color=c, lw=1.7, ls=(0, (4, 2)))
        ax.text(v if v == mean else v - .08, h * top, t, ha="center" if v == mean else "right", va="bottom" if v == mean else "top",
                fontsize=8.5)
    ax.annotate("ده درصد بدترین دوره‌ها", (cv - .55, .035 * top), (-3.5, .22 * top), fontsize=8.5, ha="center",
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=.9))
    ax.set_xlim(-4.6, 2.6)
    ax.set_ylim(0, 1.3 * top)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("بازده (راست بهتر است)", fontsize=8.5, color=INK2)
    ax.set_ylabel("احتمال", fontsize=8.5, color=INK2)
    clean(ax, False)
    save(fig, 6, "cvar")


OUT.mkdir(parents=True, exist_ok=True)
for f in (loop, assumptions, ppo, residual, price, cvar):
    f()
