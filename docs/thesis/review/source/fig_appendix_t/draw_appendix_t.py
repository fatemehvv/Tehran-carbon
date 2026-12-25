# -*- coding: utf-8 -*-
"""The six figures of appendix T (reinforcement learning and policy simulation, request d322).

    python3 draw_appendix_t.py <font dir> <out dir>

Same fonts, colours and helpers as appendix P (fig_appendix_p/draw_appendix_p.py). Figure 2: the assumed ranges of
configs/config.yaml (rq3_policy_v1, behaviour). Figure 3: the clipped objective of PPO with epsilon 0.2. Figure 5: the worked
example of the text (illustrative rewards, the real budget price of 1402). Figure 6: the 30 evaluation episodes of
rq3_daily_residual_v1, transfer 1402 -> 1403 (agent = mean of its three seeds, as in the thesis).
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[5]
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
    fig, ax = canvas(52)
    box(ax, 50, 44, 38, 13, "", BLUE_L, BLUE)
    label(ax, 50, 47, "عامل (شبکه سیاست)", 9.5, INK, weight="bold")
    label(ax, 50, 41.6, "نقش مدیر شهری", 8, INK2)
    box(ax, 50, 8, 38, 13, "", ORANGE_L, ORANGE)
    label(ax, 50, 11, "محیط (شبیه‌ساز سیاست)", 9.5, INK, weight="bold")
    label(ax, 50, 5.6, "۲۲ منطقه تهران، هر گام یک روز", 8, INK2)
    ax.plot([30.6, 19], [44, 44], color=BLUE, lw=1.6)
    ax.plot([19, 19], [44, 8], color=BLUE, lw=1.6)
    arrow(ax, (19, 8), (30.6, 8), BLUE, 1.6, 11)
    ax.plot([69.4, 81], [5, 5], color=RED, lw=1.6)
    ax.plot([81, 81], [5, 47], color=RED, lw=1.6)
    arrow(ax, (81, 47), (69.4, 47), RED, 1.6, 11)
    ax.plot([69.4, 76], [11, 11], color=INK2, lw=1.6)
    ax.plot([76, 76], [11, 41], color=INK2, lw=1.6)
    arrow(ax, (76, 41), (69.4, 41), INK2, 1.6, 11)
    label(ax, 16.6, 31, "عمل", 9.3, INK, ha="right", weight="bold")
    label(ax, 16.6, 25.6, "شدت محدودیت", 8, ha="right")
    label(ax, 16.6, 21.4, "همان روز", 8, ha="right")
    label(ax, 74, 31, "مشاهده روز بعد", 9.3, INK, ha="right", weight="bold")
    label(ax, 74, 25.6, "هوا، بودجه باقی‌مانده،", 8, ha="right")
    label(ax, 74, 21.4, "روز سال، پیامد روز قبل", 8, ha="right")
    label(ax, 98.5, 31, "پاداش", 9.3, INK, ha="right", weight="bold")
    label(ax, 98.5, 25.6, "کربن، زمان", 8, ha="right")
    label(ax, 98.5, 21.4, "سفر، مواجهه", 8, ha="right")
    save(fig, 1, "loop")


# ------------------------------------------------------------------------------------------ 2: simulator assumptions
def assumptions():
    fig = plt.figure(figsize=(W, 2.7))
    a, b = fig.add_axes([.63, .17, .365, .68]), fig.add_axes([.075, .17, .4, .68])
    lo, c, hi = .3, .5, .7
    a.fill([lo, c, hi], [0, 1, 0], color=BLUE_L, lw=0)
    a.plot([lo, c, hi], [0, 1, 0], color=BLUE, lw=2)
    a.plot([c, c], [0, 1], color=ORANGE, lw=1.4, ls=(0, (4, 3)))
    for x, y, t in ((lo - .035, .06, "کمترین"), (hi + .035, .06, "بیشترین"), (c, 1.06, "محتمل‌ترین")):
        a.text(x, y, t, ha="center", va="bottom", fontsize=8)
    a.set_xlim(.19, .81)
    a.set_ylim(0, 1.2)
    fticks(a, [.3, .4, .5, .6, .7])
    a.set_yticks([])
    a.set_xlabel("سهم انتقال به حمل‌ونقل همگانی", fontsize=8.5, color=INK2)
    a.set_ylabel("احتمال", fontsize=8.5, color=INK2)
    a.set_title("الف) توزیع مثلثی سهم انتقال", fontsize=9, weight="bold", pad=7)
    x = np.linspace(0, 40, 200)
    for eta, col, t, dy in ((2.5, RED, "کشش ۲٫۵", 0), (1.7, BLUE, "کشش ۱٫۷", 0), (1.2, ORANGE, "کشش ۱٫۲", 0)):
        y = 100 * (1 - (1 - x / 100) ** eta)
        b.plot(x, y, color=col, lw=2)
        b.text(40.8, y[-1] + dy, t, va="center", ha="left", fontsize=8)
    v = 100 * (1 - .8 ** 1.7)
    b.plot([20, 20, 0], [0, v, v], color=INK2, lw=.9, ls=(0, (3, 2)))
    b.plot(20, v, "o", color=BLUE, ms=6, mec="white", mew=1.1, zorder=4)
    b.set_xlim(0, 40)
    b.set_ylim(0, 80)
    fticks(b, [0, 10, 20, 30, 40], [0, 20, round(v), 60, 80])
    b.set_xlabel("کاهش ترافیک (درصد)", fontsize=8.5, color=INK2)
    b.set_ylabel("کاهش تاخیر (درصد)", fontsize=8.5, color=INK2)
    b.set_title("ب) اثر کاهش ترافیک بر تاخیر", fontsize=9, weight="bold", pad=7)
    clean(a, False)
    clean(b)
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


# ------------------------------------------------------------------------------------------ 4: residual policy
def residual():
    fig, ax = canvas(48)
    box(ax, 83, 38, 32, 15, "", GRAY_L, MUTED)
    label(ax, 83, 42.2, "قاعده پایه", 9.3, INK, weight="bold")
    label(ax, 83, 37.2, "کجا: مناطق ۲، ۳ و ۶", 8)
    label(ax, 83, 33.2, "محدودیت ۲۰ درصد", 8)
    box(ax, 83, 11, 32, 15, "", BLUE_L, BLUE)
    label(ax, 83, 15.2, "عامل", 9.3, INK, weight="bold")
    label(ax, 83, 10.2, "چه روزی و چقدر:", 8)
    label(ax, 83, 6.2, "یک عدد میان ‎−۱ و ۱", 8)
    box(ax, 50, 24.5, 20, 13, "", ORANGE_L, ORANGE)
    label(ax, 50, 27, "محدودیت", 8.8, INK, weight="bold")
    label(ax, 50, 22.4, "همان روز", 8.8, INK, weight="bold")
    arrow(ax, (66.5, 36), (60.6, 28.5), MUTED, 1.5, 10)
    arrow(ax, (66.5, 13), (60.6, 20.5), BLUE, 1.5, 10)
    x0, y0, w, h = 7, 9, 29, 33
    for v in (10, 20, 30):
        y = y0 + h * v / 33
        ax.plot([x0, x0 + w], [y, y], color=LINE, lw=.7, zorder=1)
        label(ax, x0 - 1, y, fa(v), 8, ha="right")
    for k, (v, t, c) in enumerate(((10, "‎−۱", BLUE), (20, "۰", MUTED), (24, "۰٫۴", BLUE), (30, "۱", BLUE))):
        x = x0 + 4.4 + 6.9 * k
        ax.add_patch(Rectangle((x - 2.1, y0), 4.2, h * v / 33, fc=c, ec="none", zorder=2))
        label(ax, x, y0 + h * v / 33 + 1.8, fa(v), 8, INK)
        label(ax, x, y0 - 2.3, t, 8, INK)
    ax.plot([x0, x0 + w], [y0, y0], color=MUTED, lw=.9)
    label(ax, x0 + w / 2, 2.4, "عمل عامل", 8.2)
    label(ax, x0 + w / 2, 46, "محدودیت روز (درصد)", 8.6, INK, weight="bold")
    save(fig, 4, "residual")


# ------------------------------------------------------------------------------------------ 5: price of the budget
def price():
    fig = plt.figure(figsize=(W * .86, 2.7))
    ax = fig.add_axes([.09, .1, .9, .78])
    u = 3 * (.2 / .3) / 22
    cost = 1.0268 * u
    for x, s, t in ((1.0, .5, "روز پاک\n(شدت ۰٫۵)"), (0.0, 2.0, "روز آلوده\n(شدت ۲)")):
        r = .05 + .005 + s * .025
        for dx, v, c in ((.26, r, BLUE), (0, -cost, MUTED), (-.26, r - cost, RED)):
            ax.bar(x + dx, v, .22, color=c, zorder=2)
            ax.text(x + dx, v + (.004 if v > 0 else -.004), "\u200e" + fa(f"{v:.4f}" if v == r and s < 1 else f"{v:.3f}").replace("-", "−"), ha="center",
                    va="bottom" if v > 0 else "top", fontsize=8.3)
        ax.text(x, .137, t, ha="center", va="center", fontsize=8.8, weight="bold", linespacing=1.3)
    ax.axhline(0, color=INK2, lw=.9, zorder=3)
    ax.plot([.5, .5], [-.118, .15], color=LINE, lw=.8)
    ax.set_xlim(-.45, 1.45)
    ax.set_ylim(-.118, .155)
    fticks(ax, None, [-.1, -.05, 0, .05, .1], "{:.2f}")
    ax.set_xticks([])
    ax.set_ylabel("مقدار", fontsize=8.5, color=INK2)
    clean(ax)
    ax.spines["bottom"].set_visible(False)
    for x, c, t in ((.98, BLUE, "پاداش محدودیت"), (.68, MUTED, "هزینه بودجه"), (.42, RED, "پاداش پس از قیمت بودجه")):
        fig.patches.append(Rectangle((x - .02, .015), .02, .04, transform=fig.transFigure, fc=c, ec="none"))
        fig.text(x - .03, .034, t, ha="right", va="center", fontsize=8.3)
    save(fig, 5, "budget_price")


# ------------------------------------------------------------------------------------------ 6: 30 episodes and CVaR
def cvar():
    z = np.load(next((REPO / "runs").glob("*_rq3_daily_residual_v1_*")) / "preds/returns_1402to1403.npz")
    n, R = list(z["names"]), z["returns"]
    rl = R[z["families"] == "rl"].mean(0)
    base = R[next(i for i, x in enumerate(n) if re.match(r"hotkm r=0.2 .*k=3", x))]
    o = np.argsort(rl)
    rl, base = rl[o], base[o]
    m = rl[:3].mean()
    print("CVaR", m, "VaR", rl[2], "diff", (rl - base).min(), (rl - base).max(), "mean", rl.mean(), base.mean())
    fig = plt.figure(figsize=(W, 2.9))
    ax = fig.add_axes([.065, .155, .93, .82])
    x = np.arange(1, 31)
    ax.axvspan(.4, 3.5, color=RED_L, alpha=.75, lw=0)
    ax.vlines(x, base, rl, color=LINE, lw=1.6, zorder=1)
    ax.plot(x, base, "o", color=ORANGE, ms=5.5, mec="white", mew=.8, zorder=3)
    ax.plot(x, rl, "o", color=BLUE, ms=5.5, mec="white", mew=.8, zorder=3)
    ax.plot([.4, 3.5], [m, m], color=RED, lw=2, zorder=2)
    ax.text(5.2, 24.4, "بخش رنگی: ده درصد بدترین دوره‌ها؛ خط: میانگین بازده عامل در آن‌ها، " + fa(f"{m:.1f}"), ha="left", va="center",
            fontsize=8.3)
    ax.set_xlim(.4, 30.6)
    ax.set_ylim(23.5, 36)
    fticks(ax, [1, 5, 10, 15, 20, 25, 30], [24, 27, 30, 33, 36])
    ax.set_xlabel("دوره‌ها، از کمترین تا بیشترین بازده عامل", fontsize=8.5, color=INK2)
    ax.set_ylabel("بازده", fontsize=8.5, color=INK2)
    clean(ax)
    for y, c, t in ((34.9, BLUE, "عامل"), (33.6, ORANGE, "قاعده پایه")):
        ax.plot(4.7, y, "o", color=c, ms=6)
        ax.text(5.4, y, t, ha="left", va="center", fontsize=8.5)
    save(fig, 6, "cvar")


OUT.mkdir(parents=True, exist_ok=True)
for f in (loop, assumptions, ppo, residual, price, cvar):
    f()
