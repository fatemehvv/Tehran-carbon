# -*- coding: utf-8 -*-
"""Shorter supplementary checks of questions 1 and 2 in the main text; their details move to Appendix A.

  python simplify_supp.py <unpacked thesis_v2_chapters_1-5.docx>

Run after apply_fixes.py and apply_proposal.py, then tocfix_v2.py structure and pages, then build_rq12.py.

  3-4-14   opens with the question the results raised (is the advantage of the graph network the graph itself, or
           its larger neighbourhood?); keeps the receptive-radius check; one paragraph names the five other checks
  4-2-9    keeps the introduction, the receptive-radius curve (Figure 9, Table 21) and short paragraphs on the
           target, the equal-radius comparison, 1404 and the other findings
  App. A   "Details of the supplementary checks of questions 1 and 2": the five method paragraphs of 3-4-14 and the
           full result paragraphs of 4-2-9, word for word, with the table of statistical tests (Table 22, now the
           last table); tables 23-29 become 22-28
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "v2_source"))
sys.path.insert(0, str(HERE))
from docxutil import EN, body_elems, esc, ptext  # noqa: E402
from build_rq12 import map_paragraphs, map_text_numbers, replace_text, set_entry  # noqa: E402

PPR_BODY = '<w:pPr><w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>'
RPR = '<w:rPr><w:rFonts w:hint="cs"/>{b}<w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
APP_TITLE = "پیوست الف: جزئیات بررسی‌های تکمیلی پرسش‌های اول و دوم"


def run(text, bold=False):
    return f'<w:r>{RPR.format(b="<w:b/><w:bCs/>" if bold else "")}<w:t xml:space="preserve">{esc(text)}</w:t></w:r>'


def para(label, text):
    return f"<w:p>{PPR_BODY}{run(label, True) if label else ''}{run((' ' if label else '') + text)}</w:p>"


# ------------------------------------------------------------------------------------------------ new main text
Q_OLD = ("پس از دیدن نتایج پرسش‌های اول و دوم، شش بررسی تکمیلی طراحی شد تا روشن شود برتری مدل گراف از کجا می‌آید و "
         "حکم‌ها به کدام انتخاب‌های ارزیابی حساس‌اند.")
Q_NEW = ("نتایج پرسش دوم این سؤال را پیش آورد که برتری شبکۀ گراف از کجا می‌آید: از خود گراف، یا از این‌که شبکۀ گراف "
         "همسایگی بزرگ‌تری از مدل‌های سنتی می‌بیند. برای پاسخ به این سؤال، و برای سنجش حساسیت حکم‌ها به انتخاب‌های "
         "ارزیابی، پس از دیدن نتایج شش بررسی تکمیلی طراحی شد.")
OTHER_CHECKS = ("بررسی‌های دیگر.", "پنج بررسی دیگر حکم‌ها را در برابر انتخاب‌های ارزیابی آزمودند: کنترل نشت در لایۀ "
                "ایستگاه‌های پایش، اثر میانگین‌گیری بذرهای تصادفی، عملگر فیزیکی‌ای که هر بخش سیاهه را جدا هموار می‌کند، "
                "آزمون‌های آماری ویژۀ تعداد کم بلوک‌ها، و ویژگی‌های خود متغیر هدف. روش هر کدام در پیوست الف آمده است.")
INTRO_ADD = " جزئیات روش، آزمون‌های آماری و همۀ عددهای این بخش در پیوست الف آمده است."
TARGET = ("ویژگی‌های هدف.", "الگوی ماهانۀ هدف بسیار هموار است و تا حدود ۲۴ کیلومتر همبستگی دارد؛ از این رو اندازۀ نمونۀ "
          "مؤثر آن در هر دو سال توسعه تنها ۴٫۹ است، در برابر ۲۴۳۶ سلول. هدف به پالایش ابر حساس نیست و الگوی ستون NO₂ را "
          "نشان می‌دهد، نه غلظت سطحی در مقیاس خیابان.")
EQUAL = ("مقایسه با شعاع برابر.", "در شعاع دقیقاً برابر، یعنی ۲۲٫۷ کیلومتر، میانگین تک‌بذرهای شبکۀ گراف تنها ۰٫۰۰۷ "
         "(۱۴۰۲) و ۰٫۰۰۸ (۱۴۰۳) در همبستگی رتبه‌ای از بهترین مدل وقفۀ مکانی جلوتر است. این اختلاف از حاشیۀ هم‌ارزی "
         "۰٫۰۲، یعنی اختلافی که از پیش بی‌اهمیت تعریف شد، کمتر است، و در امتیاز کانون نیز شبکۀ گراف از آن مدل بهتر "
         "نیست. تنها در برابر مدل‌های "
         "وقفۀ مکانی طرح اصلی، با شعاع ۱۲٫۶ کیلومتر، شبکۀ گراف جلوتر است. پس مقایسه‌ای که شبکۀ گراف را بهتر نشان داد، "
         "مقایسۀ دو شعاع دید بود.")
Y1404 = ("سال ۱۴۰۴.", "روی سال ندیدۀ ۱۴۰۴ همین الگو تکرار شد. شبکۀ گراف پنج‌لایه از گزینۀ مقایسۀ از پیش تعیین‌شده، یعنی "
         "جنگل تصادفی با وقفۀ مکانی و شعاع ۱۲٫۶ کیلومتر، جلوتر بود، ولی یک رگرسیون حداقل مربعات ساده با پنجره‌هایی به "
         "شعاع ۲۲٫۷ کیلومتر با آن هم‌سطح شد: همبستگی ۰٫۹۲۹ در برابر ۰٫۹۳۳ و امتیاز کانون ۰٫۷۸۵ در برابر ۰٫۷۸۲. اعتبارسنجی "
         "این مدل خطی روی پردازندۀ مرکزی ۸ ثانیه طول کشید و شبکۀ گراف روی پردازندۀ گرافیکی ۳۹ دقیقه. این مدل پس از دیدن "
         "نتایج از میان ۱۵ گونه انتخاب شد، که به سود آن است؛ با این حال، برتری آن بر شبکۀ گراف صفر است، نه بزرگ.")
OTHER = ("یافته‌های دیگر.", "چند یافتۀ دیگر حکم‌ها را کامل می‌کنند. میانگین‌گیری پنج بذر امتیاز کانون شبکۀ عصبی را حدود "
         "۰٫۰۳ تا ۰٫۰۴ بالا می‌برد، امتیازی که مدل‌های سنتی قطعی از آن بی‌بهره‌اند. با آزمون‌های ویژۀ تعداد کم بلوک‌ها، حکم "
         "«برتری قطعی» مقایسۀ از پیش تعیین‌شدۀ ۱۴۰۴ (بخش ۴-۲-۸) به «عدم‌فروتر» تغییر می‌کند. در پرسش اول، با پنج بذر، "
         "همجوشی سه حوزه در امتیاز کانون تنها در حد نوسان بذرها از حوزۀ انرژی جلوتر و در همبستگی رتبه‌ای در هر پنج بذر "
         "عقب‌تر بود، و روی ۱۴۰۴ دو مدل هم‌ارز بودند. عملگر فیزیکی با بهرۀ جدا برای هر بخش بسیار بهتر از عملگر طرح اصلی شد، "
         "ولی از مدل‌های وقفۀ مکانی پایین‌تر ماند، و حذف نشت لایۀ ایستگاه‌ها مهارت را پایین نیاورد.")
APP_INTRO = ("این پیوست جزئیات بررسی‌های تکمیلی بخش‌های ۳-۴-۱۴ و ۴-۲-۹ را می‌آورد: روش هر بررسی، آزمون‌های آماری و همۀ "
             "عددها.")


def main(D):
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    assert APP_TITLE not in x, "already applied"
    E = body_elems(x)
    P = [x[s:e] for s, e, t in E]
    T = [t for s, e, t in E]
    new, before = {}, {}

    def one(pred, what, lo=0, hi=None):
        hits = [i for i in range(lo, len(P) if hi is None else hi) if pred(P[i])]
        assert len(hits) == 1, (what, len(hits))
        return hits[0]

    def is_h(p, lv, text):
        return f'w:val="Heading{lv}"' in p and ptext(p).strip() == text

    def starts(text):
        return lambda p: ptext(p).startswith(text)

    # ---- 3-4-14
    h314 = one(lambda p: is_h(p, 3, "بررسی‌های تکمیلی پرسش‌های اول و دوم"), "3-4-14")
    h315 = one(lambda p: is_h(p, 3, "شبیه‌ساز سیاست (پرسش سوم)"), "3-4-15")
    sec = list(range(h314 + 1, h315))
    labels = ["پس از دیدن نتایج", "شعاع دید.", "کنترل نشت.", "بذرها.", "عملگر فیزیکی بخشی.", "استنباط با بلوک‌های کم.",
              "ویژگی‌های هدف."]
    assert len(sec) == len(labels) and all(ptext(P[i]).startswith(l) for i, l in zip(sec, labels)), \
        [ptext(P[i])[:20] for i in sec]
    new[sec[0]] = replace_text(P[sec[0]], Q_OLD, Q_NEW)
    method = sec[2:]
    new[method[0]] = para(*OTHER_CHECKS)
    for i in method[1:]:
        new[i] = ""

    # ---- 4-2-9
    h429 = one(lambda p: is_h(p, 3, "پرسش‌های اول و دوم: بررسی‌های تکمیلی و شعاع دید"), "4-2-9")
    h4210 = one(lambda p: is_h(p, 3, "پرسش سوم: یادگیری تقویتی در طرح ماهانه"), "4-2-10")
    rng = range(h429 + 1, h4210)
    k_intro = one(starts("این بخش نتایج بررسی‌های تکمیلی"), "intro", h429, h4210)
    k_target = one(starts("ویژگی‌های هدف."), "target", h429, h4210)
    k_reach = one(starts("مهارت بر حسب شعاع دید."), "reach", h429, h4210)
    k_equal = one(starts("مقایسه با شعاع برابر."), "equal", h429, h4210)
    k_tcap = one(lambda p: 'CaptionforTables' in p and "اختلاف شبکۀ گراف (میانگین پنج بذر)" in ptext(p), "Table 22",
                 h429, h4210)
    k_1404 = one(starts("سال ۱۴۰۴."), "1404", h429, h4210)
    k_seeds = one(starts("نوسان میان بذرها."), "seeds", h429, h4210)
    k_inf = one(starts("اثر شیوۀ استنباط."), "inference", h429, h4210)
    k_fus = one(starts("همجوشی با پنج بذر."), "fusion", h429, h4210)
    k_phy = one(starts("فیزیک و نشت."), "physics", h429, h4210)
    assert T[k_tcap + 1] == "tbl" and ptext(P[k_tcap + 2]).strip() == "" and k_tcap + 3 == k_1404
    assert [k_seeds, k_inf, k_fus, k_phy] == list(range(k_seeds, k_seeds + 4)) and k_phy + 1 == h4210
    moved_results = [k_target, k_equal, k_tcap, k_tcap + 1, k_tcap + 2, k_1404, k_seeds, k_inf, k_fus, k_phy]
    assert set(moved_results) <= set(rng)
    new[k_intro] = replace_text(P[k_intro], "کنار آن آمده است.", "کنار آن آمده است." + INTRO_ADD)
    new[k_target] = para(*TARGET)
    new[k_equal] = para(*EQUAL)
    for i in (k_tcap, k_tcap + 1, k_tcap + 2):
        new[i] = ""
    new[k_1404] = para(*Y1404)
    new[k_seeds] = para(*OTHER)
    for i in (k_inf, k_fus, k_phy):
        new[i] = ""

    # ---- Appendix A
    h_app = one(lambda p: 'w:val="Heading2"' in p and ptext(p).strip() == "پيوست الف", "appendix A heading")
    new[h_app] = replace_text(P[h_app], "پيوست الف", APP_TITLE)
    app = [para(None, APP_INTRO), para("الف-۱. روش بررسی‌ها", "")]
    app += [replace_text(P[i], "معیار اصلی این بخش", "معیار اصلی بررسی‌های تکمیلی")
            if ptext(P[i]).startswith("استنباط با بلوک‌های کم.") else P[i] for i in method]
    app += [para("الف-۲. نتایج", "")]
    app += [P[i] for i in moved_results]
    assert ptext(P[h_app + 1]).strip() == "" and T[h_app + 1] == "p"
    before[h_app + 1] = "".join(app)
    i_app_sect = next(i for i in range(h_app, len(P)) if "<w:sectPr" in P[i])
    for i in range(h_app + 1, i_app_sect):              # the empty lines of the template would leave a blank page
        if T[i] == "p" and not ptext(P[i]).strip() and "<w:drawing" not in P[i] and "w:br" not in P[i]:
            new[i] = ""

    # ---- assemble
    parts, pos = [], 0
    for k, (s, e, t) in enumerate(E):
        parts += [x[pos:s], before.get(k, ""), new.get(k, P[k])]
        pos = e
    x = "".join(parts) + x[pos:]

    # ---- table numbers follow the new order of the captions (Table 22 is now the last one)
    caps = []
    for m in re.finditer(r"<w:p[ >].*?</w:p>", x, flags=re.S):
        if 'w:pStyle w:val="CaptionforTables"' in m.group(0) and ptext(m.group(0)).startswith("جدول "):
            caps.append(int(re.match(r"جدول (\d+)-", ptext(m.group(0))).group(1)))
    tmap = {o: k + 1 for k, o in enumerate(caps)}
    assert sorted(caps) == list(range(1, len(caps) + 1))

    def ren(m):
        n = int(m.group("n").translate(EN))
        if m.group("n")[0] in "۰۱۲۳۴۵۶۷۸۹" and n > 60:
            return None
        return str(tmap[n]) if tmap.get(n, n) != n else None

    def fix(m):
        p = m.group(0)
        if re.search(r'w:pStyle w:val="(TOC\d|TableofFigures)"', p):
            return p
        return map_text_numbers(p, r"(جدول)[\s ]*(?P<n>\d+)", ren)
    x = re.sub(r"<w:p[ >].*?</w:p>", fix, x, flags=re.S)

    # ---- table of contents entry of Appendix A
    bm = re.search(r'w:name="(_Toc\d+)"', P[h_app]).group(1)
    m = re.search(rf'<w:p[ >](?:(?!</w:p>).)*?w:anchor="{bm}".*?</w:p>', x, flags=re.S)
    x = x[:m.start()] + set_entry(m.group(0), text=APP_TITLE) + x[m.end():]
    DOC.write_text(x, encoding="utf-8")
    print("tables renumbered:", {o: n for o, n in tmap.items() if o != n}, "moved paragraphs:", len(method) + len(moved_results))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
