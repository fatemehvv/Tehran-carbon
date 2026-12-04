# -*- coding: utf-8 -*-
"""Requests د۲۱ to د۲۴ of the review (docs/thesis/review/requests.md), on the main thesis and on the review copy:

    python apply_requests_d21_d24.py <unpacked dir> main|review <new fa_framework.png>

Run once on a file with د۱۹ and د۲۰ and without these four (it stops with an error otherwise), then tocfix_v2.py
structure and pages.
  د۲۱  figure 3-1 (word/media/image9.png): the second box of the prediction layer reads «برآورد سیاهه انتشار». The
       image is drawn by docs/thesis/v2_source/fa_figures.py (fig_framework, label changed there); same pixel size.
  د۲۲  3-3, first paragraph «انتخاب متغیر هدف»: what a CO2 column is, the size of a city's enhancement (about 1 ppm,
       MacDonald et al. 2023) against a background above 400 ppm, the satellites see Tehran only now and then and in
       part (REF to table 3-1), and the conclusion is the lack of data that could be the monthly target. In table 3-2
       the row of questions 1 and 2 says the same.
  د۲۳  3-3, the OCO-2/OCO-3 paragraph: what MacDonald et al. did, 13 usable overpasses over Tehran in about 25 months,
       mostly sunny summer days, and Tehran had the most after Phoenix and Cairo.
  د۲۴  3-3, the OCO-3 paragraph becomes two: the SAM maps and the eight months without data, then the visual check of
       six maps (why, what was seen, what it means). The five footnotes stay with their words; their order is unchanged.
No reference number changes (checked): MacDonald et al. is already the first reference of the review copy and is cited
in chapter 2 of the main thesis.
"""
import re
import shutil
import sys
from pathlib import Path
from xml.sax.saxutils import escape, unescape

D, which, PNG = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
assert which in ("main", "review"), which
DOC = D / "word/document.xml"
x = DOC.read_text(encoding="utf-8")
PARA = re.compile(r"<w:p\b(?:(?!<w:p\b).)*?</w:p>", re.S)
TEXT = re.compile(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)")
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
EN = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")


def ptext(p):
    return unescape("".join(m.group(2) for m in TEXT.finditer(p)))


def para_sub(p, pat, repl):
    """every match of pat in the text of paragraph p replaced (also across runs; the new text goes into the run where
    the match starts). (new paragraph, number of matches)"""
    ts = list(TEXT.finditer(p))
    texts = [unescape(m.group(2)) for m in ts]
    chars = [(ch, k) for k, t in enumerate(texts) for ch in t]
    ms = list(re.finditer(pat, "".join(texts)))
    for m in reversed(ms):
        k = chars[m.start()][1]
        chars[m.start():m.end()] = [(ch, k) for ch in repl]
    if not ms:
        return p, 0
    out = ["".join(ch for ch, j in chars if j == k) for k in range(len(texts))]
    res, last = [], 0
    for t, tm, old in zip(out, ts, texts):
        res.append(p[last:tm.start()])
        tag = tm.group(1)
        if t != old and "xml:space" not in tag:
            tag = '<w:t xml:space="preserve">'
        res.append(tag + escape(t) + tm.group(3))
        last = tm.end()
    res.append(p[last:])
    return "".join(res), len(ms)


def the_para(key):
    ms = [m for m in PARA.finditer(x) if key in ptext(m.group(0))]
    assert len(ms) == 1, (key, len(ms))
    return ms[0]


RPR = '<w:rPr><w:rFonts w:hint="cs"/>{}<w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'


def run(t, bold=False):
    return f'<w:r>{RPR.format("<w:b/><w:bCs/>" if bold else "")}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'


def para(*parts):
    return '<w:p><w:pPr><w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>' + "".join(parts) + "</w:p>"


def citations():
    order = []
    for m in PARA.finditer(x):
        for n in re.findall(r"\[([۰-۹]+)\]", ptext(m.group(0))):
            n = int(n.translate(EN))
            if n not in order:
                order.append(n)
    return order


# ---- number of MacDonald et al. 2023 in the reference list
heads = [m for m in PARA.finditer(x) if 'w:val="Heading1"' in m.group(0)[:600] and ptext(m.group(0)).strip() == "مراجع"]
assert len(heads) == 1
REFS = [m for m in PARA.finditer(x, heads[0].end()) if re.match(r"\[\d+\]", ptext(m.group(0)))]
hit = [i + 1 for i, m in enumerate(REFS) if "Estimating enhancement ratios of nitrogen dioxide" in ptext(m.group(0))]
assert len(hit) == 1
MAC = f"[{str(hit[0]).translate(FA)}]"
assert MAC == {"review": "[۱]", "main": "[۲۶]"}[which], MAC
order0 = citations()

