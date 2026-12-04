# -*- coding: utf-8 -*-
"""Requests د۲۵ to د۳۱ of the review (docs/thesis/review/requests.md), on the main thesis and on the review copy:

    python apply_requests_d25_d31.py <unpacked dir> main|review

Run once on a file with د۲۱ to د۲۴ and without these (it stops with an error otherwise), then tocfix_v2.py structure
and pages.
  د۲۵  3-3, OCO-3 paragraph: «روی ایستگاه جمع شده بود» -> «از کار خارج بود»
  د۲۶  «مأموریت» -> «ماموریت» (done by د۲۷, the only place)
  د۲۷  3-3, the paragraph on the six SAM maps rewritten (why no fuller analysis)
  د۲۸  table 3-1: every verdict starts with «کنار گذاشته شد:» / «انتخاب شد:»; new OCO-2, OCO-3, ODIAC and EDGAR cells;
       no reference after ODIAC and EDGAR
  د۲۹  3-3, «برآورد سیاهه انتشار و مدل ترافیک» with why the model works on a 1 km grid
  د۳۰  3-3, «انتخاب مدل گراف»: the examples footnote becomes citations (PM2.5-GNN, AirPhyNet, HENCE);
       «انتخاب روش ارزیابی» rewritten (why 22 km blocks, Roberts et al.; ROC named, its footnote moves here from
       3-4-9); review copy only: footnote "Spatial Autocorrelation"
  د۳۱  3-3, the paragraph «تفاوت با طرح تحقیق» and table 3-2 removed (kept in docs/thesis/review/removed/); the later
       tables of chapter 3 move up by one, with their cross-references; main thesis: the sentence of chapter 1 that
       points to table 3-2 removed
References: renumbered by first citation (IEEE). Main thesis: no number changes (asserted). Review copy: three
references added (from the main thesis), ODIAC and EDGAR dropped as no longer cited (asserted). Footnote ids are
renumbered in document order and unreferenced footnotes removed (LibreOffice pairs footnotes by file order).
"""
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape, unescape

D, which = Path(sys.argv[1]), sys.argv[2]
assert which in ("main", "review"), which
DOC, FN = D / "word/document.xml", D / "word/footnotes.xml"
x = DOC.read_text(encoding="utf-8")
fn = FN.read_text(encoding="utf-8")
PARA = re.compile(r"<w:p\b(?:(?!<w:p\b).)*?</w:p>", re.S)
TEXT = re.compile(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)")
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
EN = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
FNRUN = r'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/><w:rtl/></w:rPr><w:footnoteReference w:id="{}"/></w:r>'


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
        new = repl(m) if callable(repl) else repl
        k = chars[m.start()][1]
        chars[m.start():m.end()] = [(ch, k) for ch in new]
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


def the_para(key, start=False):
    ms = [m for m in PARA.finditer(x) if (ptext(m.group(0)).startswith(key) if start else key in ptext(m.group(0)))]
    assert len(ms) == 1, (key, len(ms))
    return ms[0]


def replace_para(m, new):
    global x
    x = x[:m.start()] + new + x[m.end():]


def footnote_text(i):
    return ptext(re.search(rf'<w:footnote [^>]*w:id="{i}".*?</w:footnote>', fn, re.S).group(0)).strip()


def fn_run(p, text):
    for m in re.finditer(r'<w:footnoteReference w:id="(\d+)"/>', p):
        if footnote_text(m.group(1)) == text:
            r = FNRUN.format(m.group(1))
            assert r in p
            return r
    raise AssertionError(text)


RPR = '<w:rPr><w:rFonts w:hint="cs"/>{}<w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'


def run(t, bold=False):
    return f'<w:r>{RPR.format("<w:b/><w:bCs/>" if bold else "")}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'


def para(*parts):
    return '<w:p><w:pPr><w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>' + "".join(parts) + "</w:p>"


def citations(doc):
    order = []
    for m in PARA.finditer(doc):
        for n in re.findall(r"\[([۰-۹]+)\]", ptext(m.group(0))):
            n = int(n.translate(EN))
            if n not in order:
                order.append(n)
    return order


# ---- reference list
def ref_list(doc):
    heads = [m for m in PARA.finditer(doc) if 'w:val="Heading1"' in m.group(0)[:600] and ptext(m.group(0)).strip() == "مراجع"]
    assert len(heads) == 1
    R = [m for m in PARA.finditer(doc, heads[0].end()) if re.match(r"\[\d+\]", ptext(m.group(0)))]
    assert R and R[-1].end() - R[0].start() == sum(len(m.group(0)) for m in R)          # one block
    return R


