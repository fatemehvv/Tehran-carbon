# -*- coding: utf-8 -*-
"""Figure 2-1 of request d154: the d153 gap matrix without the rows of the studies that chapter 2 no longer cites.

  python cut_rows.py            (reads ../fig_d153/fig_2-1_gap_matrix.jpg, writes fig_2-1_gap_matrix.jpg here)

Panel (a) keeps HENCE, OpenCarbon and Schmidt and Ong; the rows of Zhang et al. (2025), Wei et al. (2022), Gutterbock
et al. (2025), Tahouni et al. (2026) and Zhao et al. (2026) go. Panel (b) loses MAG-TTOLL (Lu et al., 2024) and
Jayawardana et al. (2025). Every row of the d153 image is a band of 88 pixels between two grey rules; a band is cut
with its lower rule, so the rules and the B Nazanin lettering of the rows that stay are untouched. content_ch2.py
(FIGURE_PANELS) has the same rows, for a later redraw with make_figure.py.
"""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
src = Image.open(HERE.parent / "fig_d153" / "fig_2-1_gap_matrix.jpg").convert("RGB")
a = np.asarray(src)
assert a.shape[:2] == (2490, 2400), a.shape
# [first, last] pixel rows of each band to cut (rows of the image, found from the grey rules at 519, 607, ... )
CUT = [(608, 1047),    # panel (a): rows 3 to 7
       (1658, 1745),   # panel (b): row 1
       (2010, 2097)]   # panel (b): row 5
for y0, y1 in CUT:
    assert (y1 - y0 + 1) % 88 == 0, (y0, y1)
    rule = a[y1, 120:2280].astype(int).sum(axis=1)       # the lower rule of the band: light grey across the width
    assert (rule < 720).mean() > 0.9, (y0, y1)
keep = np.ones(a.shape[0], bool)
for y0, y1 in CUT:
    keep[y0:y1 + 1] = False
Image.fromarray(a[keep]).save(HERE / "fig_2-1_gap_matrix.jpg", quality=95, subsampling=0)
print("fig_2-1_gap_matrix.jpg", a[keep].shape[1], "x", a[keep].shape[0])