# ---- د۲۲: first paragraph of 3-3
pa = the_para("انتخاب متغیر هدف.")
assert ptext(pa.group(0)).startswith("انتخاب متغیر هدف. هدف پرسش‌های اول و دوم") and "نوارهای باریک" in ptext(pa.group(0)), \
    "already applied?"
po = the_para("در مطالعه‌ای روی ۲۷ شهر بزرگ")
f = re.search(r'<w:r><w:rPr><w:rtl/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r>.*?'
              r'<w:fldChar w:fldCharType="end"/></w:r>', po.group(0), re.S).group(0)
assert "REF _Reft_co2opts_n" in f and ptext(f) == "۳-۱", ptext(f)
P1 = para(run("انتخاب متغیر هدف.", bold=True),
          run(" هدف پرسش‌های اول و دوم الگوی مکانی انتشار CO₂ است، ولی این الگو را نمی‌توان مستقیم اندازه گرفت. ماهواره‌ها "
              "CO₂ را به‌صورت ستونی اندازه می‌گیرند، یعنی مقدار CO₂ را در کل ستون هوای بالای هر نقطه، از سطح زمین تا "
              "بالای جو، می‌سنجند. CO₂ عمر طولانی دارد و در جو انباشته می‌شود؛ از این رو افزایشی که انتشار یک شهر در این "
              f"ستون می‌سازد، معمولاً حدود ۱ قسمت در میلیون (ppm) است {MAC}، در حالی که غلظت زمینه CO₂ بیش از ۴۰۰ ppm "
              "است؛ از این رو جدا کردن انتشار محلی از اندازه‌گیری ستونی دشوار است. ماهواره‌هایی هم که CO₂ را اندازه "
              "می‌گیرند، تهران را تنها گاه‌به‌گاه و هر بار بخشی از آن را می‌بینند (جدول "),
          f,
          run("). در نتیجه، داده اندازه‌گیری‌شده‌ای از CO₂ نیست که هر ماه سراسر تهران را بپوشاند و تفاوت بخش‌های مختلف "
              "شهر را نشان دهد؛ بدون چنین داده‌ای، الگوی مکانی CO₂ را نمی‌توان مستقیم هدف مدل قرار داد."))

# ---- د۲۳: the OCO-2/OCO-3 paragraph, after "(جدول ۳-۱)."
p, k = para_sub(po.group(0),
                re.escape(" در مطالعه‌ای روی ۲۷ شهر بزرگ، برای تهران ۱۰ گذر OCO-2 و ۳ گذر OCO-3، هم‌مکان با تروپومی، در "
                          "محاسبه نسبت‌های CO:CO₂ و NO₂:CO₂ به کار رفت. بازه کل آن مطالعه آوریل ۲۰۱۸ تا مه ۲۰۲۰ بود و به "
                          "گفته نویسندگان، گذرهای پذیرفته‌شده بیشتر به شرایط آفتابی و فصل تابستان مربوط‌اند ")
                + re.escape(MAC) + re.escape(". این مقدار برای ساختن هدف مدلی با ۲۴۳۶ سلول و ۱۲ ماه کافی نیست."),
                f" مک‌دونالد و همکاران افزایش CO₂ بالای ۲۷ شهر بزرگ را با افزایش NO₂ و CO در همان گذرها مقایسه کردند "
                f"{MAC}. در این مطالعه، از آوریل ۲۰۱۸ تا مه ۲۰۲۰ تنها ۱۳ گذر بر فراز تهران قابل استفاده بود (۱۰ گذر "
                "OCO-2 و ۳ گذر OCO-3)؛ یعنی به‌طور میانگین هر دو ماه یک گذر پذیرفته شد. گذرهای دیگر بیشتر به دلیل ابر "
                "کنار رفتند و گذرهای باقی‌مانده بیشتر در روزهای آفتابی تابستان بودند. با این حال، تهران پس از فینیکس و "
                "قاهره بیشترین گذر را در میان این شهرها داشت. پس حتی در شهری با آسمان کم‌ابر، این ماهواره‌ها ماهی یک "
                "اندازه‌گیری هم نمی‌دهند و نمی‌توان از آن‌ها نقشه ماهانه شهر ساخت.")
assert k == 1
P2 = p

# ---- د۲۴: the OCO-3 paragraph becomes two
p3 = the_para("ابزار OCO-3 روی ایستگاه فضایی بین‌المللی")
fr = re.findall(r'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/><w:rtl/></w:rPr><w:footnoteReference w:id="\d+"/></w:r>',
                p3.group(0))
assert len(fr) == 5
pieces = [ptext(s) for s in re.split(r'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/>.*?</w:r>', p3.group(0))]
assert pieces[0] == "ابزار OCO-3 روی ایستگاه فضایی بین‌المللی" and pieces[1].endswith("(SAM)") \
    and pieces[2].endswith("یکی از این اهداف است") and pieces[3].endswith("از سر گرفته شد") \
    and pieces[4].endswith("(XCO₂)") and pieces[5].endswith("هواویزها جدا نمی‌کند."), pieces