REFS = ref_list(x)
nref = len(REFS)
NEW = {   # references of د۳۰ that the review copy lacks: text as in the main thesis
    "hence": 'Zeng et al., "HENCE: Estimating on-road transportation carbon emissions from open data of road network and '
             'origin-destination flow data," arXiv:2402.05153, 2024.',
    "pm25": 'S. Wang, Y. Li, J. Zhang, Q. Meng, L. Meng, and F. Gao, "PM2.5-GNN: A domain knowledge enhanced graph neural '
            'network for PM2.5 forecasting," in Proc. 28th Int. Conf. Advances in Geographic Information Systems '
            '(SIGSPATIAL), 2020, pp. 163–166.',
    "airphy": 'K. H. Hettige, J. Ji, S. Xiang, C. Long, G. Cong, and J. Wang, "AirPhyNet: Harnessing physics-guided neural '
              'networks for air quality prediction," in Proc. Int. Conf. Learning Representations (ICLR), 2024.',
}
KEY = {"roberts": "Cross-validation strategies for data with temporal",
       "saito": "The precision-recall plot is more informative than the ROC plot",
       "odiac": "The Open-source Data Inventory for Anthropogenic CO2",
       "edgar": "High resolution temporal profiles in the Emissions Database for Global Atmospheric Research",
       "gurney": "Comparison of global downscaled versus bottom-up fossil fuel CO2 emissions"} | \
      {k: v.split('"')[1] for k, v in NEW.items()}
num, added = {}, []
for k, piece in KEY.items():
    hit = [i + 1 for i, m in enumerate(REFS) if piece in ptext(m.group(0))]
    assert len(hit) <= 1, k
    if hit:
        num[k] = hit[0]
    else:
        assert which == "review" and k in NEW, (which, k)
        num[k] = nref + len(added) + 1
        e = re.sub(r"<w:t>\[\d+\]</w:t>", f"<w:t>[{num[k]}]</w:t>", REFS[-1].group(0), count=1)
        e = re.sub(r'(<w:tab/></w:r><w:r(?: [^>]*)?>(?:<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)?<w:t xml:space="preserve">)[^<]*(</w:t>)',
                   lambda m: m.group(1) + escape(NEW[k]) + m.group(2), e, count=1, flags=re.S)
        assert ptext(e) == f"[{num[k]}]" + NEW[k], ptext(e)[:80]
        added.append(e)
if added:
    x = x[:REFS[-1].end()] + "".join(added) + x[REFS[-1].end():]
c = {k: f"[{str(n).translate(FA)}]" for k, n in num.items()}

# ---- د۲۵ and د۲۷: the OCO-3 paragraphs
p = the_para("ابزار OCO-3 روی ایستگاه فضایی بین‌المللی", start=True)
q, k = para_sub(p.group(0), "روی ایستگاه جمع شده بود و داده‌ای ثبت نمی‌کرد", "از کار خارج بود و داده‌ای ثبت نمی‌کرد")
assert k == 1, "already applied?"
replace_para(p, q)
p = the_para("برای سنجیدن این‌که اثر انتشار تهران در این نقشه‌ها پیداست یا نه", start=True)
f_x = fn_run(p.group(0), "Column-averaged dry-air mole fraction of CO₂ (XCO₂)")
replace_para(p, para(
    run("با وجود این کمبودها، بررسی شد که آیا اثر انتشار تهران در نقشه‌های موجود دیده می‌شود. برای این کار، شش نقشه از "
        "فصل‌های مختلف که اندازه‌گیری زیادی داشتند، بدون محاسبه عددی و تنها با نگاه به نقشه‌ها بررسی شدند. داده‌ها از "
        "نسخه تصحیح‌شده محصول ماموریت برداشته شدند و اندازه‌گیری‌های کم‌کیفیت کنار رفتند. در پنج نقشه، میانگین ستونی CO₂ "
        "(XCO₂)"), f_x,
    run(" روی مرکز شهر و اطراف آن بیشتر از مناطق دورتر بود؛ یعنی اثر انتشار شهر در این نقشه‌ها دیده می‌شود. در نقشه ششم "
        "(۹ بهمن ۱۴۰۴)، پس از کنار رفتن اندازه‌گیری‌های کم‌کیفیت، تقریباً هیچ اندازه‌گیری‌ای روی مرکز شهر باقی نماند. "
        "تحلیل عددی این نقشه‌ها انجام نشد، زیرا نتیجه آن تصمیم درباره هدف مدل را عوض نمی‌کرد. مدل برای همه ماه‌های "
        "سال‌های ۱۴۰۲ تا ۱۴۰۴ هدف لازم دارد، ولی برای دست‌کم هشت ماه از ۱۴۰۲ و ۱۴۰۳، از جمله زمستان ۱۴۰۲، هیچ نقشه‌ای "
        "وجود ندارد؛ هیچ تحلیلی روی نقشه‌های موجود این کمبود را جبران نمی‌کند. افزون بر این، جدا کردن سهم انتشار شهر از "
        "خطایی که گرد و غبار یا ناهمواری زمین در هر نقشه می‌سازد، به مدل‌سازی جابه‌جایی CO₂ در جو نیاز دارد که خود "
        "پژوهشی جداگانه است. از این رو، این نقشه‌ها تنها نشان می‌دهند که اثر شهر در داده CO₂ وجود دارد.")))

