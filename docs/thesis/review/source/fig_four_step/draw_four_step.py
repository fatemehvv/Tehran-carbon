# -*- coding: utf-8 -*-
"""Figure of section 3-4-4: the four-step traffic model as built in legacy/rq1_v2 (l2_prep.py, l2_allocate.py).

    python3 draw_four_step.py <font dir> <out.png>

<font dir> holds Vazirmatn-*.ttf (~/.fonts). Same palette and font as fig_study_area/draw_study_area.py.
Reading order is right to left: inputs on the right, the four steps in the middle, calibration on the left,
the two outputs at the bottom.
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
BLUE, BLUE_L, ORANGE, ORANGE_L, GRAY_L = "#0a7396", "#e3f0f5", "#e0a526", "#fbf3df", "#f2f1ed"
plt.rcParams.update({"font.family": ["Vazirmatn", "DejaVu Sans"], "font.size": 8.5, "text.color": INK,
                     "savefig.dpi": 300, "savefig.bbox": "tight", "figure.facecolor": "white"})
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "v2_source"))
import fa_font  # noqa: E402  (B Nazanin lettering, request d153)
fa_font.setup(FONT)

fig, ax = plt.subplots(figsize=(6.3, 6.0))
ax.set_xlim(0, 100)
ax.set_ylim(0, 96)
ax.axis("off")


def box(cx, cy, w, h, title, sub=None, fc=GRAY_L, ec=MUTED, bold=False, size=8.5):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0.4,rounding_size=1.6",
                                fc=fc, ec=ec, lw=0.9, zorder=2))
    if sub:
        ax.text(cx, cy + h * 0.17, title, ha="center", va="center", fontsize=size, weight="bold" if bold else "normal",
                zorder=3)
        ax.text(cx, cy - h * 0.22, sub, ha="center", va="center", fontsize=7.2, color=INK2, zorder=3)
    else:
        ax.text(cx, cy, title, ha="center", va="center", fontsize=size, weight="bold" if bold else "normal",
                zorder=3, linespacing=1.3)


def arrow(p, q, color=INK2, dashed=False, rad=0.0, lw=1.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=9, lw=lw, color=color, zorder=1,
                                 linestyle=(0, (3, 2)) if dashed else "-", connectionstyle=f"arc3,rad={rad}",
                                 shrinkA=0, shrinkB=0))


# column titles
ax.text(86, 93, "ورودی", ha="center", va="center", fontsize=8.5, color=INK2, weight="bold")
ax.text(50, 93, "گام‌های مدل", ha="center", va="center", fontsize=8.5, color=INK2, weight="bold")
ax.text(13, 93, "کالیبراسیون", ha="center", va="center", fontsize=8.5, color=INK2, weight="bold")

STEPS = [
    ("۱. تولید و جذب سفر", "سفرهای روزانه ساکنان هر منطقه"),
    ("۲. توزیع سفر", "مدل جاذبه دوقیدی، ماتریس ۲۲ × ۲۲"),
    ("۳. تفکیک وسیله", "خودروی شخصی، تاکسی و موتورسیکلت"),
    ("۴. تخصیص روی شبکه", "تعادل کاربر در ساعت اوج، ۸۸ ناحیه"),
]
INPUTS = [
    "آمار سفر روزانه\nمناطق",
    "فاصله مناطق؛\nکل سفرهای شهر",
    "سهم وسایل نقلیه؛\nضریب سرنشین",
    "شبکه معابر\nنقشه باز خیابان",
]
YS = [80, 62, 44, 26]
SW, SH = 40, 11
for (t, s), y, inp in zip(STEPS, YS, INPUTS):
    box(50, y, SW, SH, t, s, fc=BLUE_L, ec=BLUE, bold=True)
    box(86, y, 20, 9, inp, size=7.6)
    arrow((86 - 10.6, y), (50 + SW / 2 + 0.6, y))
for y0, y1 in zip(YS[:-1], YS[1:]):
    arrow((50, y0 - SH / 2 - 0.5), (50, y1 + SH / 2 + 0.5), color=BLUE, lw=1.3)

# calibration loops (left), dashed
CAL = [(62, "پارامتر β تا میانگین\nطول سفر مدل با طول سفر\nگزارش‌شده برابر شود"),
       (26, "ضریب ساعت اوج تا\nسرعت مدل با سرعت\nگزارش‌شده مناطق بخواند")]
for y, t in CAL:
    box(13, y, 22, 13, t, fc="white", ec=ORANGE, size=7.0)
    arrow((50 - SW / 2 - 0.6, y + 2.2), (13 + 11.6, y + 2.2), color=ORANGE, dashed=True)
    arrow((13 + 11.6, y - 2.2), (50 - SW / 2 - 0.6, y - 2.2), color=ORANGE, dashed=True)

# outputs
OUTS = [(30, "ماتریس سفر روز معمول\nمیان ۲۲ منطقه", (44, 44 - SH / 2 - 0.5)),
        (70, "حجم و نسبت حجم به ظرفیت\nمعابر در ساعت اوج", (58, 26 - SH / 2 - 0.5))]
for x, t, src in OUTS:
    box(x, 7, 30, 9, t, fc=ORANGE_L, ec=ORANGE, bold=True, size=7.8)
XG = (13 + 11 + 50 - SW / 2) / 2          # the gap between the calibration boxes and the steps
ax.plot([50 - SW / 2 - 0.6, XG], [44, 44], color=INK2, lw=1.0, zorder=1, solid_capstyle="butt")
arrow((XG, 44), (XG, 7 + 4.5 + 0.6))
arrow((62, 26 - SH / 2 - 0.5), (62, 7 + 4.5 + 0.6))          # straight down: x=62 lies in both boxes
ax.text(50, 14.6, "خروجی", ha="center", va="center", fontsize=8.5, color=INK2, weight="bold")

fig.savefig(OUT)
print(OUT)
