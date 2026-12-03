# -*- coding: utf-8 -*-
"""Fixes of the section-by-section review of chapters 3 and 4 (questions 1 and 2), applied to thesis version 2 itself.

  python apply_steps.py <unpacked thesis_v2_chapters_1-5.docx> [item ...]     (no items: all of them)

Runs after apply_fixes.py, apply_proposal.py and simplify_supp.py. As in apply_fixes.py, every edit replaces one exact
piece of text that must occur once in one paragraph (the script stops otherwise), so a second run fails instead of
applying the fixes twice. Afterwards: tocfix_v2.py structure and pages, then build_rq12.py for the review copy. The
items are listed in docs/thesis/review/issues.md, part B4.

Section 3-4-1 (analysis grid and study area):
  341a  district values: emissions (tonnes) are a weighted SUM of the cells (legacy/rq1_v2/l2_allocate.py), intensities
        such as NO2 and model output a weighted MEAN (evaluation/districts.py); the text only named the mean
  341b  a cell belongs to the core area when its centre lies inside the three counties (data/dataset.py)
  341c  label domain: inventory above zero in both 1402 and 1403 (the same cells in both years); 1404 has no inventory
        and keeps the same domain (config: label_domain.year_proxy 1404 -> 1403)
  341d  neighbouring target cells are dependent because the native satellite pixel is much coarser than a cell and NO2
        moves in the air, not because of the resampling alone
  341e  cell area about 0.7 km2 (mean of cell_area_m2 in the L2 grid file: 0.697 km2); the grid is called "one-kilometre"
        after ODIAC, as elsewhere in the thesis
"""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "v2_source"))
sys.path.insert(0, str(HERE))
from apply_fixes import replace_text  # noqa: E402
from docxutil import body_elems, ptext  # noqa: E402

# (paragraph key, old text, new text); the key is a piece of text that only that paragraph has
EDITS = {
    "341a": ("برخی داده‌ها و مقایسه‌ها در سطح ۲۲ منطقۀ شهرداری‌اند",
             "مقدار هر منطقه، میانگین وزنی مقدار سلول‌های آن با همین سهم‌هاست، و مقدار یک منطقه نیز با همین سهم‌ها "
             "به سلول‌های آن نسبت داده می‌شود.",
             "برای کمیت‌های جمع‌پذیر، مانند انتشار بر حسب تن، مقدار منطقه برابر جمع مقدار سلول‌ها ضرب در همین "
             "سهم‌هاست. برای کمیت‌هایی که شدت‌اند، مانند ستون NO₂ یا خروجی مدل، مقدار منطقه میانگین وزنی سلول‌ها با "
             "همین سهم‌هاست. مقدار یک منطقه نیز با همین سهم‌ها به سلول‌های آن نسبت داده می‌شود."),
    "341b": ("شامل سه شهرستان تهران، ری و شمیرانات است و هر ۲۲ منطقۀ شهرداری درون آن قرار دارند.",
             "و هر ۲۲ منطقۀ شهرداری درون آن قرار دارند.",
             "و هر ۲۲ منطقۀ شهرداری درون آن قرار دارند. سلولی جزو محدودۀ مرکزی شمرده شد که مرکز آن درون مرز این سه "
             "شهرستان باشد."),
    "341c": ("شامل سه شهرستان تهران، ری و شمیرانات است و هر ۲۲ منطقۀ شهرداری درون آن قرار دارند.",
             "سلول‌هایی از محدودۀ مرکزی است که سیاهه در همۀ سال‌ها برای آن‌ها انتشاری برآورد می‌کند؛ یعنی ۲۴۳۶ سلول.",
             "سلول‌هایی از محدودۀ مرکزی است که سیاهۀ سطح دوم برای آن‌ها در هر دو سال ۱۴۰۲ و ۱۴۰۳ انتشاری بیش از صفر "
             "برآورد می‌کند؛ یعنی ۲۴۳۶ سلول. این سلول‌ها در دو سال یکسان‌اند. برای ۱۴۰۴ سیاهه‌ای ساخته نشد و همین دامنه "
             "به کار رفت (بخش ۳-۴-۱۳)."),
    "341d": ("کادر مطالعه میان طول‌های",
             "ستون NO₂ ماهواره، که پیکسل‌های درشت‌تری دارد، روی همین شبکه بازنمونه‌گیری شد؛ از این رو مقدار سلول‌های "
             "همسایه در متغیر هدف به هم وابسته است (بخش ۳-۴-۹).",
             "ستون NO₂ ماهواره روی همین شبکه بازنمونه‌گیری شد. پیکسل اصلی ماهواره از سلول‌های شبکه بسیار درشت‌تر است "
             "و NO₂ پس از انتشار در هوا جابه‌جا می‌شود. از این رو مقدار سلول‌های همسایه در متغیر هدف به هم وابسته است "
             "(بخش ۳-۴-۹)."),
    "341e": ("واحد تحلیل، یک سلول از یک شبکۀ منظم",
             "هر سلول در نتیجه مستطیلی حدوداً ۰٫۷۵ در ۰٫۹۳ کیلومتری است.",
             "هر سلول در نتیجه مستطیلی حدوداً ۰٫۷۵ در ۰٫۹۳ کیلومتری است. مساحت هر سلول حدود ۰٫۷ کیلومتر مربع است. "
             "این شبکه همان شبکۀ ۳۰ ثانیه‌ای ادیاک است و در این پایان‌نامه، به پیروی از آن، «یک‌کیلومتری» نامیده "
             "می‌شود."),
}
ALL = tuple(EDITS)


def main(D, want):
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    E = body_elems(x)
    P = [x[s:e] for s, e, t in E]
    new = {}
    for item in ALL:
        if item not in want:
            continue
        key, old, text = EDITS[item]
        hits = [i for i, p in enumerate(P) if E[i][2] == "p" and key in ptext(p)]
        assert len(hits) == 1, (item, key, len(hits))
        i = hits[0]
        new[i] = replace_text(new.get(i, P[i]), old, text)
    parts, pos = [], 0
    for k, (s, e, t) in enumerate(E):
        parts += [x[pos:s], new.get(k, P[k])]
        pos = e
    DOC.write_text("".join(parts) + x[pos:], encoding="utf-8")
    print("items:", " ".join(i for i in ALL if i in want), "| edited paragraphs:", len(new))


if __name__ == "__main__":
    items = set(sys.argv[2:]) or set(ALL)
    assert items <= set(ALL), items - set(ALL)
    main(Path(sys.argv[1]), items)
