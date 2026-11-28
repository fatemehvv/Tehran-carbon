# -*- coding: utf-8 -*-
"""Review fixes of chapters 3 and 4 (questions 1 and 2), applied to thesis version 2 itself.

  python apply_fixes.py <unpacked thesis_v2_chapters_1-5.docx> [item ...]     (no items: all of them)

Every edit replaces one exact piece of text that must occur once (the script stops otherwise), so running it on a file
that already has the fixes fails instead of applying them twice. Afterwards: tocfix_v2.py structure and pages (the
caption of Table 21 changed), then build_rq12.py for the review copy. The items refer to docs/thesis/review/issues.md.

  A2  3-4-2: the yellow note under Table 3 replaced: the energy and transport statistics come from the public data
      portals of Tehran Municipality (the student's answer); applied later than the others: apply_fixes.py <dir> A2
  A3  3-4-2: the temperature bias correction: 3.49 C, the constant of column bias_delta_C of
      weather/weather_daily_era5_both.csv (set in the first phase), and what it does (annual mean 1402 from 14.4 to
      17.8 C; no effect on the standardised temperature; heating degree-days of 1402 from 2335 to 1631)
  A4  3-4-5: the speed -> fuel factor (speed_fuel.py of the first phase) described, with a new reference
      (Barth and Boriboonsomsin 2008) that becomes [157]; references 157-166 move to 158-167
  B1  4-2-5, Table 10, 4-3-1: the question 1 comparator is the single domain with the best mean over the two years
      (energy); in 1403 pollution alone was slightly better (0.691 against 0.686)
  B2  4-3-2: optimism of the random split is 0.08 to 0.14 (Table 16), not 0.1 to 0.2
  B3  4-2-9 and the caption of Table 21: against the 12.6 km lag models the graph network is ahead on the hotspot score
      with intervals above zero; on Spearman the jackknife interval includes zero (verdict non-inferior); p-values of
      Table 21 are before the Holm adjustment
  B4  3-4-9: the broken sentence on the 12 blocks
  B5  Table 15: lower bound -0.000 -> -0.0003
  B6  4-2-8: pointer to 4-2-9; 4-2-13: one-sentence answer to every question under the summary table
  C2  3-4-14 and 4-2-9: the windows are half-widths
  C3  4-2-9: 0.0067 rounds to 0.007
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "v2_source"))
from docxutil import EN, body_elems, esc, fa, ptext  # noqa: E402

LRM = "‎"
NEW_REF_AT = 157
NEW_REF = ('M. Barth and K. Boriboonsomsin, "Real-world carbon dioxide impacts of traffic congestion," Transportation '
           'Research Record, no. 2058, pp. 163–171, 2008.')

SPEED_FUEL = (
    "ضریب نسبی مصرف سوخت از منحنی تجربی CO₂ بر حسب میانگین سرعت خودروهای سبک گرفته شد ⟦B⟧: لگاریتم CO₂ به ازای "
    "هر کیلومتر، چندجمله‌ای درجۀ چهار از میانگین سرعت است که از اندازه‌گیری‌های جاده‌ای برازش شده است. این منحنی "
    "به شکل U است: در ترافیک سنگین بیشینه است و در حدود ۷۰ کیلومتر بر ساعت به کمینه می‌رسد. تنها شکل منحنی به کار "
    "رفت و مقدار آن در ۵۰ کیلومتر بر ساعت برابر یک قرار گرفت؛ برای نمونه، ضریب در ۱۰، ۳۰ و ۱۲۰ کیلومتر بر ساعت به "
    "ترتیب ۲٫۹۰، ۱٫۳۱ و ۱٫۱۰ است. سرعت‌ها به بازۀ برازش منحنی، یعنی ۸ تا ۱۳۰ کیلومتر بر ساعت، محدود شدند. فرض شد "
    "شکل این منحنی، که برای ناوگان سبک آمریکا برازش شده، برای ناوگان بنزینی و گازسوز تهران نیز برقرار است؛ چون "
    "مقدار کل انتشار از فروش سوخت می‌آید، این ضریب تنها انتشار جاده‌ای را در فضا جابه‌جا می‌کند.")

DATA_NOTE = ("آمار انرژی و حمل‌ونقل این جدول از درگاه‌های دادۀ عمومی شهرداری تهران دریافت شد؛ ستون منبع، نام هر "
             "مجموعۀ آماری را نشان می‌دهد.")

BIAS_VALUE = "برابر ۳٫۴۹ درجۀ سلسیوس که در مرحلۀ نخست پژوهش تعیین شد"
BIAS_EFFECT = (" این تصحیح میانگین سالانۀ دمای ارا۵–لند را در ۱۴۰۲ از ۱۴٫۴ به ۱۷٫۸ درجه می‌رساند. چون همۀ ویژگی‌ها پیش "
               "از آموزش استاندارد می‌شوند، تصحیح ثابت بر ویژگی دما اثری ندارد و تنها درجه–روز گرمایش را تغییر می‌دهد "
               "(در ۱۴۰۲ از ۲۳۳۵ به ۱۶۳۱ درجه–روز).")

ANSWERS_INTRO = "پاسخ کوتاه هر پرسش:"
ANSWERS = [
    ("پرسش اول:", " همجوشی دروازه‌ای بهترین شیوۀ همجوشی بود، ولی همجوشی سه حوزه در هیچ آزمونی به‌طور قطعی از بهترین "
                  "حوزۀ تنها بهتر نبود؛ مزیت آن پایداری است، نه دقت بیشتر."),
    ("پرسش دوم:", " شبکۀ گراف از مدل‌های سنتی طرح اصلی بهتر بود، ولی این برتری از شعاع دید بزرگ‌تر آن آمد؛ مدل سنتی "
                  "با همان شعاع دید هم‌سطح آن است."),
    ("پرسش سوم:", " عامل یادگیری تقویتی در طرح ماهانه به حدود ۹۹ درصد بهترین سیاست ایستا رسید و در طرح روزانه از "
                  "سیاست‌های ایستای از پیش تعیین‌شده بهتر بود، ولی یک قاعدۀ ساده که پس از نتایج افزوده شد، از همۀ "
                  "عامل‌ها بهتر بود."),
    ("پرسش چهارم:", " انتخاب سیاست با شبیه‌سازی، ده درصد بدترین پیامدها را در هر دو انتقال با بازه‌ای بالای صفر "
                    "بهتر از انتخاب بدون شبیه‌سازی کرد."),
]


def replace_text(seg, old, new):
    """replace the one occurrence of old in the visible text of seg, also across runs (the first run keeps the text)"""
    nodes = list(re.finditer(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)", seg))
    full = "".join(n.group(2) for n in nodes)
    i = full.find(old)
    assert i >= 0 and full.find(old, i + 1) < 0, ("not found exactly once", old)
    j, acc, out = i + len(old), 0, []
    for n in nodes:
        a, b = acc, acc + len(n.group(2))
        acc = b
        if b <= i or a >= j:
            continue
        lo, hi = max(i, a) - a, min(j, b) - a
        out.append((n.start(1), n.end(3), n.group(2)[:lo] + (esc(new) if a <= i < b else "") + n.group(2)[hi:]))
    for s0, e0, t in reversed(out):
        seg = seg[:s0] + f'<w:t xml:space="preserve">{t}</w:t>' + seg[e0:]
    return seg


ALL = ("A2", "A3", "A4", "B1", "B2", "B3", "B4", "B5", "B6", "C2", "C3")


def main(D, want):
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    E = body_elems(x)
    P = [x[s:e] for s, e, t in E]
    new, before = {}, {}

    def one(pred, what):
        hits = [i for i, p in enumerate(P) if pred(p)]
        assert len(hits) == 1, (what, len(hits))
        return hits[0]

    def edit(text_in, old, newtext):
        i = one(lambda p: text_in in ptext(p), text_in)
        new[i] = replace_text(new.get(i, P[i]), old, newtext)
        return i

    # ---- A4: speed -> fuel factor
    if "A4" in want:
        i_sf = one(lambda p: "speed_fuel.py" in ptext(p), "speed_fuel note")
        run = re.search(r'<w:r>(?:(?!</w:r>).)*?speed_fuel\.py(?:(?!</w:r>).)*?</w:r>', P[i_sf], flags=re.S).group(0)
        assert 'w:highlight w:val="yellow"' in run and ptext(run).endswith("را ذکر کنید.")
        plain = run.replace('<w:highlight w:val="yellow"/>', "")
        plain = re.sub(r"<w:t(?: [^>]*)?>[^<]*</w:t>", lambda m: f'<w:t xml:space="preserve">{esc(SPEED_FUEL)}</w:t>', plain)
        new[i_sf] = P[i_sf].replace(run, plain)

    # ---- B1
    if "B1" in want:
        edit("گزینۀ مقایسه، بهترین تک‌حوزه یعنی همجوشی دروازه‌ای با حوزۀ انرژی است.",
             "گزینۀ مقایسه، بهترین تک‌حوزه یعنی همجوشی دروازه‌ای با حوزۀ انرژی است.",
             "گزینۀ مقایسه، تک‌حوزه‌ای است که میانگین امتیازش در دو سال بیشترین است، یعنی همجوشی دروازه‌ای با حوزۀ "
             "انرژی (۰٫۷۶۶ و ۰٫۶۸۶). در ۱۴۰۳ حوزۀ آلودگی به‌تنهایی اندکی بهتر از انرژی بود (۰٫۶۹۱)؛ اختلاف همجوشی سه حوزه "
             f"با آن {LRM}+۰٫۰۹۶ است که به اختلاف {LRM}+۰٫۱۰۱ با انرژی نزدیک است.")
        edit("بهترین تک‌حوزه (هر شیوۀ همجوشی)", "بهترین تک‌حوزه (هر شیوۀ همجوشی)",
             "بهترین تک‌حوزه به‌طور میانگین در دو سال (انرژی، همجوشی دروازه‌ای)")
        edit("دلیل سوم، ناپایداری بهترین تک‌حوزه است.", "امتیاز ۰٫۶۹ گرفت، و در ۱۴۰۴",
             "امتیاز ۰٫۶۹ گرفت، در ۱۴۰۳ حوزۀ آلودگی به‌تنهایی اندکی از آن بهتر بود، و در ۱۴۰۴")

    # ---- B2
    if "B2" in want:
        edit("یعنی ۰٫۱ تا ۰٫۲ خوش‌بینی", "یعنی ۰٫۱ تا ۰٫۲ خوش‌بینی",
             "یعنی حدود ۰٫۰۸ تا ۰٫۱۴ خوش‌بینی (برای پرسپترون چندلایه ۰٫۱۴ تا ۰٫۱۸)")

    # ---- B3
    if "B3" in want:
        edit("شبکۀ گراف به‌روشنی بهتر است:", "شبکۀ گراف به‌روشنی بهتر است:",
             f"شبکۀ گراف جلوتر است: در امتیاز کانون {LRM}+۰٫۰۳۷ و {LRM}+۰٫۰۵۱ با بازه‌ای کاملاً بالای صفر، و")
        edit("با احتمال تعدیل‌شدۀ هولم ۰٫۰۲۱ و ۰٫۰۱۶.", "در همبستگی رتبه‌ای، با احتمال تعدیل‌شدۀ هولم ۰٫۰۲۱ و ۰٫۰۱۶.",
             "در همبستگی رتبه‌ای با احتمال تعدیل‌شدۀ هولم ۰٫۰۲۱ و ۰٫۰۱۶، هرچند بازۀ جک‌نایف همبستگی صفر را در بر دارد.")
        k = one(lambda p: 'w:pStyle w:val="CaptionforTables"' in p and ptext(p).startswith("جدول 21-"), "caption of Table 21")
        new[k] = replace_text(P[k], "(یک‌طرفه)", "(یک‌طرفه، پیش از تعدیل هولم)")

    # ---- B4
    if "B4" in want:
        edit("که ۱۲ بلوک دارای سلول ساخت.", "تقسیم شد که ۱۲ بلوک دارای سلول ساخت.",
             "تقسیم شد؛ ۱۲ بلوک از این بلوک‌ها سلولی از دامنۀ برچسب دارند.")

    # ---- B5
    if "B5" in want:
        k = one(lambda p: p.startswith("<w:tbl") and f"{LRM}-۰٫۰۰۰ تا" in ptext(p), "Table 15")
        new[k] = replace_text(P[k], f"{LRM}-۰٫۰۰۰ تا", f"{LRM}-۰٫۰۰۰۳ تا")

    # ---- B6
    if "B6" in want:
        edit("اما همجوشی سه حوزه با حوزۀ انرژی تنها هم‌سطح بود.", "اما همجوشی سه حوزه با حوزۀ انرژی تنها هم‌سطح بود.",
             "اما همجوشی سه حوزه با حوزۀ انرژی تنها هم‌سطح بود. بخش ۴-۲-۹ نشان می‌دهد که این برتری از شعاع دید بزرگ‌تر "
             "شبکۀ گراف می‌آید و در برابر مدل سنتی هم‌شعاع از میان می‌رود.")
        i_disc = one(lambda p: 'w:val="Heading2"' in p and ptext(p).strip() == "بحث و تفسیر", "heading 4-3")
        k_sum = one(lambda p: 'w:val="CaptionforTables"' in p and ptext(p).startswith("جدول 27-"), "caption of Table 27")
        assert E[k_sum + 1][2] == "tbl" and k_sum + 1 < i_disc
        k_body = one(lambda p: ptext(p).startswith("اختلاف در سه آزمون از چهار آزمون مثبت است"), "body paragraph")
        ppr_body = re.search(r"<w:pPr>.*?</w:pPr>", P[k_body], flags=re.S).group(0)
        rpr = '<w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
        rpr_b = '<w:rPr><w:rFonts w:hint="cs"/><w:b/><w:bCs/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
        item = [i for i, p in enumerate(P) if ptext(p).startswith("پرسش اول: بهترین معماری همجوشی") and "ListParagraph" in p
                and '<w:numId w:val="23"/>' in p][-1]                  # the list of questions in 3-1 (bullets)
        ppr_item = re.search(r"<w:pPr>.*?</w:pPr>", P[item], flags=re.S).group(0)
        block = f'<w:p>{ppr_body}<w:r>{rpr}<w:t xml:space="preserve">{esc(ANSWERS_INTRO)}</w:t></w:r></w:p>'
        block += "".join(f'<w:p>{ppr_item}<w:r>{rpr_b}<w:t>{esc(a)}</w:t></w:r>'
                         f'<w:r>{rpr}<w:t xml:space="preserve">{esc(b)}</w:t></w:r></w:p>' for a, b in ANSWERS)
        before[i_disc] = block

    # ---- C2, C3
    if "C2" in want:
        edit("پنجره‌هایی تا ۱۵ سلول (۱۲٫۶ کیلومتر) داشتند", "پنجره‌هایی تا ۱۵ سلول", "پنجره‌هایی به نیم‌پهنای حداکثر ۱۵ سلول")
        edit("پنجره‌های ۲۷، ۳۶ و ۴۵ سلولی", "پنجره‌های ۲۷، ۳۶ و ۴۵ سلولی", "پنجره‌هایی به نیم‌پهنای ۲۷، ۳۶ و ۴۵ سلول")
        edit("با پنجره‌هایی تا ۲۷ سلول (۲۲٫۷ کیلومتر)", "با پنجره‌هایی تا ۲۷ سلول", "با پنجره‌هایی به نیم‌پهنای حداکثر ۲۷ سلول")
    if "C3" in want:
        edit("تنها ۰٫۰۰۶ (۱۴۰۲)", "تنها ۰٫۰۰۶ (۱۴۰۲)", "تنها ۰٫۰۰۷ (۱۴۰۲)")

    # ---- A2: source of the energy and transport statistics
    if "A2" in want:
        i = one(lambda p: ptext(p).startswith("یادداشت برای نگارنده: نام دقیق ناشر"), "note under Table 3")
        assert P[i].count('<w:highlight w:val="yellow"/>') == 1 and P[i].count("<w:t>") == 1
        new[i] = re.sub(r"<w:t>[^<]*</w:t>", lambda m: f"<w:t>{esc(DATA_NOTE)}</w:t>",
                        P[i].replace('<w:highlight w:val="yellow"/>', ""))

    # ---- A3: temperature bias correction
    if "A3" in want:
        i = one(lambda p: "(مقدار و مبنای این تصحیح را ذکر کنید)" in ptext(p), "temperature note")
        run = re.search(r'<w:r>(?:(?!</w:r>).)*?\(مقدار و مبنای این تصحیح را ذکر کنید\)(?:(?!</w:r>).)*?</w:r>', P[i], flags=re.S).group(0)
        assert 'w:highlight w:val="yellow"' in run and ptext(run) == "(مقدار و مبنای این تصحیح را ذکر کنید)"
        plain = re.sub(r"<w:t(?: [^>]*)?>[^<]*</w:t>", lambda m: f"<w:t>{esc(BIAS_VALUE)}</w:t>",
                       run.replace('<w:highlight w:val="yellow"/>', ""))
        new[i] = P[i].replace(run, plain)
        new[i] = replace_text(new[i], "از دمای روزانه محاسبه شد.", "از دمای روزانه محاسبه شد." + BIAS_EFFECT)

    # ---- assemble
    parts, pos = [], 0
    for k, (s, e, t) in enumerate(E):
        parts += [x[pos:s], before.get(k, ""), new.get(k, P[k])]
        pos = e
    x = "".join(parts) + x[pos:]

    # ---- citations: the new reference becomes [157] (its first citation follows the last citation of [156])
    if "A4" not in want:
        DOC.write_text(x, encoding="utf-8")
        print("edited paragraphs:", len(new), "inserted blocks:", len(before))
        return
    first_b = x.index("⟦B⟧")
    seen = [int(c.translate(EN)) for c in re.findall(r"\[([۰-۹]+)\]", x[:first_b])]
    assert max(seen) == NEW_REF_AT - 1, max(seen)

    def shift_fa(m):
        n = int(m.group(1).translate(EN))
        return f"[{fa(n + 1)}]" if n >= NEW_REF_AT else m.group(0)
    x = re.sub(r"\[([۰-۹]+)\]", shift_fa, x)
    x = x.replace("⟦B⟧", f"[{fa(NEW_REF_AT)}]")
    refs = list(re.finditer(r'<w:p><w:pPr><w:tabs><w:tab w:val="left" w:pos="680"/></w:tabs>.*?</w:p>', x, flags=re.S))
    nums = [int(re.search(r"<w:t>\[(\d+)\]</w:t>", r.group(0)).group(1)) for r in refs]
    assert nums == list(range(1, len(nums) + 1)), "reference list"
    out, pos = [], 0
    for r, n in zip(refs, nums):
        p = r.group(0)
        if n >= NEW_REF_AT:
            p = p.replace(f"<w:t>[{n}]</w:t>", f"<w:t>[{n + 1}]</w:t>", 1)
        out += [x[pos:r.start()], p]
        if n == NEW_REF_AT - 1:
            t = re.sub(r'(<w:t xml:space="preserve">)[^<]*(</w:t></w:r></w:p>)$', lambda m: m.group(1) + esc(NEW_REF) + m.group(2), r.group(0))
            out.append(t.replace(f"<w:t>[{n}]</w:t>", f"<w:t>[{NEW_REF_AT}]</w:t>", 1))
        pos = r.end()
    x = "".join(out) + x[pos:]
    DOC.write_text(x, encoding="utf-8")
    print("references:", len(nums) + 1, "edited paragraphs:", len(new), "inserted blocks:", len(before))


if __name__ == "__main__":
    items = set(sys.argv[2:]) or set(ALL)
    assert items <= set(ALL), items - set(ALL)
    main(Path(sys.argv[1]), items)
