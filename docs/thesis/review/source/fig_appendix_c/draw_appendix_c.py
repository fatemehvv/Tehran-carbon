# -*- coding: utf-8 -*-
"""The three figures of the carbon appendix (letter ث, request d322).

    python3 draw_appendix_c.py <font dir> <out dir>

Same fonts, colours and helpers as appendices P and T. General definitions only, no numbers or data of this study (author, d335).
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


OUT.mkdir(parents=True, exist_ok=True)
for f in (scopes, tiers, chain):
    f()