P3a = para(run("ابزار OCO-3 روی ایستگاه فضایی بین‌المللی"), fr[0],
           run(" نصب است و افزون بر گذرهای معمولی، از اهداف منتخب نقشه‌های ناحیه‌ای (SAM)"), fr[1],
           run(" حدود ۸۰ در ۸۰ کیلومتری تهیه می‌کند؛ تهران یکی از این اهداف است"), fr[2],
           run(". با این حال، هدف ماهانه مدل را از این نقشه‌ها هم نمی‌توان ساخت. زمان تهیه آن‌ها نامنظم است و ابزار حدود "
               "هشت ماه، تا ۲۶ تیر ۱۴۰۳ (۱۶ ژوئیه ۲۰۲۴)، روی ایستگاه جمع شده بود و داده‌ای ثبت نمی‌کرد"), fr[3],
           run("؛ از این رو برای زمستان ۱۴۰۲ هیچ نقشه‌ای در دست نیست."))
P3b = para(run("برای سنجیدن این‌که اثر انتشار تهران در این نقشه‌ها پیداست یا نه، شش نقشه با داده زیاد از فصل‌های مختلف "
               "به‌صورت چشمی بررسی شد. داده‌ها از نسخه تصحیح‌شده محصول مأموریت برداشته شدند و اندازه‌گیری‌های کم‌کیفیت "
               "کنار رفتند. در پنج نقشه، میانگین ستونی CO₂ (XCO₂)"), fr[4],
           run(" بر هسته شهر و پیرامون نزدیک آن بیشتر از نواحی دورتر بود؛ در نقشه ششم (۹ بهمن ۱۴۰۴) تقریباً اندازه‌گیری‌ای "
               "بر هسته شهر نمانده بود. بنابراین اثر شهر گاه در داده OCO-3 دیده می‌شود. با این همه، این نتیجه از نگاهی "
               "چشمی به شش نقشه غیرتصادفی به دست آمده و روشن نمی‌کند چه سهمی از این افزایش از انتشار شهر است و چه سهمی "
               "از خطایی است که گرد و غبار یا ناهمواری زمین در اندازه‌گیری پدید می‌آورد. از این رو، این بررسی تنها "
               "نشانه‌ای کیفی به شمار می‌رود و از آن نمی‌توان هدف مدل را ساخت."))

assert pa.end() <= po.start() and po.end() <= p3.start()
x = x[:pa.start()] + P1 + x[pa.end():po.start()] + P2 + x[po.end():p3.start()] + P3a + P3b + x[p3.end():]

# ---- د۲۲: table 3-2, row of questions 1 and 2
pt = the_para("نقشه اندازه‌گیری‌شده CO₂ با تفکیک کیلومتری برای تهران وجود ندارد (")
assert 'w:val="a1"' in pt.group(0)
q, k = para_sub(pt.group(0), re.escape("نقشه اندازه‌گیری‌شده CO₂ با تفکیک کیلومتری برای تهران وجود ندارد ("),
                "داده اندازه‌گیری‌شده CO₂ که هر ماه سراسر تهران را بپوشاند وجود ندارد (")
assert k == 1
x = x[:pt.start()] + q + x[pt.end():]

# ---- checks: reference numbers, footnote order, no other text of the old paragraphs left
assert citations() == order0, "a reference number would change"
for old in ("نوارهای باریک", "۲۴۳۶ سلول و ۱۲ ماه", "هواویزها جدا نمی‌کند", "با تفکیک کیلومتری برای تهران"):
    assert old not in "".join(ptext(m.group(0)) for m in PARA.finditer(x)), old
ids = re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x)
assert ids == sorted(ids, key=int), "footnote order changed"

# ---- د۲۱: figure 3-1
rels = (D / "word/_rels/document.xml.rels").read_text(encoding="utf-8")
allp = list(PARA.finditer(x))
img = [allp[i - 1] for i, m in enumerate(allp)
       if "چارچوب پژوهش: لایه پیش‌بینی، لایه تصمیم و پیوند آن‌ها" in ptext(m.group(0)) and "r:embed=" in allp[i - 1].group(0)]
assert len(img) == 1                                                      # the image above the caption (not the list of figures)
rid = re.search(r'r:embed="([^"]+)"', img[0].group(0)).group(1)
target = re.search(rf'Id="{rid}"[^>]*Target="([^"]+)"', rels).group(1)
assert target == "media/image9.png", target
from PIL import Image                                                     # noqa: E402
assert Image.open(PNG).size == Image.open(D / "word" / target).size
shutil.copyfile(PNG, D / "word" / target)

DOC.write_text(x, encoding="utf-8")
print(f"{which}: figure 3-1 label; 3-3 paragraphs 1, 2 and 3 (now 3 and 4) rewritten with MacDonald et al. {MAC}; "
      f"table 3-2 row; references and footnotes unchanged")
