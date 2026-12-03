# -*- coding: utf-8 -*-
"""Step 16: the ezafe after heh is written as a plain heh, without hamza, in the whole thesis (شیوه, not شیوۀ).

    python apply_no_hamza.py <unpacked docx> <figures dir> <rq3 results dir>

Text: every ۀ (U+06C0) and every heh followed by a combining hamza (U+0647 U+0654) in the XML parts of the document
becomes ه. In this thesis both forms only ever end a word, so nothing else changes.

Figures: the images whose labels carried the hamza are replaced by the same figures drawn again without it. Each image
is found by the number of the caption right below it, so a renumbering cannot put a figure in the wrong place. The
drawing keeps its width; its height follows the new image, so nothing is stretched.
  <figures dir>      figure1.jpg (make_figure.py + shot.js), fa_*.png (fa_figures.py), fig_reach.png (fig_reach.py)
  <rq3 results dir>  fa_rq3_returns.png, fa_rq3_timing.png (docs/analysis/rq3_results/thesis_rq34.py)
Figures 4 and 12 have no hamza in their labels and are left as they are.
"""
import re
import sys
from pathlib import Path

from PIL import Image

D, FIG, RQ3 = (Path(a) for a in sys.argv[1:4])
HAMZA = ("ۀ", "هٔ")

NEW = {1: FIG / "figure1.jpg", 2: FIG / "fa_framework.png", 3: FIG / "fa_inventory.png", 5: FIG / "fa_models.png",
       6: FIG / "fa_receptive.png", 7: FIG / "fa_maps_1404.png", 8: FIG / "fa_comparisons.png",
       9: FIG / "fig_reach.png", 10: RQ3 / "fa_rq3_returns.png", 11: RQ3 / "fa_rq3_timing.png"}


def plain(s):
    return s.replace(HAMZA[1], "ه").replace(HAMZA[0], "ه")


def text(p):
    return "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", p))


# ---- figures (before the text, so the captions are matched as they are)
DOC = D / "word/document.xml"
x = DOC.read_text(encoding="utf-8")
rels = (D / "word/_rels/document.xml.rels").read_text(encoding="utf-8")
target = {}
for m in re.finditer(r"<Relationship [^>]*>", rels):
    i, t = re.search(r'Id="([^"]+)"', m.group(0)), re.search(r'Target="([^"]+)"', m.group(0))
    target[i.group(1)] = t.group(1)
paras = [(m.start(), m.end()) for m in re.finditer(r"<w:p[ >].*?</w:p>", x, flags=re.S)]
embeds = [(m.start(), m.group(1)) for m in re.finditer(r'r:embed="([^"]+)"', x)]
caps = {}
for a, b in paras:
    p = x[a:b]
    m = re.match(r"شکل (\d+)-", text(p))
    if 'w:val="Caption"' in p and m:
        caps[int(m.group(1))] = a
assert sorted(caps) == list(range(1, 13)), sorted(caps)
edits = []
for n, src in sorted(NEW.items()):
    pos, rid = [e for e in embeds if e[0] < caps[n]][-1]
    assert not any(pos < a < caps[n] for a, b in paras), f"figure {n}: the image is not right above its caption"
    assert sum(1 for e in embeds if e[1] == rid) == 1, f"figure {n}: image used more than once"
    media = D / "word" / target[rid]
    w, h = Image.open(src).size
    old = Image.open(media).size
    media.write_bytes(src.read_bytes())
    d0 = x.rfind("<w:drawing>", 0, pos)
    d1 = x.index("</w:drawing>", pos)
    dr = x[d0:d1]
    cx = int(re.search(r'<wp:extent cx="(\d+)"', dr).group(1))
    cy = round(cx * h / w)
    dr2 = re.sub(r'(<wp:extent cx="\d+" cy=")\d+', rf"\g<1>{cy}", dr)
    dr2 = re.sub(r'(<a:ext cx="\d+" cy=")\d+', rf"\g<1>{cy}", dr2)
    edits.append((d0, d1, dr2))
    print(f"figure {n}: {target[rid]} <- {src.name}  {old[0]}x{old[1]} -> {w}x{h}")
for d0, d1, dr2 in sorted(edits, reverse=True):
    x = x[:d0] + dr2 + x[d1:]
DOC.write_text(x, encoding="utf-8")

# ---- text of every XML part
total = 0
for p in sorted(list((D / "word").rglob("*.xml")) + list((D / "docProps").glob("*.xml"))):
    s = p.read_text(encoding="utf-8")
    k = sum(s.count(c) for c in HAMZA)
    if k:
        p.write_text(plain(s), encoding="utf-8")
        total += k
        print(f"{p.relative_to(D)}: {k}")
print("replaced:", total)
for p in list((D / "word").rglob("*.xml")) + list((D / "docProps").glob("*.xml")):
    assert not any(c in p.read_text(encoding="utf-8") for c in HAMZA), p
