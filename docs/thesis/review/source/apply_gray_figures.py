# -*- coding: utf-8 -*-
"""Step 17d: two charts redrawn so that they read in grayscale (main thesis and review copy).

  python apply_gray_figures.py <unpacked docx dir>

The grayscale check of step 17 found two charts whose series differ only by colour: the scores of the models in the
three years (each year now has its own marker shape) and the comparisons of questions 1 and 2 (an interval that
includes zero now has a hollow point). Both were drawn again with fa_figures.py (models, comparisons) from the same
tables; the new images (docs/thesis/v2_source/figures/fa_models.png and fa_comparisons.png) have the size of the old
ones and replace them in word/media. The figures are found by their captions, so the step works for both copies.
"""
import re
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "v2_source"))
from docxutil import body_elems, ptext  # noqa: E402

FIG = Path(__file__).resolve().parents[2] / "v2_source/figures"
SWAP = {"امتیاز مدل گراف و مدل‌های سنتی در دو سال توسعه": "fa_models.png",
        "اختلاف امتیاز مدل پیشنهادی و گزینه مقایسه": "fa_comparisons.png"}


def main(D):
    x = (D / "word/document.xml").read_text(encoding="utf-8")
    rels = (D / "word/_rels/document.xml.rels").read_text(encoding="utf-8")
    E = body_elems(x)
    P = [x[a:b] for a, b, t in E]
    done = []
    for i, p in enumerate(P):
        if 'w:val="Caption"' not in p[:400]:
            continue
        title = re.sub(r"^شکل \([^)]+\) ", "", ptext(p).strip())
        for start, png in SWAP.items():
            if title.startswith(start):
                rid = re.search(r'r:embed="(rId\d+)"', P[i - 1]).group(1)
                target = re.search(rf'<Relationship [^>]*Id="{rid}"[^>]*>', rels).group(0)
                media = D / "word" / re.search(r'Target="([^"]+)"', target).group(1)
                new = Image.open(FIG / png)
                assert new.size == Image.open(media).size, (png, new.size)
                media.write_bytes((FIG / png).read_bytes())
                done.append(png)
    assert sorted(done) == sorted(SWAP.values()), done
    print("step 17d: grayscale charts swapped:", ", ".join(done))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
