# -*- coding: utf-8 -*-
"""Request d151: the figures in the new palette (petrol blue, mustard, maroon; teal and soft violet as extras).

  python apply_requests_d151.py <unpacked docx dir>

Works on the main thesis, the RQ1-RQ2 review copy and the full ch3-4 copy: each figure is found by its caption, and
its image in word/media is replaced by the file of the same figure in fig_d151/ (same pixel size, so the layout and
the page numbers do not move). Only colours change: text, numbers, axes and data are the same.

How the images of fig_d151/ were made (palette in fa_figures.py, figures.py and the other figure scripts):
  redrawn from data:  2-1 make_figure.py + shot.js; 3-1, 4-1 to 4-4, 4-6 fa_figures.py (docs/tables);
                      3-2 draw_study_area.py; 3-3 draw_four_step.py; 4-7 fig_reach.py (reach_curve.csv)
  recoloured pixels:  4-5 (crops of an English image that is no longer in the repository) and 4-8 to 4-10
                      (thesis_rq34.py needs the run rq2d_gat_wind_v1, which is not in the repository). recolor.py maps
                      every pixel that is an old colour blended with white or black to the new colour with the same
                      blend; grey pixels (text, axes, land) are left as they are.
"""
import re
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "v2_source"))
from docxutil import body_elems, ptext  # noqa: E402

FIG = Path(__file__).resolve().parent / "fig_d151"
SWAP = {"جایگاه این پژوهش در برابر نزدیک‌ترین پژوهش‌های پیشین": "fig_2-1_gap_matrix.jpg",
        "چارچوب پژوهش": "fig_3-1_framework.png",
        "کادر مطالعه و شبکه تحلیل": "fig_3-2_study_area.png",
        "مدل ترافیک چهارمرحله‌ای": "fig_3-3_four_step.png",
        "انتشار CO₂ دامنه یک": "fig_4-1_inventory.png",
        "امتیاز سطح زیر منحنی دقت–بازیابی به تفکیک حوزه‌های ورودی": "fig_4-2_ablation.png",
        "امتیاز مدل گراف و مدل‌های سنتی": "fig_4-3_models.png",
        "اثر تعداد لایه‌های شبکه گراف": "fig_4-4_receptive.png",
        "میانگین سالانه NO₂ مشاهده‌شده": "fig_4-5_maps_1404.png",
        "اختلاف امتیاز مدل پیشنهادی": "fig_4-6_comparisons.png",
        "مهارت مدل‌ها بر حسب شعاع دید": "fig_4-7_reach.png",
        "میانگین بازده سالانه سیاست‌های ایستا": "fig_4-8_rq3_returns.png",
        "شدت آلودگی روزانه": "fig_4-9_rq3_timing.png",
        "کاهش CO₂ در برابر تغییر زمان سفر": "fig_4-10_rq4_scorecard.png"}


def main(D):
    x = (D / "word/document.xml").read_text(encoding="utf-8")
    rels = (D / "word/_rels/document.xml.rels").read_text(encoding="utf-8")
    P = [x[a:b] for a, b, t in body_elems(x)]
    done = []
    for i, p in enumerate(P):
        if 'w:val="Caption"' not in p[:400]:
            continue
        title = re.sub(r"^شکل \([^)]+\) ", "", ptext(p).strip())
        for start, name in SWAP.items():
            if not title.startswith(start):
                continue
            rid = re.search(r'r:embed="(rId\w+)"', P[i - 1]).group(1)
            rel = re.search(rf'<Relationship [^>]*Id="{rid}"[^>]*>', rels).group(0)
            media = D / "word" / re.search(r'Target="([^"]+)"', rel).group(1)
            new = Image.open(FIG / name)
            assert new.size == Image.open(media).size, (name, new.size, Image.open(media).size)
            assert media.suffix.lower() in (".jpg", ".jpeg") if name.endswith(".jpg") else media.suffix == ".png", media
            media.write_bytes((FIG / name).read_bytes())
            done.append(name)
    assert len(done) == len(set(done)), done
    print(f"d151: {len(done)} figures in the new palette:", ", ".join(sorted(done)))
    return done


if __name__ == "__main__":
    main(Path(sys.argv[1]))
