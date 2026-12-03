# -*- coding: utf-8 -*-
"""Chapter 3, research questions 3 and 4: one experiment (the final RQ3 design, docs/design_rq3_residual.md).

  python apply_rq3_ch3.py <unpacked thesis_v2_chapters_1-5.docx>

Run after apply_steps.py (rebuild step 10 in docs/thesis/v2_source/README.md); then tocfix_v2.py structure, the LibreOffice rendering and tocfix_v2.py pages.

  3-3      choosing simulation and RL: daily decisions under a budget; the agent starts from the best static rule
  Table 3  the simulator has a daily step; the main lever is the entry restriction (the bus lever: Appendix B)
  3-4-15   the simulator has a daily step (one design, no monthly version in the main text); the restriction budget,
           the bus lever (off), the daily exposure model and its linear emulator, the severity weight of the reward
  3-4-16   "Static policies": six families tuned on 8 episodes, Table 10 with the daily grid only (hotkm is one of the
           families; calm stays a secondary comparison)
  3-4-17   "Reinforcement learning agent" (was "daily simulator with a restriction budget"): residual agent that sets
           the day's intensity of the best static rule, observation, potential-based budget price in training,
           PPO settings, how the settings were chosen (training year only), evaluation and the pre-specified reports
  3-4-18   the 38 policies of the scorecard are the 37 static policies and the agent
  Table 11 one row for question 3
  Refs     three new references (residual policy learning x2, reward shaping), numbered by first citation: [165]-[167];
           the old [165]-[167] become [168]-[170]
  App. B   "Earlier versions of the reinforcement learning agent": the monthly design and the first daily agent
           (methods moved out of chapter 3, with their results in brief) and what the final design took from them
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "v2_source"))
sys.path.insert(0, str(HERE))
from docxutil import body_elems, esc, ptext  # noqa: E402
from build_rq12 import replace_text, set_entry  # noqa: E402

PPR_BODY = '<w:pPr><w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>'
RPR = '<w:rPr><w:rFonts w:hint="cs"/>{b}<w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
APP_B = "پیوست ب: نسخه‌های پیشین عامل یادگیری تقویتی"


def run(text, bold=False):
    return f'<w:r>{RPR.format(b="<w:b/><w:bCs/>" if bold else "")}<w:t xml:space="preserve">{esc(text)}</w:t></w:r>'


def para(label, text):
    return f"<w:p>{PPR_BODY}{run(label, True) if label else ''}{run((' ' if label else '') + text) if text else ''}</w:p>"


# ================================================================================================ 3-3 and Table 3
M447_OLD = "تصمیم‌گیری ماه‌به‌ماه یا روزبه‌روز زیر عدم قطعیت رفتاری، مسئله‌ای ترتیبی است"
M447_NEW = "تصمیم‌گیری روزبه‌روز زیر عدم قطعیت رفتاری و با بودجۀ محدود، مسئله‌ای ترتیبی است"
M447_END_OLD = "همۀ سیاست‌های ایستا روی سال آموزش تنظیم شدند تا گزینه‌های مقایسۀ قوی باشند."
M447_END_NEW = ("همۀ سیاست‌های ایستا روی سال آموزش تنظیم شدند تا گزینه‌های مقایسۀ قوی باشند، و عامل نیز از بهترین آن‌ها "
                "آغاز می‌کند و تنها اصلاح آن را می‌آموزد (بخش ۳-۴-۱۷).")
T3_SIM_OLD = "شبیه‌ساز کلان ۲۲ منطقه‌ای با گام ماهانه و روزانه"
T3_SIM_NEW = "شبیه‌ساز کلان ۲۲ منطقه‌ای با گام روزانه"
T3_LEV_OLD = "اهرم‌ها محدودیت ورود و افزایش خدمات اتوبوس در هر منطقه‌اند و انتشار حمل‌ونقل جاده‌ای را تغییر می‌دهند"
T3_LEV_NEW = ("اهرم اصلی محدودیت ورود به هر منطقه با بودجۀ سالانه است و انتشار حمل‌ونقل جاده‌ای را تغییر می‌دهد؛ "
              "افزایش خدمات اتوبوس در نسخۀ ماهانۀ شبیه‌ساز سنجیده شد (پیوست ب)")

# ================================================================================================ 3-4-15 simulator
SIM = ("شبیه‌ساز در مقیاس ۲۲ منطقۀ شهرداری ساخته شد. هر دورۀ شبیه‌سازی یک سال و هر گام یک روز است و شبیه‌ساز برای "
       "۱۴۰۲ و ۱۴۰۳ جداگانه ساخته شد. گام روزانه انتخاب شد، زیرا مسئلۀ واقعی تهران روزانه است: آلودگی در روزهای آرام و "
       "سرد اوج می‌گیرد و ابزارهای شهر، مانند تعطیلی اضطراری، روزانه به کار می‌روند. همۀ ورودی‌های شبیه‌ساز از داده‌های "
       "همین پژوهش آمده‌اند: سفرهای روزانۀ خودروی شخصی و تاکسی اینترنتی میان مناطق و فاصلۀ آن‌ها از مدل ترافیک، انتشار "
       "خودرو و اتوبوس از سطح اول سیاهه، نیم‌رخ ماهانه از سهم بنزین، انتشار جاده‌ای هر منطقه از سطح دوم سیاهه، سهم هر "
       "منطقه از سفرهای جذب‌شده برای توزیع مسافران اتوبوس، سرعت متوسط شبکه و سرعت گزارش‌شدۀ مناطق. هر کمیت ماهانه "
       "به‌طور یکنواخت روی روزهای همان ماه پخش می‌شود.")
LEVERS = ("اهرم‌ها.", "اهرم اصلی، محدودیت ورود r در هر منطقه است: سهم سفرهای خودرویی ورودی به منطقه که حذف می‌شود، تا ۳۰ "
          "درصد، مشابه طرح ترافیک تهران. محدودیت بودجۀ سالانه دارد: مجموع محدودیت یک سال حداکثر معادل ۳۰ روز محدودیت "
          "کامل در همۀ مناطق است. مصرف بودجۀ هر روز برابر میانگین r مناطق تقسیم بر بیشینۀ آن است و درخواستی بیش از بودجۀ "
          "باقی‌مانده به‌تناسب کوچک می‌شود. شبیه‌ساز اهرم دومی هم دارد: افزایش خدمات اتوبوس b در هر منطقه، تا دو برابر "
          "خدمات پایه و با سقف سالانۀ ۲۵ درصد خدمات پایه. این اهرم در آزمایش اصلی خاموش است، زیرا خدمات اتوبوس روزبه‌روز "
          "تغییر نمی‌کند؛ اثر آن در نسخۀ ماهانۀ شبیه‌ساز سنجیده شد (پیوست ب).")
NOISE_OLD, NOISE_NEW = "تقاضای خودرو هر ماه نوفۀ لگ‌نرمال", "تقاضای خودرو هر روز نوفۀ لگ‌نرمال"
EXPOSURE = ("انرژی و مواجهه.", "ΔE انرژی گازوئیل خدمات افزودۀ اتوبوس است و با خاموش بودن این اهرم صفر می‌ماند. برای "
            "پیوند لایۀ تصمیم با لایۀ پیش‌بینی، ویژگی‌های انتشار جاده‌ای، کیلومتر–وسیله و نسبت حجم به ظرفیت هر منطقه به "
            "مقادیر شبیه‌سازی‌شده مقیاس می‌شوند و مدل فریزشدۀ پرسش دوم الگوی NO₂ همان روز را پیش‌بینی می‌کند. این مدل، "
            "شبکۀ توجه گراف روزانه با باد روی یال‌هاست (بخش ۳-۴-۱۲). مواجهۀ جمعیت با همان تعریف بخش ۳-۴-۱۱ محاسبه می‌شود "
            "و CO ایستگاه‌ها در سناریوها در مقدار مشاهده‌شده ثابت می‌ماند. اجرای مستقیم مدل حدود ۰٫۸ ثانیه برای هر گام "
            "زمان می‌برد؛ برای همین یک تقریب‌گر خطی از همان مدل ساخته شد: پاسخ هر منطقه به کاهش ۳۰ درصدی ویژگی‌های جاده‌ای "
            "آن یک بار برای همۀ روزهای سال محاسبه، و الگوی هر سناریو از جمع پاسخ‌های مقیاس‌شده ساخته شد، زیرا آزمون پاسخ "
            "مدل اثرها را محلی و جمع‌پذیر نشان داده بود. خطای تقریب‌گر در برابر مدل کامل روی ۲۰ سناریوی تصادفی اندازه‌گیری "
            "و گزارش شد.")
S_OLD = "ضریب s در طرح ماهانه برابر یک است و در طرح روزانه شدت آلودگی همان روز است."
S_NEW = ("ضریب s شدت آلودگی همان روز است: میانگین NO₂ مشاهده‌شدۀ دامنه در آن روز تقسیم بر میانگین سال؛ روزهای بدون داده "
         "میانگین ماه خود را می‌گیرند. هیچ سیاستی این شدت را نمی‌بیند؛ برای کاهش مواجهه در روزهای آلوده باید آن را از هوا و "
         "فصل حدس زد.")

# ================================================================================================ 3-4-16 static policies
STATIC = ("شش خانوادۀ سیاست ایستا تعریف شد (جدول 10). هر خانواده با جست‌وجوی شبکه‌ای روی سال آموزش و بر اساس میانگین "
          "بازدۀ ۸ دوره، با بذرهایی جدا از دوره‌های ارزیابی، تنظیم شد. در خانواده‌های یکنواخت و فصل سرد، شبکۀ جست‌وجو حول "
          "شدتی است که بودجه را تا پایان دوره می‌رساند، مانند ۰٫۰۲۵ در همۀ مناطق و همۀ روزها؛ در خانواده‌های متمرکز، اگر "
          "بودجه زودتر تمام شود، باقی سال بی‌محدودیت می‌ماند. دو خانواده محدودیت را روی چند منطقه متمرکز می‌کنند: یکی "
          "مناطق را بر اساس پیش‌بینی پایۀ آلودگی رتبه‌بندی می‌کند و دیگری بر اساس کیلومتر سفر خودرویی ورودی به منطقه، یعنی "
          "CO₂ای که محدودیت می‌تواند حذف کند. قاعدۀ روزهای کم‌باد، که در هر روز آرام همۀ مناطق را محدود می‌کند، قاعده‌ای "
          "واکنشی به هواست و به‌عنوان مقایسۀ ثانویه گزارش می‌شود، نه جزو گزینه‌های مقایسۀ اصلی. مجموعۀ سیاست‌ها ۳۷ سیاست "
          "ایستا و عامل یادگیری تقویتی است.")

# ================================================================================================ 3-4-17 agent
AGENT = [
    ("عامل یادگیری تقویتی.", "پرسش سوم این است که آیا مداخلۀ تطبیقی از قاعدۀ ثابت بهتر است. قاعده‌های ایستای ساده رقیب‌های "
     "قوی‌اند [۱۲۴]، [۱۲۵] و عاملی که از صفر می‌آموزد، باید ابتدا همان کاری را دوباره کشف کند که یک قاعدۀ ساده از پیش "
     "انجام می‌دهد. از این رو عامل به روش یادگیری سیاست باقی‌مانده [۱۶۵]، [۱۶۶] ساخته شد: از بهترین سیاست ایستای سال "
     "آموزش آغاز می‌کند و تنها اصلاح آن را می‌آموزد. عمل عامل در هر روز یک عدد c میان ‎-۱ و ۱ است. محدودیت آن روز در "
     "مناطق قاعدۀ پایه برابر محدودیت قاعدۀ پایه ضرب در یک به‌علاوۀ نیم c است، یعنی نصف تا یک‌ونیم برابر آن و حداکثر ۳۰ "
     "درصد؛ c برابر صفر همان قاعدۀ پایه است. به این ترتیب «کجا» را قاعدۀ پایه تعیین می‌کند و «کی و چقدر» را عامل. قاعدۀ "
     "پایه سیاستی است که بالاترین میانگین بازده را در دوره‌های تنظیم سال آموزش دارد و سال آزمون در انتخاب آن نقشی ندارد."),
    ("مشاهده.", "عامل در آغاز هر روز همان چیزهایی را می‌بیند که یک مدیر شهری صبح همان روز می‌داند: سینوس و کسینوس روز "
     "سال، درجه–روز گرمایش، باد (سرعت و دو مؤلفه) و دمای همان روز که روی سال استاندارد شده‌اند (در عمل، پیش‌بینی هوای همان "
     "روز)، بودجۀ باقی‌ماندۀ محدودیت، سهم باقی‌ماندۀ سال، پیامدهای روز قبل (سهم انتقال، سهم جذب داوطلبانه، کاهش نسبی CO₂ "
     "و تغییر نسبی زمان سفر)، و برای هر منطقه پیش‌بینی پایۀ مدل گراف و سهم آن از انتشار جاده‌ای. شدت آلودگی همان روز جزو "
     "مشاهده نیست."),
    ("قیمت بودجه در آموزش.", "خرج کردن بودجه امروز تا ماه‌ها بعد، وقتی بودجه تمام می‌شود، هزینه‌ای نشان نمی‌دهد؛ الگوریتم "
     "آموزش اما هر عمل را بیشتر با پاداش‌های چند هفتۀ بعد می‌سنجد و از این رو به خرج زودهنگام بودجه می‌گراید. برای رفع این "
     "مشکل، پاداش آموزش با روش شکل‌دهی پاداش مبتنی بر پتانسیل [۱۶۷] تغییر داده شد. پتانسیل هر حالت، قیمت یک روز محدودیت "
     "ضرب در روزهای باقی‌ماندۀ بودجه است و در پایان دوره صفر می‌شود؛ پس هر روز بهای روزهایی را که مصرف می‌کند می‌پردازد، و "
     "روز آخر بهای روزهای خرج‌نشده را نیز. جمع این بها در یک دوره برای هر سیاستی برابر قیمت ضرب در کل بودجه است؛ بنابراین "
     "سیاست بهینه تغییر نمی‌کند و تنها پیام هزینه زودتر به عامل می‌رسد. قیمت برابر میانگین بازدۀ قاعدۀ پایه در دوره‌های "
     "تنظیم، تقسیم بر ۳۰ روز است (۱٫۰۳ در ۱۴۰۲ و ۱٫۰۵ در ۱۴۰۳). این تغییر تنها در آموزش به کار می‌رود؛ ارزیابی و همۀ "
     "عددهای گزارش‌شده با پاداش رابطۀ ۳-۱۵ به دست آمده‌اند."),
    ("آموزش.", "عامل با الگوریتم بهینه‌سازی سیاست مجاور [۹] و پیاده‌سازی استاندارد آن، با شبکۀ سیاست پرسپترون چندلایه، "
     "آموزش دید. ابرپارامترها: ۷۳۰۰ گام (۲۰ دوره) در هر به‌روزرسانی، دسته‌های ۷۳۰ تایی، نرخ یادگیری ۰٫۰۰۰۳، ضریب تنزیل "
     "یک، چون بازدۀ ارزیابی تنزیل ندارد، ضریب برآورد مزیت تعمیم‌یافتۀ ۰٫۹۹ [۱۶۸]، انحراف معیار اولیۀ جست‌وجوی ۰٫۳۷ تا "
     "عامل نزدیک قاعدۀ پایه جست‌وجو کند، و بدون پاداش آنتروپی. برای هر سال آموزش سه عامل با سه بذر جدا، هر کدام ۸۰۰ هزار "
     "گام (حدود ۲۲۰۰ دوره)، آموزش دید و بازدۀ سه بذر در هر دوره میانگین گرفته شد."),
    ("انتخاب تنظیمات.", "این تنظیمات پیش از اجرای اصلی و تنها با سال ۱۴۰۲ و دوره‌های تنظیم آن انتخاب شدند. ابتدا با چند "
     "قاعدۀ دستی سنجیده شد که جای بهبود بر قاعدۀ پایه کجاست: پخش یکنواخت‌تر بودجه بازده را بهتر نکرد، ولی محدودیت بیشتر "
     "در روزهایی که هوا و فصل آلودگی بالا را پیش‌بینی می‌کنند و کمتر در بقیۀ روزها، حدود ۳ تا ۴ درصد بهبود داد. سپس دوازده "
     "تنظیم عامل در یک آزمایش مقدماتی با یک بذر سنجیده شد. عامل‌هایی که هر روز محدودیت هر منطقه را جداگانه تعیین "
     "می‌کردند، یا بدون قیمت بودجه آموزش دیدند، از قاعدۀ پایه پایین‌تر ماندند. تنظیم برگزیده پس از ۷۰۰ هزار گام به بازدۀ "
     "حدود ۳۲٫۰ در برابر ۳۰٫۸ قاعدۀ پایه رسید و پس از آن ثابت ماند. تنظیمات، قاعدۀ تصمیم و گزارش‌ها پیش از اجرای اصلی در "
     "سند طرح ثبت شدند."),
    ("ارزیابی.", "هر سیاست روی ۳۰ دورۀ هر سال ارزیابی شد. با اعداد تصادفی مشترک، دورۀ k برای همۀ سیاست‌ها پارامترهای "
     "رفتاری و نوفۀ یکسان دارد و مقایسه‌ها جفت‌شده‌اند. آموزش روی ۱۴۰۲ و آزمون روی ۱۴۰۳ و برعکس، دو انتقال زمانی اصلی‌اند؛ "
     "نتایج همان سال تنها گزارش می‌شوند. افزون بر مقایسۀ اصلی، چهار گزارش از پیش تعیین شد: نتیجۀ هر بذر جداگانه؛ "
     "زمان‌بندی خرج بودجه، یعنی روزهای محدودیت هر ماه و سهم آن در آبان تا بهمن و در روزهای آلوده‌تر از میانۀ سال؛ آزمون "
     "تطبیق‌پذیری، یعنی مقایسۀ عامل با قاعدۀ ثابتی که هر روز میانگین محدودیت سالانۀ خود عامل را در هر منطقه اعمال می‌کند، تا "
     "روشن شود برتری از تطبیق روزبه‌روز می‌آید یا از تخصیص بهتر؛ و تفکیک بازده به کاهش CO₂، زمان سفر و مواجهه. نسخه‌های "
     "پیشین عامل، یعنی طرح ماهانه با دو اهرم و عامل روزانه‌ای که از صفر می‌آموخت، در پیوست ب آمده‌اند."),
]

# ================================================================================================ 3-4-18, Table 11
SC_OLD = "از میان همۀ ۳۸ سیاست طرح ماهانه"
SC_NEW = "از میان همۀ ۳۸ سیاست، یعنی ۳۷ سیاست ایستا و عامل"
T11_ROW = ["سوم", "عامل یادگیری تقویتی که بهترین قاعدۀ ایستا را اصلاح می‌کند",
           "بهترین سیاست ایستای تنظیم‌شده از همۀ خانواده‌ها، به‌جز روزهای کم‌باد", "دو انتقال؛ میانگین بازدۀ دوره"]

# ================================================================================================ references
NEW_REFS = [
    'T. Silver, K. Allen, J. Tenenbaum, and L. Kaelbling, "Residual policy learning," arXiv:1812.06298, 2018.',
    'T. Johannink, S. Bahl, A. Nair, J. Luo, A. Kumar, M. Loskyll, J. A. Ojea, E. Solowjow, and S. Levine, "Residual '
    'reinforcement learning for robot control," in Proc. IEEE Int. Conf. Robotics and Automation (ICRA), 2019, '
    'pp. 6023–6029.',
    'A. Y. Ng, D. Harada, and S. Russell, "Policy invariance under reward transformations: Theory and application to '
    'reward shaping," in Proc. 16th Int. Conf. Machine Learning (ICML), 1999, pp. 278–287.',
]

# ================================================================================================ Appendix B
APP = [
    (None, "پیش از طرح نهایی پرسش سوم (بخش‌های ۳-۴-۱۵ تا ۳-۴-۱۷)، دو نسخۀ دیگر از عامل ساخته و آزموده شد. این پیوست روش "
     "و نتیجۀ آن‌ها را کوتاه می‌آورد، زیرا طرح نهایی از درس‌های آن‌ها ساخته شد."),
    ("ب-۱. طرح ماهانه با دو اهرم", ""),
    (None, "در نسخۀ نخست، هر گام یک ماه بود و عامل هر ماه هر دو اهرم، یعنی محدودیت ورود و افزایش خدمات اتوبوس، را در هر "
     "۲۲ منطقه تعیین می‌کرد (۴۴ عدد). بودجۀ محدودیت وجود نداشت، بودجۀ سالانۀ اتوبوس ۲۵ درصد خدمات پایه بود و ضریب s در "
     "پاداش برابر یک بود. سیاست‌های ایستا چهار خانوادۀ بدون اقدام، یکنواخت، فصل سرد و کانون بر اساس آلودگی بودند، با r از "
     "۰٫۱، ۰٫۲ و ۰٫۳ و b از ۰، ۰٫۵ و ۱ (۳۷ سیاست)، و با ۱۶ دوره تنظیم شدند. عامل با ۱۲۰۰ گام در هر به‌روزرسانی، دسته‌های "
     "۱۲۰ تایی و ضریب تنزیل ۰٫۹۹، ۱۵۰ هزار گام برای هر بذر آموزش دید و هر سیاست روی ۱۰۰ دوره ارزیابی شد."),
    (None, "عامل به حدود ۹۹ درصد بازدۀ بهترین سیاست ایستا، یعنی محدودیت یکنواخت ۳۰ درصد همراه با دو برابر شدن خدمات "
     "اتوبوس، رسید ولی از آن بالاتر نرفت: اختلاف ‎-۰٫۰۳ و ‎-۰٫۰۴، با هر دو بازه زیر صفر. بدون بودجۀ محدودیت و با ماه‌هایی "
     "که پیش‌بینی‌پذیرند، یک سیاست ثابت می‌تواند بهینه باشد. در تحلیل حساسیت وزن زمان سفر، با وزن چهار عامل ۰٫۲۱ و ۰٫۲۴ "
     "از بهترین سیاست ایستا بالاتر بود و با وزن‌های ۰٫۲۵ تا دو اختلاف میان ‎-۰٫۰۵ و ‎+۰٫۰۱ بود. انتخاب سیاست با شبیه‌سازی در "
     "این نسخه نیز ریسک را به‌طور قطعی کاهش داد (برتری ارزش در معرض خطر شرطی ۲٫۳۷ و ۲٫۱۹)."),
    ("ب-۲. عامل روزانه‌ای که از صفر می‌آموخت", ""),
    (None, "نسخۀ دوم همان شبیه‌ساز روزانۀ طرح نهایی، با بودجۀ ۳۰ روز، را داشت، ولی عامل از صفر می‌آموخت و هر روز محدودیت "
     "هر منطقه را جداگانه تعیین می‌کرد، با ضریب تنزیل ۰٫۹۹، ۳۶۵۰ گام در هر به‌روزرسانی، دسته‌های ۳۶۵ تایی و دو میلیون گام "
     "آموزش. خانوادۀ کانون بر اساس کیلومتر سفر در این نسخه نبود. این عامل از همۀ سیاست‌های ایستای آن زمان بهتر بود (برتری "
     "۱٫۲۶ و ۲٫۲۴ بر کانون بر اساس آلودگی)، ولی کل بودجه را در چهار ماه نخست سال خرج کرد و هیچ بخشی از محدودیتش در ۱۰ "
     "درصد آلوده‌ترین روزها نبود."),
    (None, "برای فهم این‌که برتری از کجا می‌آید، پس از دیدن نتایج دو بررسی افزوده شد. نخست، خانوادۀ کانون بر اساس کیلومتر سفر "
     "خودرویی ورودی؛ بهترین عضو آن، محدودیت ۲۰ درصد هر روز در سه منطقۀ پرسفر، از عامل بسیار بهتر بود (اختلاف عامل ‎-۹٫۹ و "
     "‎-۹٫۲). دوم، آموزش دوبارۀ عامل با ضریب تنزیل ۰٫۹۹۹ و یک، که شکاف را کمتر کرد ولی از میان نبرد (‎-۷٫۲ و ‎-۶٫۲ و نیز "
     "‎-۶٫۳ و ‎-۶٫۲). پس برتری اولیۀ عامل از انتخاب مناطق پرسفر می‌آمد، نه از زمان‌بندی، و قاعدۀ ساده‌ای که همین کار را "
     "می‌کرد از آن بهتر بود."),
    ("ب-۳. درس‌ها برای طرح نهایی", ""),
    (None, "طرح نهایی بر سه درس این دو نسخه بنا شد. نخست، قاعدۀ کانون بر اساس کیلومتر سفر رقیبی قوی است؛ از این رو در طرح "
     "نهایی یکی از خانواده‌های ایستای اصلی است. دوم، عاملی که از صفر می‌آموزد باید همان کاری را دوباره کشف کند که قاعدۀ ساده "
     "انجام می‌دهد؛ از این رو عامل نهایی از بهترین قاعدۀ ایستا آغاز می‌کند. سوم، عامل بدون قیمت بودجه، حتی با ضریب تنزیل یک، "
     "بودجه را زود خرج می‌کند؛ از این رو در آموزش عامل نهایی قیمت بودجه به کار رفت. همۀ این تصمیم‌ها پیش از اجرای نهایی و "
     "تنها با سال آموزش ۱۴۰۲ گرفته شدند."),
]


# ================================================================================================ table helpers
def cells(row):
    return list(re.finditer(r"<w:tc>.*?</w:tc>", row, flags=re.S))


def set_cell(tc, text):
    """one run with the cell's first run formatting"""
    p = re.search(r"<w:p[ >].*?</w:p>", tc, flags=re.S)
    ppr = re.search(r"<w:pPr>.*?</w:pPr>", p.group(0), flags=re.S)
    rpr = re.search(r"<w:rPr>.*?</w:rPr>", p.group(0)[ppr.end() if ppr else 0:], flags=re.S)
    newp = (f'<w:p>{ppr.group(0) if ppr else ""}<w:r>{rpr.group(0) if rpr else ""}'
            f'<w:t xml:space="preserve">{esc(text)}</w:t></w:r></w:p>')
    return tc[:p.start()] + newp + tc[p.end():]


