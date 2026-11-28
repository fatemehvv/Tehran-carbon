# -*- coding: utf-8 -*-
"""Align thesis version 2 with the approved research proposal (Proposal_FatemehVafaiean.docx).

  python apply_proposal.py <unpacked thesis_v2_chapters_1-5.docx>

Run after apply_fixes.py, then tocfix_v2.py structure and pages, then build_rq12.py. Every edit replaces one exact
piece of text that must occur once, so a second run stops instead of applying the changes twice.

  cover        faculty and field of the proposal (Industrial Engineering, Information Systems); the approved title,
               Persian and English (also in the running header); English cover page
  1-4          main goal from the problem statement of the proposal; sub-goals = the four scientific and two applied
               goals of the proposal, verbatim, each with how this thesis met it
  1-5          the four hypotheses of the proposal, verbatim, each with its testable form (the former five hypotheses;
               the daily wind hypothesis becomes part (b) of hypothesis two)
  1-6          the four questions of the proposal, verbatim, each with how it was answered; pointer to the new table
  1-9          definitions of carbon footprint, smart city and carbon-emission hotspot
  3-1          the four questions verbatim; pointer to the new table
  3-3          new paragraph and new Table 3: every difference between the method and the proposal, with its reason;
               Tables 3 to 28 become 4 to 29 (captions, cross-references)
  4-2-13       the short answers to questions two and four answer the proposal wording
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "v2_source"))
sys.path.insert(0, str(HERE))
from docxutil import EN, body_elems, esc, ptext  # noqa: E402
from build_rq12 import map_paragraphs, map_text_numbers, replace_text  # noqa: E402

TITLE_OLD = "همجوشی داده‌های چندوجهی برای تحلیل پیش‌بینانۀ کاهش ردپای کربن در تهران"
TITLE = "همجوشی داده‌های چندوجهی برای تحلیل پیش‌بینانه کاهش ردپای کربن در شهرهای هوشمند: مطالعه موردی تهران"
TITLE_EN_OLD = "Multimodal Data Fusion for Predictive Analysis of Carbon Footprint Reduction in Tehran"
TITLE_EN = ("Multi-Modal Data Fusion for Predictive Analytics of Carbon Footprint Reduction in Smart Cities: "
            "A Case Study of Tehran")
NEW_TABLE_AT = 3                       # the new table follows Table 2 (data options for the target) in 3-3
NEW_BM = "_Reft_proposal"

RPR = '<w:rPr><w:rFonts w:hint="cs"/>{b}<w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
PPR_BODY = '<w:pPr><w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>'
PPR_ITEM = ('<w:pPr><w:pStyle w:val="ListParagraph"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="23"/></w:numPr>'
            '<w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>')
PPR_CELL = '<w:pPr><w:pStyle w:val="a1"/><w:rPr><w:rtl/></w:rPr></w:pPr>'
REF = lambda bm: ("ref", bm)                                                     # noqa: E731
B = lambda t: ("b", t)                                                           # noqa: E731

# ------------------------------------------------------------------------------------------------ chapter 1
MAIN_GOAL = ("طراحی چارچوبی تحلیلی و یکپارچه که داده‌های چندوجهی شهری، شامل ترافیک، آلودگی هوا و مصرف انرژی، را در "
             "یک مدل واحد ادغام کند و با شبکه‌های عصبی گراف و یادگیری تقویتی، مداخلات تطبیقی برای کاهش ردپای کربن "
             "در تهران پیشنهاد دهد.")
GOALS = [
    ("هدف علمی اول:", "توسعه یک چارچوب نوین همجوشی داده‌های چندوجهی با استفاده از شبکه‌های عصبی گراف برای مدل‌سازی "
                      "وابستگی‌های فضایی-زمانی بین حوزه‌های مختلف شهری.",
     "سه شیوۀ همجوشی (زودهنگام، دیرهنگام و دروازه‌ای) برای ترکیب حوزه‌های ترافیک، انرژی و آلودگی ساخته و مقایسه "
     "شدند و نمایش همجوشی‌شده به شبکۀ گراف داده شد (بخش‌های ۳-۴-۱۰ و ۳-۴-۱۱)."),
    ("هدف علمی دوم:", "طراحی و پیاده‌سازی مدل‌های پیش‌بینی مبتنی بر GNN برای شناسایی نقاط داغ انتشار کربن با دقت بالا "
                      "و ارائه تخمین‌های انتشار به ازای هر گره شبکه شهری.",
     "چند گونۀ شبکۀ گراف (نمونه‌گیری و تجمیع همسایگان، کانولوشنی، توجه، و توجه با باد روی یال‌ها) برای پیش‌بینی "
     "کانون‌های احتراق ساخته و با مدل‌های سنتی مکانی سنجیده شدند؛ تخمین انتشار CO₂ هر سلول از سطح دوم سیاهۀ انتشار "
     "می‌آید (بخش‌های ۳-۴-۵ و ۳-۴-۱۱)."),
    ("هدف علمی سوم:", "توسعه عامل یادگیری تقویتی عمیق برای ارائه مداخلات تطبیقی و پویا برای کاهش ردپای کربن.",
     "عامل بهینه‌سازی سیاست مجاور در شبیه‌ساز ماهانه و روزانه آموزش دید و با سیاست‌های ایستای تنظیم‌شده مقایسه شد "
     "(بخش‌های ۳-۴-۱۶ و ۳-۴-۱۷)."),
    ("هدف علمی چهارم:", "ارزیابی و اعتبارسنجی چارچوب پیشنهادی از طریق شبیه‌سازی سناریو‌های مداخله‌ای در محیط شبیه ساز "
                        "ترافیک شهری.",
     "سیاست‌ها در یک شبیه‌ساز کلان ۲۲ منطقه‌ای که از داده‌های همین پژوهش ساخته شد سنجیده شدند (بخش ۳-۴-۱۵)، و "
     "پیش‌بینی‌ها روی مکان‌ها و سالی که هیچ مدلی ندیده بود اعتبارسنجی شدند (بخش ۳-۵)."),
    ("هدف کاربردی اول:", "ارائه بینش‌های سیاستی مبتنی بر داده به شهرداری تهران و سازمان‌های مرتبط برای کاهش انتشار "
                         "گازهای گلخانه‌ای.",
     "کارنامۀ سیاست‌ها و پیوند یافته‌ها با ابزارهای سیاستی تهران و نهادهای مسئول آن‌ها (بخش‌های ۴-۲-۱۲ و ۴-۳-۵)."),
    ("هدف کاربردی دوم:", "نمونه اولیه‌ی داشبورد تصمیم‌یار مبتنی بر سناریو.",
     "نمونۀ اولیۀ داشبوردی که نتایج ۸۰ سناریو را به‌صورت تعاملی نشان می‌دهد (بخش ۴-۳-۵)."),
]
HYP_INTRO = ("فرضیه‌های زیر همان فرضیه‌های طرح تحقیق‌اند. کنار هر کدام صورت آزمون‌پذیر آن آمده است؛ قاعدۀ تصمیم هر "
             "صورت آزمون‌پذیر پیش از دیدن نتایج نوشته شد.")
HYPS = [
    ("فرضیۀ اول:", "همگرایی داده‌های ترافیک، آلودگی و انرژی در یک چارچوب واحد، دقت پیش‌بینی ردپای کربن شهری را نسبت "
                   "به تحلیل‌های تک‌حوزه‌ای به‌طور معناداری افزایش می‌دهد.", "فرضیۀ اول: "),
    ("فرضیۀ دوم:", "شبکه‌های عصبی گراف (GNN) با مدل‌سازی وابستگی‌های فضایی-زمانی بین گره‌های شبکه شهری، روابط پیچیده "
                   "بین داده‌های چندمنبعی را بهتر از مدل‌های سنتی آشکار می‌کنند.", ("فرضیۀ دوم: ", "فرضیۀ سوم: ")),
    ("فرضیۀ سوم:", "یادگیری تقویتی (RL) مداخلات تطبیقی موثرتری نسبت به سیاست‌های ایستا برای کاهش انتشار کربن ارائه "
                   "می‌دهد.", "فرضیۀ چهارم: "),
    ("فرضیۀ چهارم:", "شبیه‌سازی سناریوهای مداخله‌ای پیش از اجرا، امکان ارزیابی اثربخشی راهبردهای کاهش کربن و کاهش ریسک "
                     "سیاست‌گذاری را فراهم می‌کند.", "فرضیۀ پنجم: "),
]
QUESTIONS = [
    ("پرسش اول:", "معماری بهینه برای همجوشی داده‌های غیرهمگن (ترافیک، آلودگی و انرژی) چیست؟"),
    ("پرسش دوم:", "چه مدل‌های پیش‌بینی مبتنی بر GNN قادرند نقاط داغ انتشار کربن در تهران را با دقت بالا شناسایی کنند؟"),
    ("پرسش سوم:", "چگونه می‌توان با استفاده از یادگیری تقویتی، مداخلات تطبیقی برای کاهش ردپای کربن طراحی کرد؟"),
    ("پرسش چهارم:", "چه سیاست‌های شهری می‌توانند بر اساس نتایج این چارچوب به‌صورت عملیاتی پیاده‌سازی شوند؟"),
]
ANSWER_HOW = [
    ("(فرضیۀ اول)", "«بهینه» یعنی معماری‌ای که کانون‌های احتراق را در مکان‌ها و سال‌های ندیده بهتر پیش‌بینی کند؛ سه "
                    "شیوۀ همجوشی روی هفت ترکیب حوزه‌ها سنجیده شد."),
    ("(فرضیۀ دوم)", "نقاط داغ انتشار کربن از راه کانون‌های احتراق، یعنی کانون‌های ستون NO₂ ماهواره‌ای، شناسایی شدند؛ "
                    "«دقت بالا» با امتیاز کانون بیرون از نمونه، در برابر حدس تصادفی و بهترین مدل‌های سنتی مکانی، از جمله "
                    "مدل‌هایی با همان شعاع دید، سنجیده شد."),
    ("(فرضیۀ سوم)", "مداخله‌ها، یعنی محدودیت ورود و افزایش خدمات اتوبوس در ۲۲ منطقه، در یک شبیه‌ساز کلان طراحی و با "
                    "سیاست‌های ایستای تنظیم‌شده مقایسه شدند؛ این اهرم‌ها انتشار حمل‌ونقل جاده‌ای را تغییر می‌دهند."),
    ("(فرضیۀ چهارم)", "سیاست‌ها با شبیه‌سازی پیش از اجرا رتبه‌بندی و با ابزارهای موجود تهران پیوند داده شدند، و برای "
                      "آزمودن فرضیۀ چهارم، ریسک انتخاب آن‌ها نیز سنجیده شد."),
]
CH1_POINTER = [("t", "پرسش‌ها، فرضیه‌ها و اهداف این فصل همان متن طرح تحقیق مصوب‌اند. تفاوت‌های روش با طرح تحقیق و "
                     "دلیل هر کدام در "), REF(NEW_BM), ("t", " (بخش ۳-۳) آمده است.")]
DEFS_BEFORE = [
    ("ردپای کربن.", "در این پژوهش، انتشار مستقیم CO₂ ناشی از احتراق سوخت‌های فسیلی درون محدودۀ مرکزی تهران (دامنۀ یک)؛ "
                    "انتشار ناشی از برق مصرفی (دامنۀ دو) جداگانه گزارش می‌شود، و انتشار نهفته در کالاها و خدمات مصرفی "
                    "در محدودۀ این پژوهش نیست."),
    ("شهر هوشمند.", "شهری که داده‌های پراکندۀ سامانه‌های شهری، ایستگاه‌های پایش و ماهواره‌ها را برای پشتیبانی از "
                    "تصمیم‌های مدیریت شهری یکپارچه می‌کند. در این پژوهش، این مفهوم در یکپارچه‌سازی داده‌های شهری روی "
                    "یک شبکۀ مکانی، پیش‌بینی کانون‌های احتراق و سنجش سیاست‌ها پیش از اجرا با یک داشبورد تصمیم‌یار "
                    "نمود دارد."),
]
DEF_AFTER = ("نقطۀ داغ انتشار کربن.", "سلولی که انتشار احتراق در آن متمرکز است. چون انتشار CO₂ در این مقیاس "
                                      "اندازه‌گیری‌پذیر نیست، نقاط داغ از راه کانون‌های احتراق شناسایی می‌شوند و مقدار "
                                      "CO₂ هر سلول از سیاهۀ انتشار می‌آید.")

# ------------------------------------------------------------------------------------------------ chapter 3
CH3_POINTER = [("t", "این پرسش‌ها همان پرسش‌های طرح تحقیق‌اند. شیوۀ پاسخ به هر کدام در این فصل آمده است و تفاوت‌های "
                     "روش با طرح تحقیق، با دلیل هر کدام، در "), REF(NEW_BM), ("t", " خلاصه شده است. ")]
DIFF_PARA = [B("تفاوت با طرح تحقیق."),
             ("t", " روش این پژوهش در چند جا با طرح تحقیق مصوب تفاوت دارد. بیشتر این تفاوت‌ها از دو چیز آمدند: داده‌ای "
                   "که پاسخ مستقیم به پرسش لازم داشت، مانند نقشۀ اندازه‌گیری‌شدۀ CO₂ در مقیاس کیلومتر، وجود نداشت؛ یا "
                   "سنجش منصفانۀ پرسش‌ها روش دیگری را لازم می‌کرد. "), REF(NEW_BM),
             ("t", " هر تفاوت، دلیل آن و پرسش مربوط را نشان می‌دهد. پرسش‌ها، فرضیه‌ها و اهداف طرح تحقیق بدون تغییر "
                   "ماندند و صورت آزمون‌پذیر هر فرضیه در فصل اول آمده است.")]
CAPTION = "تفاوت روش این پژوهش با طرح تحقیق مصوب و دلیل هر کدام"
HEAD = ["پرسش", "طرح تحقیق", "این پژوهش", "دلیل"]
ROWS = [
    ["اول و دوم", "پیش‌بینی ردپای کربن و شناسایی «نقاط داغ انتشار کربن»",
     "هدف مدل‌ها الگوی مکانی ستون NO₂ ماهواره‌ای است و نقاط داغ از راه کانون‌های احتراق شناسایی می‌شوند؛ مقدار CO₂ "
     "هر سلول از سیاهۀ انتشار می‌آید",
     [("t", "نقشۀ اندازه‌گیری‌شدۀ CO₂ با تفکیک کیلومتری برای تهران وجود ندارد ("), REF("_Reft_co2opts"),
      ("t", ") و سیاهه، اگر هدف باشد، استدلال دوری می‌سازد؛ NO₂ همراه CO₂ از احتراق منتشر می‌شود و جای آن را نشان "
            "می‌دهد")]],
    ["اول و دوم", "گره‌های گراف: نواحی و مناطق شهری تهران؛ خروجی: تخمین انتشار به ازای هر گره",
     "گره‌ها سلول‌های شبکه‌ای حدوداً یک‌کیلومتری‌اند (۲۴۳۶ سلول در دامنه)؛ تخمین انتشار هر سلول از سطح دوم سیاهه "
     "می‌آید و ۲۲ منطقه در شبیه‌ساز و مقایسه‌های منطقه‌ای به کار رفتند",
     "با ۲۲ گره، نمونه برای آموزش مدل گراف و اعتبارسنجی بلوکی مکانی بسیار کم بود؛ شبکۀ کیلومتری هم سیاهه و هم ستون "
     "ماهواره را در خود جا می‌دهد و کانون‌ها را درون هر منطقه نیز نشان می‌دهد"],
    ["اول و دوم", "آموزش و تنظیم ابرپارامترها",
     "ابرپارامترهای همۀ مدل‌ها پیش از اجرا ثابت شدند و جست‌وجو نشدند",
     "تا مقایسۀ مدل‌ها منصفانه بماند و برتری از تنظیم روی همان داده‌ها نیاید؛ با اندازۀ نمونۀ مؤثر حدود ۵ (بخش "
     "۴-۲-۹)، تنظیم ابرپارامتر خطر بیش‌برازش را بیشتر می‌کرد"],
    ["دوم", "مدل GNN با مکانیسم توجه بین‌یالی",
     "مدل اصلی، شبکۀ گراف چندمقیاس با نمونه‌گیری و تجمیع همسایگان است؛ شبکۀ توجه گراف نیز ساخته و سنجیده شد و در "
     "طرح روزانه، با باد روی یال‌ها، مدل پیشنهادی است",
     [("t", "شبکۀ توجه هزینۀ محاسباتی بسیار بیشتری داشت (بخش ۳-۴-۱۱) و در نتایج نیز برتری پایداری بر مدل اصلی نشان "
            "نداد ("), REF("_Reft_sec"), ("t", ")")]],
    ["دوم", "مدل‌سازی وابستگی‌های فضایی-زمانی (فرضیۀ دوم)",
     "افزون بر طرح ماهانه، یک طرح روزانه با باد روی یال‌های گراف ساخته شد",
     "در طرح ماهانه تنها وابستگی مکانی سنجیده می‌شود؛ طرح روزانه بخش زمانی فرضیه را، با جابه‌جایی آلودگی با باد هر روز، "
     "می‌آزماید"],
    ["همه", "تصاویر ماهواره‌ای لندست",
     "ستون NO₂ ابزار تروپومی، روشنایی شبانۀ ویرز، لایۀ جهانی سکونتگاه و بازتحلیل هواشناسی ارا۵–لند",
     [("t", "لندست بازتاب سطح زمین را اندازه می‌گیرد و گازهای جوی را نه؛ محصولات به‌کاررفته هدف و ویژگی‌های شهری را "
            "مستقیم‌تر می‌دهند ("), REF("_Reft_data"), ("t", ")")]],
    ["همه", "حجم ترافیک و شمارش خودروها در معابر اصلی؛ و در نبود شمارش میدانی، برآورد جریان از شبکۀ معابر و تقاضای "
            "شبیه‌سازی‌شده",
     "جریان ترافیک با مدل چهارمرحله‌ای روی شبکۀ معابر نقشۀ باز خیابان برآورد شد (بخش ۳-۴-۴)؛ یعنی همان راه جایگزین "
     "طرح تحقیق",
     "توزیع انتشار جاده‌ای و شبیه‌سازی محدودیت ورود به ماتریس سفر میان مناطق و حجم همۀ معابر نیاز داشت، که شمارش "
     "نقطه‌ای آن را نمی‌دهد"],
    ["سوم و چهارم", "شبیه‌ساز ترافیک استاندارد میکروسکوپیک و چندعامله",
     "شبیه‌ساز کلان ۲۲ منطقه‌ای با گام ماهانه و روزانه، ساخته‌شده از داده‌های همین پژوهش (بخش ۳-۴-۱۵)",
     "عامل یادگیری تقویتی به میلیون‌ها گام شبیه‌سازی نیاز داشت که با شبیه‌ساز خرد در مقیاس کل شهر شدنی نبود؛ داده‌های "
     "واسنجی شبیه‌ساز خرد، مانند شمارش معابر و زمان‌بندی چراغ‌ها، در این پژوهش نبود؛ و اهرم‌های سیاستی تهران، مانند "
     "محدودۀ طرح ترافیک، در سطح منطقه تعریف می‌شوند"],
    ["سوم", "مداخلات تطبیقی برای کاهش ردپای کربن؛ فضای تصمیم: متغیرهای عملیاتی مدیریت ترافیک",
     "اهرم‌ها محدودیت ورود و افزایش خدمات اتوبوس در هر منطقه‌اند و انتشار حمل‌ونقل جاده‌ای را تغییر می‌دهند",
     "مطابق فضای تصمیم طرح تحقیق؛ اهرم‌های انرژی ساختمان، بزرگ‌ترین بخش انتشار، برای پژوهش‌های آینده ماند (فصل پنجم)"],
    ["چهارم", "سیاست‌های شهری قابل پیاده‌سازی عملیاتی",
     "سیاست‌ها با شبیه‌سازی پیش از اجرا رتبه‌بندی و با ابزارهای موجود تهران پیوند داده شدند، و ریسک انتخاب آن‌ها با "
     "ارزش در معرض خطر شرطی سنجیده شد",
     "فرضیۀ چهارم طرح تحقیق کاهش ریسک سیاست‌گذاری با شبیه‌سازی را پیش‌بینی می‌کند و آزمودن آن سنجش ریسک را لازم داشت"],
]

# ------------------------------------------------------------------------------------------------ chapter 4 answers
ANSWER_Q2_OLD = ("شبکۀ گراف از مدل‌های سنتی طرح اصلی بهتر بود، ولی این برتری از شعاع دید بزرگ‌تر آن آمد؛ مدل سنتی "
                 "با همان شعاع دید هم‌سطح آن است.")
ANSWER_Q2 = ("شبکۀ گراف چندمقیاس با سه تا پنج لایه کانون‌های احتراق را با دقت بالا شناسایی کرد (امتیاز کانون حدود ۰٫۸ "
             "در برابر ۰٫۱ حدس تصادفی، و ۸۰ درصد سلول‌های کانون ۱۴۰۴) و از مدل‌های سنتی طرح اصلی بهتر بود؛ ولی این "
             "برتری از شعاع دید بزرگ‌تر آن آمد و مدل سنتی با همان شعاع دید هم‌سطح آن است.")
ANSWER_Q4_OLD = ("انتخاب سیاست با شبیه‌سازی، ده درصد بدترین پیامدها را در هر دو انتقال با بازه‌ای بالای صفر بهتر از "
                 "انتخاب بدون شبیه‌سازی کرد.")
ANSWER_Q4 = ("محدودیت ملایم و پیوستۀ ورود خودروی شخصی به مناطق پرترافیک ۲، ۳ و ۶ بهترین سیاست عملیاتی شبیه‌ساز بود "
             "و با سهمیۀ ورود و قیمت‌گذاری پیمایش‌مبنا اجراپذیر است؛ انتخاب سیاست با شبیه‌سازی نیز ده درصد بدترین "
             "پیامدها را در هر دو انتقال با بازه‌ای بالای صفر بهتر از انتخاب بدون شبیه‌سازی کرد.")


# ------------------------------------------------------------------------------------------------ xml helpers
def run(text, bold=False):
    return f'<w:r>{RPR.format(b="<w:b/><w:bCs/>" if bold else "")}<w:t xml:space="preserve">{esc(text)}</w:t></w:r>'


def ref_field(bm):
    return ('<w:r><w:rPr><w:rtl/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r>'
            f'<w:r><w:rPr><w:rtl/></w:rPr><w:instrText xml:space="preserve"> REF {bm} \\h </w:instrText></w:r>'
            '<w:r><w:rPr><w:rtl/></w:rPr><w:fldChar w:fldCharType="separate"/></w:r>'
            '<w:r><w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr><w:t xml:space="preserve">جدول </w:t></w:r>'
            f'<w:r><w:rPr><w:noProof/><w:rtl/></w:rPr><w:t>⟦N:{bm}⟧</w:t></w:r>'
            '<w:r><w:rPr><w:rtl/></w:rPr><w:fldChar w:fldCharType="end"/></w:r>')


def runs(segs):
    out = []
    for kind, val in segs:
        out.append(ref_field(val) if kind == "ref" else run(val, bold=(kind == "b")))
    return "".join(out)


def para(segs, ppr=PPR_BODY):
    return f"<w:p>{ppr}{runs(segs)}</w:p>"


def cell(segs, pct, head=False):
    shd = '<w:shd w:val="clear" w:color="auto" w:fill="FFD6C1"/>' if head else ""
    if isinstance(segs, str):
        segs = [("b" if head else "t", segs)]
    return (f'<w:tc><w:tcPr><w:tcW w:w="{pct}" w:type="pct"/>{shd}<w:vAlign w:val="center"/></w:tcPr>'
            f"<w:p>{PPR_CELL}{runs(segs)}</w:p></w:tc>")


def table():
    pcts = [500, 1500, 1500, 1500]
    tr_h = '<w:tr><w:trPr><w:cantSplit/><w:tblHeader/><w:jc w:val="center"/></w:trPr>'
    tr = '<w:tr><w:trPr><w:cantSplit/><w:jc w:val="center"/></w:trPr>'
    rows = tr_h + "".join(cell(h, p, head=True) for h, p in zip(HEAD, pcts)) + "</w:tr>"
    for r in ROWS:
        rows += tr + "".join(cell(c, p) for c, p in zip(r, pcts)) + "</w:tr>"
    return ('<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:bidiVisual/><w:tblW w:w="5000" w:type="pct"/>'
            '<w:jc w:val="center"/><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" '
            'w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr><w:tblGrid><w:gridCol w:w="906"/>'
            '<w:gridCol w:w="2718"/><w:gridCol w:w="2718"/><w:gridCol w:w="2718"/></w:tblGrid>' + rows + "</w:tbl>")


def caption(bid):
    return ('<w:p><w:pPr><w:pStyle w:val="CaptionforTables"/><w:rPr><w:rtl/></w:rPr></w:pPr>'
            f'<w:bookmarkStart w:id="{bid}" w:name="{NEW_BM}"/>'
            '<w:r><w:rPr><w:rFonts w:hint="cs"/><w:rtl/></w:rPr><w:t xml:space="preserve">جدول </w:t></w:r>'
            '<w:r><w:rPr><w:rtl/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r>'
            '<w:r><w:rPr><w:rtl/></w:rPr><w:instrText xml:space="preserve"> SEQ جدول \\* ARABIC </w:instrText></w:r>'
            '<w:r><w:rPr><w:rtl/></w:rPr><w:fldChar w:fldCharType="separate"/></w:r>'
            f'<w:r><w:rPr><w:noProof/><w:rtl/></w:rPr><w:t>{NEW_TABLE_AT}</w:t></w:r>'
            '<w:r><w:rPr><w:rtl/></w:rPr><w:fldChar w:fldCharType="end"/></w:r>'
            f'<w:bookmarkEnd w:id="{bid}"/>'
            f'<w:r><w:rPr><w:rFonts w:hint="cs"/><w:rtl/></w:rPr><w:t>- {esc(CAPTION)}</w:t></w:r></w:p>')


def set_first_text(p, text):
    nodes = list(re.finditer(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)", p))
    assert nodes
    out, pos = [], 0
    for k, n in enumerate(nodes):
        out += [p[pos:n.start(2)], esc(text) if k == 0 else ""]
        pos = n.end(2)
    return "".join(out) + p[pos:]


# ------------------------------------------------------------------------------------------------ main
def main(D):
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    assert NEW_BM not in x, "the proposal alignment is already applied"
    E = body_elems(x)
    P = [x[s:e] for s, e, t in E]
    new, before, after = {}, {}, {}

    def one(pred, what, lo=0, hi=None):
        hits = [i for i in range(lo, len(P) if hi is None else hi) if pred(P[i])]
        assert len(hits) == 1, (what, len(hits))
        return hits[0]

    def is_h(p, lv, text):
        return f'w:val="Heading{lv}"' in p and ptext(p).strip() == text

    # ---- 1. table numbers 3.. -> 4.. everywhere in the body (the two lists are rebuilt by tocfix_v2.py)
    def shift(m):
        n = int(m.group("n").translate(EN))
        if m.group("n")[0] in "۰۱۲۳۴۵۶۷۸۹" and n > 60:
            return None
        return str(n + 1) if n >= NEW_TABLE_AT else None
    for i, p in enumerate(P):
        if re.search(r'w:pStyle w:val="(TOC\d|TableofFigures)"', p):
            continue
        q = map_paragraphs(p, lambda par: map_text_numbers(par, r"(جدول)[\s ]*(?P<n>\d+)", shift))
        if q != p:
            new[i] = q

    def cur(i):
        return new.get(i, P[i])

    # ---- 2. cover and English cover
    k = one(lambda p: ptext(p).strip() == "دانشكدۀ مهندسي عمران", "faculty", 0, 30)
    new[k] = set_first_text(cur(k), "دانشکدۀ مهندسی صنایع")
    k = one(lambda p: ptext(p).startswith("در رشته مهندسي عمران"), "field", 0, 30)
    new[k] = set_first_text(cur(k), "در رشتۀ مهندسی صنایع گرایش سیستم‌های اطلاعاتی")
    k = one(lambda p: ptext(p).strip() == TITLE_OLD, "title", 0, 30)
    new[k] = set_first_text(cur(k), TITLE)
    k = one(lambda p: ptext(p).strip() == TITLE_EN_OLD, "English title")
    new[k] = set_first_text(cur(k), TITLE_EN)
    k = one(lambda p: ptext(p).strip() == "School of Civil Engineering", "English faculty")
    new[k] = set_first_text(cur(k), "School of Industrial Engineering")
    k = one(lambda p: "Degree of Master of Science in -------" in ptext(p), "English degree")
    new[k] = replace_text(cur(k), "Master of Science in -------", "Master of Science in Industrial Engineering "
                                                                  "(Information Systems)")

    # ---- 3. chapter 1
    i_g = one(lambda p: is_h(p, 3, "هدف اصلی پژوهش"), "main goal heading")
    assert ptext(P[i_g + 1]).startswith("ساخت و ارزیابی چارچوبی یکپارچه")
    new[i_g + 1] = para([("t", MAIN_GOAL)])
    i_sub = one(lambda p: is_h(p, 3, "اهداف فرعی پژوهش"), "sub-goals heading")
    i_hyp = one(lambda p: is_h(p, 2, "فرضیات پژوهش"), "hypotheses heading")
    i_q = one(lambda p: is_h(p, 2, "سوالات پژوهش"), "questions heading")
    i_scope = one(lambda p: is_h(p, 2, "محدودۀ پژوهش"), "scope heading")
    old_goals = list(range(i_sub + 1, i_hyp))
    old_hyps = list(range(i_hyp + 1, i_q))
    old_qs = list(range(i_q + 1, i_scope))
    assert len(old_goals) == 6 and len(old_hyps) == 5 and len(old_qs) == 4
    assert all("ListParagraph" in P[i] for i in old_goals + old_hyps + old_qs)
    new[old_goals[0]] = "".join(para([B(a), ("t", " " + b + " "), B("در این پژوهش:"), ("t", " " + c)], PPR_ITEM)
                                for a, b, c in GOALS)
    for i in old_goals[1:]:
        new[i] = ""
    old_h = {ptext(P[i]).split(":")[0] + ": ": ptext(P[i]).split(": ", 1)[1] for i in old_hyps}
    blocks = [para([("t", HYP_INTRO)])]
    for label, text, olds in HYPS:
        if isinstance(olds, str):
            test = [("t", " " + old_h[olds])]
        else:
            test = [("t", " (الف) " + old_h[olds[0]].rstrip(".") + "؛ (ب) " + old_h[olds[1]])]
        blocks.append(para([B(label), ("t", " " + text + " "), B("صورت آزمون‌پذیر:")] + test, PPR_ITEM))
    new[old_hyps[0]] = "".join(blocks)
    for i in old_hyps[1:]:
        new[i] = ""
    new[old_qs[0]] = "".join(para([B(a), ("t", " " + b + " " + h + " "), B("شیوۀ پاسخ:"), ("t", " " + how)], PPR_ITEM)
                             for (a, b), (h, how) in zip(QUESTIONS, ANSWER_HOW)) + para(CH1_POINTER)
    for i in old_qs[1:]:
        new[i] = ""
    k = one(lambda p: ptext(p).startswith("کانون احتراق. در این پژوهش"), "definition of hotspot")
    before[k] = "".join(para([B(a), ("t", " " + b)]) for a, b in DEFS_BEFORE)
    after[k] = para([B(DEF_AFTER[0]), ("t", " " + DEF_AFTER[1])])

    # ---- 4. chapter 3: questions in 3-1, pointer, new paragraph and table in 3-3
    i_ch3 = one(lambda p: is_h(p, 1, "روش پژوهش"), "chapter 3")
    k = one(lambda p: ptext(p).strip() == "پژوهش به چهار پرسش پاسخ می‌دهد:", "3-1 list intro", i_ch3)
    new[k] = replace_text(cur(k), "به چهار پرسش پاسخ", "به چهار پرسش طرح تحقیق پاسخ")
    items = list(range(k + 1, k + 5))
    assert [ptext(P[i]).split(":")[0] for i in items] == ["پرسش اول", "پرسش دوم", "پرسش سوم", "پرسش چهارم"]
    ppr3 = re.search(r"<w:pPr>.*?</w:pPr>", P[items[0]], flags=re.S).group(0)
    for i, (a, b) in zip(items, QUESTIONS):
        new[i] = para([B(a), ("t", " " + b)], ppr3)
    k = items[-1] + 1
    assert ptext(P[k]).startswith("پاسخ هر پرسش از مقایسۀ کمّی")
    a = cur(k).index("</w:pPr>") + len("</w:pPr>")
    new[k] = cur(k)[:a] + runs(CH3_POINTER) + cur(k)[a:]
    i_steps = one(lambda p: is_h(p, 2, "گام‌های انجام پژوهش"), "3-4 heading", i_ch3)
    assert ptext(P[i_steps - 1]).startswith("انتخاب شبیه‌سازی و یادگیری تقویتی")
    bid = max(int(b) for b in re.findall(r'w:bookmarkStart w:id="(\d+)"', x)) + 1
    before[i_steps] = (para(DIFF_PARA) + caption(bid) + table()
                       + '<w:p><w:pPr><w:rPr><w:rtl/></w:rPr></w:pPr></w:p>')

    # ---- 5. chapter 4: short answers
    k = one(lambda p: ptext(p).startswith("پرسش دوم: شبکۀ گراف از مدل‌های سنتی طرح اصلی بهتر بود"), "answer 2")
    new[k] = replace_text(cur(k), ANSWER_Q2_OLD, ANSWER_Q2)
    k = one(lambda p: ptext(p).startswith("پرسش چهارم: انتخاب سیاست با شبیه‌سازی"), "answer 4")
    new[k] = replace_text(cur(k), ANSWER_Q4_OLD, ANSWER_Q4)

    # ---- assemble, then the numbers of the cross-references
    parts, pos = [], 0
    for k, (s, e, t) in enumerate(E):
        parts += [x[pos:s], before.get(k, ""), new.get(k, P[k]), after.get(k, "")]
        pos = e
    x = "".join(parts) + x[pos:]

    def number_of(bm):
        m = re.search(rf'<w:bookmarkStart w:id="\d+" w:name="{bm}"/>', x)
        p0 = max(x.rfind("<w:p ", 0, m.start()), x.rfind("<w:p>", 0, m.start()))
        return re.match(r"جدول (\d+)-", ptext(x[p0:x.index("</w:p>", m.start())])).group(1)
    x = re.sub(r"⟦N:([^⟧]+)⟧", lambda m: number_of(m.group(1)), x)
    assert "⟦" not in x
    caps = [re.match(r"جدول (\d+)-", ptext(m.group(0))).group(1) for m in re.finditer(r"<w:p[ >].*?</w:p>", x, flags=re.S)
            if 'w:pStyle w:val="CaptionforTables"' in m.group(0) and ptext(m.group(0)).startswith("جدول ")]
    assert caps == [str(n) for n in range(1, len(caps) + 1)], caps
    DOC.write_text(x, encoding="utf-8")

    # ---- running header: cached result of STYLEREF of the title style
    for h in (D / "word").glob("header*.xml"):
        t = h.read_text(encoding="utf-8")
        if TITLE_OLD in "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", t)):
            h.write_text(replace_text(t, TITLE_OLD, TITLE), encoding="utf-8")
    print("tables:", len(caps), "edited:", len(new), "inserted before/after:", len(before), len(after))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
