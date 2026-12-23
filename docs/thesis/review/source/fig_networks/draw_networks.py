# -*- coding: utf-8 -*-
"""Figure of section 3-4-11 (request d192): the two prediction networks, monthly (question 2) and daily (simulator).

    python3 draw_networks.py <font dir> <out.png>

<font dir> holds the B Nazanin .ttf (request d153) and Vazirmatn-*.ttf. Colours of figures (3-1) and (3-3): grey for
the inputs, blue for the layers of the networks, mustard for the outputs.
Every number is from the code and configs/config.yaml:
  inputs      model.modalities (monthly: 7 + 5 + 1 + 7 features; daily, rq2d_mlp_v1: 7 + 5 + 1 + 11); the graph
              models get no spatial-lag features (data.spatial_lags: [] in rq2_mlp_v1 and rq2d_mlp_v1)
  encoder     encoders.MLPEncoder: Linear(f, 32) + SiLU, one residual block (Linear, SiLU, dropout 0.1)
  monthly     fusion.GatedFusion (one encoder per branch, softmax gate per cell and month) and
              backbones.MultiScaleSAGE (scales 1, 3, 9; sum over scales, SiLU, residual), 3 layers (rq2_sage)
  daily       fusion.EarlyFusion (one shared encoder) and backbones.MultiScaleGAT (GATv2, 2 heads, edge features
              scale one-hot + direction + wind carried from the neighbour), 3 layers (rq2d_gat_wind_v1)
  head        model.CarbonModel: Linear(32, 1)
  simulator   rl.daily.response_experiment: rq2d_gat_wind_v1, frozen, with the linear emulator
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
import fa_font  # noqa: E402
fa_font.setup(FONT)

fig, ax = plt.subplots(figsize=(6.3, 7.4))
ax.set_xlim(0, 100)
ax.set_ylim(0, 110)
ax.axis("off")


def box(cx, cy, w, h, title, sub=None, fc=BLUE_L, ec=BLUE, size=8.2, ts=None, ss=None):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0.4,rounding_size=1.6",
                                fc=fc, ec=ec, lw=0.9, zorder=2))
    if sub:
        two = "\n" in sub
        ts = ts if ts is not None else (0.3 if two else 0.22)
        ss = ss if ss is not None else (0.14 if two else 0.2)
        ax.text(cx, cy + h * ts, title, ha="center", va="center", fontsize=size, weight="bold", zorder=3)
        ax.text(cx, cy - h * ss, sub, ha="center", va="center", fontsize=6.9, color=INK2, zorder=3,
                linespacing=1.3)
    else:
        ax.text(cx, cy, title, ha="center", va="center", fontsize=size, weight="bold", zorder=3, linespacing=1.3)


def arrow(p, q, color=BLUE, lw=1.2, dashed=False):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=9, lw=lw, color=color, zorder=1,
                                 linestyle=(0, (3, 2)) if dashed else "-", shrinkA=0, shrinkB=0))


# inputs: the four branches of table (3-4), right to left
ax.text(50, 107.5, "ورودی هر سلول: چهار شاخه (جدول ۳-۴)", ha="center", va="center", fontsize=8.5, color=INK2,
        weight="bold")
BR = [(86, "ترافیک", "۷ ویژگی"), (62, "انرژی", "۵ ویژگی"), (38, "آلودگی", "CO ایستگاه‌ها"),
      (14, "زمینه", "۷ ماهانه، ۱۱ روزانه")]
YB = 98
for x, t, s in BR:
    box(x, YB, 20, 11, t, s, fc=GRAY_L, ec=MUTED, size=8.0)

# the two networks
XM, XD, W = 74, 26, 44          # monthly on the right (read first), daily on the left
ax.text(XM, 86.5, "طرح ماهانه (بخش ۳-۴-۱۱)", ha="center", va="center", fontsize=9, color=BLUE, weight="bold", bbox=dict(fc="white", ec="none", pad=1.5), zorder=3)
ax.text(XD, 86.5, "طرح روزانه (بخش ۳-۴-۱۲)", ha="center", va="center", fontsize=9, color=BLUE, weight="bold", bbox=dict(fc="white", ec="none", pad=1.5), zorder=3)
ax.plot([50, 50], [10, 86], color="#d9d8d3", lw=0.8, zorder=0)

MONTHLY = [
    (77, "رمزگذار جدا برای هر شاخه", "لایه خطی ۳۲ نورونی و یک بلوک باقی‌مانده\nبا حذف تصادفی ۰٫۱", 13),
    (61, "همجوشی دروازه‌ای", "وزن هر شاخه برای هر سلول در هر ماه\nبا لایه خطی و سافت‌مکس (رابطه ۳-۴)", 13),
    (45, "سه لایه گراف با تجمیع همسایگان", "میانگین همسایگان در فاصله ۱، ۳ و ۹ سلول\nدر هشت جهت؛ اتصال میان‌بر (رابطه ۳-۵)",
     13),
]
DAILY = [
    (70, "همجوشی زودهنگام", "ویژگی‌های چهار شاخه کنار هم،\nیک رمزگذار مشترک ۳۲ نورونی", 13),
    (45, "سه لایه شبکه توجه گراف", "همان همسایگی، با دو سر توجه؛ ویژگی یال:\nمقیاس، جهت و باد در راستای یال (رابطه ۳-۶)",
     13),
]
YH, HH = 29, 9
for x, rows, out in ((XM, MONTHLY, "NO₂ هر سلول در هر ماه"), (XD, DAILY, "NO₂ هر سلول در هر روز")):
    for y, t, s, h in rows:
        box(x, y, W, h, t, s)
    for (y0, *_, h0), (y1, *_, h1) in zip(rows[:-1], rows[1:]):
        arrow((x, y0 - h0 / 2 - 0.5), (x, y1 + h1 / 2 + 0.5))
    y, *_, h = rows[-1]
    arrow((x, y - h / 2 - 0.5), (x, YH + HH / 2 + 0.5))
    box(x, YH, W, HH, "سر خروجی: لایه خطی", out, fc=ORANGE_L, ec=ORANGE)
    # from the branches to the first layer
    y, *_, h = rows[0]
    arrow((x, YB - 5.5 - 0.5 - 2.5), (x, y + h / 2 + 0.5), color=MUTED, lw=1.0)
ax.plot([14, 86], [YB - 5.5 - 0.5 - 2.5] * 2, color=MUTED, lw=1.0, zorder=1)
for x, *_ in BR:
    ax.plot([x, x], [YB - 5.5 - 0.5, YB - 5.5 - 0.5 - 2.5], color=MUTED, lw=1.0, zorder=1)

# uses of the two networks
box(XM, 15, W, 9, "کانون‌های احتراق و مقایسه با مدل‌های سنتی", "بخش‌های ۴-۲-۵ تا ۴-۲-۸", fc="white", ec=ORANGE,
    size=7.8)
box(XD, 15, W, 9, "با وزن‌های ثابت در شبیه‌ساز", "تقریب‌گر خطی، سپس مواجهه جمعیت (بخش ۳-۴-۱۴)", fc="white",
    ec=ORANGE, size=7.8)
for x in (XM, XD):
    arrow((x, YH - HH / 2 - 0.5), (x, 15 + 4.5 + 0.5), color=INK2, lw=1.0)

ax.text(50, 4.5, "گراف هر دو مدل: ۹۰۷۲ سلول یک‌کیلومتری؛ هر سلول به همسایه‌های هشت جهت در فاصله ۱، ۳ و ۹ سلول وصل است.",
        ha="center", va="center", fontsize=7.4, color=INK2)

fig.savefig(OUT)
print(OUT)