def set_width(tc, pct):
    return re.sub(r'<w:tcW w:w="\d+" w:type="pct"/>', f'<w:tcW w:w="{pct}" w:type="pct"/>', tc, count=1)


def table10(tbl):
    rows = re.findall(r"<w:tr[ >].*?</w:tr>", tbl, flags=re.S)
    assert len(rows) == 7, len(rows)
    texts = {
        "هیچ محدودیت و افزایش خدماتی": "هیچ محدودیتی",
        "r و b یکسان در همۀ مناطق و همۀ گام‌ها": "r یکسان در همۀ مناطق و همۀ روزها",
        "همان، فقط در k منطقه با بیشترین پیش‌بینی پایه": "r در k منطقه با بیشترین پیش‌بینی پایۀ آلودگی، همۀ روزها",
        "کانون بر اساس کیلومتر سفر (افزوده پس از نتایج)": "کانون بر اساس کیلومتر سفر",
        "r در k منطقه با بیشترین کیلومتر سفر خودرویی ورودی": "r در k منطقه با بیشترین کیلومتر سفر خودرویی ورودی، همۀ روزها",
        "شبکۀ جست‌وجو (روزانه)": "شبکۀ جست‌وجو",
    }
    out = []
    for r in rows:
        cs = cells(r)
        assert len(cs) == 4
        keep = [cs[0].group(0), cs[1].group(0), cs[3].group(0)]
        keep = [set_cell(c, texts[ptext(c).strip()]) if ptext(c).strip() in texts else c for c in keep]
        keep = [set_width(c, w) for c, w in zip(keep, (1100, 1900, 2000))]
        out.append(r[:cs[0].start()] + "".join(keep) + r[cs[3].end():])
    used = sum(ptext(r).count(k) for r in rows for k in texts)
    assert used == len(texts), used
    out[5], out[6] = out[6], out[5]                         # kanoon by car-km before the secondary calm rule
    assert ptext(out[6]).startswith("روزهای کم‌باد")
    a, b = tbl.index(rows[0]), tbl.rindex(rows[-1]) + len(rows[-1])
    tbl = tbl[:a] + "".join(out) + tbl[b:]
    grid = '<w:tblGrid><w:gridCol w:w="1994"/><w:gridCol w:w="3443"/><w:gridCol w:w="3623"/></w:tblGrid>'
    tbl, k = re.subn(r"<w:tblGrid>.*?</w:tblGrid>", grid, tbl, count=1, flags=re.S)
    assert k == 1
    return tbl


