# -*- coding: utf-8 -*-
"""Step 17a: content asked for by the university guide, and the smart-city framing (main thesis only).

  python apply_guide_content.py <unpacked thesis_v2_chapters_1-5.docx> <references_notes_v2.md> <references_v2.ris>

Run after apply_no_hamza.py (step 16) and before apply_guide_format.py (step 17b). New text has no "ۀ" and no "ه‌ی".

  Chapter 1  shorter, without citations (the guide: about five pages, no references): the smart-city framing in the
             scope paragraph and in "importance"; shorter "in this research" notes of the objectives and "how answered"
             notes of the questions; the scope paragraphs without details that chapter 3 gives; the method in one
             paragraph; a new section "مراحل پژوهش" (the guide asks for the steps, titles only); the definitions
             without citations (refs [1]-[4] stay cited in chapter 2); the thesis structure with eleven review areas.
  Abstract   Persian and English, at most 300 words; keyword "شبیه‌سازی سیاست" -> "شهر هوشمند" (policy simulation ->
             smart city). Every number of the abstract stays as it was.
  Chapter 2  "شهر هوشمند" in the theory section (2-2), one sentence on data fusion in smart cities, a new subsection
             2-3-11 "شهر هوشمند، رایانش شهری و همزاد دیجیتال" (Tehran becomes 2-3-12), two rows in table 1, the review
             areas ten -> eleven, and one sentence in the conclusion (2-4). Ten new references, all checked on Crossref
             by DOI (see NEW_REFS).
  Chapter 5  title "جمع‌بندی و پیشنهادها" (the guide's name), the three smart-city layers in 5-1 and the first innovation,
             "پیشنهاداتی" -> "پیشنهادهایی".
  Front      the guide's order: cover, inner title page (with the advisors, to fill), bismillah, dedication,
             acknowledgements, jury approval (new, from the university template), originality, licence, abstract, lists;
             abjad page letters start at the dedication. New list of abbreviations after the list of tables, with its
             table-of-contents entry. English cover page (without advisors) after the English inner title page.
  Refs       citations and the reference list renumbered by first citation (IEEE), footnote ids in document order;
             references_notes_v2.md and references_v2.ris follow the new numbers.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "v2_source"))
sys.path.insert(0, str(HERE))
from docxutil import body_elems, esc, ptext  # noqa: E402
from build_rq12 import replace_text  # noqa: E402
from apply_guide_format import spacing  # noqa: E402

EN = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
RPR = '<w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
RPRB = '<w:rPr><w:rFonts w:hint="cs"/><w:b/><w:bCs/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
PPR = '<w:pPr><w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>'
PB = '<w:p><w:pPr><w:rPr><w:rtl/></w:rPr></w:pPr><w:r><w:rPr><w:rtl/></w:rPr><w:br w:type="page"/></w:r></w:p>'
NBSP = " "

# ---------------------------------------------------------------- new references (temporary numbers 171-180)
NEW_REFS = [  # (number, IEEE entry, DOI, RIS type)
    (171, 'A. Caragliu, C. Del Bo, and P. Nijkamp, "Smart cities in Europe," Journal of Urban Technology, vol. 18, '
          'no. 2, pp. 65–82, 2011.', "10.1080/10630732.2011.601117", "JOUR"),
    (172, 'M. Batty, K. W. Axhausen, F. Giannotti, A. Pozdnoukhov, A. Bazzani, M. Wachowicz, G. Ouzounis, and '
          'Y. Portugali, "Smart cities of the future," The European Physical Journal Special Topics, vol. 214, no. 1, '
          'pp. 481–518, 2012.', "10.1140/epjst/e2012-01703-3", "JOUR"),
    (173, 'Y. Zheng, L. Capra, O. Wolfson, and H. Yang, "Urban computing: Concepts, methodologies, and applications," '
          'ACM Transactions on Intelligent Systems and Technology, vol. 5, no. 3, Art. no. 38, 2014.',
     "10.1145/2629592", "JOUR"),
    (174, 'S. E. Bibri and J. Krogstie, "Smart sustainable cities of the future: An extensive interdisciplinary '
          'literature review," Sustainable Cities and Society, vol. 31, pp. 183–212, 2017.',
     "10.1016/j.scs.2017.02.016", "JOUR"),
    (175, 'H. Ahvenniemi, A. Huovila, I. Pinto-Seppä, and M. Airaksinen, "What are the differences between '
          'sustainable and smart cities?," Cities, vol. 60, pp. 234–245, 2017.', "10.1016/j.cities.2016.09.009", "JOUR"),
    (176, 'B. P. L. Lau, S. H. Marakkalage, Y. Zhou, N. U. Hassan, C. Yuen, M. Zhang, and U.-X. Tan, "A survey of '
          'data fusion in smart city applications," Information Fusion, vol. 52, pp. 357–374, 2019.',
     "10.1016/j.inffus.2019.05.004", "JOUR"),
    (177, 'Y. Zheng, F. Liu, and H.-P. Hsieh, "U-Air: When urban air quality inference meets big data," in Proc. 19th '
          'ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining, 2013, pp. 1436–1444.',
     "10.1145/2487575.2488188", "CONF"),
    (178, 'R. Kitchin, "The real-time city? Big data and smart urbanism," GeoJournal, vol. 79, no. 1, pp. 1–14, 2014.',
     "10.1007/s10708-013-9516-8", "JOUR"),
    (179, 'R. Kitchin, T. P. Lauriault, and G. McArdle, "Knowing and governing cities through urban indicators, city '
          'benchmarking and real-time dashboards," Regional Studies, Regional Science, vol. 2, no. 1, pp. 6–28, 2015.',
     "10.1080/21681376.2014.983149", "JOUR"),
    (180, 'M. Batty, "Digital twins," Environment and Planning B: Urban Analytics and City Science, vol. 45, no. 5, '
          'pp. 817–820, 2018.', "10.1177/2399808318796416", "JOUR"),
]
WHY = {  # why each reference was added (references_notes_v2.md)
    171: "تعریف شهر هوشمند و پیوند ویژگی‌های آن با ثروت شهری (۲-۲، ۲-۳-۱۱).",
    172: "تعریف فنی شهر هوشمند و دستور کار پژوهشی آن (۲-۲، ۲-۳-۱۱).",
    173: "رایانش شهری: یکپارچه‌سازی و تحلیل داده‌های ناهمگن شهری، و چهار لایه آن (۲-۲، ۲-۳-۱۱).",
    174: "شهر هوشمند پایدار و پایداری محیطی به‌عنوان هدف شهر هوشمند (۲-۲، ۲-۳-۱۱).",
    175: "کمبود شاخص‌های محیطی در چارچوب‌های ارزیابی شهر هوشمند (۲-۲، ۲-۳-۱۱، جدول ۱).",
    176: "مرور همجوشی داده در کاربردهای شهر هوشمند (۲-۲، ۲-۳-۱۱).",
    177: "یو-ایر: استنباط کیفیت هوای شهر از داده‌های ناهمگن شهری، نزدیک‌ترین کار شهر هوشمند به لایه پیش‌بینی (۲-۳-۱۱، جدول ۱).",
    178: "شهر بی‌درنگ و نقد آن (۲-۳-۱۱).",
    179: "شاخص‌ها و داشبوردهای شهری و محدودیت‌های آن‌ها؛ پشتوانه این جمله که داده‌های شهری بیشتر برای پایش و نمایش به کار رفته‌اند (۲-۳-۱۱، ۲-۴).",
    180: "همزاد دیجیتال شهر (۲-۳-۱۱).",
}

# ---------------------------------------------------------------- texts (** bold **, ⟦fn:Latin⟧ footnote)
THEORY_SMART = (
    "**شهر هوشمند.** شهر هوشمند⟦fn:Smart city⟧ را شهری دانسته‌اند که سرمایه‌گذاری در سرمایه انسانی و اجتماعی و در "
    "زیرساخت‌های حمل‌ونقل و فناوری اطلاعات و ارتباطات را، با مدیریت خردمندانه منابع طبیعی و حکمرانی مشارکتی، به رشد "
    "اقتصادی پایدار و کیفیت زندگی بالاتر پیوند می‌دهد [۱۷۱]. در نگاهی فنی‌تر، شهر هوشمند شهری است که فناوری اطلاعات "
    "و ارتباطات با زیرساخت‌های سنتی آن درآمیخته و با فناوری‌های دیجیتال تازه هماهنگ و یکپارچه می‌شود [۱۷۲]. "
    "رایانش شهری⟦fn:Urban computing⟧ فرایند گردآوری، یکپارچه‌سازی و تحلیل داده‌های بزرگ و ناهمگنی است که حسگرها، "
    "دستگاه‌ها، وسایل نقلیه، ساختمان‌ها و مردم در شهر پدید می‌آورند، برای رویارویی با مسائلی مانند آلودگی هوا، مصرف "
    "انرژی و ترافیک؛ چارچوب آن چهار لایه دارد: سنجش و گردآوری داده، مدیریت داده، تحلیل داده و ارائه خدمت [۱۷۳]. "
    "پایداری محیطی، از جمله کاهش انتشار، از هدف‌هایی است که پژوهشگران برای شهر هوشمند برمی‌شمارند [۱۷۴]، هرچند "
    "چارچوب‌های ارزیابی شهر هوشمند کمتر به آن پرداخته‌اند [۱۷۵]. این پژوهش را می‌توان در سه لایه شهر هوشمند دید: لایه "
    "داده، که داده‌های ناهمگن شهری را روی یک شبکه مکانی یکپارچه می‌کند؛ لایه پیش‌بینی، که کانون‌های احتراق را پیش‌بینی "
    "می‌کند؛ و لایه تصمیم، که سیاست‌ها را پیش از اجرا در یک شبیه‌ساز می‌سنجد."
)
FUSION_OLD = "روش‌های جدیدتر نمایش هر حوزه را درون مدل و با وزن‌های آموخته‌شده ترکیب می‌کنند [۶]."
FUSION_NEW = (FUSION_OLD + " در شهر هوشمند نیز همجوشی داده‌ها در کاربردهای گوناگون به کار رفته و از چند دیدگاه "
              "دسته‌بندی شده است [۱۷۶].")
SMART_HEAD = "شهر هوشمند، رایانش شهری و همزاد دیجیتال"
SMART_PARAS = [
    "کاراگلیو⟦fn:Caragliu et al.⟧ و همکاران (۲۰۱۱) با داده‌های پایگاه آماری شهرهای اروپا⟦fn:Urban Audit⟧ نشان دادند "
    "که حضور طبقه خلاق، کیفیت محیط شهری و توجه به آن، سطح آموزش، و دسترسی به فناوری اطلاعات و ارتباطات و به‌کارگیری آن "
    "در اداره شهر با ثروت شهری همبستگی مثبت دارند [۱۷۱]. بتی⟦fn:Batty et al.⟧ و همکاران (۲۰۱۲) دستور کاری پژوهشی برای "
    "شهرهای هوشمند آینده پیشنهاد کردند که در آن داده‌های تازه شهری با مدل‌ها و روش‌های تحلیل در مقیاس‌های مکانی و زمانی "
    "گوناگون، با پشتیبانی از تصمیم و با شیوه‌های تازه حکمرانی شهری پیوند می‌خورند [۱۷۲].",
    "ژنگ⟦fn:Zheng, Liu and Hsieh⟧، لیو و هسیه (۲۰۱۳) در روشی به نام یو-ایر⟦fn:U-Air⟧، کیفیت هوای بی‌درنگ و ریزدانه "
    "سراسر شهر را از داده‌های چند ایستگاه پایش و داده‌های شهری دیگر، یعنی هواشناسی، جریان ترافیک، جابه‌جایی مردم، "
    "ساختار شبکه معابر و نقاط مورد علاقه، استنباط کردند. روش آن‌ها یادگیری نیمه‌نظارتی با چارچوب هم‌آموزی⟦fn:Co-training⟧ "
    "و دو دسته‌بند جداگانه بود: یک دسته‌بند مکانی و یک دسته‌بند زمانی. در پکن و شانگهای، این روش از چهار دسته روش پایه "
    "بهتر بود [۱۷۷]. ژنگ⟦fn:Zheng, Capra, Wolfson and Yang⟧ و همکاران (۲۰۱۴) در مروری بر رایانش شهری، استنباط کیفیت "
    "هوا را از کاربردهای آن در حوزه محیط زیست برشمردند و محاسبه با داده‌های ناهمگن، یعنی ترکیب دانش داده‌های حوزه‌های "
    "گوناگون، را از چالش‌های اصلی آن دانستند [۱۷۳].",
    "کیچین⟦fn:Kitchin⟧ (۲۰۱۴) شهر بی‌درنگ را بررسی کرد: شهری که با جریان پیوسته داده‌های بزرگ از حسگرها، دوربین‌ها و "
    "تلفن‌های همراه پایش و اداره می‌شود. او چند نگرانی درباره این رویکرد برشمرد: سیاست‌ورزی در داده‌های بزرگ شهری، "
    "حکمرانی فن‌سالارانه، شرکتی شدن حکمرانی شهری و قفل شدن در فناوری‌های خاص، شهرهای پرخطا، شکننده و نفوذپذیر، و نظارت "
    "فراگیر بر شهروندان [۱۷۸]. کیچین، لوریو⟦fn:Kitchin, Lauriault and McArdle⟧ و مک‌آردل (۲۰۱۵) شاخص‌های شهری، مقایسه "
    "شهرها با یکدیگر و داشبوردهای بی‌درنگ را به‌عنوان ابزارهای شناخت و اداره شهر بررسی کردند و محدودیت‌های آن‌ها را "
    "برشمردند، از جمله این فرض که داده شهر را بی‌طرفانه بازمی‌نماید، نگاه بخشی و ساده‌شده به مسائل پیچیده شهری، و "
    "وابستگی به کیفیت داده [۱۷۹].",
    "آونیمی⟦fn:Ahvenniemi et al.⟧ و همکاران (۲۰۱۷) شانزده چارچوب ارزیابی، هشت چارچوب پایداری شهری و هشت چارچوب شهر "
    "هوشمند، را مقایسه کردند. چارچوب‌های شهر هوشمند بر فناوری‌های نو و «هوشمندی» تأکید بسیار بیشتری داشتند و شاخص‌های "
    "محیطی در آن‌ها کم بود؛ نویسندگان پیشنهاد کردند به‌جای «شهر هوشمند»، از «شهر هوشمند پایدار» سخن گفته شود [۱۷۵]. "
    "بیبری⟦fn:Bibri and Krogstie⟧ و کروگستی (۲۰۱۷) در مروری گسترده و میان‌رشته‌ای، پیوند شهر هوشمند و شهر پایدار را "
    "بررسی کردند و سهم فناوری اطلاعات و ارتباطات و داده‌های بزرگ در پایداری شهر را هنوز نیازمند پژوهش دانستند [۱۷۴].",
    "بتی⟦fn:Batty⟧ (۲۰۱۸) همزاد دیجیتال⟦fn:Digital twin⟧ را تصویر آینه‌ای یک فرایند فیزیکی دانست که در کنار آن فرایند و "
    "در حالت آرمانی هم‌زمان با آن کار می‌کند، و تردید کرد که بتوان همزادی کامل برای یک شهر ساخت [۱۸۰]. "
    "لاو⟦fn:Lau et al.⟧ و همکاران (۲۰۱۹) کاربردهای همجوشی داده را در حوزه‌های گوناگون شهر هوشمند مرور کردند و برای "
    "ارزیابی آن‌ها دسته‌بندی‌ای از چند دیدگاه پیشنهاد کردند [۱۷۶]. فدراسیون همزادهای دیجیتال لی و همکاران (۲۰۲۶) در "
    "بخش ۲-۳-۱۰ مرور شد [۱۴۱].",
    "کارهای این حوزه هدف شهر هوشمند را یکپارچه کردن داده‌های ناهمگن شهری برای پشتیبانی از تصمیم می‌دانند [۱۷۳]، [۱۷۶] "
    "و پایداری محیطی را از هدف‌های آن برمی‌شمارند [۱۷۴]، ولی چارچوب‌های ارزیابی شهر هوشمند کمتر به محیط زیست "
    "پرداخته‌اند [۱۷۵]. داده‌های بی‌درنگ شهری بیشتر برای پایش و نمایش، مانند شاخص‌ها و داشبوردها، به کار رفته‌اند و خود "
    "این کاربرد نیز نقدهایی دارد [۱۷۸]، [۱۷۹]. همزادهای دیجیتال شهری بیشتر در سطح مفهوم و معماری پیشنهاد شده‌اند [۱۴۱]، "
    "[۱۸۰]. نزدیک‌ترین کار به لایه پیش‌بینی این پژوهش، یو-ایر، کیفیت هوا را از داده‌های ناهمگن شهری استنباط کرد، ولی "
    "هدف آن رده کیفیت هوای سطح زمین بود، نه جای احتراق، و پیش‌بینی آن به آزمودن سیاست پیوند داده نشد [۱۷۷]. در کارهای "
    "مرورشده، کاری دیده نشد که لایه‌های داده، پیش‌بینی و تصمیم شهر هوشمند را برای کاهش انتشار کربن در یک چارچوب کنار "
    "هم بگذارد و سیاست‌ها را پیش از اجرا بسنجد.",
]
TABLE1_ROWS = [  # after the row of reference [140]; cells: author-year (with citation), title, venue, aim, result, note
    ("ژنگ و همکاران، ۲۰۱۳ [۱۷۷]", "یو-ایر: استنباط کیفیت هوای شهری با داده‌های بزرگ", "همایش کشف دانش و داده‌کاوی",
     "استنباط کیفیت هوای ریزدانه شهر از داده‌های ناهمگن", "بهتر از چهار دسته روش پایه در پکن و شانگهای",
     "هدف کیفیت هوای سطح زمین؛ بی‌پیوند با سیاست"),
    ("آونیمی و همکاران، ۲۰۱۷ [۱۷۵]", "تفاوت شهرهای پایدار و هوشمند چیست؟", "شهرها",
     "مقایسه چارچوب‌های ارزیابی شهر هوشمند و پایدار", "کمبود شاخص‌های محیطی در چارچوب‌های شهر هوشمند",
     "پیشنهاد مفهوم شهر هوشمند پایدار"),
]
AREAS_OLD = "این فصل پژوهش‌های پیشین را در ده حوزه مرور می‌کند."
AREAS_NEW = "این فصل پژوهش‌های پیشین را در یازده حوزه مرور می‌کند."
ELEVEN_OLD = "سپس پژوهش‌هایی که درباره تهران انجام شده‌اند مرور می‌شوند."
ELEVEN_NEW = ("حوزه یازدهم، شهر هوشمند، رایانش شهری و همزاد دیجیتال، این دو لایه را در چارچوب شهر هوشمند کنار هم "
              "می‌گذارد. " + ELEVEN_OLD)
SECTIONS_OLD = "مقالات در ده حوزه موضوعی و یک بخش ویژه تهران دسته‌بندی شده‌اند."
SECTIONS_NEW = "مقالات در یازده حوزه موضوعی و یک بخش ویژه تهران دسته‌بندی شده‌اند."
GAPS_OLD = "در کارهای مرورشده، این پرسش‌ها با هم پاسخ داده نشده‌اند."
GAPS_NEW = (GAPS_OLD + " از نگاه شهر هوشمند، پاسخ هم‌زمان به این پرسش‌ها یعنی کنار هم گذاشتن لایه‌های داده، پیش‌بینی و "
            "تصمیم؛ در کارهای مرورشده شهر هوشمند، داده‌های شهری بیشتر برای پایش و نمایش به کار رفته‌اند [۱۷۹] و پیوند "
            "پیش‌بینی جای احتراق با آزمودن سیاست دیده نشد.")

CH1 = {  # paragraph start -> new text
    "این پژوهش در حوزه مدل‌سازی داده‌محور محیط شهری قرار دارد":
        "این پژوهش در حوزه شهر هوشمند و مدل‌سازی داده‌محور محیط شهری قرار دارد و سه لایه شهر هوشمند را به هم پیوند "
        "می‌دهد: لایه داده، که داده‌های ناهمگن ترافیک، انرژی و آلودگی را روی یک شبکه مکانی یکپارچه می‌کند و از آن‌ها "
        "سیاهه انتشار و مدل ترافیک شهر را می‌سازد؛ لایه پیش‌بینی، که الگوی مکانی احتراق را با یادگیری ماشین پیش‌بینی "
        "می‌کند؛ و لایه تصمیم، که سیاست‌های کاهش انتشار را پیش از اجرا در یک شبیه‌ساز می‌سنجد. محدوده کار، شهر تهران "
        "در سال‌های ۱۴۰۲ تا ۱۴۰۴ و بخش‌های حمل‌ونقل جاده‌ای و انرژی است.",
    "مرور پژوهش‌های پیشین در فصل دوم نشان می‌دهد":
        "مرور پژوهش‌های پیشین در فصل دوم نشان می‌دهد که مدل‌های یادگیری ماشین برای نقشه کربن شهری بیشتر یک محصول "
        "مدل‌شده را بازتولید کرده‌اند، برتری مدل‌های گراف بیشتر در برابر رقیب‌هایی با همسایگی کوچک‌تر گزارش شده، و "
        "ارزیابی با تقسیم تصادفی دقت را بیش از واقع نشان داده است. در سوی تصمیم، یادگیری تقویتی در حمل‌ونقل کمتر برای "
        "محدودیت ورود مناطق با بودجه سالانه به کار رفته و برتری آن کمتر در برابر سیاست‌های ایستای خوب‌تنظیم‌شده سنجیده "
        "شده است. در کارهای شهر هوشمند نیز داده‌های شهری بیشتر برای پایش و نمایش به کار رفته‌اند و پیوند پیش‌بینی جای "
        "احتراق با آزمودن سیاست دیده نشد. برای تهران، که بیشترین ستون NO₂ را در میان شهرهای بزرگ دارد، الگوی "
        "یک‌کیلومتری احتراق از داده‌های محلی مدل نشده و طرح‌های ترافیکی تنها برای چند سناریوی ازپیش‌تعیین‌شده ارزیابی "
        "شده‌اند.",
    "**محدوده مکانی و زمانی.**":
        "**محدوده مکانی و زمانی.** محدوده مطالعه سه شهرستان تهران، ری و شمیرانات با ۲۲ منطقه شهرداری است و واحد "
        "تحلیل، سلولی حدوداً ۰٫۷۵ در ۰٫۹۳ کیلومتری در یک ماه است. سال‌های ۱۴۰۲ و ۱۴۰۳ دوره توسعه و سال ۱۴۰۴ دوره ارزیابی "
        "نهایی پرسش‌های اول و دوم است. پرسش‌های سوم و چهارم با آموزش روی یکی از دو سال توسعه و آزمون روی دیگری ارزیابی "
        "شدند، زیرا شبیه‌ساز از سیاهه ساخته می‌شود و برای ۱۴۰۴ سیاهه‌ای ساخته نشد.",
    "**محدوده موضوعی.**":
        "**محدوده موضوعی.** سیاهه انتشار مستقیم حمل‌ونقل جاده‌ای، ساختمان‌های مسکونی و تجاری، صنعت و نیروگاه‌ها را در "
        "بر دارد و انتشار ناشی از برق مصرفی جداگانه گزارش می‌شود. هدف مدل‌ها الگوی مکانی ستون NO₂ است، نه مقدار CO₂؛ "
        "مقدار CO₂ از سیاهه می‌آید. اهرم سیاستی شبیه‌ساز، محدودیت ورود خودروی شخصی به هر منطقه تا ۳۰ درصد با بودجه "
        "سالانه‌ای برابر ۳۰ روز محدودیت کامل است. اندازه‌گیری مستقیم CO₂، اثر مطلق بر سلامت، هزینه اجرا و مقبولیت "
        "اجتماعی سیاست‌ها و اثرهای بلندمدت بیرون از محدوده پژوهش‌اند.",
    "**مفروضات و محدودیت‌ها.**":
        "**مفروضات و محدودیت‌ها.** سیاهه و داده‌های ترافیک ۱۴۰۴ هنوز منتشر نشده بود و مقادیر ۱۴۰۳ جای آن‌ها نشست، و "
        "پارامترهای رفتاری شبیه‌ساز از ادبیات، با توزیع‌های عدم قطعیت، گرفته شدند. محدودیت‌های پژوهش در بخش ۵-۴ آمده‌اند.",
    "این پژوهش کمّی و محاسباتی است":
        "این پژوهش کمّی و محاسباتی است و تنها بر داده‌های ثانویه، یعنی داده‌های ماهواره‌ای، هواشناسی، آمار انرژی و "
        "حمل‌ونقل و ایستگاه‌های پایش کیفیت هوا، تکیه دارد. داده‌ها روی یک شبکه یک‌کیلومتری یکپارچه شدند و از آن‌ها سیاهه "
        "انتشار و مدل ترافیک تهران ساخته شد. مدل‌های همجوشی و شبکه‌های عصبی گراف الگوی ستون NO₂ را پیش‌بینی کردند و "
        "با اعتبارسنجی بلوکی مکانی و روی سال کنارگذاشته ۱۴۰۴ با مدل‌های سنتی مقایسه شدند. سپس مدل گراف به‌عنوان مدل "
        "مواجهه در شبیه‌ساز ۲۲ منطقه‌ای قرار گرفت و عامل یادگیری تقویتی، که از بهترین سیاست ایستا آغاز می‌کند، با "
        "سیاست‌های ایستای تنظیم‌شده مقایسه شد. قاعده مقایسه‌های اصلی پیش از دیدن نتایج نوشته شد و بررسی‌های تکمیلی پس "
        "از نتایج انجام شدند؛ طرح نهایی عامل پس از دو نسخه پیشین (پیوست ب) و تنها با سال آموزش انتخاب شد.",
    "**شهر هوشمند.** شهری که داده‌های پراکنده":
        "**شهر هوشمند.** شهری که داده‌های پراکنده سامانه‌های شهری، ایستگاه‌های پایش و ماهواره‌ها را برای پشتیبانی از "
        "تصمیم‌های مدیریت شهری یکپارچه می‌کند.",
    "این پایان‌نامه از پنج فصل تشکیل شده است.":
        "این پایان‌نامه از پنج فصل تشکیل شده است. فصل دوم پژوهش‌های پیشین را در یازده حوزه، از NO₂ ماهواره‌ای و "
        "سیاهه‌های انتشار تا یادگیری تقویتی، شبیه‌سازی سیاست و شهر هوشمند، مرور می‌کند و شکاف‌های پژوهشی را برمی‌شمارد. "
        "فصل سوم روش پژوهش را شرح می‌دهد. فصل چهارم یافته‌های هر چهار پرسش را ارائه و تفسیر می‌کند، و فصل پنجم "
        "جمع‌بندی، نوآوری‌ها، محدودیت‌ها و پیشنهادهایی برای پژوهش‌های آینده را در بر دارد.",
}
# objectives and questions: the approved proposal text stays, the note after it is shorter
OBJ = {
    "**هدف علمی اول:**": "**در این پژوهش:** سه شیوه همجوشی (زودهنگام، دیرهنگام و دروازه‌ای) ساخته و مقایسه شدند "
                         "(بخش‌های ۳-۴-۱۰ و ۳-۴-۱۱).",
    "**هدف علمی دوم:**": "**در این پژوهش:** چند گونه شبکه گراف با مدل‌های سنتی مکانی سنجیده شدند؛ تخمین CO₂ هر سلول "
                         "از سیاهه انتشار می‌آید (بخش‌های ۳-۴-۵ و ۳-۴-۱۱).",
    "**هدف علمی سوم:**": "**در این پژوهش:** عامل بهینه‌سازی سیاست مجاور در شبیه‌ساز روزانه آموزش دید و با سیاست‌های "
                         "ایستای تنظیم‌شده مقایسه شد (بخش‌های ۳-۴-۱۶ و ۳-۴-۱۷).",
    "**هدف علمی چهارم:**": "**در این پژوهش:** سیاست‌ها در شبیه‌ساز ۲۲ منطقه‌ای سنجیده (بخش ۳-۴-۱۵) و پیش‌بینی‌ها روی "
                           "مکان‌ها و سالی که مدل‌ها ندیده بودند اعتبارسنجی شدند (بخش ۳-۵).",
    "**هدف کاربردی اول:**": "**در این پژوهش:** کارنامه سیاست‌ها و پیوند یافته‌ها با ابزارهای سیاستی تهران (بخش‌های ۴-۲-۱۱ "
                            "و ۴-۳-۵).",
    "**هدف کاربردی دوم:**": "**در این پژوهش:** داشبوردی که نتایج ۸۰ سناریو را به‌صورت تعاملی نشان می‌دهد (بخش ۴-۳-۵).",
    "**پرسش اول:**": "**شیوه پاسخ:** سه شیوه همجوشی روی هفت ترکیب حوزه‌ها، با پیش‌بینی کانون‌های احتراق در مکان‌ها و "
                     "سال‌های ندیده، سنجیده شدند.",
    "**پرسش دوم:**": "**شیوه پاسخ:** نقاط داغ از راه کانون‌های ستون NO₂ ماهواره‌ای شناسایی و مدل‌های گراف با بهترین "
                     "مدل‌های سنتی مکانی، از جمله مدل‌هایی با همان شعاع دید، مقایسه شدند.",
    "**پرسش سوم:**": "**شیوه پاسخ:** محدودیت روزانه ورود خودروی شخصی به ۲۲ منطقه با بودجه سالانه روزهای محدودیت، در یک "
                     "شبیه‌ساز با یادگیری تقویتی طراحی و با سیاست‌های ایستای تنظیم‌شده مقایسه شد.",
    "**پرسش چهارم:**": "**شیوه پاسخ:** سیاست‌ها با شبیه‌سازی پیش از اجرا رتبه‌بندی، ریسک انتخاب آن‌ها سنجیده و با "
                       "ابزارهای موجود تهران پیوند داده شدند.",
}
STEPS_HEAD = "مراحل پژوهش"
STEPS_INTRO = "پژوهش در هشت گام انجام شد:"
STEPS = [
    "**گام ۱.** مرور منابع و تعیین شکاف‌های پژوهشی (فصل دوم).",
    "**گام ۲.** گردآوری داده‌ها و یکپارچه‌سازی آن‌ها روی شبکه مکانی (بخش‌های ۳-۴-۱ و ۳-۴-۲).",
    "**گام ۳.** ساخت سیاهه انتشار و مدل ترافیک (بخش‌های ۳-۴-۳ تا ۳-۴-۵).",
    "**گام ۴.** ساخت مدل‌های همجوشی و شبکه‌های عصبی گراف (بخش‌های ۳-۴-۶ تا ۳-۴-۱۲).",
    "**گام ۵.** ارزیابی مدل‌ها با اعتبارسنجی بلوکی و روی سال ۱۴۰۴ (بخش‌های ۳-۴-۹، ۳-۴-۱۳ و ۳-۴-۱۴).",
    "**گام ۶.** ساخت شبیه‌ساز سیاست و آموزش عامل یادگیری تقویتی (بخش‌های ۳-۴-۱۵ تا ۳-۴-۱۷).",
    "**گام ۷.** سنجش ریسک، کارنامه سیاست‌ها و نمونه اولیه داشبورد تصمیم‌یار (بخش‌های ۳-۴-۱۸ و ۴-۳-۵).",
    "**گام ۸.** تحلیل یافته‌ها، نتیجه‌گیری و پیشنهادها (فصل‌های چهارم و پنجم).",
]
ABS_FA = [
    "برای کاهش انتشار کربن در یک شهر هوشمند باید دانست احتراق در کجای شهر متمرکز است و کدام مداخله پیش از اجرا "
    "مؤثرتر است. این پژوهش چارچوبی یکپارچه برای "
    "تهران می‌سازد که کانون‌های احتراق را از داده‌های ترافیک، انرژی و آلودگی پیش‌بینی کند و سیاست‌های کاهش انتشار را پیش "
    "از اجرا در یک شبیه‌ساز بسنجد. سیاهه انتشار از پایین به بالا و مدل ترافیک چهارمرحله‌ای ساخته شد و ستون NO₂ ماهواره "
    "تروپومی هدف مستقل مدل‌ها شد. مدل‌های همجوشی و شبکه عصبی گراف با اعتبارسنجی بلوکی ۲۲ کیلومتری و روی سال "
    "کنارگذاشته ۱۴۰۴ با مدل‌های سنتی مقایسه شدند. مدل گراف به‌عنوان مدل مواجهه در شبیه‌ساز روزانه ۲۲ منطقه قرار گرفت و "
    "یک عامل یادگیری تقویتی، که از بهترین سیاست ایستا آغاز می‌کند، با سیاست‌های ایستای "
    "تنظیم‌شده مقایسه شد.",
    "همجوشی سه حوزه برتری قطعی بر بهترین حوزه تنها نداشت. شبکه گراف از مدل‌های سنتی با پنجره کوچک بهتر بود، ولی در "
    "برابر مدل وقفه مکانی با همان شعاع دید برتری نداشت: روی ۱۴۰۴ یک رگرسیون خطی با پنجره ۲۳ کیلومتری همبستگی رتبه‌ای "
    "۰٫۹۲۹ در برابر ۰٫۹۳۳ شبکه گراف گرفت. با بودجه ۳۰ روز محدودیت، عامل در هر دو انتقال زمانی و با هر سه بذر از همه "
    "سیاست‌های ایستا بهتر بود (۴٫۹ و ۲٫۷ درصد بازده بیشتر از بهترین آن‌ها). برتری از زمان‌بندی آمد: عامل بودجه را به "
    "روزهای آلوده‌تر پاییز و زمستان برد و با تقریباً همان کاهش CO₂، مواجهه جمعیت را بیشتر کم کرد. انتخاب سیاست با "
    "شبیه‌سازی، ده درصد بدترین پیامدها را بهتر از انتخاب بدون شبیه‌سازی کرد. برای یافتن کانون‌های "
    "احتراق، شعاع دید مدل مهم‌تر از معماری گراف است؛ در سیاست ترافیکی، بهترین گزینه محدودیت ملایم و پیوسته در مناطق "
    "پرترافیک ۲، ۳ و ۶ است که در روزهای آلوده‌تر شدیدتر شود؛ و یادگیری تقویتی تنها با آغاز از بهترین قاعده ساده "
    "برتر شد.",
]
ABS_EN = [
    "Cutting carbon emissions in a smart city requires knowing where combustion is concentrated and which "
    "intervention works before implementation. This thesis "
    "builds an integrated framework for Tehran that predicts combustion hotspots from traffic, energy and pollution data "
    "and evaluates emission-reduction policies in a simulator before implementation. A bottom-up emission inventory and "
    "a four-step traffic model were built, and the TROPOMI NO2 column served as an inventory-independent target. "
    "Fusion models and graph neural networks were compared with traditional models under 22-km spatial block "
    "cross-validation and on the held-out year 1404. The graph model served as the exposure model of a daily "
    "22-district simulator, in which a reinforcement learning agent that starts from the best static policy was "
    "compared with tuned static policies.",
    "Fusing the three data domains gave no conclusive gain over the best single domain. The graph network beat "
    "traditional models with small windows but not spatial-lag models with the same reach: on 1404 a linear regression "
    "with a 23-km window reached a Spearman correlation of 0.929 against 0.933 for the graph network. With a budget of "
    "30 restriction days, the agent beat every static policy in both temporal transfers and with all three seeds (4.9% "
    "and 2.7% above the best one). The gain came from timing: the agent moved the budget to the more polluted autumn and "
    "winter days and, at about the same CO2 reduction, cut population exposure more. Choosing a policy by "
    "simulation improved the worst 10% of outcomes over choosing without simulation. For mapping combustion hotspots, a "
    "model's reach matters more than the graph architecture; in traffic policy, the best option is a mild, continuous "
    "restriction in the high-traffic districts 2, 3 and 6 that tightens on more polluted days; and reinforcement "
    "learning beat simple rules only by starting from the best of them.",
]
CH5_TITLE = ("جمع‌بندی", "جمع‌بندی و پیشنهادها")
CH5_INTRO_OLD = "این پژوهش به دنبال چارچوبی یکپارچه برای شناسایی کانون‌های احتراق تهران و سنجش سیاست‌های کاهش انتشار پیش از اجرا بود."
CH5_INTRO_NEW = ("این پژوهش به دنبال چارچوبی یکپارچه برای شناسایی کانون‌های احتراق تهران و سنجش سیاست‌های کاهش انتشار پیش "
                 "از اجرا بود، چارچوبی که سه لایه شهر هوشمند، یعنی داده، پیش‌بینی و تصمیم، را به هم پیوند می‌دهد.")
INNOV_START = "پیوند پیش‌بینی مکانی انتشار با شبیه‌سازی سیاست در یک چارچوب واحد برای تهران"
INNOV_NEW = ("پیوند سه لایه شهر هوشمند، یعنی داده، پیش‌بینی و تصمیم، در یک چارچوب واحد برای تهران: داده‌های ناهمگن شهری "
             "روی یک شبکه مکانی یکپارچه شدند، مدل گراف پرسش دوم به‌عنوان مدل مواجهه در پاداش عامل یادگیری تقویتی به کار "
             "رفت، و نتایج در یک داشبورد تصمیم‌یار نمایش داده شد.")

# ---------------------------------------------------------------- front matter
JURY_TITLE = "تأییدیه هیأت داوران جلسه دفاع از پایان‌نامه"
JURY_FIELDS = [("نام دانشکده:", "مهندسی صنایع"), ("نام دانشجو:", "فاطمه وفائیان"), ("عنوان پایان‌نامه:", None),
               ("تاریخ دفاع:", ""), ("رشته:", "مهندسی صنایع"), ("گرایش:", "سیستم‌های اطلاعاتی")]
JURY_COLS = [("ردیف", 560), ("سمت", 2300), ("نام و نام خانوادگی", 1900), ("مرتبه دانشگاهی", 1200),
             ("دانشگاه یا مؤسسه", 1400), ("امضا", 860)]                        # 8220, centred in the 9070 of the text
JURY_ROWS = [("استاد راهنما", "دکتر وحید خطیبی"), ("استاد راهنما", ""), ("استاد مشاور", ""), ("استاد مشاور", ""),
             ("استاد مدعو خارجی", ""), ("استاد مدعو خارجی", ""), ("استاد مدعو داخلی", ""), ("استاد مدعو داخلی", "")]
ADVISOR_LABEL, ADVISOR_BLANK = "استادان مشاور:", "دکتر ................ و دکتر ................"
ABBR_TITLE = "فهرست اختصارها"
ABBR = [  # (abbreviation, English, Persian) — English letters in order; each one occurs in the text or a footnote
    ("AQCC", "Tehran Air Quality Control Company", "شرکت کنترل کیفیت هوای تهران"),
    ("BPR", "Bureau of Public Roads", "تابع تأخیر اداره راه‌های عمومی"),
    ("CMAQ", "Community Multiscale Air Quality", "مدل کیفیت هوای چندمقیاسی"),
    ("CNG", "Compressed Natural Gas", "گاز طبیعی فشرده"),
    ("CO", "Carbon monoxide", "مونوکسید کربن"),
    ("CO₂", "Carbon dioxide", "دی‌اکسید کربن"),
    ("CVaR", "Conditional Value-at-Risk", "ارزش در معرض خطر شرطی"),
    ("EDGAR", "Emissions Database for Global Atmospheric Research", "پایگاه داده انتشار برای پژوهش جهانی جو"),
    ("EF", "Emission Factor", "ضریب انتشار"),
    ("GCN", "Graph Convolutional Network", "شبکه کانولوشنی گراف"),
    ("GHSL", "Global Human Settlement Layer", "لایه جهانی سکونتگاه‌های انسانی"),
    ("GNN", "Graph Neural Network", "شبکه عصبی گراف"),
    ("GRU", "Gated Recurrent Unit", "واحد بازگشتی دروازه‌دار"),
    ("HCI", "Hotspot Contrast Index", "شاخص تمایز کانون"),
    ("HDD", "Heating Degree-Days", "درجه–روز گرمایش"),
    ("IDW", "Inverse Distance Weighting", "درون‌یابی وزن عکس فاصله"),
    ("IPCC", "Intergovernmental Panel on Climate Change", "هیئت بین‌دولتی تغییر اقلیم"),
    ("ISS", "International Space Station", "ایستگاه فضایی بین‌المللی"),
    ("LEZ", "Low Emission Zone", "منطقه کم‌انتشار"),
    ("MDP", "Markov Decision Process", "فرایند تصمیم مارکوف"),
    ("MLP", "Multi-Layer Perceptron", "پرسپترون چندلایه"),
    ("NCV", "Net Calorific Value", "ارزش حرارتی خالص"),
    ("NO₂", "Nitrogen dioxide", "دی‌اکسید نیتروژن"),
    ("NOx", "Nitrogen oxides", "اکسیدهای نیتروژن"),
    ("OCO-2", "Orbiting Carbon Observatory-2", "رصدخانه مداری کربن ۲"),
    ("OCO-3", "Orbiting Carbon Observatory-3", "رصدخانه مداری کربن ۳"),
    ("OD", "Origin–Destination", "مبدأ–مقصد"),
    ("ODIAC", "Open-source Data Inventory for Anthropogenic CO2", "سیاهه داده باز انتشار انسانی CO₂"),
    ("OMI", "Ozone Monitoring Instrument", "ابزار پایش ازن"),
    ("OSM", "OpenStreetMap", "نقشه باز خیابان"),
    ("PCU", "Passenger Car Unit", "معادل سواری"),
    ("PEX", "Population Exposure", "مواجهه جمعیت"),
    ("PM10", "Particulate matter, 10 µm or less", "ذرات معلق ۱۰ میکرومتر و کوچک‌تر"),
    ("PM2.5", "Particulate matter, 2.5 µm or less", "ذرات معلق ۲٫۵ میکرومتر و کوچک‌تر"),
    ("POI", "Points of Interest", "نقاط مورد علاقه"),
    ("PPO", "Proximal Policy Optimization", "بهینه‌سازی سیاست مجاور"),
    ("PR-AUC", "Area Under the Precision–Recall Curve", "سطح زیر منحنی دقت–بازیابی"),
    ("RDM", "Robust Decision Making", "تصمیم‌گیری مقاوم"),
    ("RL", "Reinforcement Learning", "یادگیری تقویتی"),
    ("ROC-AUC", "Area Under the ROC Curve", "سطح زیر منحنی مشخصه عملکرد"),
    ("SAM", "Snapshot Area Map", "نقشه‌های ناحیه‌ای منتخب"),
    ("SLX", "Spatial Lag of X", "وقفه مکانی متغیرهای توضیحی"),
    ("SO₂", "Sulfur dioxide", "دی‌اکسید گوگرد"),
    ("TROPOMI", "TROPOspheric Monitoring Instrument", "ابزار پایش تروپوسفری"),
    ("ULEZ", "Ultra Low Emission Zone", "منطقه بسیار کم‌انتشار"),
    ("UTM", "Universal Transverse Mercator", "دستگاه تصویر مرکاتور معکوس جهانی"),
    ("VaR", "Value-at-Risk", "ارزش در معرض خطر"),
    ("VIIRS", "Visible Infrared Imaging Radiometer Suite", "رادیومتر تصویربرداری مرئی و فروسرخ"),
    ("WRF", "Weather Research and Forecasting", "مدل پژوهش و پیش‌بینی هواشناسی"),
    ("XCO₂", "Column-averaged dry-air mole fraction of CO₂", "میانگین ستونی CO₂ در هوای خشک"),
]


def nb(t):
    """a citation is bound to the word before it with a no-break space, as everywhere in the thesis"""
    return re.sub(r" \[([۰-۹])", "\u00a0[\\1", t)


def runs(text, fid=None, notes=None, bold_rpr=RPRB, rpr=RPR):
    """runs of one paragraph text: ** toggles bold, ⟦fn:..⟧ is a footnote (ids from fid, consumed)"""
    text = nb(text)
    out, bold = [], False
    for piece in re.split(r"(⟦fn:[^⟧]*⟧|\*\*)", text):
        if piece == "**":
            bold = not bold
        elif piece.startswith("⟦fn:"):
            i = fid.pop(0)
            out.append(f'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/><w:rtl/></w:rPr><w:footnoteReference w:id="{i}"/></w:r>')
            notes.append((i, piece[4:-1]))
        elif piece:
            out.append(f'<w:r>{bold_rpr if bold else rpr}<w:t xml:space="preserve">{esc(piece)}</w:t></w:r>')
    assert not bold, text[:60]
    return "".join(out)


def plain(text):
    return re.sub(r"⟦fn:[^⟧]*⟧|\*\*", "", text)


def footnote(i, text):
    return (f'<w:footnote w:id="{i}"><w:p><w:pPr><w:pStyle w:val="FootnoteText"/><w:bidi w:val="0"/></w:pPr><w:r><w:rPr>'
            f'<w:rStyle w:val="FootnoteReference"/></w:rPr><w:footnoteRef/></w:r><w:r><w:t xml:space="preserve"> {esc(text)}'
            f'</w:t></w:r></w:p></w:footnote>')


def pptr(p):
    m = re.match(r"<w:p(?: [^>]*)?>(<w:pPr>.*?</w:pPr>)", p, flags=re.S)
    return m.group(1) if m else ""


def nobm(p):
    return re.sub(r"<w:bookmark(?:Start|End) [^>]*/>", "", p)


def cites(text):
    return [int(m.translate(EN)) for m in re.findall(r"\[([۰-۹]+)\]", text)]


def words(t):
    return len(t.split())


def main(D, notes_md, ris):
    DOC, FN = D / "word/document.xml", D / "word/footnotes.xml"
    x, fx = DOC.read_text(encoding="utf-8"), FN.read_text(encoding="utf-8")
    assert SMART_HEAD not in ptext(x), "already applied"
    E = body_elems(x)
    P = [x[s:e] for s, e, t in E]
    b0 = x.index("<w:body>") + len("<w:body>")
    gap = [x[(E[i - 1][1] if i else b0):E[i][0]] for i in range(len(E))]          # bookmarks etc. between elements
    is_toc = [bool(re.search(r'w:pStyle w:val="(TOC\d|TableofFigures)"', p[:400])) for p in P]
    i_ref = next(i for i, p in enumerate(P) if re.match(r"\[1\]", ptext(p)))
    free = [max(int(i) for i in re.findall(r'<w:footnote [^>]*w:id="(-?\d+)"', fx)) + 1]
    newnotes = []
    bid = [max(int(i) for i in re.findall(r'<w:bookmarkStart w:id="(\d+)"', x)) + 1]
    did = [max(int(i) for i in re.findall(r'<wp:docPr id="(\d+)"', x)) + 1]

    def fids(n=12):
        ids = list(range(free[0], free[0] + n))
        return ids

    def mk(text, ppr):
        ids = fids()
        r = runs(text, ids, newnotes)
        free[0] = ids[0] if ids else free[0]
        return f"<w:p>{ppr}{r}</w:p>"

    def one(start, lo=0, hi=None):
        hi = i_ref if hi is None else hi
        hits = [i for i in range(lo, hi) if not is_toc[i] and E[i][2] == "p" and ptext(P[i]).startswith(start)]
        assert len(hits) == 1, (start, hits)
        return hits[0]

    def markup(p):
        fnt = {m.group(1): ptext(m.group(0)).strip() for m in re.finditer(r'<w:footnote w:id="(\d+)">.*?</w:footnote>', fx, flags=re.S)}
        out = []
        for r in re.findall(r"<w:r[ >].*?</w:r>", p, flags=re.S):
            f = re.search(r'<w:footnoteReference w:id="(\d+)"/>', r)
            if f:
                out.append(("fn", f.group(1)))
                continue
            t = "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", r))
            out.append(("b" if "<w:b/>" in r and t.strip() else "t", t))
        return out

    def dedocpr(p):
        def sub(m):
            v = did[0]
            did[0] += 1
            return f'<wp:docPr id="{v}"'
        p = re.sub(r' w14:(?:paraId|textId)="[^"]*"', "", nobm(p))
        return re.sub(r'<wp:docPr id="\d+"', sub, p).replace("<w:lastRenderedPageBreak/>", "")

    new = {}

    def put(i, xml):
        assert i not in new, i
        new[i] = xml

    # ======================================================== chapter 1
    h1 = next(i for i in range(i_ref) if 'w:val="Heading1"' in P[i][:400] and ptext(P[i]) == "مقدمه")
    h2c = next(i for i in range(i_ref) if 'w:val="Heading1"' in P[i][:400] and ptext(P[i]) == "مروری بر منابع")
    for start, text in CH1.items():
        i = one(plain(start), h1, h2c)
        assert not re.search(r'<w:footnoteReference', P[i]), "no footnote is lost"
        put(i, mk(text, pptr(P[i])))
    for lead, note in OBJ.items():
        i = one(plain(lead), h1, h2c)
        parts = markup(P[i])
        assert not any(k == "fn" for k, t in parts)
        # keep the approved proposal text: everything before the bold "در این پژوهش:" / "شیوه پاسخ:"
        mtxt = "".join(f"**{t}**" if kind == "b" else t for kind, t in parts).replace("****", "")
        cut = [mtxt.find(lab) for lab in ("**در این پژوهش:**", "**شیوه پاسخ:**") if mtxt.find(lab) > 0]
        assert len(cut) == 1, mtxt[:80]
        head = mtxt[:cut[0]].replace("نمونه اولیه‌ی ", "نمونه اولیه ")
        put(i, mk(head.rstrip() + " " + note, pptr(P[i])))
    for i in range(h1, h2c):                              # the definitions without citations (the guide: none in ch. 1)
        if i in new or E[i][2] != "p":
            continue
        if cites(ptext(P[i])):
            q = P[i]
            for c in re.findall(r"[ \u00a0]?\[[۰-۹]+\]", ptext(q)):        # the citation and the space before it
                q = replace_text(q, c, "")
            put(i, q)
    left = [ptext(new.get(i, P[i])) for i in range(h1, h2c)]
    assert not any(cites(t) for t in left), "chapter 1 has no citation"
    # new section "مراحل پژوهش" after the method section (before the definitions)
    k_def = next(i for i in range(h1, h2c) if 'w:val="Heading2"' in P[i][:400] and ptext(P[i]) == "تعاریف")
    k_met = next(i for i in range(h1, h2c) if 'w:val="Heading2"' in P[i][:400] and ptext(P[i]) == "روش پژوهش")
    assert k_def == k_met + 2
    head = replace_text(nobm(P[k_met]), "روش پژوهش", STEPS_HEAD)
    li = pptr(P[one("هدف علمی اول:", h1, h2c)])
    block = head + mk(STEPS_INTRO, PPR) + "".join(mk(s, li) for s in STEPS)
    put(k_def, block + P[k_def])

    # ======================================================== abstracts and keywords
    a0 = one("برای کاهش انتشار کربن یک شهر باید دانست", 0, h1)
    put(a0, mk(ABS_FA[0], pptr(P[a0])))
    put(a0 + 1, mk(ABS_FA[1], pptr(P[a0 + 1])))
    n_fa = sum(words(t) for t in ABS_FA)
    assert n_fa <= 300, n_fa
    kw = one("واژگان کلیدی:", 0, h1)
    put(kw, replace_text(P[kw], "شبیه‌سازی سیاست", "شهر هوشمند"))
    e0 = next(i for i in range(i_ref, len(P)) if ptext(P[i]).startswith("Cutting a city's carbon emissions"))
    rpr_en = '<w:rPr><w:rFonts w:hint="cs"/></w:rPr>'
    for k, t in enumerate(ABS_EN):
        put(e0 + k, f'<w:p>{pptr(P[e0 + k])}<w:r>{rpr_en}<w:t xml:space="preserve">{esc(t)}</w:t></w:r></w:p>')
    n_en = sum(words(t) for t in ABS_EN)
    assert n_en <= 300, n_en
    kwe = next(i for i in range(i_ref, len(P)) if ptext(P[i]).startswith("Keywords:"))
    put(kwe, replace_text(P[kwe], "policy simulation", "smart city"))

    # ======================================================== chapter 2
    ch3 = next(i for i in range(i_ref) if 'w:val="Heading1"' in P[i][:400] and ptext(P[i]) == "روش پژوهش")
    k = one(AREAS_OLD, h2c, ch3)
    put(k, replace_text(replace_text(P[k], AREAS_OLD, AREAS_NEW), ELEVEN_OLD, ELEVEN_NEW))
    k = one(SECTIONS_OLD, h2c, ch3)
    put(k, replace_text(P[k], SECTIONS_OLD, SECTIONS_NEW))
    k = one("نشانگر هم‌انتشار.", h2c, ch3)
    put(k, mk(THEORY_SMART, pptr(P[k])) + P[k])
    k = one("همجوشی داده‌ها.", h2c, ch3)
    put(k, replace_text(P[k], nb(FUSION_OLD), nb(FUSION_NEW)))
    k = next(i for i in range(h2c, ch3) if 'w:val="Heading3"' in P[i][:400] and ptext(P[i]) == "پژوهش‌های انجام‌شده درباره تهران")
    h3 = replace_text(nobm(P[k]), "پژوهش‌های انجام‌شده درباره تهران", SMART_HEAD)
    body_ppr = pptr(P[k - 1])
    put(k, h3 + "".join(mk(t, body_ppr) for t in SMART_PARAS) + P[k])
    k = one("این پژوهش به نقطه‌ای می‌پردازد که این شکاف‌ها", h2c, ch3)
    put(k, replace_text(P[k], nb(GAPS_OLD), nb(GAPS_NEW)))
    # table 1: two rows after the row of [140]; the rows after it are renumbered
    t1 = next(i for i in range(h2c, ch3) if E[i][2] == "tbl" and "بورتساکی و پیستوره" in ptext(P[i]))
    tb = P[t1]
    rows = re.findall(r"<w:tr[ >].*?</w:tr>", tb, flags=re.S)
    r140 = next(r for r in rows if "[۱۴۰]" in ptext(r))
    n140 = int(ptext(re.findall(r"<w:tc>.*?</w:tc>", r140, flags=re.S)[0]).translate(EN))
    def row(num, cells, tmpl=r140):
        tcs = re.findall(r"<w:tc>.*?</w:tc>", tmpl, flags=re.S)
        out = []
        for tc, val in zip(tcs, [str(num).translate(FA)] + list(cells)):
            tcpr = re.search(r"<w:tcPr>.*?</w:tcPr>", tc, flags=re.S).group(0)
            p = re.search(r"<w:p[ >].*?</w:p>", tc, flags=re.S).group(0)
            out.append(f"<w:tc>{tcpr}<w:p>{pptr(p)}<w:r>{RPR}<w:t xml:space=\"preserve\">{esc(val)}</w:t></w:r></w:p></w:tc>")
        trpr = re.match(r"<w:tr(?: [^>]*)?>((?:<w:trPr>.*?</w:trPr>)?)", tmpl, flags=re.S).group(1)
        return f"<w:tr>{trpr}{''.join(out)}</w:tr>"
    added = "".join(row(n140 + 1 + j, cells) for j, cells in enumerate(TABLE1_ROWS))
    after = rows[rows.index(r140) + 1:]
    renum = []
    for j, r in enumerate(after):
        first = re.search(r"<w:tc>.*?</w:tc>", r, flags=re.S).group(0)
        old_n = ptext(first)
        r2 = r.replace(first, replace_text(first, old_n, str(n140 + len(TABLE1_ROWS) + 1 + j).translate(FA)), 1)
        renum.append(r2)
    pos = tb.index(r140) + len(r140)
    tail_end = tb.index(after[-1]) + len(after[-1])
    put(t1, tb[:pos] + added + "".join(renum) + tb[tail_end:])

    # ======================================================== chapter 5
    k = next(i for i in range(ch3, i_ref) if 'w:val="Heading1"' in P[i][:400] and ptext(P[i]) == CH5_TITLE[0])
    put(k, replace_text(P[k], CH5_TITLE[0], CH5_TITLE[1]))
    k5 = k
    k = one(CH5_INTRO_OLD, k5, i_ref)
    put(k, replace_text(P[k], CH5_INTRO_OLD, CH5_INTRO_NEW))
    k = one(INNOV_START, k5, i_ref)
    put(k, mk(INNOV_NEW, pptr(P[k])))
    k = next(i for i in range(k5, i_ref) if 'w:val="Heading2"' in P[i][:400] and ptext(P[i]) == "پیشنهاداتی برای پژوهش‌های آینده")
    put(k, replace_text(P[k], "پیشنهاداتی", "پیشنهادهایی"))

    # ======================================================== references: the ten new entries after [170]
    last = next(i for i in range(i_ref, len(P)) if ptext(P[i]).startswith("[170]"))
    assert not any(ptext(P[i]).startswith("[171]") for i in range(i_ref, len(P)))
    ent = "".join(P[last].replace("<w:t>[170]</w:t>", f"<w:t>[{n}]</w:t>").replace(
        esc(ptext(P[last])[len("[170]"):]), esc(t)) for n, t, d, ty in NEW_REFS)
    assert ent.count("Shafer") == 0
    put(last, P[last] + ent)

    # ======================================================== front matter
    cover_end = next(i for i in range(h1) if "<w:sectPr" in P[i])                 # sectPr of the cover section
    bism_end = next(i for i in range(cover_end + 1, h1) if "<w:sectPr" in P[i])
    lists_end = next(i for i in range(bism_end + 1, h1) if "<w:sectPr" in P[i])
    i_sahat = next(i for i in range(bism_end, lists_end) if ptext(P[i]).startswith("تأييديه صحت"))
    i_mojaz = next(i for i in range(bism_end, lists_end) if ptext(P[i]).startswith("مجوز بهره‌برداری"))
    i_taqdim = next(i for i in range(bism_end, lists_end) if ptext(P[i]).startswith("تقدیم به"))
    i_tashakor = next(i for i in range(bism_end, lists_end) if ptext(P[i]).startswith("تشکر و قدردانی"))
    i_abs = next(i for i in range(bism_end, lists_end) if 'w:val="Heading2"' in P[i][:400] and ptext(P[i]) == "چکيده")
    # each titled page: ornament, title, ornament, ...; it starts one element before its title
    s_sahat, s_mojaz, s_taqdim, s_tashakor = i_sahat - 1, i_mojaz - 1, i_taqdim - 1, i_tashakor - 1
    assert bism_end + 1 == s_sahat and s_mojaz < s_taqdim < s_tashakor < i_abs
    assert 'w:type="page"' in P[s_taqdim - 1] and not ptext(P[s_taqdim - 1]).strip(), "licence page ends with a page break"
    assert 'w:type="page"' in P[i_abs], "the abstract heading starts its page"
    # inner title page: the cover with the advisors (to fill)
    cov = [gap[i] + new.get(i, P[i]) for i in range(cover_end + 1)]
    i_sup = next(i for i in range(cover_end) if ptext(P[i]).startswith("دکتر وحید خطیبی"))
    i_lab = i_sup - 1
    assert ptext(P[i_lab]) == "استاد راهنما:"
    inner = []
    def blank(p):
        return not ptext(p).strip() and not re.search(r"<w:drawing|<w:sectPr|<w:br ", p)
    assert blank(P[i_sup - 2]) and blank(P[cover_end - 1])
    for i in range(cover_end + 1):                       # the page stays one page: two blank lines less, the blank
        p = dedocpr(new.get(i, P[i]))                    # lines without space before, the advisors on one line
        if i in (i_sup - 2, cover_end - 1):
            continue
        inner.append(spacing(p, before=0) if blank(p) else p)
        if i == i_sup:
            inner += [replace_text(P[i_lab], "استاد راهنما:", ADVISOR_LABEL), replace_text(P[i_sup], "دکتر وحید خطیبی", ADVISOR_BLANK)]
    # cover and inner page: month and year with Persian digits (the student fills the month and the last digit)
    def month(p):
        return replace_text(p, "........ماه 140", "........ماه ۱۴۰..") if "ماه 140" in ptext(p) else p
    cov = [month(p) for p in cov]
    inner = [month(p) for p in inner]
    # jury approval page (university template), the same ornaments as the other front-matter pages
    title_ppr = pptr(P[i_sahat])
    title_rpr = '<w:rPr><w:rFonts w:hint="cs"/><w:b/><w:bCs/><w:sz w:val="36"/><w:szCs w:val="36"/><w:rtl/></w:rPr>'
    jury = [dedocpr(P[s_sahat]), f'<w:p>{title_ppr}<w:r>{title_rpr}<w:t>{esc(JURY_TITLE)}</w:t></w:r></w:p>',
            dedocpr(P[i_sahat + 1]), f"<w:p>{PPR}</w:p>"]
    title_txt = ptext(P[next(i for i in range(cover_end) if 'w:val="a"' in P[i][:300])]).strip()
    for lab, val in JURY_FIELDS:
        val = title_txt if val is None else val
        jury.append(f'<w:p><w:pPr><w:spacing w:before="100"/><w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>'
                    f'<w:r>{RPRB}<w:t xml:space="preserve">{esc(lab)}</w:t></w:r>'
                    + (f'<w:r>{RPR}<w:t xml:space="preserve"> {esc(val)}</w:t></w:r>' if val else "") + "</w:p>")
    jury.append(f"<w:p>{PPR}</w:p>")
    def cell(text, w, bold=False, shade=False):
        tcpr = f'<w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>' + ('<w:shd w:val="clear" w:color="auto" w:fill="D9D9D9"/>' if shade else "") + '<w:vAlign w:val="center"/></w:tcPr>'
        rp = (RPRB if bold else RPR).replace("<w:rtl/>", '<w:sz w:val="22"/><w:szCs w:val="24"/><w:rtl/>')   # table text 12
        r = f'<w:r>{rp}<w:t xml:space="preserve">{esc(text)}</w:t></w:r>' if text else ""
        return f'<w:tc>{tcpr}<w:p><w:pPr><w:spacing w:before="0"/><w:jc w:val="center"/><w:rPr><w:rtl/></w:rPr></w:pPr>{r}</w:p></w:tc>'
    border = "".join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="auto"/>' for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for t, w in JURY_COLS)
    trs = '<w:tr><w:trPr><w:trHeight w:val="510"/><w:jc w:val="center"/></w:trPr>' + "".join(cell(t, w, True, True) for t, w in JURY_COLS) + "</w:tr>"
    for n, (role, name) in enumerate(JURY_ROWS, 1):
        vals = [str(n).translate(FA), role, name, "", "", ""]
        trs += '<w:tr><w:trPr><w:trHeight w:val="510"/><w:jc w:val="center"/></w:trPr>' + "".join(cell(v, w) for v, (t, w) in zip(vals, JURY_COLS)) + "</w:tr>"
    jury.append(f'<w:tbl><w:tblPr><w:bidiVisual/><w:tblW w:w="{sum(w for t, w in JURY_COLS)}" w:type="dxa"/><w:jc w:val="center"/>'
                f'<w:tblBorders>{border}</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" '
                f'w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr><w:tblGrid>{grid}</w:tblGrid>{trs}</w:tbl>')
    jury.append(f"<w:p>{PPR}</w:p>")
    # list of abbreviations after the list of tables, with an entry in the table of contents
    i_tables = next(i for i in range(bism_end, lists_end) if 'w:val="Heading2"' in P[i][:400] and ptext(P[i]) == "فهرست جداول")
    name = f"_Toc9{bid[0]:08d}"
    ah = re.sub(r' w14:(?:paraId|textId)="[^"]*"', "", nobm(P[i_tables])).replace("<w:lastRenderedPageBreak/>", "")
    assert 'w:type="page"' in ah
    a = ah.index("</w:pPr>") + len("</w:pPr>")
    ah = ah[:a] + f'<w:bookmarkStart w:id="{bid[0]}" w:name="{name}"/>' + ah[a:].replace("</w:p>", f'<w:bookmarkEnd w:id="{bid[0]}"/></w:p>', 1)
    bid[0] += 1
    ah = replace_text(ah, "فهرست جداول", ABBR_TITLE)
    body_txt = ptext(x) + ptext(fx)
    for ab, en, fa_ in ABBR:
        assert ab in body_txt, ab
    keys = [ab for ab, en, fa_ in ABBR]
    assert keys == sorted(keys, key=lambda s: s.lower().replace("₂", "2")), "English letters in order"
    acols = [("شرح", 3900), ("نام کامل", 3000), ("اختصار", 1320)]
    def acell(text, w, ltr=False, bold=False):
        rp = ('<w:rPr><w:b/><w:bCs/></w:rPr>' if bold else "<w:rPr/>") if ltr else (RPRB if bold else RPR)
        ppr = ('<w:pPr><w:bidi w:val="0"/><w:spacing w:before="0"/><w:jc w:val="left"/></w:pPr>' if ltr
               else '<w:pPr><w:spacing w:before="0"/><w:rPr><w:rtl/></w:rPr></w:pPr>')
        return f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/></w:tcPr><w:p>{ppr}<w:r>{rp}<w:t xml:space="preserve">{esc(text)}</w:t></w:r></w:p></w:tc>'
    head_row = ("<w:tr><w:trPr><w:tblHeader/></w:trPr>" + acell("شرح", 3900, bold=True) + acell("نام کامل", 3000, bold=True)
                + acell("اختصار", 1320, ltr=False, bold=True) + "</w:tr>")
    arows = "".join("<w:tr>" + acell(fa_, 3900) + acell(en, 3000, ltr=True) + acell(ab, 1320, ltr=True) + "</w:tr>" for ab, en, fa_ in ABBR)
    hb = '<w:top w:val="single" w:sz="8" w:space="0" w:color="auto"/><w:bottom w:val="single" w:sz="8" w:space="0" w:color="auto"/><w:insideH w:val="single" w:sz="2" w:space="0" w:color="auto"/>'
    abbr_tbl = (f'<w:tbl><w:tblPr><w:bidiVisual/><w:tblW w:w="8220" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>{hb}</w:tblBorders>'
                f'<w:tblLayout w:type="fixed"/><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" '
                f'w:noHBand="0" w:noVBand="1"/></w:tblPr><w:tblGrid><w:gridCol w:w="3900"/><w:gridCol w:w="3000"/><w:gridCol w:w="1320"/>'
                f'</w:tblGrid>{head_row}{arows}</w:tbl>')
    abbr = [ah, f"<w:p>{PPR}</w:p>", abbr_tbl, f"<w:p>{PPR}</w:p>"]
    toc_tab = next(i for i in range(bism_end, lists_end) if is_toc[i] and ptext(P[i]).startswith("فهرست جداول"))
    te = P[toc_tab]
    old_anchor = re.search(r'w:anchor="([^"]+)"', te).group(1)
    te = te.replace(f'w:anchor="{old_anchor}"', f'w:anchor="{name}"')
    te, nn = re.subn(r"(<w:instrText[^>]*>)(\d{6,})( </w:instrText>)", r"\g<1>" + name.replace("_Toc", "") + r"\3", te)
    assert nn == 1
    te = replace_text(te, "فهرست جداول", ABBR_TITLE)
    put(toc_tab, P[toc_tab] + te)

    # ======================================================== assemble the body (front matter in the guide's order)
    i_sign = next(i for i in range(s_sahat, s_mojaz) if ptext(P[i]).startswith("نام و نام خانوادگي دانشجو"))
    for i in range(i_sign - 1, s_mojaz):                 # the originality page stays one page: the signature block
        if "<w:br " in P[i]:                             # without blank lines and without space before; the page
            assert 'w:type="page"' in P[i] and not ptext(P[i]).strip()      # break paragraph goes too (on a full page
            put(i, "")                                                      # it would open an empty one): the
        elif blank(P[i]):                                                   # licence page starts with a page break
            put(i, "")
        else:
            put(i, spacing(P[i], before=0))
    assert "<w:pageBreakBefore" not in P[s_mojaz]
    from apply_guide_format import set_ppr
    put(s_mojaz, set_ppr(P[s_mojaz], pageBreakBefore="<w:pageBreakBefore/>"))
    cur = [gap[i] + new.get(i, P[i]) for i in range(len(P))]
    sect_cover = cur[cover_end]
    front = (cov + inner[:-1] + [inner[-1]]                       # cover section, inner title page (same section kind)
             + cur[cover_end + 1:bism_end + 1]                    # bismillah
             + cur[s_taqdim:s_tashakor] + cur[s_tashakor:i_abs] + [PB] + jury + [PB]
             + cur[s_sahat:s_mojaz] + cur[s_mojaz:s_taqdim - 1]   # the licence page's own page break is dropped
             + cur[i_abs:i_tables] + cur[i_tables:lists_end - 1] + abbr + cur[lists_end - 1:lists_end + 1])
    assert sum(1 for p in front if "<w:sectPr" in p and p.endswith(P[cover_end])) == 2
    # the abjad letters start at the dedication (first page of the section that ends with the lists)
    sec = front[-1]
    assert "<w:sectPr" in sec and 'w:fmt="arabicAbjad"' in sec and "w:start=" not in sec
    front[-1] = sec.replace('<w:pgNumType w:fmt="arabicAbjad"/>', '<w:pgNumType w:fmt="arabicAbjad" w:start="1"/>')
    # English cover page (no advisors) after the English inner title page
    tail = cur[lists_end + 1:]
    off = lists_end + 1
    en_title = next(i for i in range(i_ref, len(P)) if ptext(P[i]).startswith("Iran University of Science"))
    en_end = len(P) - 1
    assert E[en_end][2] == "sectPr"
    adv = [i for i in range(en_title, en_end) if ptext(P[i]).startswith("Advisor:") or ptext(P[i]).startswith("Dr. ----")]
    assert len(adv) == 3
    en_cover = [dedocpr(new.get(i, P[i])) for i in range(en_title - 1, en_end) if i not in adv]
    tail = tail[:en_end - off] + [PB] + en_cover + tail[en_end - off:]
    parts = front + tail
    x = x[:b0] + "".join(parts) + x[E[-1][1]:]

    # ======================================================== citations: renumber by first citation
    E2 = body_elems(x)
    P2 = [x[s:e] for s, e, t in E2]
    toc2 = [bool(re.search(r'w:pStyle w:val="(TOC\d|TableofFigures)"', p[:400])) for p in P2]
    r0 = next(i for i, p in enumerate(P2) if re.match(r"\[1\]", ptext(p)))
    body = [i for i in range(r0) if not toc2[i]]
    refs = {int(re.match(r"\[(\d+)\]", ptext(P2[i])).group(1)): i for i in range(r0, len(P2)) if re.match(r"\[\d+\]", ptext(P2[i]))}
    assert sorted(refs) == list(range(1, 181)), (len(refs), max(refs))
    after_refs = [i for i in range(r0, len(P2)) if i not in refs.values()]
    o = []
    for i in body + after_refs:
        for c in cites(ptext(P2[i])):
            if c not in o:
                o.append(c)
    assert sorted(o) == list(range(1, 181)), "every reference is cited"
    cmap = {old: n + 1 for n, old in enumerate(o)}

    def remap(el):
        return re.sub(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)",
                      lambda m: m.group(1) + re.sub(r"\[([۰-۹]+)\]",
                                                    lambda c: f"[{str(cmap[int(c.group(1).translate(EN))]).translate(FA)}]",
                                                    m.group(2)) + m.group(3), el)
    cur2 = list(P2)
    for i in body + after_refs:
        before_c = cites(ptext(cur2[i]))
        cur2[i] = remap(cur2[i])
        assert cites(ptext(cur2[i])) == [cmap[c] for c in before_c], ("citation split across text nodes", i)
    first = min(refs.values())
    entries = []
    for old in o:
        p, n = re.subn(r"<w:t>\[\d+\]</w:t>", f"<w:t>[{cmap[old]}]</w:t>", P2[refs[old]], count=1)
        assert n == 1
        entries.append(p)
    for i in refs.values():
        cur2[i] = ""
    cur2[first] = "".join(entries)
    out, pos = [], 0
    for i, (s, e, t) in enumerate(E2):
        out += [x[pos:s], cur2[i]]
        pos = e
    x = "".join(out) + x[pos:]

    # ======================================================== footnotes: the new ones, ids in document order
    fx = fx.replace("</w:footnotes>", "".join(footnote(i, t) for i, t in newnotes) + "</w:footnotes>")
    seq = re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x)
    assert len(seq) == len(set(seq))
    defined = set(re.findall(r'<w:footnote w:id="(\d+)"', fx))
    assert set(seq) <= defined
    lo = min(int(i) for i in seq)
    fmap = {old: str(lo + n) for n, old in enumerate(seq)}
    x = re.sub(r'<w:footnoteReference w:id="(\d+)"/>', lambda m: f'<w:footnoteReference w:id="{fmap[m.group(1)]}"/>', x)
    blocks = {m.group(1): m.group(0) for m in re.finditer(r'<w:footnote w:id="(\d+)">.*?</w:footnote>', fx, flags=re.S)}
    headf = fx[:fx.index(next(iter(blocks.values())))]
    assert "separator" in headf
    rest = re.sub(r'<w:footnote w:id="\d+">.*?</w:footnote>', "", fx[len(headf):], flags=re.S)
    fx = headf + "".join(re.sub(r'w:id="\d+"', f'w:id="{fmap[old]}"', blocks[old], count=1) for old in seq) + rest
    dropped = sorted(defined - set(seq), key=int)

    # ======================================================== checks
    E3 = body_elems(x)
    P3 = [x[s:e] for s, e, t in E3]
    r3 = next(i for i, p in enumerate(P3) if re.match(r"\[1\]", ptext(p)))
    oo = []
    for i in range(r3):
        if re.search(r'w:pStyle w:val="(TOC\d|TableofFigures)"', P3[i][:400]):
            continue
        for c in cites(ptext(P3[i])):
            if c not in oo:
                oo.append(c)
    assert oo == list(range(1, 181)), oo[:20]
    nums = [int(re.match(r"\[(\d+)\]", ptext(p)).group(1)) for p in P3[r3:] if re.match(r"\[\d+\]", ptext(p))]
    assert nums == list(range(1, 181))
    for n, t, d, ty in NEW_REFS:
        entry = next(ptext(p) for p in P3[r3:] if ptext(p).startswith(f"[{cmap[n]}]"))
        assert t[:40] in entry, (n, entry[:80])
    mine = " ".join([THEORY_SMART, FUSION_NEW, SMART_HEAD, AREAS_NEW, ELEVEN_NEW, SECTIONS_NEW, GAPS_NEW, STEPS_HEAD,
                     STEPS_INTRO, CH5_INTRO_NEW, INNOV_NEW, JURY_TITLE, ABBR_TITLE] + SMART_PARAS + STEPS + ABS_FA
                    + list(CH1.values()) + list(OBJ.values()) + [c for r in TABLE1_ROWS for c in r] + [a[2] for a in ABBR])
    assert "ۀ" not in mine and "هٔ" not in mine and "ه‌ی " not in mine
    assert len(re.findall(r"<wp:docPr id=\"(\d+)\"", x)) == len(set(re.findall(r"<wp:docPr id=\"(\d+)\"", x)))
    assert len(re.findall(r'<w:bookmarkStart w:id="(\d+)"', x)) == len(set(re.findall(r'<w:bookmarkStart w:id="(\d+)"', x)))
    DOC.write_text(x, encoding="utf-8")
    FN.write_text(fx, encoding="utf-8")

    # ======================================================== references_notes_v2.md and references_v2.ris
    where = locations(x, r3)
    md = notes_md.read_text(encoding="utf-8")
    blocks_md = re.split(r"\n(?=\*\*\[\d+\]\*\* )", md)
    preamble, items = blocks_md[0], {int(re.match(r"\*\*\[(\d+)\]\*\*", b).group(1)): b.rstrip("\n") for b in blocks_md[1:]}
    assert sorted(items) == list(range(1, 171))
    for n, t, d, ty in NEW_REFS:
        items[n] = f"**[{n}]** {t}\n- کجا: \n- چرا: {WHY[n]}"
    newmd = []
    for old in o:
        b = items[old]
        b = re.sub(r"^\*\*\[\d+\]\*\*", f"**[{cmap[old]}]**", b)
        b = re.sub(r"^- کجا: .*$", "- کجا: " + "، ".join(where.get(cmap[old], [])), b, count=1, flags=re.M)
        if old != cmap[old] and old <= 170:
            b += f"\n- شماره پیش از گام ۱۷ (آذر ۱۴۰۵): [{old}]"
        newmd.append(b)
    note17 = ("> **گام ۱۷ (آذر ۱۴۰۵).** ده منبع شهر هوشمند افزوده شد (بخش‌های ۲-۲ و ۲-۳-۱۱، همه با DOI در Crossref "
              "بررسی شدند) و ارجاع‌های فصل ۱ به خواست راهنمای دانشگاه برداشته شدند؛ پس همه منابع به ترتیب نخستین ارجاع "
              "دوباره شماره خوردند و شمار منابع ۱۸۰ شد. شماره پیشین هر منبع جابه‌جاشده زیر آن آمده است. «کجا» از روی متن "
              "پس از این گام دوباره ساخته شد.\n")
    pre = preamble.replace("\n> **گام ۱۴", "\n" + note17 + "\n> **گام ۱۴", 1)
    assert pre != preamble
    notes_md.write_text(pre.rstrip("\n") + "\n\n" + "\n\n".join(newmd) + "\n", encoding="utf-8")
    meta = json.loads((HERE / "smart_city_refs.json").read_text(encoding="utf-8"))
    add = []
    for n, t, d, ty in NEW_REFS:
        m = meta[d]
        lines = [f"TY  - {ty}", f"TI  - {m['title']}"] + [f"AU  - {a}" for a in m["authors"]] + [f"PY  - {m['year']}", f"T2  - {m['venue']}"]
        lines += [f"{k}  - {m[v]}" for k, v in (("VL", "volume"), ("IS", "issue"), ("SP", "pages")) if m.get(v)]
        lines += [f"DO  - {d}", "ER  - "]
        add.append("\n".join(lines))
    r = ris.read_text(encoding="utf-8")
    assert "10.1145/2629592" not in r
    ris.write_text(r.rstrip("\n") + "\n\n" + "\n\n".join(add) + "\n", encoding="utf-8")

    moved = sum(1 for k_, v in cmap.items() if k_ != v)
    print(f"step 17a: chapter 1 {len(CH1) + len(OBJ)} paragraphs rewritten, {len(STEPS)} steps; abstract {n_fa} words "
          f"(English {n_en}); chapter 2: 1 theory paragraph, 1 subsection with {len(SMART_PARAS)} paragraphs, "
          f"{len(TABLE1_ROWS)} table rows; {len(newnotes)} new footnotes; references 170 -> 180, {moved} renumbered; "
          f"new refs -> {[cmap[n] for n, *_ in NEW_REFS]}; unreferenced footnotes dropped: {len(dropped)}")
    return cmap


def locations(x, r0):
    """reference number -> where it is cited: heading numbers, tables as "جدول (۲-۱)" (chapter-based, as after step
    17b), appendices by name"""
    E = body_elems(x)
    P = [x[s:e] for s, e, t in E]
    h1 = next(i for i, p in enumerate(P) if 'w:val="Heading1"' in p[:400] and ptext(p) == "مقدمه")
    c, where, label, cap, ntab, chap = [0, 0, 0], {}, "", None, {}, None
    for i in range(h1, r0):
        p = P[i]
        if re.search(r'w:pStyle w:val="(TOC\d|TableofFigures)"', p[:400]):
            continue
        m = re.search(r'w:pStyle w:val="Heading([123])"', p[:400])
        t = ptext(p)
        if m and '<w:numId w:val="0"/>' not in p[:600]:
            lv = int(m.group(1))
            c[lv - 1] += 1
            c[lv:] = [0] * (3 - lv)
            label = "-".join(str(n) for n in c[:lv]).translate(FA)
            chap = str(c[0]).translate(FA)
        if 'w:val="CaptionforTables"' in p[:400]:
            ntab[chap] = ntab.get(chap, 0) + 1
            cap = f"جدول ({chap}-{str(ntab[chap]).translate(FA)})"
        lab = cap if (E[i][2] == "tbl" and cap) else label
        for n in cites(t):
            if lab not in where.setdefault(n, []):
                where[n].append(lab)
    # appendices after the reference list
    lab = None
    for i in range(r0, len(P)):
        t = ptext(P[i])
        if 'w:val="Heading2"' in P[i][:400] and t.startswith("پیوست"):
            lab = t.split(":")[0]
        if lab:
            for n in cites(t):
                if lab not in where.setdefault(n, []):
                    where[n].append(lab)
    return where


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
