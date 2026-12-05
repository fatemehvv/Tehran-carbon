# -*- coding: utf-8 -*-
"""Requests د۴۵ to د۵۰ of the review (docs/thesis/review/requests.md), on the main thesis and on the review copy:

    python apply_requests_d45_d50.py <unpacked dir> main|review

Run once on a file with د۳۹ to د۴۴ and without these (it stops with an error otherwise), then tocfix_v2.py structure
and pages. Texts are the same in both files except the citations, which each file keeps (read from the paragraph):
IPCC Vol. 2 [۱۷]/[۱۶۱], Shahbazi 2022 [۱۸]/[۳۷], GPC [۱۹]/[۱۶۲], IPCC Vol. 1 Ch. 3 [۲۰]/[۱۶۳] (review/main).
  د۴۵  3-4-3, the two paragraphs around equation (3-1) (footnotes Tier 1, IPCC and NCV kept; the REF field to table 3-3 kept)
  د۴۶  table 3-3: nine source cells and the name of the gasoline row
  د۴۷  3-4-3, the five items of «خطوط سیاهه» (CNG footnote kept; the «METRO Ring» footnote goes with «حلقه پیرامونی»)
  د۴۸  3-4-3, the two «دامنه دو» paragraphs around equation (3-2) (footnotes Scope 2 and Scope 1 kept)
  د۴۹  3-4-3, paragraph «عدم قطعیت» (footnotes Monte Carlo and Random Seed kept; the REF field to table 3-3 used twice)
  د۵۰  chapter 3 up to «عدم قطعیت»: thirteen examples taken out
Bold lead-in runs are kept (merged into one run when Word had split them); the rest becomes plain runs.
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
RUN = re.compile(r"<w:r\b[^>]*>(?:(?!</w:r>).)*?</w:r>", re.S)
RPR = '<w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
CITE = {"review": dict(ipcc2="[۱۷]", shb="[۱۸]", gpc="[۱۹]", ipcc1="[۲۰]"),
        "main": dict(ipcc2="[۱۶۱]", shb="[۳۷]", gpc="[۱۶۲]", ipcc1="[۱۶۳]")}[which]
assert "سیاهه نیروگاه‌ها به گاز محدود ماند" not in x, "د۴۷ is already applied"


def ptext(p):
    return unescape("".join(m.group(2) for m in TEXT.finditer(p)))


def para_sub(p, pat, repl):
    """every match of pat in the text of paragraph p replaced (also across runs). (new paragraph, matches)"""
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


def sub_unique(old, new):
    m = the_para(old)
    p, k = para_sub(m.group(0), re.escape(old), new)
    assert k == 1, (old, k)
    replace_para(m, p)


def run(t):
    return f'<w:r>{RPR}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'


def rewrite(key, old_end, body, lead=None, n_fn=0, drop_fn=0, n_ref=0):
    """paragraph starting with key: paragraph properties (and the bold lead-in, if lead) kept, the rest replaced by
    body, with «{fn}» where its footnote runs go (in order) and «{ref}» where its REF field goes (reused if needed).
    drop_fn: the last drop_fn footnotes are removed with their notes."""
    global fn
    m = the_para(key, start=True)
    p = m.group(0)
    assert ptext(p).endswith(old_end), ptext(p)[-80:]
    fns = [r for r in RUN.findall(p) if "<w:footnoteReference" in r]
    assert len(fns) == n_fn, (key, len(fns))
    refs = re.findall(r'<w:r\b[^>]*>(?:(?!</w:r>).)*?w:fldCharType="begin".*?w:fldCharType="end"/></w:r>', p, re.S)
    assert len(refs) == n_ref and all("REF _Reft_factors" in r for r in refs), (key, len(refs))
    for r in fns[len(fns) - drop_fn:]:
        nid = re.search(r'<w:footnoteReference w:id="(\d+)"/>', r).group(1)
        fn, k = re.subn(rf'<w:footnote w:id="{nid}"[^>]*>.*?</w:footnote>', "", fn, flags=re.S)
        assert k == 1, nid
    keep = fns[:len(fns) - drop_fn]
    head = re.match(r"<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?", p, re.S).group(0)
    lead_xml = ""
    if lead:
        rest, got, first = p[len(head):], "", None
        while got != lead:
            r = re.match(r"(?:<w:bookmark(?:Start|End)[^>]*/>)*(<w:r\b[^>]*>(?:(?!</w:r>).)*?</w:r>)", rest, re.S)
            assert r and "<w:b/>" in r.group(1), (key, got)
            first = first or r.group(1)
            got += ptext(r.group(1))
            rest = rest[r.end():]
            assert len(got) <= len(lead), (key, got)
        assert len(TEXT.findall(first)) == 1, key
        lead_xml = TEXT.sub(lambda t: t.group(1) + escape(lead) + t.group(3), first).replace("<w:lastRenderedPageBreak/>", "")
    out, fi = [], iter(keep)
    for piece in re.split(r"(\{fn\}|\{ref\})", body):
        if piece == "{fn}":
            out.append(next(fi))
        elif piece == "{ref}":
            out.append(refs[0])
        elif piece:
            out.append(run(piece))
    assert next(fi, None) is None, key
    replace_para(m, head + lead_xml + "".join(out) + "</w:p>")
    return (lead or "") + body.replace("{fn}", "").replace("{ref}", "جدول (۳-۳)")


def check_cites(key, expected):
    got = re.findall(r"\[[۰-۹]+\]", ptext(the_para(key, start=True).group(0)))
    assert got == expected, (key, got)


done = {}

# ---- د۴۵: around equation (3-1)
check_cites("سطح اول، انتشار سالانه CO₂ هر بخش", [CITE["ipcc2"]])
done["د۴۵a"] = rewrite(
    "سطح اول، انتشار سالانه CO₂ هر بخش", "چگالی و ضریب انتشار سوخت است:",
    "سطح اول، انتشار سالانه CO₂ ناشی از احتراق سوخت را در هر بخش با رویکرد بخشی سطح یک{fn} راهنمای هیئت بین‌دولتی "
    f"تغییر اقلیم{{fn}} برآورد می‌کند {CITE['ipcc2']}. برای هر سوخت، CO₂ از ضرب مقدار مصرف در ارزش حرارتی، چگالی و "
    "ضریب انتشار به دست می‌آید و انتشار هر بخش، جمع CO₂ سوخت‌های آن است:", n_fn=2)
done["د۴۵b"] = rewrite(
    "در این رابطه A مقدار سوخت مصرفی f", "آمده است.",
    "در این رابطه A مقدار سوخت مصرفی f (لیتر برای سوخت‌های مایع و مترمکعب برای گاز طبیعی)، NCV ارزش حرارتی خالص{fn}، "
    "ρ چگالی بر حسب کیلوگرم بر لیتر و EF ضریب انتشار CO₂ بر حسب کیلوگرم بر گیگاژول است. ارزش حرارتی سوخت‌های مایع بر "
    "حسب مگاژول بر کیلوگرم و گاز طبیعی بر حسب مگاژول بر مترمکعب است؛ برای همین ρ در رابطه گاز نمی‌آید. حاصل ضرب، پس از "
    "تقسیم بر ۱۰۰۰ برای تبدیل مگاژول به گیگاژول، کیلوگرم CO₂ را می‌دهد. مقادیر پارامترها در {ref} آمده است.",
    n_fn=1, n_ref=1)

# ---- د۴۶: table 3-3
cap = [m for m in PARA.finditer(x) if 'w:val="CaptionforTables"' in m.group(0)
       and "پارامترهای سطح اول سیاهه (توزیع مثلثی" in ptext(m.group(0))]
assert len(cap) == 1, len(cap)
t0 = x.index("<w:tbl>", cap[0].end())
t1 = x.index("</w:tbl>", t0) + len("</w:tbl>")
tbl = x[t0:t1]
G = "ارزش حرارتی و ضریب انتشار: راهنمای ۲۰۰۶؛ چگالی: مقدار رایج (فرض پژوهش)"
CELLS = [  # (first cell starts with, column, old cell text, new cell text)
    ("گاز طبیعی: ارزش حرارتی", 2, "فرض پژوهش برای گاز شبکه ایران",
     "فرض پژوهش برای گاز شبکه ایران؛ با انرژی سوخت نیروگاه‌های کشور در آمار صنعت برق کنترل شد"),
    ("بنزین: ارزش حرارتی", 0, "بنزین: ارزش حرارتی (مگاژول بر کیلوگرم)؛ چگالی (کیلوگرم بر لیتر)؛ ضریب انتشار",
     "بنزین: ارزش حرارتی (مگاژول بر کیلوگرم)؛ چگالی (کیلوگرم بر لیتر)؛ ضریب انتشار (کیلوگرم بر گیگاژول)"),
    ("بنزین: ارزش حرارتی", 2, "راهنمای ۲۰۰۶", G),
    ("گازوئیل: همان سه پارامتر", 2, "راهنمای ۲۰۰۶", G),
    ("نفت کوره: همان سه پارامتر", 2, "راهنمای ۲۰۰۶", G),
    ("نفت سفید؛ گاز مایع", 2, "راهنمای ۲۰۰۶", "راهنمای ۲۰۰۶؛ چگالی نفت سفید ۰٫۸۰ کیلوگرم بر لیتر فرض شد"),
    ("فروش روزانه بنزین استان", 2,
     "اعلام شرکت ملی پخش (۲۰ تا ۲۲ میلیون لیتر)؛ کنترل: مصرف کشوری ۱۲۴ میلیون لیتر ضرب در سهم ۱۶٫۷ تا ۱۸٫۰ درصدی استان؛ "
     "۱۴۰۲ با نسبت مصرف کشوری دو سال",
     "اعلام شرکت ملی پخش (۲۰ تا ۲۲ میلیون لیتر)؛ کنترل: مصرف کشوری ۱۲۴ میلیون لیتر ضرب در سهم ۱۶٫۷ تا ۱۸٫۰ درصدی استان؛ "
     "۱۴۰۲: فروش ۱۴۰۳ ضرب در نسبت مصرف کشوری دو سال (۱۱۵٫۴ به ۱۲۴)، و کران بالا با رقم کشوری ۱۱۹"),
    ("سهم محدوده مرکزی از بنزین استان", 2,
     "سهم پنج ناحیه شهری شرکت ملی پخش و شهر ری از فروش استان: ۰٫۷۷۰ در ۱۳۹۲ و ۰٫۷۴۴ در ۱۳۹۸، با کاهش حدود ۰٫۴ واحد درصد "
     "در سال",
     "سهم پنج ناحیه شهری شرکت ملی پخش و شهر ری از فروش استان: ۰٫۷۷۰ در ۱۳۹۲ و ۰٫۷۴۴ در ۱۳۹۸، با کاهش حدود ۰٫۴ واحد درصد "
     "در سال؛ مقدار مرکزی با گرد کردن به سمت بالا انتخاب شد و بازه، ادامه خط روند را هم در بر می‌گیرد"),
    ("سهم لیترهای ناوگان اتوبوس", 2, "۳۸۴۰ دستگاه از ۵۳۸۷ اتوبوس دیزلی‌اند",
     "مصرف اتوبوس‌های گازسوز به مترمکعب ثبت می‌شود، پس لیترهای گزارش‌شده گازوئیل در نظر گرفته شدند (۳۸۴۰ دستگاه از "
     "۵۳۸۷ اتوبوس دیزلی‌اند)"),
    ("گازوئیل وسایل سنگین دیگر", 2,
     f"کامیون ۴۵۷، اتوبوس خصوصی ۱۶۴ و مینی‌بوس ۲۴۹ هزار تن در ۱۳۹۶ {CITE['shb']} منهای سهم مینی‌بوس‌های شهرداری؛ ثابت در "
     "سطح ۱۳۹۶ با ۴۰± درصد",
     f"جمع کامیون ۴۵۷، اتوبوس خصوصی ۱۶۴ و مینی‌بوس ۲۴۹ هزار تن در ۱۳۹۶ {CITE['shb']} برابر ۸۷۰ است؛ ۷۹۰ با کسر تقریبی "
     "سهم ناوگان شهرداری به دست آمد و ثابت در سطح ۱۳۹۶ ماند؛ بازه ۴۰± درصد این عدم قطعیت را هم در بر می‌گیرد"),
    ("سهم تلفات شبکه برق", 2, "آمار صنعت برق؛ تنها برای ضریب برق تحویلی",
     "آمار صنعت برق؛ بازه ۰٫۰۱± فرض پژوهش است؛ برای محاسبه ضریب برق تحویلی به کار رفت"),
]
for first, col, old, new in CELLS:
    rows = [r for r in re.finditer(r"<w:tr\b.*?</w:tr>", tbl, re.S)
            if ptext(re.findall(r"<w:tc>.*?</w:tc>", r.group(0), re.S)[0]).startswith(first)]
    assert len(rows) == 1, (first, len(rows))
    row = rows[0].group(0)
    cells = list(re.finditer(r"<w:tc>.*?</w:tc>", row, re.S))
    c = cells[col].group(0)
    assert ptext(c) == old and len(PARA.findall(c)) == 1, (first, ptext(c))
    c2, k = para_sub(c, re.escape(old), new)
    assert k == 1 and ptext(c2) == new
    row = row[:cells[col].start()] + c2 + row[cells[col].end():]
    tbl = tbl[:rows[0].start()] + row + tbl[rows[0].end():]
x = x[:t0] + tbl + x[t1:]
done["table cells"] = len(CELLS)

# ---- د۴۷: the five items of «خطوط سیاهه»
done["د۴۷"] = [
    rewrite("ساختمان‌ها: مصرف گاز طبیعی خانگی", "سه شهرستان محدوده مرکزی.",
            " مصرف گاز خانگی و تجاری–عمومی سه شهرستان محدوده مرکزی (تهران، ری و شمیرانات) حساب شد.", lead="ساختمان‌ها:"),
    rewrite("صنعت: مصرف گاز صنعتی همین شهرستان‌ها", "در این سیاهه نیست.",
            " مصرف گاز صنعتی همین سه شهرستان، همراه با گاز سوخت پالایشگاه تهران در ری، شمرده شد. CO₂ که از خود فرایند "
            "تولید آزاد می‌شود و از سوختن نمی‌آید، در این سیاهه نیست.", lead="صنعت:"),
    rewrite("حمل‌ونقل جاده‌ای: (۱) بنزین", f"از برآورد پیشین {CITE['shb']}.",
            " چهار جزء دارد. (۱) بنزین: برای شهر رقم رسمی منتشر نمی‌شود، پس فروش روزانه استان در سهم محدوده مرکزی و تعداد "
            "روزهای سال ضرب شد. (۲) گاز طبیعی فشرده{fn}: مصرف ثبت‌شده همین سه شهرستان آمد. (۳) گازوئیل اتوبوس و مینی‌بوس "
            "شهرداری: لیترهای گزارش‌شده ناوگان به کار رفت. (۴) گازوئیل کامیون، اتوبوس خصوصی و مینی‌بوس‌های دیگر: داده تازه "
            f"ندارند و از سیاهه پیشین تهران برای ۱۳۹۶ {CITE['shb']} برداشته شدند.", lead="حمل‌ونقل جاده‌ای:", n_fn=1),
    rewrite("نیروگاه‌ها: مصرف گاز نیروگاهی", "و تنها گاز آن‌ها شمرده شد.",
            " گاز نیروگاهی شهرستان‌های تهران (بعثت و طرشت) و ری در جمع محدوده مرکزی آمد. گاز نیروگاهی پاکدشت (چرخه ترکیبی "
            "دماوند، ۲۸۰۰ مگاوات) و رباط‌کریم (ناحیه رودشور) بیرون از این محدوده است و جدا گزارش شد. مصرف سوخت مایع هیچ "
            "نیروگاهی در دسترس نبود و سیاهه نیروگاه‌ها به گاز محدود ماند.", lead="نیروگاه‌ها:", n_fn=1, drop_fn=1),
    rewrite("سوخت‌های مایع دیگر: گازوئیل غیرجاده‌ای", "بیرون از جمع اصلی گزارش می‌شوند.",
            " برای گازوئیل، نفت کوره و نفت سفید، میانگین فروش ۱۳۹۵ تا ۱۳۹۸ نواحی توزیع محدوده مرکزی مبنا قرار گرفت. گازوئیل "
            "با نسبت فروش کشوری ۱۴۰۰ به سال‌های ۱۳۹۶ تا ۱۳۹۸ بزرگ شد و سهم جاده‌ای آن که پیش‌تر شمرده شده بود، کم شد. "
            "باقی‌مانده، فروش عمده‌ای را هم دارد که جای مصرفش معلوم نیست. گاز مایع از فروش استان در ۱۳۹۶، ضرب در همان سهم "
            "۰٫۷۳ و روند کشوری تا ۱۴۰۰، به دست آمد. این سوخت‌ها آمار تازه ندارند، برای همین جدا و بیرون از جمع اصلی گزارش "
            "شدند.", lead="سوخت‌های مایع دیگر:"),
]

# ---- د۴۸: scope 2
check_cites("دامنه دو. انتشار ناشی از برق مصرفی", [CITE["gpc"]])
done["د۴۸a"] = rewrite(
    "دامنه دو. انتشار ناشی از برق مصرفی", "و تولید خالص آن‌ها بازسازی شد:",
    " انتشار ناشی از برق مصرفی (دامنه دو{fn}) جداگانه گزارش شد و به جمع دامنه یک{fn} اضافه نشد. CO₂ نیروگاه‌های درون "
    f"محدوده در دامنه یک آمده است و با این کار دو بار شمرده نمی‌شود {CITE['gpc']}. ضریب انتشار شبکه از تقسیم CO₂ سوخت "
    "نیروگاه‌های حرارتی کشور بر تولید خالص همه نیروگاه‌های حرارتی و غیرحرارتی به دست آمد:", lead="دامنه دو.", n_fn=2)
done["د۴۸b"] = rewrite(
    "در این رابطه G مقدار گاز طبیعی", "تنها به‌عنوان گونه دیگر گزارش شد.",
    "در این رابطه G مقدار گاز طبیعی (ng)، نفت کوره (fo) و گازوئیل (go) مصرفی نیروگاه‌های حرارتی کشور است. EF هر سوخت، "
    "CO₂ یک واحد از آن را نشان می‌دهد و با رابطه (۳-۱) و جدول (۳-۳) حساب شد. P تولید خالص برق کشور از همه منابع است و "
    "واحد ضریب، تن CO₂ بر مگاوات‌ساعت است. در آمار در دسترس، تولید خالص ۱۴۰۲ نبود؛ پس تولید ناخالص ۱۴۰۲ در نسبت خالص "
    "به ناخالص ۱۴۰۳ ضرب شد، با این فرض که این نسبت در دو سال تقریبا ثابت مانده است. این ضریب در مصرف برق هر بخش در کل "
    "استان تهران به کار رفت. تبادل برق با کشورهای همسایه در آن نیامده است. ضریب برق تحویلی، که تلفات انتقال و توزیع را هم "
    f"در بر دارد، جدا و برای مقایسه گزارش شد، چون در GPC این تلفات جزو دامنه سه است {CITE['gpc']}.")

# ---- د۴۹: uncertainty
check_cites("عدم قطعیت. هر پارامتر", [CITE["ipcc1"]])
done["د۴۹"] = rewrite(
    "عدم قطعیت. هر پارامتر", "تا نتایج تکرارپذیر باشند.",
    " بازه انتشار با روش مونت‌کارلو{fn} برآورد شد. فصل سوم جلد اول راهنمای ۲۰۰۶ هیئت بین‌دولتی تغییر اقلیم این روش را "
    f"برای ترکیب عدم قطعیت پارامترهای سیاهه ارائه می‌کند {CITE['ipcc1']}. برای هر پارامتر {{ref}} مقدار مرکزی، کمینه و "
    "بیشینه در دست بود؛ پس توزیع مثلثی برای آن به کار رفت و ۱۰۰۰۰ نمونه کشیده شد. هر نمونه یک پارامتر در همه خط‌هایی که "
    "آن را دارند به کار رفت. مقدار مرکزی گزارش‌شده، میانه نمونه‌هاست و بازه گزارش‌شده، فاصله صدک ۵ تا ۹۵ آن‌هاست. "
    "داده‌های فعالیتی بیرون از {ref} ثابت ماندند؛ پس این بازه عدم قطعیت پارامترها را نشان می‌دهد و خطای آمار رسمی را در "
    "بر نمی‌گیرد. نمونه‌ها برای هر سال با بذر تصادفی{fn} ثابت کشیده شدند تا نتایج تکرارپذیر باشند.",
    lead="عدم قطعیت.", n_fn=2, n_ref=1)

# ---- د۵۰: examples out (chapter 3 up to «عدم قطعیت»)
EX = [
    ("بارها به کار رفته است؛ برای نمونه، انتشار روزانه NOx و CO₂ شهر ووهان با ترکیب NO₂ تروپومی و CO₂ ابزار OCO-2 "
     "برآورد شده است [",
     "بارها به کار رفته است. ترکیب NO₂ تروپومی و CO₂ ابزار OCO-2، انتشار روزانه NOx و CO₂ شهر ووهان را برآورد کرده است ["),
    ("ولی برای دست‌کم هشت ماه از ۱۴۰۲ و ۱۴۰۳، از جمله زمستان ۱۴۰۲، هیچ نقشه‌ای وجود ندارد؛",
     "ولی برای دست‌کم هشت ماه از ۱۴۰۲ و ۱۴۰۳ هیچ نقشه‌ای وجود ندارد و زمستان ۱۴۰۲ هم در این ماه‌هاست؛"),
    ("نقشه ناحیه‌ای حدود ۸۰ در ۸۰ کیلومتر از اهداف منتخب، از جمله تهران",
     "نقشه ناحیه‌ای حدود ۸۰ در ۸۰ کیلومتر از اهداف منتخب، که تهران یکی از آن‌هاست"),
    ("نمونه‌برداری نامنظم و نزدیک به ده ماه از ۱۴۰۲ و ۱۴۰۳، از جمله زمستان ۱۴۰۲، بدون نقشه",
     "نمونه‌برداری نامنظم و نزدیک به ده ماه از ۱۴۰۲ و ۱۴۰۳ بدون نقشه، که زمستان ۱۴۰۲ را هم در بر می‌گیرد"),
    ("با نقشه‌هایی مانند جمعیت و راه‌ها روی شبکه پخش شده", "با نقشه‌های کمکی روی شبکه پخش شده"),
    ("یا انتشار را با داده‌هایی مانند روشنایی شبانه میان مکان‌ها پخش کرده‌اند",
     "یا انتشار را با نقشه‌های کمکی میان مکان‌ها پخش کرده‌اند"),
    ("مدل‌های سنتی قوی، از جمله نسخه‌هایی که میانگین همسایگی را به‌عنوان ورودی می‌گیرند، کنار مدل گراف ساخته شدند.",
     "مدل‌های سنتی قوی، با ورودی میانگین همسایگی و بدون آن، کنار مدل گراف ساخته شدند."),
    ("برخی داده‌ها، مانند ماتریس سفر، و برخی مقایسه‌ها، مانند رده‌بندی مناطق، در سطح ۲۲ منطقه شهرداری‌اند",
     "ماتریس سفر و رده‌بندی مناطق در سطح ۲۲ منطقه شهرداری‌اند"),
    ("برای نمونه، سلول نارنجی روی مرز مناطق ۷ و ۱۳ قرار دارد؛ ۷۳ درصد آن در منطقه ۱۳ و ۲۷ درصد آن در منطقه ۷ است. ", ""),
    ("کمیت‌های جمع‌شدنی، مانند انتشار بر حسب تن، به همین نسبت میان مناطق تقسیم می‌شوند.",
     "انتشار بر حسب تن به همین نسبت میان مناطق تقسیم می‌شود."),
    ("برای کمیت‌هایی که جمع‌شدنی نیستند، مانند ستون NO₂ یا خروجی مدل، مقدار منطقه",
     "برای ستون NO₂ و خروجی مدل، که جمع‌شدنی نیستند، مقدار منطقه"),
    ("که بیشترین هم‌پوشانی را با آن دارد؛ برای نمونه، فروردین با آوریل و اسفند با مارس.",
     "که بیشترین هم‌پوشانی را با آن دارد."),
    ("نقشه باز خیابان می‌پوشانند؛ برای نمونه، سلولی که یک‌چهارم آن کارخانه است، سهم ۰٫۲۵ می‌گیرد.",
     "نقشه باز خیابان می‌پوشانند."),
]
for old, new in EX:
    sub_unique(old, new)
done["examples"] = len(EX)

# nothing of the old wording left, no example word left in chapter 3 up to «عدم قطعیت»
for gone in ("به‌عنوان حلقه پیرامونی", "تولید خالص آن‌ها بازسازی شد", "به سال‌های اخیر رسانده", "METRO Ring"):
    assert gone not in x + fn, gone
paras = [ptext(m.group(0)) for m in PARA.finditer(x)]
unc = [j for j, u in enumerate(paras) if u.startswith("عدم قطعیت.")][0]
ch3 = max(i for i, t in enumerate(paras[:unc]) if "فصل سوم" in t)
assert unc - ch3 > 150, (ch3, unc)
left = [t[:60] for t in paras[ch3:unc + 1] if re.search(r"برای نمونه|برای مثال|مثلا|مثلاً|مانند|از جمله|نظیر|همچون", t)]
assert not left, left
DOC.write_text(x, encoding="utf-8")
FN.write_text(fn, encoding="utf-8")
print(f"{which}: requests د۴۵-د۵۰; paragraphs rewritten 11, table cells {done['table cells']}, "
      f"examples {done['examples']}, citations {CITE}")
