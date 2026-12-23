# -*- coding: utf-8 -*-
"""Figure of section 3-4-14 (request d191): one day of the policy simulator, from the morning to the reward.

    python3 draw_daily_loop.py <font dir> <out.png>

<font dir> holds Vazirmatn-*.ttf and, for the final figure, the B Nazanin .ttf (request d153). Without B Nazanin a
draft is drawn in Vazirmatn. Palette of request d151 as in figures (3-1) and (3-3): blue for the steps of the day, grey for the two
branches, mustard for the outcomes and the reward; layout of the author's sketch (sketch_from_author.png).
Numbers follow 3-4-14, table (3-6) and src/tehran_carbon/rl/env.py.
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

FONT, OUT = sys.argv[1:3]
for _f in Path(FONT).glob("Vazirmatn-*.ttf"):
    matplotlib.font_manager.fontManager.addfont(str(_f))
INK, INK2, MUTED = "#0b0b0b", "#52514e", "#8a8984"
BLUE, BLUE_L = "#0a7396", "#e3f0f5"
ORANGE, ORANGE_L = "#e0a526", "#fbf3df"
GRAY_L = "#f2f1ed"
plt.rcParams.update({"font.family": ["Vazirmatn", "DejaVu Sans"], "font.size": 8.5, "text.color": INK,
                     "savefig.dpi": 300, "savefig.bbox": "tight", "figure.facecolor": "white"})
if any("nazanin" in f.name.lower() for f in Path(FONT).iterdir()):
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "v2_source"))
    import fa_font  # noqa: E402
    fa_font.setup(FONT)
else:
    print("no B Nazanin in", FONT, "- draft in Vazirmatn")

fig, ax = plt.subplots(figsize=(6.3, 7.6))
ax.set_xlim(0, 100)
ax.set_ylim(0, 112)
ax.axis("off")


def box(cx, cy, w, h, title, sub=None, fc=GRAY_L, ec=MUTED, size=8.6, tcolor=INK):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0.4,rounding_size=1.6",
                                fc=fc, ec=ec, lw=0.9, zorder=2))
    if sub:
        ax.text(cx, cy + h * 0.2, title, ha="center", va="center", fontsize=size, weight="bold", color=tcolor,
                zorder=3)
        ax.text(cx, cy - h * 0.2, sub, ha="center", va="center", fontsize=7.1, color=INK2, zorder=3,
                linespacing=1.35)
    else:
        ax.text(cx, cy, title, ha="center", va="center", fontsize=size, weight="bold", color=tcolor, zorder=3)


def arrow(p, q, color=INK2, dashed=False, rad=0.0, lw=1.1):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=9, lw=lw, color=color, zorder=1,
                                 linestyle=(0, (3, 2)) if dashed else "-", connectionstyle=f"arc3,rad={rad}",
                                 shrinkA=0, shrinkB=0))


CX, W, H = 53, 72, 9.5
STEPS = [
    (104, "۱. صبح: عامل ۵۸ عدد را می‌بیند",
     "هوا و فصل، پیش‌بینی پایه مدل گراف، بودجه باقی‌مانده، پیامد دیروز (بدون مواجهه)", BLUE_L, BLUE),
    (91, "۲. کنش: یک عدد c میان −۱ و +۱",
     "محدودیت مناطق ۲، ۳ و ۶ از ۱۰ تا ۳۰ درصد؛ c = ۰ همان ۲۰ درصد قاعده پایه است", BLUE_L, BLUE),
    (78, "۳. بودجه کم می‌شود",
     "مصرف امروز = میانگین r در ۲۲ منطقه ÷ ۰٫۳ (روز)؛ کل سال ۳۰ روز", BLUE_L, BLUE),
]
for y, t, s, fc, ec in STEPS:
    box(CX, y, W, H, t, s, fc=fc, ec=ec)
for (y0, *_), (y1, *_) in zip(STEPS[:-1], STEPS[1:]):
    arrow((CX, y0 - H / 2 - 0.5), (CX, y1 + H / 2 + 0.5), color=BLUE, lw=1.3)

Y4 = 66
box(CX, Y4, W, 8.5, "۴. سفرهای خودرویی ورودی حذف‌شده", "خودروهای مانده خیابان خلوت‌تری دارند (کشش تاخیر η)", fc=BLUE_L, ec=BLUE)
arrow((CX, 78 - H / 2 - 0.5), (CX, Y4 + 4.25 + 0.5), color=BLUE, lw=1.3)

YS = 53
box(CX + 16, YS, 30, 9.5, "سهم φ: به حمل‌ونقل همگانی", "درب‌به‌درب ۱۵ کیلومتر بر ساعت",
    size=8.0)
box(CX - 16, YS, 30, 9.5, "سهم ۱ − φ: سفر انجام نمی‌شود", "بی CO₂، ولی زمان پایه‌اش زیان است",
    size=8.0)
arrow((CX + 10, Y4 - 4.25 - 0.4), (CX + 16, YS + 4.75 + 0.5))
arrow((CX - 10, Y4 - 4.25 - 0.4), (CX - 16, YS + 4.75 + 0.5))

YO, WO, HO = 32, 29, 16
OUTS = [(CX + 31, "مواجهه جمعیت (PEX)",
         "ویژگی‌های جاده‌ای منطقه کم می‌شود\n← مدل گراف (تقریب‌گر)\n← سهم جمعیت در کانون‌ها"),
        (CX, "زمان سفر (نفر–ساعت)", "خودروهای مانده با زمان تازه،\nهمگانی و زیان سفرهای\nانجام‌نشده"),
        (CX - 31, "CO₂", "کیلومتر حذف‌شده ×\nضریب انتشار مؤثر\n(۳۲۳ و ۳۲۸ گرم)")]
for x, t, s in OUTS:
    ax.add_patch(FancyBboxPatch((x - WO / 2, YO - HO / 2), WO, HO, boxstyle="round,pad=0.4,rounding_size=1.6",
                                fc="white", ec=ORANGE, lw=0.9, zorder=2))
    ax.text(x, YO + HO * 0.33, t, ha="center", va="center", fontsize=8.0, weight="bold", zorder=3)
    ax.text(x, YO - HO * 0.12, s, ha="center", va="center", fontsize=6.8, color=INK2, zorder=3, linespacing=1.3)
arrow((CX - 16, YS - 4.75 - 0.4), (CX - 4, YO + HO / 2 + 0.6), color=MUTED)
arrow((CX + 16, YS - 4.75 - 0.4), (CX + 4, YO + HO / 2 + 0.6), color=MUTED)
# fewer car kilometres in both branches: CO2 and exposure, from the sides of step 4
for side in (-1, 1):
    x0, x1 = CX + side * (W / 2 + 0.6), CX + side * 40
    ax.plot([x0, x1], [Y4, Y4], color=MUTED, lw=1.1, zorder=1, solid_capstyle="butt")
    arrow((x1, Y4), (x1, YO + HO / 2 + 0.6), color=MUTED)
    ax.text(x1 + side * 1.6, (Y4 + YO + HO / 2) / 2, "کیلومتر خودروی کمتر", rotation=90, ha="center", va="center",
            fontsize=6.6, color=INK2)

YR = 12
box(CX, YR, 58, 10, "۵. پاداش روز", "r = ΔC/R − λ·ΔT/T₀ − κ·s·ΔPEX/PEX₀", fc=ORANGE_L, ec=ORANGE, size=9.0)
for x in (CX - 31, CX, CX + 31):
    arrow((x, YO - HO / 2 - 0.5), (CX + (x - CX) * 0.55, YR + 5 + 0.6))

# tomorrow: dashed loop on the left, up to step 1
XL = 2.5
ax.plot([CX - 29 - 0.6, XL], [YR, YR], color=BLUE, lw=1.1, ls=(0, (3, 2)), zorder=1)
ax.plot([XL, XL], [YR, 104], color=BLUE, lw=1.1, ls=(0, (3, 2)), zorder=1)
arrow((XL, 104), (CX - W / 2 - 0.6, 104), color=BLUE, dashed=True)
ax.text(XL - 2.4, 60, "فردا: همین حلقه، ۳۶۵ یا ۳۶۶ بار در سال", rotation=90, ha="center", va="center",
        fontsize=7.6, color=BLUE, weight="bold")

ax.text(CX, 2.5, "جمع پاداش‌های یک سال = بازده؛ سیاست‌ها با بازده مقایسه می‌شوند.", ha="center", va="center",
        fontsize=8.0, color=INK2)

fig.savefig(OUT)
print(OUT)
