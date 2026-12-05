# -*- coding: utf-8 -*-
"""Requests د۳۹ to د۴۴ of the review (docs/thesis/review/requests.md), on the main thesis and on the review copy:

    python apply_requests_d39_d44.py <unpacked dir> main|review

Run once on a file with د۳۲ to د۳۸ and without these (it stops with an error otherwise), then tocfix_v2.py structure
and pages. All texts are the same in both files except the citation of Shepard (1968) in the stations paragraph:
[۱۶] in the review copy, [۱۶۰] in the main thesis; each file keeps its own.
  د۳۹  table 3-2 (data sources) checked against the code: six rows (TROPOMI, VIIRS, GHSL, ERA5-Land, oil products,
       electricity), three footnotes (GHSL release, OSM licence, both ERA5-Land collections), the sentence under the
       table, the residential-volume clause of the L2 buildings item and the NO2 sentence of «دوره زمانی»
  د۴۰  3-4-2, paragraph «NO₂ ماهواره‌ای» (why the -0.001 cut and the cloud mask)
  د۴۱  3-4-2, paragraph «روشنایی شبانه، جمعیت و ساختمان» (replaces the «تابش ← تابندگی» item of د۳۹)
  د۴۲  3-4-2, paragraph «هواشناسی» (its footnote HDD kept after «درجه–روز گرمایش»)
  د۴۳  3-4-2, paragraph «ایستگاه‌های پایش» (its footnote IDW kept after «وزن عکس فاصله»)
  د۴۴  3-4-2, paragraph «آمار انرژی و حمل‌ونقل»
The bold lead-in run of each rewritten paragraph is kept as it is; the rest becomes plain runs. Section numbers in
these texts (3-4-3, 3-4-10) are the same in both files (checked).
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
RPR = '<w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
LRM = "‎"
assert "میانگین فضایی، یکسان برای همه سلول‌ها" not in x, "د۳۹ is already applied"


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


def the_para(key, start=False, s=None):
    s = x if s is None else s
    ms = [m for m in PARA.finditer(s) if (ptext(m.group(0)).startswith(key) if start else key in ptext(m.group(0)))]
    assert len(ms) == 1, (key, len(ms))
    return ms[0]


def replace_para(m, new):
    global x
    x = x[:m.start()] + new + x[m.end():]


def sub_in_para(key, old, new, start=False):
    m = the_para(key, start)
    p, k = para_sub(m.group(0), re.escape(old), new)
    assert k == 1, (old, k)
    replace_para(m, p)


def run(t):
    return f'<w:r>{RPR}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'


def runs(text, footnotes=()):
    out, fns = [], iter(footnotes)
    for piece in re.split(r"(\{fn\})", text):
        if piece == "{fn}":
            out.append(next(fns))
        elif piece:
            out.append(run(piece))
    assert next(fns, None) is None
    return "".join(out)


def rewrite_body(key, lead, old_end, body, n_fn=0):
    """paragraph starting with the bold lead-in «lead»: lead run and paragraph properties kept, the rest replaced by
    body (with «{fn}» where its footnote runs go, in order)"""
    m = the_para(key, start=True)
    p = m.group(0)
    assert ptext(p).endswith(old_end), ptext(p)[-80:]
    fns = re.findall(r'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/>.*?</w:r>', p, re.S)
    assert len(fns) == n_fn and all("<w:footnoteReference" in f for f in fns), (key, len(fns))
    head = re.match(r"<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?", p, re.S).group(0)
    lead_run = re.match(r"<w:r>(?:(?!</w:r>).)*?</w:r>", p[len(head):], re.S).group(0)
    assert "<w:b/>" in lead_run and ptext(lead_run) == lead, ptext(lead_run)
    replace_para(m, head + lead_run + runs(body, fns) + "</w:p>")
    return lead + body.replace("{fn}", "")


done = {}

# ---- د۳۹: table 3-2
cap = [m for m in PARA.finditer(x) if ptext(m.group(0)).startswith("جدول (") and "منابع داده، تفکیک و کاربرد هر کدام" in ptext(m.group(0))
       and 'w:val="CaptionforTables"' in m.group(0)]
assert len(cap) == 1, len(cap)
t0 = x.index("<w:tbl>", cap[0].end())
t1 = x.index("</w:tbl>", t0) + len("</w:tbl>")
tbl = x[t0:t1]
CELLS = [
    ("ستون تروپوسفری NO₂، ترکیب ماهانه و روزانه", "ستون تروپوسفری NO₂؛ میانگین ماهانه و مقدار روزانه"),
    ("پیکسل حدود ۳٫۵ در ۵٫۵ کیلومتر؛ ۱۴۰۲ تا ۱۴۰۴", "پیکسل حدود ۳٫۵ در ۵٫۵ کیلومتر، در محصول روی شبکه ۰٫۰۱ درجه؛ ۱۴۰۲ تا ۱۴۰۴"),
    ("روشنایی شبانه (میانگین سالانه تابش)", "روشنایی شبانه (میانگین سالانه تابندگی)"),
    ("جمعیت، حجم ساختمان مسکونی و غیرمسکونی (۲۰۲۰)", "جمعیت، حجم کل ساختمان و حجم ساختمان غیرمسکونی (۲۰۲۰)"),
    ("دمای روزانه دومتری؛ باد ده‌متری روزانه و ساعت ۱۰ به وقت جهانی",
     "دمای روزانه دومتری؛ سرعت روزانه باد ده‌متری؛ مؤلفه‌های باد ده‌متری در ساعت ۱۰ به وقت جهانی"),
    ("حدود ۹ کیلومتر؛ روزانه", "میانگین فضایی، یکسان برای همه سلول‌ها؛ روزانه و ساعتی"),
    ("فروش ماهانه و سالانه فرآورده‌های نفتی به تفکیک ناحیه توزیع",
     "فروش فرآورده‌های نفتی به تفکیک ناحیه توزیع، ۱۳۹۲ تا ۱۳۹۸؛ فروش روزانه بنزین استان در ۱۴۰۳"),
    ("شرکت ملی پخش فرآورده‌های نفتی", "آمار فروش فرآورده‌های نفتی نواحی توزیع؛ اعلام شرکت ملی پخش در رسانه‌ها"),
    ("ناحیه؛ ماهانه", "ناحیه، ماهانه و سالانه؛ استان، روزانه"),
    ("مصرف برق به تفکیک نوع مشترک؛ سوخت و تولید نیروگاه‌های حرارتی",
     "مصرف برق استان به تفکیک نوع مشترک؛ سوخت نیروگاه‌های حرارتی و تولید برق کشور"),
    ("آمار صنعت برق", "آمار مصرف برق بر حسب نوع مشترک، سوخت نیروگاه‌های حرارتی و تولید نیروگاه‌ها"),
]
for old, new in CELLS:
    ms = [m for m in PARA.finditer(tbl) if ptext(m.group(0)) == old]     # the whole cell paragraph, nothing else
    assert len(ms) == 1, (old, len(ms))
    p, k = para_sub(ms[0].group(0), re.escape(old), new)
    assert k == 1 and ptext(p) == new
    tbl = tbl[:ms[0].start()] + p + tbl[ms[0].end():]
x = x[:t0] + tbl + x[t1:]
done["table cells"] = len(CELLS)

FNS = [
    ("GHS-POP and GHS-BUILT-V, epoch 2020, 100 m", "GHS-POP and GHS-BUILT-V, release R2023A, epoch 2020, 100 m"),
    ("© OpenStreetMap contributors", "© OpenStreetMap contributors, Open Database License (ODbL)"),
    ("Copernicus Climate Change Service (ECMWF/ERA5_LAND)",
     "Copernicus Climate Change Service: daily aggregates (ECMWF/ERA5_LAND/DAILY_AGGR) and hourly data (ECMWF/ERA5_LAND/HOURLY)"),
]
for old, new in FNS:
    ms = [m for m in PARA.finditer(fn) if old in ptext(m.group(0))]
    assert len(ms) == 1, (old, len(ms))
    assert not ptext(ms[0].group(0)).strip().endswith(new), "already applied"
    p, k = para_sub(ms[0].group(0), re.escape(old), new)
    assert k == 1 and ptext(p).rstrip().endswith(new), ptext(p)
    fn = fn[:ms[0].start()] + p + fn[ms[0].end():]
done["footnotes"] = len(FNS)

m = the_para("آمار انرژی و حمل‌ونقل این جدول از درگاه‌های داده عمومی شهرداری تهران دریافت شد؛", start=True)
assert ptext(m.group(0)) == "آمار انرژی و حمل‌ونقل این جدول از درگاه‌های داده عمومی شهرداری تهران دریافت شد؛ ستون منبع، نام هر مجموعه آماری را نشان می‌دهد."
assert "<w:footnoteReference" not in m.group(0)
head = re.match(r"<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?", m.group(0), re.S).group(0)
UNDER = ("آمار انرژی و حمل‌ونقل این جدول از درگاه‌های داده عمومی دریافت شد و ستون منبع، عنوان هر مجموعه آماری را در آن "
         "درگاه نشان می‌دهد. فروش بنزین استان در ۱۴۰۳ از اعلام مسئولان شرکت ملی پخش در رسانه‌ها گرفته شد (بخش ۳-۴-۳).")
replace_para(m, head + run(UNDER) + "</w:p>")
done["sentence under the table"] = UNDER

sub_in_para("ساختمان مسکونی و تجاری:", "به نسبت حجم ساختمان مسکونی (برای خانگی)",
            "به نسبت حجم ساختمان مسکونی (برای خانگی؛ برابر حجم کل منهای حجم غیرمسکونی)", start=True)
sub_in_para("دوره زمانی.", "داده‌هایی که به ماه میلادی منتشر می‌شوند، مانند ترکیب ماهانه NO₂، به ماه شمسی‌ای نسبت داده شدند",
            "ترکیب ماهانه NO₂ به ماه میلادی ساخته شد و هر ماه آن به ماه شمسی‌ای نسبت داده شد", start=True)

# ---- د۴۰: NO2 from the satellite
done["د۴۰"] = rewrite_body(
    "NO₂ ماهواره‌ای.", "NO₂ ماهواره‌ای.", "۲۸۶ روز از ۱۴۰۲ و ۲۹۳ روز از ۱۴۰۳.",
    " میانگین ماهانه ستون تروپوسفری NO₂ از محصول سطح ۳ آفلاین تروپومی در سامانه پردازش ابری، مستقیما روی همین شبکه "
    "ساخته شد. خطای اندازه‌گیری گاهی مقدار یک گذر ماهواره را کمی منفی می‌کند؛ این مقادیر نگه داشته شدند، چون حذفشان "
    f"میانگین ماه را به سمت بالا می‌برد. فقط مقادیر کمتر از {LRM}-۰٫۰۰۱ مول بر مترمربع کنار رفتند، زیرا چند برابر ستون "
    "معمول تهران‌اند و جز خطا توضیحی ندارند. برای طرح روزانه، ستون NO₂ هر روز جداگانه و تنها برای پیکسل‌هایی با کسر ابر "
    "کمتر از ۰٫۳ استخراج شد. ماهواره زیر ابر را نمی‌بیند؛ از این رو NO₂ نزدیک زمین، یعنی همان آلودگی شهر، در پیکسل ابری "
    "کمتر از واقع اندازه‌گیری می‌شود. پیکسل‌های ابری و روزهای بدون گذر ماهواره داده گم‌شده به شمار آمدند. روزی به کار "
    "رفت که دست‌کم نیمی از دامنه برچسب در آن بدون ابر بود؛ این شرط ۲۸۶ روز از ۱۴۰۲ و ۲۹۳ روز از ۱۴۰۳ را نگه داشت.")

# ---- د۴۱: night lights, population and buildings
done["د۴۱"] = rewrite_body(
    "روشنایی شبانه، جمعیت و ساختمان.", "روشنایی شبانه، جمعیت و ساختمان.", "در دستگاه تصویر متریک محاسبه شد.",
    " روشنایی شبانه از محصول ماهانه ویرز گرفته شد. در ساخت این محصول، مشاهده‌هایی که نور پراکنده خورشید به حسگر رسیده "
    "و تصویر را روشن‌تر از واقع کرده است، کنار گذاشته شده‌اند. میانگین دوازده ماه هر سال روی شبکه ساخته شد. در نقاط "
    "تاریک، کم کردن نور زمینه گاهی مقدار را کمی منفی می‌کند؛ چون روشنایی منفی معنا ندارد، این مقادیر صفر شدند. جمعیت، "
    "حجم کل ساختمان و حجم ساختمان غیرمسکونی از پیکسل‌های ۱۰۰ متری لایه جهانی سکونتگاه می‌آیند. مقدار هر سلول جمع "
    "پیکسل‌های درون آن است تا جمع کل تغییر نکند. سهم کاربری صنعتی هر سلول، بخشی از مساحت آن است که چندضلعی‌های صنعتی "
    "و نیروگاهی نقشه باز خیابان می‌پوشانند؛ برای نمونه، سلولی که یک‌چهارم آن کارخانه است، سهم ۰٫۲۵ می‌گیرد.")

# ---- د۴۲: weather (footnote HDD kept)
done["د۴۲"] = rewrite_body(
    "هواشناسی. دمای روزانه دومتری", "هواشناسی.", "(همبستگی ۰٫۹۹۹ برای دما و ۰٫۸۵ برای باد).",
    " دما و باد هر روز از ارا۵–لند به صورت یک مقدار برای کل شهر گرفته شدند؛ از این رو همه سلول‌ها در هر ماه مقدار "
    "یکسانی دارند و ویژگی ماهانه، میانگین روزهای هر ماه شمسی است. پهنه میانگین‌گیری، دامنه‌های سرد البرز را هم در بر "
    "می‌گیرد و حدود ۳٫۵ درجه از خود شهر سردتر است. این اختلاف از مقایسه با سری دمای برآوردشده برای یک نقطه درون شهر، از "
    "سرویس اوپن‌متئو، در سال ۱۴۰۳ به دست آمد. دو سری روزبه‌روز هم‌گام‌اند (همبستگی ۰٫۹۹)؛ بنابراین اختلاف آن‌ها ثابت "
    "فرض شد و به دمای همه روزها افزوده شد. درجه–روز گرمایش{fn}، یعنی جمع اختلاف دمای روزهای سرد از ۱۸ درجه، از همین "
    "دمای تصحیح‌شده محاسبه شد. این تصحیح برای درجه–روز لازم است، زیرا بدون آن سرمای شهر بیش از واقع برآورد می‌شود (در "
    "۱۴۰۲، ۲۳۳۵ درجه–روز به جای ۱۶۳۱)؛ ویژگی دما از آن اثری نمی‌گیرد، چون همه ویژگی‌ها پیش از آموزش استاندارد می‌شوند. "
    "برای طرح روزانه، مؤلفه‌های شرقی و شمالی باد در ساعت ۱۰ به وقت جهانی، یعنی نزدیک زمان گذر ماهواره، از میانگین کادر "
    "مطالعه گرفته شدند. داده‌های هوای ۱۴۰۴ از برونداد تازه‌ای آمدند که سطح آن متفاوت بود؛ از این رو هر متغیر با یک برازش "
    "خطی روی روزهای مشترک ۱۴۰۲ و ۱۴۰۳ به مقیاس داده‌های پیشین برگردانده شد (همبستگی ۰٫۹۹۹ برای دما و ۰٫۸۵ برای باد).",
    n_fn=1)

# ---- د۴۳: monitoring stations (footnote IDW kept; each file keeps its own citation of Shepard)
st = the_para("ایستگاه‌های پایش.", start=True)
cit = re.findall(r"\[[۰-۹]+\]", ptext(st.group(0)))
assert cit == [{"review": "[۱۶]", "main": "[۱۶۰]"}[which]], cit
done["د۴۳"] = rewrite_body(
    "ایستگاه‌های پایش.", "ایستگاه‌های پایش.", "و شاخه آلودگی را می‌سازد.",
    " برای هر ایستگاه کیفیت هوا، فقط روزهایی حساب شدند که دست‌کم ۱۸ ساعت داده داشتند. میانگین هر ماه از همین روزها "
    "ساخته شد و اگر ایستگاهی در ماهی کمتر از ۱۵ روز داده داشت، آن ماه برایش کنار رفت. ایستگاه‌ها فقط ۱۸ تا ۲۳ نقطه در "
    "شهرند، اما مدل برای هر سلول یک عدد می‌خواهد. برای پر کردن فاصله میان ایستگاه‌ها از روش وزن عکس فاصله{fn} "
    f"{cit[0]} استفاده شد: مقدار هر سلول میانگین همه ایستگاه‌هاست، ولی ایستگاه نزدیک‌تر سهم بیشتری دارد. وزن با مجذور "
    "فاصله کم می‌شود؛ یعنی ایستگاهی که دو برابر دورتر است، یک‌چهارم وزن می‌گیرد. فاصله کمتر از ۰٫۱ کیلومتر هم ۰٫۱ حساب "
    "شد تا ایستگاهی که درست وسط سلول است، همه وزن را نگیرد. اگر در ماهی هیچ ایستگاهی داده کافی نداشت، میانگین سالانه "
    "ایستگاه‌ها به کار رفت. در طرح روزانه همین کار برای هر روز تکرار شد. پرونده‌های آلودگی ۱۴۰۳ فقط CO، NO₂ و NOx "
    "دارند. NO₂ ایستگاه همان گازی است که مدل باید پیش‌بینی کند و NOx هم آن را در خود دارد؛ پس شاخه آلودگی فقط با CO "
    "ساخته شد تا مدل گاز هدف را از ورودی نگیرد. گذاشتن NO₂ و NOx به جای CO هم جداگانه آزموده شد (بخش ۳-۴-۱۰).",
    n_fn=1)

# ---- د۴۴: energy and transport statistics
done["د۴۴"] = rewrite_body(
    "آمار انرژی و حمل‌ونقل. جداول", "آمار انرژی و حمل‌ونقل.", "در بخش‌های بعد آمده است.",
    " فایل‌های اکسل این آمارها هر کدام قالب خودشان را داشتند. همه به جدول‌هایی با ساختار یکسان تبدیل شدند که در هر ردیف "
    "آن‌ها بخش، شهرستان یا منطقه، سال شمسی و مقدار آمده است. شیوه استفاده از آن‌ها در سیاهه، مدل ترافیک و شبیه‌ساز در "
    "بخش‌های بعد توضیح داده شده است.")

assert "حدوداً" not in x and "مستقیماً روی همین شبکه" not in x
DOC.write_text(x, encoding="utf-8")
FN.write_text(fn, encoding="utf-8")
print(f"{which}: requests د۳۹-د۴۴; table cells {done['table cells']}, footnotes {done['footnotes']}, "
      f"paragraphs rewritten 6 (citation {cit[0]})")
