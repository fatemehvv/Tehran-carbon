# -*- coding: utf-8 -*-
"""Request d175 (25 Azar 1405): nine Persian sources in chapter 2; the main thesis only (the full copy and the
RQ1-RQ2 review copy have no chapter 2).

    python apply_requests_d175.py <unpacked docx of the main thesis>

What changes:
  1. new sentences in sections 2-3-1, 2-3-2, 2-3-4, 2-3-7, 2-3-8, 2-3-9, 2-3-10 and 2-4, each on a paper the author
     sent (all read in full; each sentence gives the paper's method or finding, none of its numbers apart from the
     study years, the station count and the grid sizes);
  2. model and product names in those sentences follow the chapter's rule: a Persian name in the text and the Latin
     name in a footnote at its first use (IVE, kriging, Aimsun, SUMO, 3DQN, DQN, BRT, EMME/2, WRF-Chem); footnote ids
     are then renumbered 1..N in the order of the marks, as in d173;
  3. two rows in table (2-1): Hadian and Moradizadeh (1403) and Teyrani et al. (1399), in citation order; the row
     numbers follow;
  4. five rows in the list of abbreviations (3DQN, BRT, DQN, IVE, SUMO), in its alphabetical order;
  5. nine Persian entries in the reference list (right to left, Persian digits, no DOI, as the English entries have
     none); the citations and the list are then renumbered in order of first citation (IEEE), as in d145. A Persian
     entry keeps a Persian-digit label, an English entry a Latin-digit one.
No number of the text changes apart from citation labels; the checks at the end say so.
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape, unescape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apply_requests_d161 as L  # noqa: E402

PARA = re.compile(r"<w:p\b(?:(?!<w:p\b).)*?</w:p>", re.S)
TEXT = re.compile(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)")
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
EN = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
N_OLD = 70                                   # entries of the reference list before d175
FA_CITE = re.compile(r"\[ف([۱-۹])\]")       # placeholders of the new sources: [ف۱] .. [ف۹]

# ------------------------------------------------------------------ 5. the Persian entries, ف۱ .. ف۹
REFS = {
    1: "ح. شهبازی، س. تقوایی، و. حسینی و ح. افشین، «سیاهه انتشار آلایندگی مقدماتی شهر تهران برای سال مبنای ۱۳۹۲»، "
       "در چهارمین همایش ملی مدیریت آلودگی هوا و صدا، تهران، ۱۳۹۴.",
    2: "م. معین‌الدینی، م. ص. علی طالشی و ر. عظیمی یانچشمه، «مدل‌سازی فضایی انتشار آلاینده‌های هوا از منابع متحرک در "
       "کلان‌شهر کرج»، محیط زیست طبیعی، دوره ۷۰، شماره ۴، ص. ۹۳۵–۹۴۷، ۱۳۹۶.",
    3: "خ. اشرفی، س. م. فاتحی و م. پوته‌ریگی، «بررسی اثرات گسترش اتوبوس‌های تندرو شهری بر ترافیک و آلودگی هوا با "
       "استفاده از مدل EMME/2 و IVE (مطالعه موردی: خط شماره ۱۰ مسیر برگشت دانشگاه آزاد به سمت میدان آزادی)»، "
       "پژوهش در بهداشت محیط، دوره ۴، شماره ۳، ص. ۱۶۵–۱۸۴، ۱۳۹۷.",
    4: "ا. طیرانی یوسف‌آبادی، ع. ماهپور و ح. جوانشیر، «ارزیابی و مقایسه فنی تاثیر طرح زوج یا فرد با سیاست نرخ‌گذاری "
       "محدوده، در میزان کاهش آلاینده‌های تولید شده از تردد وسایل نقلیه (مطالعه موردی: محدوده منتخب در شهر تهران)»، "
       "پژوهشنامه حمل و نقل، سال ۱۷، شماره ۶۳، ص. ۸۱–۹۶، ۱۳۹۹.",
    5: "ا. ممدوحی و ا. همرنگ دیرجی قورتلار، «تاثیر تغییر سیاست قیمت‌گذاری محدوده طرح ترافیک در انتخاب وسیله سفر "
       "(نمونه موردی: شهر تهران)»، مهندسی عمران شریف، دوره ۲-۳۷، شماره ۱/۱، ص. ۱۳–۲۱، ۱۴۰۰.",
    6: "م. شیرین، م. قرایلو، ع. ع. علی‌اکبری بیدختی و ن. پگاه‌فر، «مطالعه عددی موردی تغییرات زمانی–مکانی غلظت‌های "
       "سطحی دی‌اکسید نیتروژن و ازن در تهران با استفاده از مدل WRF-Chem»، فیزیک زمین و فضا، دوره ۴۹، شماره ۲، "
       "ص. ۴۷۱–۴۹۰، ۱۴۰۲.",
    7: "ه. عبدالعظیمی، ه. فرهادی، ح. روستا و ن. مختاری، «پایش غلظت دی‌اکسید نیتروژن در دوره کووید-۱۹ با استفاده از "
       "داده‌های ماهواره سنتینل-۵ (مطالعه موردی: کلان‌شهر شیراز)»، مخاطرات محیط طبیعی، دوره ۱۲، شماره ۳۸، "
       "ص. ۱۱۳–۱۳۰، ۱۴۰۲.",
    8: "ا. هادیان و م. مرادی‌زاده، «مدل‌سازی توزیع غلظت آلاینده‌های NO₂ و O₃ با توان تفکیک مکانی مناسب با استفاده از "
       "تلفیق داده‌های زمینی و ماهواره‌ای»، سنجش از دور و GIS ایران، سال ۱۶، شماره ۲، ص. ۸۵–۱۰۴، ۱۴۰۳.",
    9: "ا. گلپایگانی، ع. بابازاده و ا. نیری، «عملکرد یادگیری تقویتی عمیق در کنترل تطبیقی فاز گردش به چپ چراغ راهنمایی»، "
       "مهندسی عمران شریف، دوره ۴۱، شماره ۳، ص. ۲۵–۳۴، ۱۴۰۴.",
}

# ------------------------------------------------------------------ 2. the new footnotes (Latin names)
NEW_FN = {"International Vehicle Emissions (IVE)", "Kriging", "Aimsun", "Simulation of Urban MObility (SUMO)",
          "Dueling Double Deep Q-Network (3DQN)", "Deep Q-Network (DQN)", "Bus Rapid Transit (BRT)", "EMME/2",
          "WRF-Chem"}

# ------------------------------------------------------------------ 1. the text: (paragraph start, operations)
# operations on the paragraph's markup (L.markup: {FN:...} for a footnote mark):
#   ("end", text)            text after the paragraph's last sentence
#   ("start", text)          text before its first sentence
#   ("after", old, text)     text right after old (old once in the paragraph)
#   ("before", old, text)    text right before old
#   ("sub", old, new)        old replaced by new
EDITS = [
    ("مک‌دونالد{FN:MacDonald et al.} و همکاران (۲۰۲۳) نسبت افزایش", [
        ("end", "عبدالعظیمی و همکاران (۱۴۰۲) داده NO₂ سنتینل-۵ پیش‌درآمد را در سال‌های ۲۰۱۹ و ۲۰۲۰، پیش و هم‌زمان "
                "با کووید-۱۹، برای شیراز بررسی کردند. بیشترین مقدار در هسته مرکزی و پرتردد شهر بود. در میان عوامل "
                "اقلیمی، باد بیشترین همبستگی را با میانگین ماهانه NO₂ داشت [ف۷]."),
    ]),
    ("بنابراین NO₂ ماهواره‌ای جای احتراق را نشان می‌دهد", [
        ("after", "[۴].", " مقدار آن به شرایط جوی، به‌ویژه باد، هم بستگی دارد [ف۷]."),
    ]),
    ("شهبازی{FN:Shahbazi et al.} و همکاران (۲۰۲۲) سیاهه پایین‌به‌بالای تهران", [
        ("start", "شهبازی و همکاران (۱۳۹۴) سیاهه مقدماتی تهران را برای سال مبنای ۱۳۹۲ ساختند. آن‌ها انتشار خودروها را "
                  "با مدل بین‌المللی انتشار خودرو{FN:International Vehicle Emissions (IVE)} و حجم ترافیک معابر را با "
                  "مدل تقاضای سفر برآورد کردند [ف۱]. معین‌الدینی و همکاران (۱۳۹۶) با همین مدل انتشار، نقشه انتشار "
                  "آلاینده‌ها و CO₂ منابع متحرک کرج را روی شبکه‌ای با سلول‌های ۵۰ متری ساختند [ف۲]."),
    ]),
    ("در مدل‌سازی مکانی سنتی، هالک وگا", [
        ("end", "در تهران، هادیان و مرادی‌زاده (۱۴۰۳) داده سنتینل-۵ پیش‌درآمد را با داده ۲۱ ایستگاه سنجش آلودگی تلفیق "
                "کردند. آن‌ها اریبی داده ماهواره را نسبت به ایستگاه‌ها حذف کردند و با کریجینگ{FN:Kriging} نقشه ماهانه "
                "NO₂ و ازن را با تفکیک حدود یک کیلومتر ساختند. خطای نقشه تلفیقی در برابر ایستگاه‌ها کمتر از داده "
                "خام ماهواره بود [ف۸]."),
    ]),
    ("بنابراین همجوشی دروازه‌ای و شبکه گراف در نقشه‌سازی آلودگی", [
        ("sub", "یا پیش‌بینی زمانی است.", "یا پیش‌بینی زمانی است [ف۸]."),
    ]),
    ("گرا{FN:Guerra et al.} و همکاران (۲۰۲۲) ۲۳۵ مقاله", [
        ("end", "در تهران، طیرانی و همکاران (۱۳۹۹) یک محدوده مرکزی شهر را با شبیه‌ساز خرد ترافیک{FN:Aimsun} و "
                "حجم‌های ثبت‌شده در سامانه کنترل چراغ‌ها شبیه‌سازی کردند. در روزهای نخست گسترش قیمت‌گذاری طرح ترافیک "
                "به این محدوده، انتشار هیدروکربن‌ها، CO و NOx کمتر از هفته‌های طرح زوج و فرد بود. با بازگشت به زوج "
                "و فرد، انتشار دوباره بالا رفت [ف۴]. ممدوحی و همرنگ (۱۴۰۰) با پرسش از کاربران محدوده طرح ترافیک، "
                "چند نرخ ساعتی ورود را سنجیدند. سفر با خودروی شخصی به هزینه طرح حساس بود. با بالا رفتن هزینه، بیشتر "
                "کسانی که خودرو را کنار می‌گذاشتند به حمل‌ونقل همگانی می‌رفتند [ف۵]."),
    ]),
    ("این شواهد سه نکته دارند.", [
        ("after", "[۴۲].", " در تهران هم قیمت‌گذاری و زوج و فرد اثر یکسانی بر انتشار نداشتند [ف۴]."),
        ("sub", "سوم، این ارزیابی‌ها پس از اجرا و برای یک طرح انجام شده‌اند،",
                "سوم، بیشتر این ارزیابی‌ها پس از اجرا و برای یک یا چند طرح انجام شده‌اند [ف۴]،"),
        ("before", "انتخاب میان گزینه‌های ممکن پیش از اجرا",
                   "کار ممدوحی و همرنگ پیش از اجرا بود، اما تنها چند نرخ را سنجید و انتشار را برآورد نکرد [ف۵]. "),
    ]),
    ("جونگ{FN:Jung et al.} و همکاران (۲۰۲۵) در اکوام‌آرال", [
        ("after", "[۴۶].", " گلپایگانی و همکاران (۱۴۰۴) فاز گردش به چپ چراغ راهنمایی را با یادگیری تقویتی عمیق تنظیم "
                           "کردند. محیط آن‌ها شبیه‌ساز ترافیک سومو{FN:Simulation of Urban MObility (SUMO)} با داده‌های "
                           "یک تقاطع تهران بود. شبکه کیو عمیق دوگانه با معماری دوئلی{FN:Dueling Double Deep Q-Network "
                           "(3DQN)} طول صف را از شبکه کیو عمیق ساده{FN:Deep Q-Network (DQN)} کمتر کرد [ف۹]."),
    ]),
    ("اهرم‌های یادگیری تقویتی در حمل‌ونقل بیشتر عملیاتی", [
        ("sub", "[۴۶]، [۴۸]", "[۴۶]، [ف۹]، [۴۸]"),
    ]),
    ("مانیا{FN:Mania et al.} و همکاران (۲۰۱۸)", [
        ("end", "در کار گلپایگانی و همکاران، تنها دو روش یادگیری تقویتی با هم سنجیده شدند و کنترل ثابت یا سیاستی ساده "
                "در مقایسه نبود [ف۹]."),
    ]),
    ("بورتساکی{FN:Burzacchi and Pistore} و پیستوره (۲۰۲۶)", [
        ("end", "اشرفی و همکاران (۱۳۹۷) خط ۱۰ اتوبوس تندرو{FN:Bus Rapid Transit (BRT)} تهران را در دو سناریوی با و بدون "
                "این خط سنجیدند. حجم ترافیک از مدل تقاضای سفر{FN:EMME/2}، الگوی رانندگی از ثبت میدانی و انتشار از مدل "
                "بین‌المللی انتشار خودرو به دست آمد. این خط انتشار CO و CO₂ را کم کرد، اما انتشار ذرات و اکسیدهای "
                "گوگرد را بالا برد. داده اندازه‌گیری‌شده‌ای برای صحت‌سنجی انتشار در دست نبود [ف۳]."),
    ]),
    ("مک‌دونالد و همکاران تهران را در میان ۲۷ شهر", [
        ("sub", "سیاهه تهران [۱۸] در بخش ۲-۳-۲ مرور شد.",
                "سیاهه‌های تهران [ف۱]، [۱۸] در بخش ۲-۳-۲ و نقشه تلفیقی NO₂ آن [ف۸] در بخش ۲-۳-۴ مرور شدند. شواهد "
                "طرح ترافیک و زوج و فرد [ف۴]، [ف۵] در بخش ۲-۳-۷ آمد. کاربرد یادگیری تقویتی در چراغ راهنمایی [ف۹] و "
                "سنجش خط اتوبوس تندرو [ف۳] هم در بخش‌های ۲-۳-۸ و ۲-۳-۹ آمد."),
    ]),
    ("شهبازی{FN:Shahbazi et al.} و همکاران (۲۰۱۷) اثر طرح‌های ترافیکی", [
        ("after", "[۵۶].", " شیرین و همکاران (۱۴۰۲) NO₂ و ازن تهران را در روزهایی از تابستان با مدل جفت‌شده هواشناسی و "
                           "شیمی جو{FN:WRF-Chem} و سیاهه جهانی ادگار شبیه‌سازی کردند. مدل جای بیشینه NO₂ را کم‌وبیش "
                           "درست نشان داد، اما NO₂ ایستگاه‌ها را بسیار کمتر از واقع برآورد کرد. نویسندگان نقش داده‌های "
                           "جهانی انتشار را در نتایج مدل پررنگ دانستند [ف۶]."),
    ]),
    ("پژوهش‌های تهران پنج گونه‌اند", [
        ("sub", "پژوهش‌های تهران پنج گونه‌اند: سیاهه‌سازی، شبیه‌سازی فیزیکی، ارزیابی داده ماهواره‌ای، پیش‌بینی آماری "
                "ایستگاه‌ها، و ارزیابی طرح‌های ترافیکی برای چند سناریوی ازپیش‌تعیین‌شده.",
                "پژوهش‌های تهران شش گونه‌اند: سیاهه‌سازی، شبیه‌سازی فیزیکی، ارزیابی و تلفیق داده ماهواره‌ای، پیش‌بینی "
                "آماری ایستگاه‌ها، ارزیابی طرح‌های ترافیکی برای چند سناریوی ازپیش‌تعیین‌شده، و کنترل چراغ راهنمایی با "
                "یادگیری تقویتی."),
        ("after", "و با اعتبارسنجی مکانی بسنجد.",
                  " نقشه تلفیقی تهران [ف۸] از خود داده ماهواره و ایستگاه‌ها ساخته شده و ایستگاه‌های آزمون آن تصادفی "
                  "برگزیده شده‌اند."),
    ]),
    ("چهارم، الگوی یک‌کیلومتری سیاهه تهران", [
        ("end", "مدل فیزیکی که با سیاهه جهانی اجرا شد هم NO₂ ایستگاه‌های تهران را بسیار کمتر از واقع برآورد کرد [ف۶]."),
    ]),
    ("پنجم، یادگیری تقویتی در حمل‌ونقل بیشتر", [
        ("sub", "[۴۶]، [۴۸]", "[۴۶]، [ف۹]، [۴۸]"),
        ("sub", "خوب‌تنظیم‌شده سنجیده شده است،", "خوب‌تنظیم‌شده سنجیده شده است [ف۹]،"),
    ]),
    ("ششم، شبیه‌سازی پیش از اجرا و مدل‌های جانشین", [
        ("sub", "[۵۶]، [۵۸]", "[ف۴]، [ف۵]، [ف۳]، [۵۶]، [۵۸]"),
    ]),
]

# ------------------------------------------------------------------ 3. rows of table (2-1): (row after which, cells)
ROWS = [
    ("زِنگ و همکاران، ۲۰۲۵ [۲۱]",
     ["هادیان و مرادی‌زاده، ۱۴۰۳ [ف۸]", "مدل‌سازی غلظت NO₂ و ازن با تلفیق داده زمینی و ماهواره‌ای",
      "سنجش از دور و GIS ایران", "نقشه ماهانه یک‌کیلومتری NO₂ و ازن تهران", "خطای کمتر از داده خام ماهواره",
      "هدف غلظت ایستگاه‌ها؛ ایستگاه‌های آزمون تصادفی"]),
    ("کوک و همکاران، ۲۰۲۵ [۴۴]",
     ["طیرانی و همکاران، ۱۳۹۹ [ف۴]", "مقایسه طرح زوج یا فرد با نرخ‌گذاری محدوده در کاهش آلاینده‌ها",
      "پژوهشنامه حمل و نقل", "شبیه‌سازی خرد ترافیک یک محدوده مرکزی تهران", "انتشار کمتر در روزهای نخست قیمت‌گذاری",
      "ارزیابی پس از اجرا برای دو طرح"]),
]

# ------------------------------------------------------------------ 4. rows of the list of abbreviations
ABBR = [  # (Persian, English, abbreviation)
    ("شبکه کیو عمیق دوگانه با معماری دوئلی", "Dueling Double Deep Q-Network", "3DQN"),
    ("اتوبوس تندرو", "Bus Rapid Transit", "BRT"),
    ("شبکه کیو عمیق", "Deep Q-Network", "DQN"),
    ("مدل بین‌المللی انتشار خودرو", "International Vehicle Emissions", "IVE"),
    ("شبیه‌ساز تحرک شهری", "Simulation of Urban MObility", "SUMO"),
]

BANNED = ("مانند", "برای نمونه", "مثلا", "مثلاً", "از جمله", "می‌گردد", "گردید", "از آنجا که", "أ", "إ", " ولی ")


def style(p):
    m = re.search(r'<w:pStyle w:val="([^"]+)"', p[:1500])
    return m.group(1) if m else ""


def ptext(p):
    return unescape("".join(m.group(2) for m in TEXT.finditer(p)))


def placeholders(s):
    """[فk] -> [N_OLD + k] in Persian digits; no-break space before a citation, as in the text"""
    s = FA_CITE.sub(lambda m: "[" + str(N_OLD + int(m.group(1).translate(EN))).translate(FA) + "]", s)
    return L.NBSP.sub("\xa0[", s)


def body_paras(x):
    return [m for m in PARA.finditer(x) if not (style(m.group(0)).startswith("TOC") or
                                                 style(m.group(0)) == "TableofFigures")]


def ref_span(x):
    ps = body_paras(x)
    a = [m for m in ps if ptext(m.group(0)).strip() == "مراجع"]
    assert len(a) == 1
    a = a[0].end()
    b = [m for m in ps if m.start() > a and ptext(m.group(0)).strip() == "پیوست‌ها"][0].start()
    return a, b


def para_sub(p, pat, repl):
    """every match of pat in the text of paragraph p replaced (also across runs), as in d145"""
    ts = list(TEXT.finditer(p))
    texts = [unescape(m.group(2)) for m in ts]
    chars = [(ch, k) for k, t in enumerate(texts) for ch in t]
    ms = list(re.finditer(pat, "".join(texts)))
    for m in reversed(ms):
        new = repl(m)
        k, k2 = chars[m.start()][1], chars[m.end() - 1][1]
        between = p[ts[k].end():ts[k2].start()]
        assert "<w:footnoteReference" not in between and "fldChar" not in between, m.group(0)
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


def renumber_by_first_cite(x):
    """d145's renumbering; a label may be in Latin (English entry) or Persian digits (Persian entry) and keeps its
    digits."""
    A, B = ref_span(x)
    order = []
    for m in body_paras(x):
        if m.start() >= A:
            break
        for c in re.findall(r"\[([۰-۹]+)\]", ptext(m.group(0))):
            n = int(c.translate(EN))
            if n not in order:
                order.append(n)
    seg = x[A:B]
    ms = [m for m in PARA.finditer(seg) if re.match(r"\[[0-9۰-۹]+\]", ptext(m.group(0)))]
    entries = {int(re.match(r"\[([0-9۰-۹]+)\]", ptext(m.group(0))).group(1).translate(EN)): m for m in ms}
    N = len(entries)
    assert sorted(entries) == list(range(1, N + 1)), "reference labels not 1..N"
    assert sorted(order) == list(range(1, N + 1)), ("cited set differs from the list", set(range(1, N + 1)) ^ set(order))
    new = {old: k for k, old in enumerate(order, 1)}
    out, last = [], 0
    for m in PARA.finditer(x):
        if A <= m.start() < B:
            continue
        q, k = para_sub(m.group(0), r"\[([۰-۹]+)\]",
                        lambda mm: "[" + str(new[int(mm.group(1).translate(EN))]).translate(FA) + "]")
        if k:
            out.append(x[last:m.start()] + q)
            last = m.end()
    out.append(x[last:])
    x = "".join(out)
    A, B = ref_span(x)
    seg = x[A:B]
    ms = sorted((m for m in PARA.finditer(seg) if re.match(r"\[[0-9۰-۹]+\]", ptext(m.group(0)))),
                key=lambda m: m.start())
    assert all(seg[a.end():b.start()].strip() == "" for a, b in zip(ms, ms[1:])), "something between entries"
    by = {int(re.match(r"\[([0-9۰-۹]+)\]", ptext(m.group(0))).group(1).translate(EN)): m.group(0) for m in ms}
    parts = []
    for k, old in enumerate(order, 1):
        p = by[old]
        fa = bool(re.search(r"<w:t>\[[۰-۹]+\]</w:t>", p))
        lab = str(k).translate(FA) if fa else str(k)
        p2, c = re.subn(r"<w:t>\[[0-9۰-۹]+\]</w:t>", f"<w:t>[{lab}]</w:t>", p, count=1)
        assert c == 1, old
        parts.append(p2)
    x = x[:A] + seg[:ms[0].start()] + "".join(parts) + seg[ms[-1].end():] + x[B:]
    return x, new


def entry_texts(x):
    """label -> text of the entry (label left out)"""
    A, B = ref_span(x)
    out = {}
    for m in PARA.finditer(x[A:B]):
        t = ptext(m.group(0))
        lab = re.match(r"\[([0-9۰-۹]+)\]", t)
        if lab:
            out[int(lab.group(1).translate(EN))] = t[lab.end():].strip()
    return out


def cited_seq(x):
    """the cited entries, as texts, in the order of the citations (text before the reference list)"""
    ent = entry_texts(x)
    A, _ = ref_span(x)
    seq = []
    for m in body_paras(x):
        if m.start() >= A:
            break
        seq += [ent[int(c.translate(EN))] for c in re.findall(r"\[([۰-۹]+)\]", ptext(m.group(0)))]
    return seq


def is_subseq(a, b):
    it = iter(b)
    return all(any(v == w for w in it) for v in a)


def main(d):
    d = Path(d)
    doc, fnx = d / "word/document.xml", d / "word/footnotes.xml"
    x0 = x = doc.read_text(encoding="utf-8")
    f0 = fx = fnx.read_text(encoding="utf-8")
    assert "عبدالعظیمی" not in x, "d175 is already applied"
    fnt = L.footnotes(fx)
    ids = [int(v) for v in re.findall(r'<w:footnote w:id="(-?\d+)"', fx)]
    nid = [max(ids)]
    new_notes = []

    def note_run(t):
        nid[0] += 1
        new_notes.append(f'<w:footnote w:id="{nid[0]}"><w:p><w:pPr><w:pStyle w:val="FootnoteText"/>'
                         '<w:bidi w:val="0"/></w:pPr><w:r><w:rPr><w:rStyle w:val="FootnoteReference"/></w:rPr>'
                         f'<w:footnoteRef/></w:r><w:r><w:t xml:space="preserve"> {escape(t)}</w:t></w:r></w:p>'
                         '</w:footnote>')
        return ('<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/><w:rtl/></w:rPr>'
                f'<w:footnoteReference w:id="{nid[0]}"/></w:r>')

    def rebuild(p, pcs, target):
        """L.rebuild, with a new footnote for each {FN:...} of NEW_FN that the paragraph does not have"""
        fns = [(t, xml) for k, xml, t in pcs if k == "FN"]
        used, body = set(), []
        for k, t in L.parse(target):
            if k == "FN":
                hit = [j for j, (tt, _) in enumerate(fns) if tt == t and j not in used]
                if hit:
                    used.add(hit[0])
                    body.append(fns[hit[0]][1])
                else:
                    assert t in NEW_FN, ("unknown footnote", t)
                    body.append(note_run(t))
            elif k == "FLD":
                raise AssertionError("no fields in these paragraphs")
            elif t:
                body.append(L.run(k, t))
        assert len(used) == len(fns), "footnotes left out"
        head = p[:p.index("</w:pPr>") + 8] if "</w:pPr>" in p else p[:p.index(">") + 1]
        return head + "".join(body) + "</w:p>"

    # ---------------------------------------------------------------- 1, 2. the text and its footnotes
    changed = {}                                       # paragraph start -> (old markup, new markup)
    for key, ops in EDITS:
        plain = re.sub(r"\{FN:.*?\}", "", key)
        hits = [m for m in body_paras(x) if ptext(m.group(0)).startswith(plain)]
        assert len(hits) == 1, (key, len(hits))
        assert L.markup(L.pieces(hits[0].group(0), fnt)).startswith(key), key
        m = hits[0]
        p = m.group(0)
        pcs = L.pieces(p, fnt)
        old = new = L.markup(pcs)
        for op in ops:
            if op[0] == "end":
                new = new.rstrip() + " " + placeholders(op[1])
            elif op[0] == "start":
                new = placeholders(op[1]) + " " + new
            else:
                a = next((c for c in (op[1], op[1].replace(" [", "\xa0[")) if new.count(c) == 1), None)
                assert a is not None, (key, op[1])
                if op[0] == "after":
                    new = new.replace(a, a + placeholders(op[2]))
                elif op[0] == "before":
                    new = new.replace(a, placeholders(op[2]) + a)
                else:
                    new = new.replace(a, placeholders(op[2]))
        changed[key] = (old, new)
        x = x[:m.start()] + rebuild(p, pcs, new) + x[m.end():]
    fx = fx.replace("</w:footnotes>", "".join(new_notes) + "</w:footnotes>")
    assert len(new_notes) == len(NEW_FN), (len(new_notes), len(NEW_FN))

    # footnote ids 1..N in the order of the marks, footnotes.xml in that order (as d173)
    notes = {m.group(1): m.group(0) for m in re.finditer(r'<w:footnote w:id="(\d+)">.*?</w:footnote>', fx, re.S)}
    refs = re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x)
    assert sorted(refs, key=int) == sorted(notes, key=int) and len(refs) == len(set(refs))
    new_id = {r: str(k + 1) for k, r in enumerate(refs)}
    i0 = fx.index('<w:footnote w:id="')
    rest = re.sub(r'<w:footnote w:id="\d+">.*?</w:footnote>', "", fx[i0:], flags=re.S)
    assert rest == "</w:footnotes>", rest[:200]
    fx = fx[:i0] + "".join(notes[r].replace(f'<w:footnote w:id="{r}">', f'<w:footnote w:id="{new_id[r]}">', 1)
                           for r in refs) + rest
    x = re.sub(r'<w:footnoteReference w:id="(\d+)"/>',
               lambda m: f'<w:footnoteReference w:id="{new_id[m.group(1)]}"/>', x)

    # ---------------------------------------------------------------- 3. rows of table (2-1)
    cap = [m for m in body_paras(x) if style(m.group(0)).startswith("Caption")
           and ptext(m.group(0)).startswith("جدول (۲-۱) ")]
    assert len(cap) == 1
    j = x.index("<w:tbl>", cap[0].end())
    k = x.index("</w:tbl>", j) + len("</w:tbl>")
    assert "<w:p" not in x[cap[0].end():j]
    tb = x[j:k]
    rows = re.findall(r"<w:tr\b.*?</w:tr>", tb, re.S)
    n_rows0 = len(rows)
    tmpl = rows[2]                                  # row ۲: one paragraph a cell

    def cell_texts(r):
        return [ptext(c) for c in re.findall(r"<w:tc>.*?</w:tc>", r, re.S)]

    def make_row(texts):
        cells = re.findall(r"<w:tc>.*?</w:tc>", tmpl, re.S)
        assert len(cells) == 7 and len(texts) == 7
        out = tmpl
        for c, t in zip(cells, texts):
            ph = re.search(r"<w:p\b[^>]*>(<w:pPr>.*?</w:pPr>)", c, re.S)
            tcpr = re.search(r"<w:tcPr>.*?</w:tcPr>", c, re.S).group(0)
            p = ph.group(0)[:ph.group(0).index("<w:pPr>")] + ph.group(1) + L.run("", t) + "</w:p>"
            out = out.replace(c, "<w:tc>" + tcpr + p + "</w:tc>", 1)
        return out

    for after, texts in ROWS:
        r_after = [r for r in re.findall(r"<w:tr\b.*?</w:tr>", tb, re.S)
                   if cell_texts(r)[1].replace("\xa0", " ") == after]
        assert len(r_after) == 1, after
        new_row = make_row(["۰"] + [placeholders(t) for t in texts])
        tb = tb.replace(r_after[0], r_after[0] + new_row, 1)
    # row numbers ۱..n in order
    rows = re.findall(r"<w:tr\b.*?</w:tr>", tb, re.S)
    assert len(rows) == n_rows0 + len(ROWS)
    for n, r in enumerate(rows[1:], 1):
        c0 = re.search(r"<w:tc>.*?</w:tc>", r, re.S).group(0)
        c1 = re.sub(r"(<w:t(?: [^>]*)?>)[۰-۹]+(</w:t>)", lambda mm: mm.group(1) + str(n).translate(FA) + mm.group(2),
                    c0, count=1)
        tb = tb.replace(r, r.replace(c0, c1, 1), 1)
    x = x[:j] + tb + x[k:]

    # ---------------------------------------------------------------- 4. the list of abbreviations
    i = x.index(">BPR<")
    a = x.rfind("<w:tr>", 0, i)
    b = x.index("</w:tr>", i) + len("</w:tr>")
    tmpl_a = x[a:b]
    ta = x.rfind("<w:tbl>", 0, a)
    tz = x.index("</w:tbl>", a)
    tbl = x[ta:tz]
    arows = re.findall(r"<w:tr\b.*?</w:tr>", tbl, re.S)
    abbr0 = [cell_texts(r)[2] for r in arows[1:]]
    for fa_t, en_t, ab in ABBR:
        assert ab not in abbr0, ab
        r = tmpl_a
        for old, new in zip(("تابع تأخیر اداره راه‌های عمومی", "Bureau of Public Roads", "BPR"), (fa_t, en_t, ab)):
            assert r.count(">" + old + "<") == 1
            r = r.replace(">" + old + "<", ">" + escape(new) + "<")
        # alphabetical place, case-insensitive, as the list has it
        arows = re.findall(r"<w:tr\b.*?</w:tr>", tbl, re.S)
        keys = [cell_texts(rr)[2].lower() for rr in arows[1:]]
        pos = next((q for q, kk in enumerate(keys) if kk > ab.lower()), len(keys))
        anchor = arows[1 + pos]
        tbl = tbl.replace(anchor, r + anchor, 1)
    x = x[:ta] + tbl + x[tz:]

    # ---------------------------------------------------------------- 5. the Persian entries, then renumbering
    A, B = ref_span(x)
    seg = x[A:B]
    ms = [m for m in PARA.finditer(seg) if re.match(r"\[\d+\]", ptext(m.group(0)))]
    assert len(ms) == N_OLD and ptext(ms[-1].group(0)).startswith(f"[{N_OLD}]")
    rpr = L.RPR[""]
    new_entries = "".join(
        '<w:p><w:pPr><w:spacing w:after="80"/><w:ind w:left="680" w:hanging="680"/></w:pPr>'
        f'<w:r>{rpr}<w:t>[{str(N_OLD + n).translate(FA)}]</w:t></w:r><w:r>{rpr}<w:tab/></w:r>'
        f'<w:r>{rpr}<w:t xml:space="preserve">{escape(t)}</w:t></w:r></w:p>' for n, t in sorted(REFS.items()))
    x = x[:A + ms[-1].end()] + new_entries + x[A + ms[-1].end():]
    x_pre = x                                       # before renumbering, for the checks
    x, new_num = renumber_by_first_cite(x)

    # ---------------------------------------------------------------- checks
    # (a) every paragraph not edited: the same text, citations aside
    def norm_cite(t):
        return re.sub(r"\[[0-9۰-۹]+\]", "[]", t).replace("\xa0", " ")
    old_ps = [ptext(m.group(0)) for m in body_paras(x0)]
    new_ps = [ptext(m.group(0)) for m in body_paras(x)]
    edited_new = {L.plain_text(n).replace("\xa0", " ") for _, (o, n) in changed.items()}
    edited_old = {L.plain_text(o).replace("\xa0", " ") for _, (o, n) in changed.items()}
    o_rest = Counter(norm_cite(t) for t in old_ps if t.replace("\xa0", " ") not in edited_old)
    assert len(old_ps) - sum(o_rest.values()) == len(changed)
    n_rest = Counter(norm_cite(t) for t in new_ps)
    missing = o_rest - n_rest
    assert not missing, list(missing)[:3]
    added = n_rest - o_rest
    # what is new: the edited paragraphs, the cells of the two rows, the abbreviations, the entries, row numbers
    allowed = {norm_cite(t) for t in edited_new}
    allowed |= {norm_cite(placeholders(t)) for _, ts in ROWS for t in ts}
    allowed |= {t for row in ABBR for t in row}
    allowed |= {str(n).translate(FA) for n in range(1, 40)}
    ent = entry_texts(x)
    allowed |= {norm_cite("[" + str(k).translate(FA) + "]") + v for k, v in ent.items()}
    for t in added:
        assert t in allowed, t[:120]
    # (b) numbers of each edited paragraph: the old ones all kept (citations and section labels aside)
    for key, (o, n) in changed.items():
        po, pn = L.plain_text(o), L.plain_text(n)
        no = Counter(L.NUM.findall(L.SECREF.sub(" ", L.CITE.sub(" ", po))))
        nn = Counter(L.NUM.findall(L.SECREF.sub(" ", L.CITE.sub(" ", pn))))
        assert not (no - nn), (key[:30], no - nn)
        assert not re.search(r"[0-9]", re.sub(r"\{FN:.*?\}", "", n)), (key[:30], "Latin digit")
        for w in BANNED:
            assert pn.count(w) <= po.count(w), (key[:30], w)
        assert len(re.findall(r" پس (?!از)", pn)) <= len(re.findall(r" پس (?!از)", po)), key[:30]
        assert "ـ" not in pn and "ي" not in pn and "ك" not in pn
    # (c) citations: the old ones point to the same entries, in the same order; the new ones are the Persian
    #     entries; every entry cited; labels 1..N in order
    s0, s1 = cited_seq(x0), cited_seq(x)
    assert is_subseq(s0, s1), "an old citation moved or changed"
    plus = Counter(s1) - Counter(s0)
    fa_entries = set(REFS.values())
    assert set(plus) == fa_entries, [t[:40] for t in plus]
    labs = [int(re.match(r"\[([0-9۰-۹]+)\]", ptext(m.group(0))).group(1).translate(EN))
            for m in PARA.finditer(x[slice(*ref_span(x))]) if re.match(r"\[[0-9۰-۹]+\]", ptext(m.group(0)))]
    assert labs == list(range(1, N_OLD + len(REFS) + 1)), labs
    assert set(int(c.translate(EN)) for c in re.findall(r"\[([۰-۹]+)\]", "\n".join(
        ptext(m.group(0)) for m in body_paras(x) if m.start() < ref_span(x)[0]))) == set(labs)
    # (d) footnotes: nine more; the old notes keep their order; ids 1..N in mark order
    def fn_seq(xx, ff):
        body = {m.group(1): L.ptext(m.group(2)).strip()
                for m in re.finditer(r'<w:footnote w:id="(\d+)">(.*?)</w:footnote>', ff, re.S)}
        return [body[r] for r in re.findall(r'<w:footnoteReference w:id="(\d+)"/>', xx)]
    q0, q1 = fn_seq(x0, f0), fn_seq(x, fx)
    assert len(q1) == len(q0) + len(NEW_FN) and Counter(q1) - Counter(q0) == Counter(NEW_FN)
    assert is_subseq(q0, q1)
    assert re.findall(r'<w:footnote w:id="(\d+)"', fx) == [str(k + 1) for k in range(len(q1))]
    # (e) bookmarks, fields, drawings unchanged
    assert re.findall(r'<w:bookmarkStart w:id="(\d+)" w:name="([^"]+)"', x0) == \
        re.findall(r'<w:bookmarkStart w:id="(\d+)" w:name="([^"]+)"', x)
    for tag in ("fldChar", "instrText", "fldSimple", "<w:drawing", "<m:oMath", "<w:tbl>"):
        assert x0.count(tag) == x.count(tag), tag
    # (f) the old part of the reference list: the same entries
    e0 = entry_texts(x0)
    assert set(e0.values()) | fa_entries == set(ent.values())

    doc.write_text(x, encoding="utf-8")
    fnx.write_text(fx, encoding="utf-8")
    moved = sum(1 for o, n in new_num.items() if o != n)
    print(f"main: {len(changed)} paragraphs, {len(new_notes)} footnotes, {len(ROWS)} rows of table (2-1), "
          f"{len(ABBR)} abbreviations, {len(REFS)} entries; {N_OLD + len(REFS)} references, {moved} relabelled")
    for k in range(1, len(REFS) + 1):
        print(f"  ف{str(k).translate(FA)} -> [{new_num[N_OLD + k]}]")
    return x_pre


if __name__ == "__main__":
    main(sys.argv[1])