def table11(tbl):
    rows = re.findall(r"<w:tr[ >].*?</w:tr>", tbl, flags=re.S)
    monthly = [r for r in rows if "عامل یادگیری تقویتی (ماهانه)" in ptext(r)]
    daily = [r for r in rows if ptext(r).startswith("سوم") and "عامل روزانه" in ptext(r)]
    assert len(monthly) == 1 and len(daily) == 1
    cs = cells(monthly[0])
    new = monthly[0][:cs[0].start()] + "".join(set_cell(c.group(0), t) for c, t in zip(cs, T11_ROW)) + monthly[0][cs[-1].end():]
    return tbl.replace(monthly[0], new, 1).replace(daily[0], "", 1)


def main(D):
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    assert APP_B not in x, "already applied"
    fn = D / "word/footnotes.xml"
    if fn.exists():
        assert not re.search(r"\[(۱۶[۵-۷])\]", ptext(fn.read_text(encoding="utf-8"))), "a footnote cites [165]-[167]"
    E = body_elems(x)
    P = [x[s:e] for s, e, t in E]
    T = [t for s, e, t in E]
    new, after = {}, {}

    def one(pred, what, lo=0, hi=None):
        hits = [i for i in range(lo, len(P) if hi is None else hi) if pred(P[i])]
        assert len(hits) == 1, (what, len(hits))
        return hits[0]

    def is_h(p, lv, text):
        return f'w:val="Heading{lv}"' in p and ptext(p).strip() == text

    # ---- 3-3 and Table 3
    k447 = one(lambda p: ptext(p).startswith("انتخاب شبیه‌سازی و یادگیری تقویتی."), "3-3 simulation and RL")
    new[k447] = replace_text(replace_text(P[k447], M447_OLD, M447_NEW), M447_END_OLD, M447_END_NEW)
    k_t3 = one(lambda p: 'CaptionforTables' in p and ptext(p).startswith("جدول 3-"), "Table 3 caption")
    assert T[k_t3 + 1] == "tbl"
    new[k_t3 + 1] = replace_text(replace_text(P[k_t3 + 1], T3_SIM_OLD, T3_SIM_NEW), T3_LEV_OLD, T3_LEV_NEW)

    # ---- 3-4-15
    h15 = one(lambda p: is_h(p, 3, "شبیه‌ساز سیاست (پرسش سوم)"), "3-4-15")
    h16 = one(lambda p: is_h(p, 3, "سیاست‌ها و عامل یادگیری تقویتی"), "3-4-16")
    h17 = one(lambda p: is_h(p, 3, "طرح روزانۀ شبیه‌ساز با بودجۀ محدودیت"), "3-4-17")
    h18 = one(lambda p: is_h(p, 3, "کارنامۀ سیاست‌ها (پرسش چهارم)"), "3-4-18")
    h19 = one(lambda p: is_h(p, 3, "مقایسه‌ها و برآورد عدم قطعیت"), "3-4-19")
    assert h15 < h16 < h17 < h18 < h19
    assert ptext(P[h15 + 1]).startswith("شبیه‌ساز در مقیاس ۲۲ منطقۀ شهرداری و ۱۲ ماه شمسی")
    new[h15 + 1] = para(None, SIM)
    k = one(lambda p: ptext(p).startswith("اهرم‌ها."), "levers", h15, h16)
    new[k] = para(*LEVERS)
    k = one(lambda p: NOISE_OLD in ptext(p), "noise", h15, h16)
    new[k] = replace_text(P[k], NOISE_OLD, NOISE_NEW)
    k = one(lambda p: ptext(p).startswith("انرژی و مواجهه."), "exposure", h15, h16)
    new[k] = para(*EXPOSURE)
    k = one(lambda p: S_OLD in ptext(p), "severity", h15, h16)
    new[k] = replace_text(P[k], S_OLD, S_NEW)

    # ---- 3-4-16 static policies
    new[h16] = replace_text(P[h16], "سیاست‌ها و عامل یادگیری تقویتی", "سیاست‌های ایستا")
    k = one(lambda p: ptext(p).startswith("سیاست‌های ایستا. چهار خانوادۀ"), "static", h16, h17)
    new[k] = para(None, STATIC)
    k10 = one(lambda p: 'CaptionforTables' in p and ptext(p).startswith("جدول 10-"), "Table 10 caption", h16, h17)
    assert T[k10 + 1] == "tbl"
    new[k10 + 1] = table10(P[k10 + 1])
    k_ag = one(lambda p: ptext(p).startswith("عامل یادگیری تقویتی. عامل با الگوریتم"), "old agent", h16, h17)
    k_ev = one(lambda p: ptext(p).startswith("ارزیابی. هر سیاست روی ۱۰۰ دور"), "old evaluation", h16, h17)
    assert k_ev == k_ag + 1 == h17 - 1
    new[k_ag] = new[k_ev] = ""

    # ---- 3-4-17 agent
    new[h17] = replace_text(P[h17], "طرح روزانۀ شبیه‌ساز با بودجۀ محدودیت", "عامل یادگیری تقویتی")
    old17 = list(range(h17 + 1, h18))
    assert [ptext(P[i])[:12] for i in old17] == ["در طرح ماهان", "جملۀ مواجهه ", "عامل روزانه "], [ptext(P[i])[:12] for i in old17]
    new[old17[0]] = "".join(para(*a) for a in AGENT)
    for i in old17[1:]:
        new[i] = ""

    # ---- 3-4-18 scorecard, Table 11
    k = one(lambda p: SC_OLD in ptext(p), "scorecard", h18, h19)
    new[k] = replace_text(P[k], SC_OLD, SC_NEW)
    k11 = one(lambda p: 'CaptionforTables' in p and ptext(p).startswith("جدول 11-"), "Table 11 caption", h19)
    assert T[k11 + 1] == "tbl"
    new[k11 + 1] = table11(P[k11 + 1])

    # ---- citations [166] -> [169] (bootstrap, 3-4-19) and [167] -> [170] (chapter 4)
    refs_h = one(lambda p: is_h(p, 1, "مراجع"), "references")
    for old, nw in (("[۱۶۶]", "[۱۶۹]"), ("[۱۶۷]", "[۱۷۰]")):
        hits = [i for i in range(refs_h) if old in ptext(P[i])]          # in the original text
        assert len(hits) == 1, (old, hits)
        new[hits[0]] = replace_text(new.get(hits[0], P[hits[0]]), old, nw)

    # ---- reference list: three new entries [165]-[167], old [165]-[167] -> [168]-[170]
    r165 = one(lambda p: ptext(p).startswith("[165]"), "ref 165", refs_h)
    assert ptext(P[r165 + 1]).startswith("[166]") and ptext(P[r165 + 2]).startswith("[167]")
    assert not any(ptext(P[i]).startswith("[168]") for i in range(refs_h, len(P)))

    def renum(p, a, b):
        return p.replace(f"<w:t>[{a}]</w:t>", f"<w:t>[{b}]</w:t>", 1)
    tmpl = P[r165]
    body = re.search(r'(<w:r><w:t xml:space="preserve">)(.*?)(</w:t></w:r></w:p>)$', tmpl, flags=re.S)
    assert body
    made = [renum(tmpl[:body.start(2)] + esc(t) + tmpl[body.end(2):], 165, 165 + j) for j, t in enumerate(NEW_REFS)]
    new[r165] = "".join(made) + renum(P[r165], 165, 168)
    new[r165 + 1] = renum(P[r165 + 1], 166, 169)
    new[r165 + 2] = renum(P[r165 + 2], 167, 170)

    # ---- Appendix B after the last paragraph of Appendix A
    hA = one(lambda p: 'w:val="Heading2"' in p and ptext(p).strip().startswith("پیوست الف:"), "appendix A")
    sect = next(i for i in range(hA, len(P)) if "<w:sectPr" in P[i])
    bid = max(int(i) for i in re.findall(r'<w:bookmarkStart w:id="(\d+)"', x)) + 1
    name = f"_Toc9{bid:08d}"
    hB = re.sub(r'<w:bookmarkStart w:id="\d+" w:name="_Toc\d+"/>', f'<w:bookmarkStart w:id="{bid}" w:name="{name}"/>', P[hA], count=1)
    hB = re.sub(r'<w:bookmarkEnd w:id="\d+"/>', f'<w:bookmarkEnd w:id="{bid}"/>', hB, count=1)
    hB = replace_text(hB.replace("<w:lastRenderedPageBreak/>", ""), ptext(P[hA]).strip(), APP_B)
    hB = hB.replace('<w:pStyle w:val="Heading2"/>', '<w:pStyle w:val="Heading2"/><w:pageBreakBefore/>', 1)
    after[sect - 1] = hB + "".join(para(*a) for a in APP)

    # ---- table of contents entry of Appendix B, right after the one of Appendix A
    bmA = re.search(r'w:name="(_Toc\d+)"', P[hA]).group(1)
    kA = one(lambda p: f'w:anchor="{bmA}"' in p and 'w:val="TOC2"' in p, "TOC entry of appendix A")
    after[kA] = set_entry(P[kA], anchor=name, text=APP_B)

    # ---- assemble
    parts, pos = [], 0
    for k, (s, e, t) in enumerate(E):
        parts += [x[pos:s], new.get(k, P[k]), after.get(k, "")]
        pos = e
    x = "".join(parts) + x[pos:]
    DOC.write_text(x, encoding="utf-8")
    print("chapter 3 (questions 3 and 4) rewritten; appendix B added; references 165-167 new, old 165-167 -> 168-170")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