# ---- د۲۸: table 3-1
caps = [m for m in PARA.finditer(x) if 'w:val="CaptionforTables"' in m.group(0) and "گزینه‌های داده برای هدف مدل" in ptext(m.group(0))]
assert len(caps) == 1
t0 = x.index("<w:tbl>", caps[0].end())
t1 = x.index("</w:tbl>", t0) + len("</w:tbl>")
tbl = x[t0:t1]
CELLS = [("چند برش در سال؛ نقشه نمی‌سازد",
          "کنار گذاشته شد: در ۲۵ ماه تنها ۱۰ گذر قابل استفاده بر فراز تهران؛ برای بیشتر ماه‌ها داده ندارد"),
         ("همان، از ایستگاه فضایی؛ نقشه ناحیه‌ای حدود ۸۰ در ۸۰ کیلومتر از اهداف منتخب",
          "همان اندازه‌گیری، از ایستگاه فضایی؛ نقشه ناحیه‌ای حدود ۸۰ در ۸۰ کیلومتر از اهداف منتخب، از جمله تهران"),
         ("گذرها و نقشه‌های پراکنده؛ توقف از آبان ۱۴۰۲ تا تیر ۱۴۰۳",
          "گذرها و نقشه‌های نامنظم؛ بدون نقشه تهران از مهر ۱۴۰۲ تا تیر ۱۴۰۳"),
         ("تهران هدف رسمی آن است، ولی نقشه ماهانه نمی‌سازد",
          "کنار گذاشته شد: نمونه‌برداری نامنظم و نزدیک به ده ماه از ۱۴۰۲ و ۱۴۰۳، از جمله زمستان ۱۴۰۲، بدون نقشه"),
         (f"ادیاک {c['odiac']}", "ادیاک"),
         ("محصول مدل‌شده: نیروگاه‌ها در محل خود و بقیه انتشار ملی پخش‌شده با روشنایی شبانه",
          "برآورد مدل‌شده: کل انتشار کشور به نسبت روشنایی شبانه میان مکان‌ها پخش شده (نیروگاه‌ها در جای خود)"),
         (f"اندازه‌گیری نیست؛ روشنایی شبانه ورودی مدل ما هم هست؛ در مقیاس زیرشهری خطای محلی دارد {c['gurney']}",
          f"کنار گذاشته شد: اندازه‌گیری نیست؛ روشنایی شبانه ورودی مدل ما هم هست؛ در مقیاس درون‌شهری خطای محلی دارد {c['gurney']}"),
         (f"ادگار {c['edgar']}", "ادگار"),
         ("محصول مدل‌شده: ریزمقیاس‌سازی انتشار ملی",
          "برآورد مدل‌شده: کل انتشار هر بخش در هر کشور با نقشه‌هایی مانند جمعیت و راه‌ها روی شبکه پخش شده"),
         ("برای شبکه یک‌کیلومتری درشت است", "کنار گذاشته شد: اندازه‌گیری نیست و برای شبکه یک‌کیلومتری درشت است"),
         ("به‌عنوان هدف، استدلال دوری است", "کنار گذاشته شد: به‌عنوان هدف، استدلال دوری است"),
         ("نشانگر جای احتراق، نه مقدار CO₂", "انتخاب شد: نشانگر جای احتراق است، نه مقدار CO₂")]
