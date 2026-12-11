"""Figure 3-2 (section 3-4-1): study box, analysis grid, core counties, 22 districts and the label domain.

    python3 draw_study_area.py osm_bounds.json <L2 1402 csv> <L2 1403 csv> <font dir> <out.png>

osm_bounds.json comes from fetch_osm.py (OpenStreetMap). The L2 grids are
legacy/rq1_v2/outputs/v2/{1402,1403}/L2/L2_grid_1km_{year}.csv; <font dir> holds Vazirmatn-*.ttf (~/.fonts).
(a) the box (126 x 72 cells of 1/120 degree), the three core counties, the 22 districts; label domain = core cells
(cell centre inside the counties) to which the inventory gives CO2 in both years (as in src/tehran_carbon/data/dataset.py).
With the OSM county boundaries that is 2382 cells; the thesis's own counties.shp gives 2436, so no count is printed.
(b) a 7 x 5 window around a cell on the boundary of districts 7 and 13; its area shares are computed in UTM 39N.
The explanation of the figure is in its caption, not in the image.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch, Rectangle  # noqa: E402
from pyproj import Transformer  # noqa: E402
from shapely import contains_xy, transform, wkt  # noqa: E402
from shapely.geometry import Point, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

BND, L2A, L2B, FONT, OUT = sys.argv[1:6]
for _f in Path(FONT).glob("Vazirmatn-*.ttf"):
    matplotlib.font_manager.fontManager.addfont(str(_f))

INK, INK2, MUTED, GRID = "#0b0b0b", "#52514e", "#8a8984", "#e6e5e0"
SERIES = ["#0a7396", "#e0a526", "#b84a62", "#3fa79c", "#5b559a", "#8c6a14", "#7a2e45", "#4a5a66"]
SEQ = ["#d3e6ee", "#a6cddd", "#6eaec8", "#3a8fb0", "#0a7396", "#075870", "#043e4f"]
WIDTH = 6.3
plt.rcParams.update({
    "font.family": ["Vazirmatn", "DejaVu Sans"], "font.size": 8.5, "axes.titlesize": 9, "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5, "legend.fontsize": 7.5, "legend.frameon": False, "axes.edgecolor": MUTED,
    "xtick.color": INK2, "ytick.color": INK2, "text.color": INK, "savefig.dpi": 300, "savefig.bbox": "tight",
    "figure.facecolor": "white"})
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "v2_source"))
import fa_font  # noqa: E402  (B Nazanin lettering, request d153)
fa_font.setup(FONT)
FA = str.maketrans("0123456789.", "۰۱۲۳۴۵۶۷۸۹٫")


def fa(s):
    return str(s).translate(FA)


# grid of the thesis: 1/120 degree, north-west corner (50.85, 35.95), 72 rows x 126 columns
H, W, LON0, LAT0, D = 72, 126, 50.85, 35.95, 1 / 120
LON1, LAT1 = LON0 + W * D, LAT0 - H * D
clon = LON0 + (np.arange(W) + 0.5) * D
clat = LAT0 - (np.arange(H) + 0.5) * D
CLON, CLAT = np.meshgrid(clon, clat)

b = json.load(open(BND, encoding="utf-8"))
counties = {k: wkt.loads(v) for k, v in b["counties"].items()}
districts = {int(k): wkt.loads(v) for k, v in b["districts"].items()}
core = unary_union(list(counties.values()))
in_core = contains_xy(core, CLON, CLAT)

cols = ["road_transport", "buildings_residential", "buildings_commercial", "industry", "power_plants_CORE",
        "power_plants_METRO"]
pos = np.ones((H, W), bool)
for f in (L2A, L2B):
    inv = pd.read_csv(f, encoding="utf-8-sig").sort_values("cell_id")
    pos &= (inv[cols].sum(axis=1).values > 0).reshape(H, W)
domain = in_core & pos
print("cells: core", int(in_core.sum()), "label domain", int(domain.sum()))

# 0 outside the core, 1 core without CO2 (mountain, desert), 2 label domain
cls = np.where(domain, 2, np.where(in_core, 1, 0))
cmap = ListedColormap(["white", "#ecebe7", SEQ[1]])


def outline(ax, g, **kw):
    for p in getattr(g, "geoms", [g]):
        x, y = p.exterior.xy
        ax.plot(x, y, **kw)


def lonlat_ticks(ax, xt, yt):
    ax.set_xticks(xt)
    ax.set_yticks(yt)
    ax.set_xticklabels([fa(f"{v:.2f}") + "°" for v in xt])
    ax.set_yticklabels([fa(f"{v:.2f}") + "°" for v in yt])


KX = np.cos(np.radians(35.65))          # aspect: one degree of longitude is shorter than one of latitude here

# window of panel (b): 7 columns x 5 rows around a cell on the boundary of districts 7 and 13
C0, C1, R0, R1 = 70, 77, 27, 32            # columns C0..C1-1, rows R0..R1-1
HR, HC = 29, 73                             # the highlighted cell
wx0, wx1 = LON0 + C0 * D, LON0 + C1 * D
wy1, wy0 = LAT0 - R0 * D, LAT0 - R1 * D

FW = WIDTH
HA = FW * 0.60 / (1.05 * KX)                # height of panel (a) in inches, true aspect
HB = 2.0                                    # height of panel (b)
FH = 0.35 + HA + 0.72 + HB + 0.30           # legend inside panel (a), so that figure and caption fit a page
fig = plt.figure(figsize=(FW, FH))
ax = fig.add_axes([0.0, (FH - 0.35 - HA) / FH, 1.0, HA / FH])
ax.imshow(cls, extent=[LON0, LON1, LAT1, LAT0], cmap=cmap, vmin=0, vmax=2, interpolation="nearest", zorder=0)
for g in districts.values():
    outline(ax, g, color=INK2, lw=0.45, zorder=2)
for name, g in counties.items():
    outline(ax, g, color=INK, lw=1.3, zorder=3)
ax.set_xlim(LON0, LON1)
ax.set_ylim(LAT1, LAT0)
ax.set_aspect(1 / KX)
lonlat_ticks(ax, [50.85, 51.20, 51.55, 51.90], [35.35, 35.55, 35.75, 35.95])
ax.tick_params(length=3, width=0.6)
for s_ in ax.spines.values():
    s_.set_color(INK)
    s_.set_linewidth(1.0)

LBL = {"تهران": (51.43, 35.66), "ری": (51.47, 35.47), "شمیرانات": (51.62, 35.86)}
for name, (x, y) in LBL.items():
    ax.text(x, y, name, ha="center", va="center", fontsize=8.5, weight="bold", color=INK, zorder=5,
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))

# window of panel (b)
ax.add_patch(Rectangle((wx0, wy0), wx1 - wx0, wy1 - wy0, fill=False, ec=SERIES[2], lw=1.4, zorder=6))
ax.text(wx1 + 0.008, wy1, "ب", ha="left", va="bottom", fontsize=8.5, weight="bold", color=SERIES[2], zorder=6)

# scale bar (10 km at the latitude of the bar) and north arrow
sy = 35.385
dl = 10 / (111.32 * np.cos(np.radians(sy)))
sx = 51.86 - dl
ax.plot([sx, sx + dl], [sy, sy], color=INK, lw=2.2, solid_capstyle="butt", zorder=6)
ax.text(sx + dl / 2, sy + 0.012, f"{fa(10)} کیلومتر", ha="center", va="bottom", fontsize=7.5, zorder=6)
ax.annotate("", xy=(50.90, 35.935), xytext=(50.90, 35.885),
            arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.1, mutation_scale=9), zorder=6)
ax.text(50.90, 35.875, "شمال", ha="center", va="top", fontsize=7.5, zorder=6)

# legend in the empty corner south-east of the counties, above the scale bar (the caption explains the colours)
handles = [Patch(fc=SEQ[1], ec="none", label="دامنه برچسب"),
           Patch(fc="#ecebe7", ec="none", label="سلول بی‌انتشار"),
           Line2D([], [], color=INK, lw=1.3, label="مرز شهرستان‌ها"),
           Line2D([], [], color=INK2, lw=0.45, label="مرز مناطق")]
leg = ax.legend(handles=handles, loc="lower right", bbox_to_anchor=(0.995, 0.12), ncol=1, handlelength=1.4,
                handletextpad=0.5, markerfirst=False, labelspacing=0.45, borderaxespad=0.2)
ax.set_title(f"(الف) کادر مطالعه: {fa(W)} ستون × {fa(H)} ردیف = {fa(H * W)} سلول", loc="right", pad=5)

# ---------------------------------------------------------------- panel (b)
WB = HB * (wx1 - wx0) * KX / (wy1 - wy0)
BY = 0.30                                  # bottom of panel (b), room for the width arrow
BX = (FW - WB) / 2                         # panel (b) centred; its explanation is in the caption
bx = fig.add_axes([BX / FW, BY / FH, WB / FW, HB / FH])
TU = Transformer.from_crs(4326, 32639, always_xy=True)


def to_utm(g):
    return transform(g, lambda xy: np.column_stack(TU.transform(xy[:, 0], xy[:, 1])))


win = box(wx0, wy0, wx1, wy1)
hx0, hy1 = LON0 + HC * D, LAT0 - HR * D
hcell = box(hx0, hy1 - D, hx0 + D, hy1)
hm = to_utm(hcell)
fr = {k: to_utm(g).intersection(hm).area / hm.area for k, g in districts.items() if g.intersects(hcell)}
fr = {k: v for k, v in fr.items() if v > 0.005}
print("highlighted cell fractions:", {k: round(v, 3) for k, v in fr.items()})
cols_b = {k: c for k, c in zip(sorted(fr, key=lambda k: -fr[k]), ["#d3e6ee", "#f3dde3"])}
for k, c in cols_b.items():
    part = districts[k].intersection(hcell)
    for p in getattr(part, "geoms", [part]):
        if p.geom_type == "Polygon":
            x, y = p.exterior.xy
            bx.fill(x, y, fc=c, ec="none", zorder=1)
    rp = part.representative_point()
    bx.text(rp.x, rp.y, f"{fa(round(100 * fr[k]))}٪", ha="center", va="center", fontsize=8, weight="bold", zorder=5)
for c in range(C0, C1 + 1):
    bx.plot([LON0 + c * D] * 2, [wy0, wy1], color=MUTED, lw=0.6, zorder=2)
for r in range(R0, R1 + 1):
    bx.plot([wx0, wx1], [LAT0 - r * D] * 2, color=MUTED, lw=0.6, zorder=2)
for k, g in districts.items():
    part = g.intersection(win)
    if part.is_empty:
        continue
    outline(bx, g, color=INK, lw=1.4, zorder=3)
DL = {7: (51.445, 35.716), 8: (51.483, 35.7205), 12: (51.4395, 35.6895), 13: (51.481, 35.7015), 14: (51.473, 35.6865)}
for k, (x, y) in DL.items():
    assert districts[k].contains(Point(x, y)), k
    bx.text(x, y, f"منطقه {fa(k)}", ha="center", va="center", fontsize=8, color=INK2, zorder=4,
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
bx.add_patch(Rectangle((hx0, hy1 - D), D, D, fill=False, ec=SERIES[2], lw=1.6, zorder=6))
# cell size, drawn on the top-right cell of the window
tx0, ty1 = wx1 - D, wy1
bx.annotate("", xy=(tx0, wy0 - 0.0012), xytext=(tx0 + D, wy0 - 0.0012),
            arrowprops=dict(arrowstyle="<->", color=INK, lw=0.8, shrinkA=0, shrinkB=0), annotation_clip=False)
bx.text(tx0 + D / 2, wy0 - 0.0022, f"{fa('0.75')} کیلومتر", ha="center", va="top", fontsize=7.5)
bx.annotate("", xy=(wx1 + 0.0012, ty1), xytext=(wx1 + 0.0012, ty1 - D),
            arrowprops=dict(arrowstyle="<->", color=INK, lw=0.8, shrinkA=0, shrinkB=0), annotation_clip=False)
bx.text(wx1 + 0.0022, ty1 - D / 2, f"{fa('0.93')}\nکیلومتر", ha="left", va="center", fontsize=7.5, linespacing=1.1)
bx.set_xlim(wx0, wx1)
bx.set_ylim(wy0, wy1)
bx.set_aspect(1 / KX)
bx.set_xticks([])
bx.set_yticks([])
for s_ in bx.spines.values():
    s_.set_color(SERIES[2])
    s_.set_linewidth(1.4)
fig.text((BX + WB) / FW, (BY + HB + 0.08) / FH, "(ب) بزرگ‌نمایی: سلول‌های شبکه روی مرز مناطق",
         ha="right", va="bottom", fontsize=9)

fig.savefig(OUT)
print("written", OUT)
