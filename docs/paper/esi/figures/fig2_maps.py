"""Fig2.png of the Earth Science Informatics version: the label domain, the observed and predicted target of the
held-out year 2025-26 and their hotspots, on a longitude/latitude frame.

The maps are those of the thesis figure docs/figures/fig06_maps_1404.png (`python main.py figures`), whose run
outputs are not in the repository. That figure draws every grid cell as a uniform block of 605/126 = 4.80 px, so the
colour of each of the 72 x 126 cells is read at the block centre and drawn again; no value is re-computed. The
colours are moved to the article's palette (petrol blue, mustard, maroon): every cell of panels a-b takes the colour at
the same position of the new diverging map, and each hotspot class of panel c its new colour (new_palette). The script stops unless every panel gives the 2,436 label cells of the article, every
block is uniform, the three panels share one domain and panel c holds the four colours of the hotspot classes.

Changes from the thesis figure: a frame with longitude and latitude, cells drawn at their true shape (east-west
stretched by 1/cos(latitude), so that a kilometre is the same length in both directions), a 10-km scale bar, the
location of Tehran (35.689 N, 51.389 E), the grey class of panel c in the legend, Gregorian year in the title, bold
panel letters and no lettering below 8 pt.

    python docs/paper/esi/figures/fig2_maps.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "src"))

from tehran_carbon.viz.figures import DIV, INK, INK2, MUTED, SERIES, _style  # noqa: E402

SRC = ROOT / "docs" / "figures" / "fig06_maps_1404.png"
H, W, RES, LON0, LAT0 = 72, 126, 1 / 120, 50.85, 35.95          # the analysis grid (configs/config.yaml)
N_LABEL = 2436                                                  # label cells (Section 2.1)
CELL = 605.0 / W                                                # px per cell in the thesis figure
# top-left corner (px) of the grid in each panel of the thesis figure, located from the cell edges
ORIGIN = {"a": (30.0, 187.13), "b": (660.0, 187.18), "c": (1290.0, 79.53)}
LIM = 1.914                     # colour-bar limit of the thesis figure (98th percentile of |z|), read off its bar
HOT_OLD = {"both": "#1baf7a", "observed only": "#2a78d6", "predicted only": "#eb6834", "other label cells": "#f0efec"}   # as drawn in the thesis figure
HOT = {"both": SERIES[2], "observed only": SERIES[0], "predicted only": SERIES[1], "other label cells": "#f0efec"}
DIV_OLD = ["#104281", "#2a78d6", "#f0efec", "#e34948", "#a32b2a"]      # diverging palette of the thesis figure
TEHRAN = (51.389, 35.689)                                       # lon, lat


def read_cells() -> dict[str, np.ndarray]:
    """RGB of every cell of panels a-c, (72, 126, 3); white = outside the label domain."""
    img = np.asarray(Image.open(SRC).convert("RGB")).astype(int)
    cells = {}
    for name, (x0, y0) in ORIGIN.items():
        rgb = np.zeros((H, W, 3), int)
        for i in range(H):
            for j in range(W):
                cx, cy = int(x0 + (j + 0.5) * CELL), int(y0 + (i + 0.5) * CELL)
                block = img[cy - 1:cy + 2, cx - 1:cx + 2].reshape(-1, 3)
                if np.abs(block - block[4]).max() > 0:
                    raise SystemExit(f"panel {name}, cell ({i}, {j}): block not uniform; the grid is misplaced")
                rgb[i, j] = block[4]
        cells[name] = rgb
    domain = {k: ~(v == 255).all(2) for k, v in cells.items()}
    for k, d in domain.items():
        if d.sum() != N_LABEL:
            raise SystemExit(f"panel {k}: {d.sum()} coloured cells, expected {N_LABEL}")
    if not (domain["a"] == domain["c"]).all() or not (domain["b"] == domain["c"]).all():
        raise SystemExit("the panels do not share one label domain")
    found = {"#%02x%02x%02x" % tuple(c) for c in cells["c"][domain["c"]]}
    if found != set(HOT_OLD.values()):
        raise SystemExit(f"panel c colours {sorted(found)}, expected {sorted(HOT_OLD.values())}")
    return new_palette(cells, domain["c"])


def new_palette(cells: dict[str, np.ndarray], domain: np.ndarray) -> dict[str, np.ndarray]:
    """The same cells in the article's palette: a cell of panels a-b takes the colour at the same position of the new
    diverging colour map (each cell sits on one of the 256 steps of the old map), a hotspot class its new colour."""
    from matplotlib.colors import LinearSegmentedColormap, to_rgb
    old = np.rint(LinearSegmentedColormap.from_list("o", DIV_OLD)(np.linspace(0, 1, 256))[:, :3] * 255)
    new = np.rint(LinearSegmentedColormap.from_list("n", DIV)(np.linspace(0, 1, 256))[:, :3] * 255)
    out = {}
    for k in ("a", "b"):
        v = cells[k][domain]
        d = np.abs(v[:, None, :] - old[None]).sum(2)
        if d.min(1).max() > 3:
            raise SystemExit(f"panel {k}: a cell is not on the diverging colour map of the thesis figure")
        rgb = np.full((H, W, 3), 255)
        rgb[domain] = new[d.argmin(1)]
        out[k] = rgb.astype(int)
    hot = {tuple(np.rint(np.array(to_rgb(o)) * 255).astype(int)): np.rint(np.array(to_rgb(HOT[n])) * 255).astype(int)
           for n, o in HOT_OLD.items()}
    rgb = np.full((H, W, 3), 255)
    for i, j in zip(*np.nonzero(domain)):
        rgb[i, j] = hot[tuple(cells["c"][i, j])]
    out["c"] = rgb.astype(int)
    return out


def rgba(rgb: np.ndarray) -> np.ndarray:
    out = np.zeros((H, W, 4))
    out[..., :3] = rgb / 255
    out[..., 3] = (~(rgb == 255).all(2)).astype(float)          # outside the domain: transparent, as before
    return out


def main() -> Path:
    cells = read_cells()
    plt = _style()
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["DejaVu Sans"], "font.size": 8,
                         "xtick.labelsize": 8, "ytick.labelsize": 8, "axes.labelsize": 8, "legend.fontsize": 8})
    from matplotlib.cm import ScalarMappable
    from matplotlib.colors import LinearSegmentedColormap, Normalize
    from matplotlib.patches import Patch

    ext = [LON0, LON0 + W * RES, LAT0 - H * RES, LAT0]
    aspect = 1 / np.cos(np.radians((ext[2] + ext[3]) / 2))
    # one row of maps at the same height; below them the colour bar (under a and b) and the legend (under c)
    fig = plt.figure(figsize=(6.85, 2.75), layout="constrained")
    gs = fig.add_gridspec(2, 3, height_ratios=[1, 0.3])
    axes = [fig.add_subplot(gs[0, j]) for j in range(3)]
    bax, lax = fig.add_subplot(gs[1, :2]), fig.add_subplot(gs[1, 2])
    bax.axis("off")
    lax.axis("off")
    cax = bax.inset_axes([0.125, 0.78, 0.75, 0.16])             # three quarters of the width of panels a and b
    titles = {"a": "Observed NO₂, mean 2025–26", "b": "GNN out-of-fold prediction", "c": "Hotspots (top 10 %)"}
    for ax, k in zip(axes, "abc"):
        ax.imshow(rgba(cells[k]), extent=ext, interpolation="nearest", aspect=aspect)
        ax.set_title(titles[k], loc="left", fontsize=8, fontweight="normal", pad=4)
        ax.text(-0.02, 1.0, k, transform=ax.transAxes, ha="right", va="bottom", fontsize=9, fontweight="bold",
                color=INK)
        ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(True)
            s.set_color(MUTED)
            s.set_linewidth(0.6)
        ax.set_xticks([51.0, 51.4, 51.8], ["51.0°E", "51.4°E", "51.8°E"])
        ax.set_xticks([51.2, 51.6], minor=True)
        ax.set_yticks([35.4, 35.6, 35.8], ["35.4°N", "35.6°N", "35.8°N"] if k == "a" else [])
        ax.set_yticks([35.5, 35.7, 35.9], minor=True)
        ax.tick_params(which="both", length=2.5, width=0.6, color=MUTED, direction="out")
        ax.tick_params(which="minor", length=1.5)
        ax.set_xlim(ext[0], ext[1])
        ax.set_ylim(ext[2], ext[3])

    # Tehran and a 10-km scale bar on the domain map
    c = axes[2]
    c.plot(*TEHRAN, marker="o", ms=3.4, mfc="none", mec=INK, mew=0.9, ls="none", zorder=5)
    c.annotate("Tehran", xy=TEHRAN, xytext=(51.03, 35.56), fontsize=8, color=INK, ha="center", va="top",
               arrowprops=dict(arrowstyle="-", color=INK, lw=0.6, shrinkA=1, shrinkB=2.5))
    km_per_deg = 111.32 * np.cos(np.radians(35.39))
    x0, y0 = 51.68, 35.385
    c.plot([x0, x0 + 10 / km_per_deg], [y0, y0], color=INK, lw=1.4, solid_capstyle="butt", zorder=5)
    c.text(x0 + 5 / km_per_deg, y0 + 0.012, "10 km", ha="center", va="bottom", fontsize=8, color=INK)

    div = LinearSegmentedColormap.from_list("div", DIV)
    cb = fig.colorbar(ScalarMappable(Normalize(-LIM, LIM), div), cax=cax, orientation="horizontal")
    cb.set_label("z (standardised log NO₂)", fontsize=8)
    cb.outline.set_edgecolor(MUTED)
    cb.ax.tick_params(labelsize=8, color=INK2)
    lax.legend([Patch(color=v) for v in HOT.values()], list(HOT), loc="upper center", ncol=2, fontsize=8,
               handlelength=1.4, columnspacing=1.0, borderaxespad=0)
    out = HERE / "Fig2.png"
    fig.savefig(out, dpi=300, pil_kwargs={"dpi": (300, 300)})
    plt.close(fig)
    print("wrote", out, Image.open(out).size)
    return out


if __name__ == "__main__":
    main()