for old, new in CELLS:
    hits = [m for m in PARA.finditer(tbl) if ptext(m.group(0)) == old]
    assert len(hits) == 1, (old, len(hits))
    q, k = para_sub(hits[0].group(0), "^" + re.escape(old) + "$", new)
    assert k == 1
    tbl = tbl[:hits[0].start()] + q + tbl[hits[0].end():]
x = x[:t0] + tbl + x[t1:]

# ---- د۲۹: «برآورد سیاهه انتشار و مدل ترافیک»
p = the_para("انتخاب سیاهه انتشار و مدل ترافیک.", start=True)
f_ref = re.search(r'<w:r><w:rPr><w:rtl/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r>.*?'
                  r'<w:fldChar w:fldCharType="end"/></w:r>', p.group(0), re.S).group(0)
assert "REF _Reft_co2opts_n" in f_ref and ptext(f_ref) == "۳-۱"
f_bu = fn_run(p.group(0), "Bottom-up Inventory")
replace_para(p, para(
    run("برآورد سیاهه انتشار و مدل ترافیک.", bold=True),
    run(" برای ساخت ویژگی‌های انتشار و برای شبیه‌سازی سیاست، مقدار CO₂ هر بخش و توزیع مکانی آن لازم است. سیاست‌ها در "
        "سطح ۲۲ منطقه شهرداری سنجیده می‌شوند، ولی مدل‌ها روی شبکه‌ای حدوداً یک‌کیلومتری کار می‌کنند. ۲۲ منطقه برای آموزش "
        "و اعتبارسنجی مدل نمونه بسیار کمی است، و شبکه یک‌کیلومتری کانون‌های انتشار درون هر منطقه را هم نشان می‌دهد؛ "
        "مقدار هر منطقه نیز از جمع سلول‌های آن به دست می‌آید. محصولات جهانی انتشار یا برای این شبکه درشت‌اند یا انتشار "
        "را با داده‌هایی مانند روشنایی شبانه میان مکان‌ها پخش کرده‌اند (جدول "), f_ref,
    run(")؛ از این رو سیاهه‌ای از پایین به بالا"), f_bu,
    run(" از آمار و برآورد مصرف سوخت تهران ساخته شد. مدل ترافیک نیز لازم بود، زیرا آمار رسمی سفر تنها در سطح شهر و منطقه "
        "منتشر می‌شود، در حالی که توزیع انتشار جاده‌ای روی معابر و شبیه‌سازی محدودیت ورود به ماتریس سفر میان مناطق و حجم "
        "ترافیک معابر نیاز دارد.")))

# ---- د۳۰: «انتخاب مدل گراف»
p = the_para("انتخاب مدل گراف.", start=True)
f_ex = re.search(r'<w:footnoteReference w:id="(\d+)"/>', p.group(0)).group(1)
assert footnote_text(f_ex).startswith("برای نمونه، مدل‌های PM2.5-GNN و AirPhyNet")
q = p.group(0).replace(FNRUN.format(f_ex), "", 1)
q, k = para_sub(q, re.escape("این مدل‌ها در پیش‌بینی کیفیت هوا و برآورد انتشار حمل‌ونقل جاده‌ای نتایج خوبی داشته‌اند"),
                f"در پژوهش‌های پیشین، این مدل‌ها در پیش‌بینی کیفیت هوا {c['pm25']}، {c['airphy']} و برآورد انتشار کربن "
                f"حمل‌ونقل جاده‌ای {c['hence']} نتایج خوبی داشته‌اند")
assert k == 1
replace_para(p, q)

# ---- د۳۰: «انتخاب روش ارزیابی»; the ROC footnote moves here from «معیارها» (3-4-9)
pm = the_para("معیارها. معیار اصلی، سطح زیر منحنی دقت–بازیابی", start=True)
f_roc = fn_run(pm.group(0), "Area Under the ROC Curve (ROC-AUC)")
replace_para(pm, pm.group(0).replace(f_roc, "", 1))
p = the_para("انتخاب روش ارزیابی.", start=True)
f_blk = fn_run(p.group(0), "Spatial Block Cross-Validation")
f_pr = fn_run(p.group(0), "Area Under the Precision–Recall Curve (PR-AUC)")
f_auto = ""
if which == "review":
    ids = [int(i) for i in re.findall(r'<w:footnote w:id="(\d+)"', fn)]
    new_id = max(ids) + 1
    tmpl = re.search(r'<w:footnote w:id="(\d+)">(?:(?!</w:footnote>).)*Spatial Block Cross-Validation</w:t></w:r></w:p></w:footnote>',
                     fn, re.S).group(0)
    nf = re.sub(r'w:id="\d+"', f'w:id="{new_id}"', tmpl, count=1).replace(" Spatial Block Cross-Validation", " Spatial Autocorrelation")
    fn = fn.replace("</w:footnotes>", nf + "</w:footnotes>")
    f_auto = FNRUN.format(new_id)
