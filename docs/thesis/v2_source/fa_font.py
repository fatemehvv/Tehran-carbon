# -*- coding: utf-8 -*-
"""Lettering of the thesis figures in B Nazanin, the font of the thesis text (request d153).

    import fa_font; fa_font.setup(<font dir>)      # after the script's own rcParams

<font dir> holds the B Nazanin TrueType file (any file whose name contains "nazanin", case ignored; the font is not
in the repository: copy it from Windows, C:\\Windows\\Fonts) and may hold Vazirmatn-*.ttf. B Nazanin has Persian
letters and digits only, so every other character comes from the next font of the list: FreeSerif (a Times New Roman
look-alike, the guide's font for English: Latin letters, subscripts as in NO₂, Greek, dashes, the decimal sign ٫),
then Vazirmatn. Matplotlib (3.10 or newer) picks the font per character.

At the same size B Nazanin is about 20 % narrower than Vazirmatn and looks smaller, so every text is drawn SCALE
times larger: the lines are as long as before and the layouts hold. B Nazanin has no bold face; bold text is drawn
in the regular face with a thin outline of its own colour, which reads as bold.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
from matplotlib import font_manager
from matplotlib import patheffects
from matplotlib.figure import Figure
from matplotlib.text import Text

FAMILY = ["B Nazanin", "FreeSerif", "Vazirmatn", "DejaVu Sans"]
FREESERIF = ["/usr/share/fonts/truetype/freefont/FreeSerif.ttf", "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf"]
SCALE = 1.2
BOLD_STROKE = 0.035          # outline width of bold text, as a share of its size in points


def setup(font_dir) -> None:
    """Register the fonts, make B Nazanin the first font and finish every figure before it is saved."""
    font_dir = Path(font_dir)
    found = [f for f in font_dir.iterdir() if "nazanin" in f.name.lower() and f.suffix.lower() == ".ttf"]
    if not found:
        raise SystemExit(f"no B Nazanin .ttf in {font_dir}")
    for f in found + [Path(p) for p in FREESERIF if Path(p).exists()] + sorted(font_dir.glob("Vazirmatn-*.ttf")):
        font_manager.fontManager.addfont(str(f))
    matplotlib.rcParams["font.family"] = FAMILY
    if not getattr(Figure.savefig, "_fa_font", False):
        save = Figure.savefig

        def savefig(fig, *a, **k):
            finish(fig)
            return save(fig, *a, **k)

        savefig._fa_font = True
        Figure.savefig = savefig
        tight = Figure.tight_layout

        def tight_layout(fig, *a, **k):          # remembered, and done again once the text is enlarged
            fig._fa_tight = (a, k)
            return tight(fig, *a, **k)

        Figure.tight_layout = tight_layout


def finish(fig) -> None:
    """Enlarge every text by SCALE (once) and draw bold text as outlined regular text."""
    if getattr(fig, "_fa_font_done", False):
        return
    fig._fa_font_done = True
    fig.canvas.draw()                      # creates every tick label, so that all of them are enlarged
    for t in fig.findobj(Text):
        if not t.get_text():
            continue
        t.set_fontsize(t.get_fontsize() * SCALE)
        w = t.get_fontweight()
        if w == "bold" or (isinstance(w, (int, float)) and w >= 600) or w in ("semibold", "demibold", "heavy", "black"):
            t.set_fontweight("normal")
            t.set_path_effects([patheffects.withStroke(linewidth=BOLD_STROKE * t.get_fontsize(),
                                                       foreground=t.get_color())])
    if getattr(fig, "_fa_tight", None):
        a, k = fig._fa_tight
        Figure.tight_layout(fig, *a, **k)
