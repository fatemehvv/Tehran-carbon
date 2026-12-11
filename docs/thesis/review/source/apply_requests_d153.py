# -*- coding: utf-8 -*-
"""Request d153: the lettering of every figure in B Nazanin, the font of the thesis text (palette of d151 kept).

  python apply_requests_d153.py <unpacked docx dir>

Works on the main thesis, the RQ1-RQ2 review copy and the full ch3-4 copy: each figure is found by its caption and
its image in word/media is replaced by the file of the same figure in fig_d153/. With the new font some images are a
few pixels wider or taller, so the height of the picture on the page is set from its width and the new image's
proportions (the width on the page does not change). Text, numbers, axes and data are those of d151.

How the images of fig_d153/ were made (fa_font.py in v2_source: B Nazanin, FreeSerif and Vazirmatn for the
characters B Nazanin lacks, every text 1.2 times its earlier size, bold drawn as outlined regular text):
  redrawn from data:  2-1 make_figure.py + shot.js; 3-1, 4-1 to 4-4, 4-6 fa_figures.py; 3-2 draw_study_area.py;
                      3-3 draw_four_step.py; 4-7 fig_reach.py
  fig_d153/draw_saved.py: 4-8 and 4-10 from scorecard.csv and h3.csv, the bottom panel of 4-9 from months.csv; the
                      maps of 4-5 and the inside of the top panel of 4-9 are cut from the d151 images (their inputs
                      are not in the repository), with new titles, axes, colour bar and legend.
"""
import re
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "v2_source"))
from docxutil import body_elems, ptext  # noqa: E402

FIG = Path(__file__).resolve().parent / "fig_d153"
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
    f = D / "word/document.xml"
    x = f.read_text(encoding="utf-8")
    rels = (D / "word/_rels/document.xml.rels").read_text(encoding="utf-8")
    E = body_elems(x)
    P = [x[a:b] for a, b, t in E]
    done, new_p = [], {}
    for i, p in enumerate(P):
        if 'w:val="Caption"' not in p[:400]:
            continue
        title = re.sub(r"^شکل \([^)]+\) ", "", ptext(p).strip())
        for start, name in SWAP.items():
            if not title.startswith(start):
                continue
            pic = P[i - 1]
            rid = re.search(r'r:embed="(rId\w+)"', pic).group(1)
            rel = re.search(rf'<Relationship [^>]*Id="{rid}"[^>]*>', rels).group(0)
            media = D / "word" / re.search(r'Target="([^"]+)"', rel).group(1)
            assert media.suffix.lower() in (".jpg", ".jpeg") if name.endswith(".jpg") else media.suffix == ".png", media
            w, h = Image.open(FIG / name).size
            media.write_bytes((FIG / name).read_bytes())
            cx = int(re.search(r'<wp:extent cx="(\d+)"', pic).group(1))
            cy = round(cx * h / w)
            pic2 = re.sub(r'(<wp:extent cx="\d+" cy=")\d+(")', rf"\g<1>{cy}\g<2>", pic)
            pic2 = re.sub(r'(<a:ext cx="\d+" cy=")\d+(")', rf"\g<1>{cy}\g<2>", pic2)
            assert pic2.count(f'cy="{cy}"') == 2, name
            new_p[i - 1] = pic2
            done.append(name)
    assert len(done) == len(set(done)), done
    for k in sorted(new_p, reverse=True):
        a, b, _ = E[k]
        x = x[:a] + new_p[k] + x[b:]
    f.write_text(x, encoding="utf-8")
    print(f"d153: {len(done)} figures in B Nazanin:", ", ".join(sorted(done)))
    return done


if __name__ == "__main__":
    main(Path(sys.argv[1]))