else:
    assert "Spatial autocorrelation" in fn          # the main thesis has it at its first use, in chapter 2
replace_para(p, para(
    run("انتخاب روش ارزیابی.", bold=True),
    run(" الگوی NO₂ تا فاصله حدود ۲۰ کیلومتر خودهمبستگی"), f_auto,
    run(" دارد؛ یعنی سلول‌های نزدیک به هم مقدارهای نزدیک به هم دارند. در تقسیم تصادفی، سلول‌های آزمون همسایه سلول‌های "
        "آموزش‌اند و مدل تنها «همسایه را رونویسی می‌کند». بنابراین اعتبارسنجی متقابل بلوکی مکانی"), f_blk,
    run(f" به کار رفت. اندازه بلوک‌ها ۲۲ کیلومتر، یعنی کمی بیشتر از فاصله خودهمبستگی، گرفته شد، زیرا بلوک‌ها باید "
        f"دست‌کم هم‌اندازه این فاصله باشند {c['roberts']} (بخش ۳-۴-۹). کانون‌ها تنها ۱۰ درصد سلول‌ها هستند. برای چنین "
        f"داده‌های نامتوازنی، سطح زیر منحنی دقت–بازیابی"), f_pr,
    run(" از معیار رایج سطح زیر منحنی مشخصه عملکرد"), f_roc,
    run(f" گویاتر است {c['saito']}، زیرا معیار دوم به دلیل فراوانی سلول‌های غیرکانون، امتیاز را خوش‌بینانه نشان می‌دهد.")))

# ---- د۳۱: remove «تفاوت با طرح تحقیق» and table 3-2 (and the empty paragraph after it)
p = the_para("تفاوت با طرح تحقیق.", start=True)
cp = [m for m in PARA.finditer(x, p.end()) if 'w:val="CaptionforTables"' in m.group(0)][0]
assert ptext(cp.group(0)).startswith("جدول (۳-۲) تفاوت روش این پژوهش با طرح تحقیق مصوب") and \
    x[p.end():cp.start()].strip() == ""
t0 = x.index("<w:tbl>", cp.end())
assert x[cp.end():t0].strip() == ""
t1 = x.index("</w:tbl>", t0) + len("</w:tbl>")
empty = re.match(r"<w:p><w:pPr><w:rPr><w:rtl/></w:rPr></w:pPr></w:p>", x[t1:])
assert empty
x = x[:p.start()] + x[t1 + empty.end():]
if which == "main":
    p = the_para("پرسش‌ها، فرضیه‌ها و اهداف این فصل همان متن طرح تحقیق مصوب‌اند.", start=True)
    assert "REF _Reft_proposal" in p.group(0)
    replace_para(p, para(run("پرسش‌ها، فرضیه‌ها و اهداف این فصل همان متن طرح تحقیق مصوب‌اند.")))
assert "_Reft_proposal" not in x

# ---- د۳۱: tables of chapter 3 after the removed one move up by one (captions, REF results, plain text)
def dec_s(s):
    n = int(s.translate(EN))
    assert n != 2
    return "۳-" + str(n - 1 if n > 2 else n).translate(FA)


def dec(m):
    return dec_s(m.group(1))


names = {}
out, last = [], 0
for m in PARA.finditer(x):
    q = m.group(0)
    if 'w:val="CaptionforTables"' in q and ptext(q).startswith("جدول (۳-"):
        n = int(re.match(r"جدول \(۳-([۰-۹]+)\)", ptext(q)).group(1).translate(EN))
        for b in re.findall(r'w:name="(_Reft_[^"]+)"', q):
            names[b] = n
        if n > 2:
            q, k = para_sub(q, r"^جدول \(۳-([۰-۹]+)\)", lambda mm: f"جدول ({dec_s(mm.group(1))})")
            assert k == 1, ptext(q)
            out += [x[last:m.start()], q]
            last = m.end()
