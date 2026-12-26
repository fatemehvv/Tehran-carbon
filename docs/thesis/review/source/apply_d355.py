"""d355: figure (2-1) with a row for Yang et al. (2021).

    python3 docs/thesis/review/source/apply_d355.py <unpacked main thesis>

The figure is drawn from FIGURE_PANELS in v2_source/content_ch2.py with v2_source/make_figure.py and shot.js.
"""
import shutil
import struct
import sys
from pathlib import Path

W, OLD = 5759450, round(5759450 * 1528 / 2400)
src = Path(__file__).parent / "fig_2-1" / "fig_2-1.jpg"
d, i = src.read_bytes(), 2
while d[i + 1] not in (0xC0, 0xC2):          # the frame header holds the size
    i += 2 + struct.unpack(">H", d[i + 2:i + 4])[0]
h, w = struct.unpack(">HH", d[i + 5:i + 9])
D = Path(sys.argv[1]) / "word"
x = (D / "document.xml").read_text(encoding="utf-8")
assert x.count(f'cy="{OLD}"') == 2
x = x.replace(f'cy="{OLD}"', f'cy="{round(W * h / w)}"')
(D / "document.xml").write_text(x, encoding="utf-8")
shutil.copyfile(src, D / "media" / "image8.jpeg")
print("applied d355;", w, "x", h)