x = "".join(out) + x[last:]
# REF fields: begin .. separate (instruction, maybe split over runs) .. end (result)
res, last, nref_fix = [], 0, 0
for m in re.finditer(r'<w:fldChar w:fldCharType="begin"/>', x):
    if m.start() < last:
        continue
    sep = x.index('<w:fldChar w:fldCharType="separate"/>', m.end())
    end = x.index('<w:fldChar w:fldCharType="end"/>', sep)
    instr = "".join(re.findall(r"<w:instrText[^>]*>([^<]*)</w:instrText>", x[m.end():sep]))
    r = re.match(r"\s*REF (\S+)", instr)
    if not (r and r.group(1) in names and names[r.group(1)] > 2):
        continue
    seg = x[sep:end]
    seg2, k = re.subn(r"۳-([۰-۹]+)", dec, seg)
    assert k == 1, (r.group(1), ptext(seg))
    res += [x[last:sep], seg2]
    last = end
    nref_fix += 1
x = "".join(res) + x[last:]
if which == "main":                    # the one plain-text mention: «(جدول ۳-۹)» in 3-4
    p = the_para("ایستا تعریف شد (جدول ۳-۹)")
    q, k = para_sub(p.group(0), re.escape("ایستا تعریف شد (جدول ۳-۹)"), "ایستا تعریف شد (جدول ۳-۸)")
    assert k == 1
    replace_para(p, q)

# ---- references in order of first citation (IEEE); unreferenced ones dropped
order = citations(x)
total = nref + len(added)
assert all(1 <= o <= total for o in order)
dropped = sorted(set(range(1, total + 1)) - set(order))
assert dropped == ([] if which == "main" else sorted([num["odiac"], num["edgar"]])), dropped
cmap = {o: k + 1 for k, o in enumerate(order)}
moved = sum(1 for o, n in cmap.items() if o != n)
assert which == "review" or moved == 0, ("main thesis: reference numbers would change", moved)
if moved or dropped:
    out, last = [], 0
    for m in PARA.finditer(x):
        q, k = para_sub(m.group(0), r"\[([۰-۹]+)\]", lambda mm: f"[{str(cmap[int(mm.group(1).translate(EN))]).translate(FA)}]")
        if k:
            out += [x[last:m.start()], q]
            last = m.end()
    x = "".join(out) + x[last:]
    R = ref_list(x)
    assert len(R) == total
    keep = sorted((cmap[int(re.match(r"\[(\d+)\]", ptext(m.group(0))).group(1))], m.group(0)) for m in R
                  if int(re.match(r"\[(\d+)\]", ptext(m.group(0))).group(1)) in cmap)
    block = "".join(re.sub(r"<w:t>\[\d+\]</w:t>", f"<w:t>[{n}]</w:t>", e, count=1) for n, e in keep)
    x = x[:R[0].start()] + block + x[R[-1].end():]
    assert len(ref_list(x)) == total - len(dropped)

# ---- footnotes: unreferenced ones removed, ids in document order
order_fn = re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x)
assert len(order_fn) == len(set(order_fn))
FNB = list(re.finditer(r"<w:footnote\b([^>]*)>.*?</w:footnote>", fn, re.S))
normal = [m for m in FNB if "w:type=" not in m.group(1)]
own = {re.search(r'w:id="(\d+)"', m.group(1)).group(1): m.group(0) for m in normal}
gone = set(own) - set(order_fn)
assert set(order_fn) <= set(own)
assert len(gone) == 1 and footnote_text(next(iter(gone))).startswith("برای نمونه، مدل‌های PM2.5-GNN"), [footnote_text(i) for i in gone]
assert FNB[-1].end() == normal[-1].end() and all("w:type=" in m.group(1) for m in FNB if m.end() <= normal[0].start())
base = min(int(i) for i in own)
newid = {o: str(base + k) for k, o in enumerate(order_fn)}
x = re.sub(r'<w:footnoteReference w:id="(\d+)"/>', lambda m: f'<w:footnoteReference w:id="{newid[m.group(1)]}"/>', x)
fn = (fn[:normal[0].start()] + "".join(re.sub(r'w:id="\d+"', f'w:id="{newid[o]}"', own[o], count=1) for o in order_fn)
      + fn[normal[-1].end():])

DOC.write_text(x, encoding="utf-8")
FN.write_text(fn, encoding="utf-8")
print(f"{which}: requests د۲۵-د۳۱; references {nref} -> {total - len(dropped)} ({len(added)} added, {len(dropped)} dropped, "
      f"{moved} renumbered); footnotes {len(order_fn)} ({len(gone)} removed); table REFs renumbered: {nref_fix}")
