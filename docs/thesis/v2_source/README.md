# نسخهٔ دوم پایان‌نامه (`thesis_v2_chapters_1-5.docx`)

> **اصلاح‌های بازبینی (آذر ۱۴۰۵).** پس از ساختن این نسخه، اصلاح‌های بازبینی فصل‌های ۳ و ۴ (پرسش‌های اول و دوم) با `docs/thesis/review/source/apply_fixes.py` روی همین فایل اعمال شدند. فهرست و دلیل هر اصلاح در `docs/thesis/review/issues.md` آمده است. یکی از اصلاح‌ها منبع تازهٔ [157] است (بارث و بوریبونسومسین ۲۰۰۸، برای منحنی مصرف سوخت بر حسب سرعت در بخش ۳-۴-۵). منابع ۱۵۷ تا ۱۶۶ یک شماره جلو رفتند و شمار منابع ۱۶۷ شد. `references_notes_v2.md` و `references_v2.ris` هم به‌روز شدند. سپس با `docs/thesis/review/source/apply_proposal.py` با پروپوزال هماهنگ شد: دانشکده و رشته (مهندسی صنایع، سیستم‌های اطلاعاتی)، عنوان مصوب، هدف‌ها، فرضیه‌ها و پرسش‌های عین پروپوزال در فصل ۱، و جدول تازهٔ ۳ «تفاوت روش این پژوهش با طرح تحقیق مصوب» در بخش ۳-۳. با این جدول، جدول‌های ۳ تا ۲۸ پیشین ۴ تا ۲۹ شدند. در پایان، `docs/thesis/review/source/simplify_supp.py` بخش‌های تکمیلی ۳-۴-۱۴ و ۴-۲-۹ را کوتاه کرد و جزئیاتشان را به پیوست الف برد؛ جدول آزمون‌های آماری (جدول ۲۲ پیشین) جدول ۲۹ شد و جدول‌های ۲۳ تا ۲۹ پیشین ۲۲ تا ۲۸ شدند. پس از آن، اصلاح‌های بازبینی بخش به بخش (مقایسهٔ متن با کد) با `docs/thesis/review/source/apply_steps.py` اعمال می‌شوند. گام ۱۵ اصلاح‌های بازبینی کامل پایان‌نامه است: هماهنگی فصل‌های ۱، ۳ و ۵ با طرح روزانهٔ پرسش‌های سوم و چهارم، ستون «سیاست‌های زیان‌آور» جدول ۲۴ پس از اصلاح شمارش بازده‌های گردشده (`loss_shares` در `src/tehran_carbon/evaluation/policy_tests.py`؛ اجرای `runs/20261203-141259_hypothesis_H4r_6b2e82`)، و ارجاع متن به جدول‌های ۱۶ و ۲۶. گام ۱۶ در کل پایان‌نامه، هم در متن و هم در برچسب شکل‌ها، «ۀ» را «ه» می‌نویسد (شیوه، نه شیوۀ). شکل‌های ۲ تا ۸ با `fa_figures.py` (بازگردانده از کامیت `5210f6d`)، شکل ۱ و ۹ با `make_figure.py` و `fig_reach.py`، و شکل‌های ۱۰ و ۱۱ با `thesis_rq34.py` از نو کشیده می‌شوند. هر اسکریپت تازه‌ای که پس از این گام متنی را در سند جست‌وجو کند، باید «ه» را جست‌وجو کند. همین گام با همان شکل‌ها روی نسخهٔ بازبینی فصل‌های ۳ و ۴ هم اجرا شد (`apply_no_hamza.py <نسخهٔ بازبینی بازشده> figs16 ../docs/analysis/rq3_results 7`). داشبورد (`docs/dashboard/index.html`) هم همین‌طور نوشته می‌شود. برای ساختن دوباره، پس از گام ۶ پایین، گام‌های ۷ تا ۱۶ را هم اجرا کنید.

> **بازنویسی روش پرسش‌های سوم و چهارم (آذر ۱۴۰۵).** پس از گام ۹، `docs/thesis/review/source/apply_rq3_ch3.py` بخش‌های ۳-۳ (جدول ۳)، ۳-۴-۱۵ تا ۳-۴-۱۸ (جدول‌های ۱۰ و ۱۱) را با طرح نهایی عامل (`docs/design_rq3_residual.md`، آزمایش `rq3_daily_residual_v1`) بازنویسی کرد: شبیه‌ساز روزانه، شش خانوادهٔ سیاست ایستا و عامل باقی‌مانده که از بهترین قاعدهٔ ایستا شروع می‌کند. سه منبع تازه افزوده شد: [165] سیلور و همکاران ۲۰۱۸، [166] یوهانینک و همکاران ۲۰۱۹ (یادگیری باقی‌مانده) و [167] انگ، هارادا و راسل ۱۹۹۹ (شکل‌دهی پاداش)؛ منابع ۱۶۵ تا ۱۶۷ پیشین ۱۶۸ تا ۱۷۰ شدند و شمار منابع ۱۷۰ شد. طرح ماهانه و عامل روزانهٔ از صفر با نتیجه‌هایشان به پیوست تازهٔ ب رفتند. گام ۱۰ پایین همین بازنویسی است.

> **نتیجه‌های پرسش‌های سوم و چهارم در فصل ۴ (آذر ۱۴۰۵).** پس از گام ۱۰، `docs/thesis/review/source/apply_rq34_ch4.py` بخش‌های ۴-۲-۱۰ تا ۴-۲-۱۲ و بحث یادگیری تقویتی (۴-۳-۴) را با نتیجه‌های آزمایش نهایی بازنویسی کرد (گام ۱۱). همۀ عددها از `docs/analysis/rq3_results/` خوانده می‌شوند که `docs/analysis/rq3_results/thesis_rq34.py` از پوشۀ اجرای `rq3_daily_residual_v1` می‌سازد، و از فایل‌های تصمیم H3r و H4r. شکل‌های پیشین ۱۰ (وزن زمان سفر) و ۱۱ (نقشۀ مناطق) و جدول پیشین ۲۴ (عامل روزانۀ از صفر) برداشته شدند، زیرا نتیجه‌هایشان در پیوست ب آمده است؛ شکل‌های ۱۲ تا ۱۴ پیشین ۱۰ تا ۱۲ و جدول‌های ۲۵ تا ۲۹ پیشین ۲۳ تا ۲۸ شدند. سپس `docs/thesis/review/source/apply_ch5_abstracts.py` چکیده‌های فارسی و انگلیسی، پاسخ پرسش‌های سوم و چهارم در فصل ۵ (۵-۲)، نوآوری یادگیری تقویتی، محدودیت‌ها و دو پیشنهاد پژوهش آینده، و سه جای فصل ۱ (هدف علمی سوم، شیوۀ پاسخ پرسش سوم و خلاصۀ روش) را با همین نتیجه‌ها هماهنگ کرد (گام ۱۲). در پایان، `docs/thesis/review/source/apply_consistency.py` دو جملهٔ باقی‌مانده از نسخه‌های پیشین را درست کرد (گام ۱۳): بحث شبکهٔ گراف (۴-۳-۲) جملهٔ مواجهه را «بخش کوچکی از پاداش» می‌نامید، در حالی که این جمله ۲۸ تا ۳۴ درصد بازده است و برتری عامل از آن می‌آید؛ و فهرست صحت‌سنجی فصل ۳ وزن زمان سفر و ضریب تنزیل را بی‌اشاره به پیوست ب در تحلیل حساسیت می‌آورد. سپس `docs/thesis/review/source/apply_ch2_residual.py` دو ایدهٔ عامل نهایی را به مرور ادبیات افزود (گام ۱۴): یک پاراگراف در پایان ۲-۳-۹ دربارهٔ یادگیری سیاست باقی‌مانده (سیلور و همکاران ۲۰۱۸؛ یوهانینک و همکاران ۲۰۱۹) و شکل‌دهی پاداش مبتنی بر پتانسیل (انگ و همکاران ۱۹۹۹)، و یک جمله در شکاف پنجم (۲-۴). این سه منبع اکنون نخستین بار در فصل ۲ ارجاع می‌گیرند، پس ارجاع‌ها به ترتیب نخستین ارجاع دوباره شماره خوردند: [165] تا [167] پیشین اکنون [128] تا [130]اند و [128] تا [164] پیشین سه شماره جلو رفتند؛ `docs/thesis/references_notes_v2.md` هم با همین شماره‌ها به‌روز شد. ده پاورقی بی‌ارجاع که از بازنویسی‌های پیشین فصل‌های ۳ و ۴ مانده بودند و هرگز دیده نمی‌شدند نیز برداشته شدند. اکنون همۀ فصل‌ها نتیجۀ نهایی پرسش سوم را دارند.

فایل `docs/thesis/thesis_v2_chapters_1-5.docx` نسخهٔ تازهٔ پایان‌نامه است و فایل‌های پیشین (`thesis_chapters_2-5.docx`، `thesis_chapters_3-5.docx` و `thesis_chapters_3-5_RQ1-RQ2.docx`) از ۳ دسامبر ۲۰۲۶ از پوشه پاک شده‌اند و فقط در تاریخچهٔ git (کامیت `7af3286`) هستند. پایهٔ آن همان فایل کامل فصل‌های ۳ تا ۵ با اصلاح‌های داوری است (گام ۱ و ۲ پایین)، به‌علاوهٔ:

1. **جلد و چکیده‌ها**: عنوان «همجوشی داده‌های چندوجهی برای تحلیل پیش‌بینانۀ کاهش ردپای کربن در تهران»، نام دانشجو و استاد راهنما، چکیده و واژگان کلیدی فارسی و انگلیسی، و عنوان در سربرگ صفحه‌ها. دانشکده، گرایش، تاریخ، تقدیم و تشکر برای پر کردن شما مانده‌اند.
2. **فصل اول کامل** (متن در `content_v2.py`): ۱-۱ مقدمه تا ۱-۱۰ ساختار پایان‌نامه، با هدف اصلی، شش هدف فرعی، پنج فرضیه، چهار پرسش، محدوده و مفروضات، روش و تعریف‌ها.
3. **فصل دوم به‌روز** (`content_ch2.py`، بر پایهٔ `content.py` نسخهٔ نخست): بخش تازهٔ ۲-۳-۵ «شبکه‌های گراف در برابر رگرسیون مکانی و نقش شعاع دید»، افزوده‌هایی در NO₂ ماهواره‌ای، یادگیری ماشین کربن، شبکه‌های گراف آلودگی، ارزیابی مدل‌های مکانی و تهران؛ ۳۹ منبع تازه از مقالهٔ شاخهٔ `paper_TC`؛ ستون «رقیب با شعاع دید برابر» و دو ردیف تازه در شکل ۱؛ شش ردیف تازه در جدول ۱ (۴۳ مقاله).
4. **نتایج شاخهٔ `paper_TC` در فصل‌های ۳ تا ۵**:
   - بخش تازهٔ ۳-۴-۱۴ «بررسی‌های تکمیلی پرسش‌های اول و دوم»: شعاع دید، کنترل نشت، پنج بذر، عملگر فیزیکی بخشی، استنباط با بلوک‌های کم (آزمون دقیق جایگشت علامت، جک‌نایف، آزمون هم‌ارزی، هولم) و ویژگی‌های هدف؛
   - بخش تازهٔ ۴-۲-۹ با شکل ۹ (مهارت بر حسب شعاع دید، از `reach_curve.csv` با `fig_reach.py`)، جدول ۲۰ (مهارت بر حسب شعاع دید) و جدول ۲۱ (اختلاف شبکهٔ گراف با رقیب‌ها)؛
   - بحث ۴-۳-۱ و ۴-۳-۲ و ۴-۳-۶، نتیجه‌گیری پرسش‌های اول و دوم، نوآوری‌ها، محدودیت‌ها و پیشنهادها در فصل پنجم، چهار ردیف تازه در جدول خلاصه (جدول ۲۷)، و یک خانه از جدول پیامدهای سیاستی.
   - پرسش‌های سوم و چهارم دست نخوردند: ورودی‌های آن‌ها در دو شاخه یکی است.
5. **شماره‌گذاری دوباره**: شکل‌های ۹ به بعد یک شماره و جدول‌های ۲۰ به بعد دو شماره جلو رفتند، و همهٔ ارجاع‌های متن به آن‌ها هم؛ بخش‌های ۳-۴-۱۴ به بعد و ۴-۲-۹ به بعد یک شماره جلو رفتند. ارجاع‌ها به ترتیب نخستین ارجاع در کل پایان‌نامه (IEEE) دوباره شماره خوردند: ۱۶۶ منبع. هر ارجاع قدیمی فصل‌های ۳ تا ۵ پس از شماره‌گذاری به همان متن منبع پیشین اشاره می‌کند (بررسی خودکار: ۴۶ منبع، ۳۵ پاراگراف).
6. **فهرست مطالب، اشکال و جداول** از روی همهٔ عنوان‌ها و زیرنویس‌ها دوباره ساخته شدند و شمارهٔ صفحه از یک خروجی PDF لیبره‌آفیس آمد. یادداشت‌های قرمز قالب («فهرست را به‌روز کنید و این متن را حذف کنید») برداشته شدند. Word هنگام باز شدن می‌پرسد فیلدها به‌روز شوند یا نه: **بله** بزنید تا شمارهٔ صفحه‌ها با Word یکی شوند.

فهرست همهٔ منابع، محل ارجاع و دلیل آوردن منابع تازه: `docs/thesis/references_notes_v2.md`. فایل وارد کردن در Mendeley یا EndNote: `docs/thesis/references_v2.ris` (همهٔ منابعی که از پایان‌نامهٔ اولیه نبودند).

عددهای بخش‌های ۳-۴-۱۴ و ۴-۲-۹ از اجراهای بدون نشت با پنج بذر در `docs/paper/results_stageA` شاخهٔ `paper_TC` آمده‌اند و برای همین اندکی با عددهای بخش‌های ۴-۲-۵ تا ۴-۲-۸ (سه بذر، طرح اصلی) فرق دارند؛ این در متن گفته شده است.

## ساختن دوباره

پیش‌نیاز: Python 3 با Pillow و Matplotlib 3.11 یا تازه‌تر (برای شکل ۹؛ نسخه‌های قدیمی‌تر `arabic_reshaper` و `python-bidi` می‌خواهند)، LibreOffice، Poppler، Node با Playwright، و قلم Vazirmatn (`npm install vazirmatn`).

```bash
# 1) باز کردن فایل‌ها
mkdir -p build && cd build
# فایل‌های پایه از تاریخچهٔ git (از ۳ دسامبر ۲۰۲۶ در پوشه نیستند)
git -C .. show 7af3286:docs/thesis/thesis_chapters_3-5.docx > thesis_chapters_3-5.docx
git -C .. show 7af3286:docs/thesis/thesis_chapters_3-5_RQ1-RQ2.docx > thesis_chapters_3-5_RQ1-RQ2.docx
unzip -q thesis_chapters_3-5.docx -d full
unzip -q thesis_chapters_3-5_RQ1-RQ2.docx -d rq12
# 2) اصلاح‌های داوری روی فایل کامل (همان گام نسخهٔ نخست)
python ../docs/thesis/ch2_source/port_review_fixes.py full rq12 full_fixed
# 3) شکل ۱ (ماتریس شکاف) و شکل ۹ (شعاع دید)
python ../docs/thesis/v2_source/make_figure.py node_modules/vazirmatn/fonts/ttf figure1.html
node ../docs/thesis/v2_source/shot.js "$PWD/figure1.html" figure1.png
python -c "from PIL import Image; Image.open('figure1.png').convert('RGB').save('figure1.jpg', quality=93)"
mkdir -p figs && python ../docs/thesis/v2_source/fig_reach.py ../docs/thesis/v2_source/reach_curve.csv node_modules/vazirmatn/fonts/ttf figs/fig_reach.png
# 4) فصل اول، فصل دوم، به‌روزرسانی فصل‌های ۳ تا ۵، شماره‌گذاری ارجاع‌ها، فهرست منابع و فایل RIS
python ../docs/thesis/v2_source/build_v2.py full_fixed final figure1.jpg figs references_v2.ris ../docs/thesis/v2_source/lit > build_log.json
# 5) فهرست مطالب و فهرست‌های شکل و جدول: ساختار، سپس شمارهٔ صفحه از خروجی PDF
python ../docs/thesis/v2_source/tocfix_v2.py structure final
(cd final && zip -qXrD ../thesis.docx .) && soffice --headless --convert-to pdf thesis.docx
python ../docs/thesis/v2_source/tocfix_v2.py pages final thesis.pdf
rm thesis.docx && (cd final && zip -qXrD ../thesis_v2_chapters_1-5.docx .)
# 6) یادداشت منابع
python ../docs/thesis/v2_source/notes_v2.py final references_notes_v2.md build_log.json
# 7) اصلاح‌های بازبینی فصل‌های ۳ و ۴
rm -rf fixed && mkdir fixed && (cd fixed && unzip -q ../thesis_v2_chapters_1-5.docx)
python ../docs/thesis/review/source/apply_fixes.py fixed
# 8) هماهنگی با پروپوزال و انتقال جزئیات بخش‌های تکمیلی به پیوست الف، سپس فهرست‌ها و شمارهٔ صفحه از نو
python ../docs/thesis/review/source/apply_proposal.py fixed
python ../docs/thesis/review/source/simplify_supp.py fixed
python ../docs/thesis/v2_source/tocfix_v2.py structure fixed
(cd fixed && zip -qXrD ../fixed.docx .) && soffice --headless --convert-to pdf fixed.docx
python ../docs/thesis/v2_source/tocfix_v2.py pages fixed fixed.pdf
rm fixed.docx thesis_v2_chapters_1-5.docx && (cd fixed && zip -qXrD ../thesis_v2_chapters_1-5.docx .)
# 9) اصلاح‌های بازبینی بخش به بخش (issues.md، بخش «ب۴»)، سپس شمارهٔ صفحه از نو
python ../docs/thesis/review/source/apply_steps.py fixed
python ../docs/thesis/v2_source/tocfix_v2.py structure fixed
(cd fixed && zip -qXrD ../fixed.docx .) && soffice --headless --convert-to pdf fixed.docx
python ../docs/thesis/v2_source/tocfix_v2.py pages fixed fixed.pdf
rm fixed.docx thesis_v2_chapters_1-5.docx && (cd fixed && zip -qXrD ../thesis_v2_chapters_1-5.docx .)
# 10) بازنویسی روش پرسش‌های سوم و چهارم (طرح نهایی عامل) و پیوست ب، سپس فهرست‌ها و شمارهٔ صفحه از نو
python ../docs/thesis/review/source/apply_rq3_ch3.py fixed
python ../docs/thesis/v2_source/tocfix_v2.py structure fixed
(cd fixed && zip -qXrD ../fixed.docx .) && soffice --headless --convert-to pdf fixed.docx
python ../docs/thesis/v2_source/tocfix_v2.py pages fixed fixed.pdf
rm fixed.docx thesis_v2_chapters_1-5.docx && (cd fixed && zip -qXrD ../thesis_v2_chapters_1-5.docx .) && zip -d thesis_v2_chapters_1-5.docx '*/'
# 11) نتیجه‌های پرسش‌های سوم و چهارم در فصل ۴: عددها و شکل‌ها از اجرای نهایی، سپس متن، فهرست‌ها و شمارۀ صفحه
(cd .. && python docs/analysis/rq3_results/thesis_rq34.py runs/20261203-105445_rq3_daily_residual_v1_5782ec build/node_modules/vazirmatn/fonts/ttf docs/analysis/rq3_results)
python ../docs/thesis/review/source/apply_rq34_ch4.py fixed ../docs/analysis/rq3_results ../runs/20261203-113103_hypothesis_H3r_6b2e82/H3r_decision.csv ../runs/20261203-113104_hypothesis_H4r_6b2e82/H4r_decision.csv
python ../docs/thesis/v2_source/tocfix_v2.py structure fixed
(cd fixed && zip -qXrD ../fixed.docx .) && soffice --headless --convert-to pdf fixed.docx
python ../docs/thesis/v2_source/tocfix_v2.py pages fixed fixed.pdf
rm fixed.docx thesis_v2_chapters_1-5.docx && (cd fixed && zip -qXrD ../thesis_v2_chapters_1-5.docx .) && zip -d thesis_v2_chapters_1-5.docx '*/'
# 12) چکیده‌ها، فصل ۵ و سه جای فصل ۱: پاسخ پرسش‌های سوم و چهارم با نتیجۀ نهایی
python ../docs/thesis/review/source/apply_ch5_abstracts.py fixed ../docs/analysis/rq3_results ../runs/20261203-113103_hypothesis_H3r_6b2e82/H3r_decision.csv ../runs/20261203-113104_hypothesis_H4r_6b2e82/H4r_decision.csv
python ../docs/thesis/v2_source/tocfix_v2.py structure fixed
(cd fixed && zip -qXrD ../fixed.docx .) && soffice --headless --convert-to pdf fixed.docx
python ../docs/thesis/v2_source/tocfix_v2.py pages fixed fixed.pdf
rm fixed.docx thesis_v2_chapters_1-5.docx && (cd fixed && zip -qXrD ../thesis_v2_chapters_1-5.docx .) && zip -d thesis_v2_chapters_1-5.docx '*/'
# 13) دو جملهٔ باقی‌مانده از نسخه‌های پیشین عامل (بحث ۴-۳-۲ و فهرست صحت‌سنجی فصل ۳)
python ../docs/thesis/review/source/apply_consistency.py fixed ../docs/analysis/rq3_results
python ../docs/thesis/v2_source/tocfix_v2.py structure fixed
rm -f fixed.docx && (cd fixed && zip -qXrD ../fixed.docx .) && soffice --headless --convert-to pdf fixed.docx
python ../docs/thesis/v2_source/tocfix_v2.py pages fixed fixed.pdf
rm thesis_v2_chapters_1-5.docx && (cd fixed && zip -qXrD ../thesis_v2_chapters_1-5.docx .) && zip -d thesis_v2_chapters_1-5.docx '*/'
# 14) مرور ادبیات: یادگیری سیاست باقی‌مانده و شکل‌دهی پاداش (۲-۳-۹، ۲-۴)؛ ارجاع‌ها به ترتیب نخستین ارجاع
python ../docs/thesis/review/source/apply_ch2_residual.py fixed
python ../docs/thesis/v2_source/tocfix_v2.py structure fixed
rm -f fixed.docx && (cd fixed && zip -qXrD ../fixed.docx .) && soffice --headless --convert-to pdf fixed.docx
python ../docs/thesis/v2_source/tocfix_v2.py pages fixed fixed.pdf
rm thesis_v2_chapters_1-5.docx && (cd fixed && zip -qXrD ../thesis_v2_chapters_1-5.docx .) && zip -d thesis_v2_chapters_1-5.docx '*/'
# 15) بازبینی کامل: فصل ۱ و ۳ با طرح روزانه، جدول‌های ۹ و ۲۴، ارجاع به جدول‌های ۱۶ و ۲۶، بحث ۴-۳ و فصل ۵
python ../docs/thesis/review/source/apply_review_fixes.py fixed ../runs/20261203-141259_hypothesis_H4r_6b2e82/H4r_decision.csv
python ../docs/thesis/v2_source/tocfix_v2.py structure fixed
rm -f fixed.docx && (cd fixed && zip -qXrD ../fixed.docx .) && soffice --headless --convert-to pdf fixed.docx
python ../docs/thesis/v2_source/tocfix_v2.py pages fixed fixed.pdf
rm thesis_v2_chapters_1-5.docx && (cd fixed && zip -qXrD ../thesis_v2_chapters_1-5.docx .) && zip -d thesis_v2_chapters_1-5.docx '*/'
# 16) «ه» به‌جای «ۀ» در کل پایان‌نامه: متن، و شکل‌های ۱ تا ۳ و ۵ تا ۱۱ که از نو کشیده می‌شوند
git -C .. show 5210f6d:docs/thesis/build/template_v1.docx > template_v1.docx && rm -rf tpl && unzip -q template_v1.docx -d tpl
mkdir -p figs16 && python ../docs/thesis/v2_source/fa_figures.py ../docs/tables tpl/word/media figs16 node_modules/vazirmatn/fonts/ttf
python ../docs/thesis/v2_source/fig_reach.py ../docs/thesis/v2_source/reach_curve.csv node_modules/vazirmatn/fonts/ttf figs16/fig_reach.png
python ../docs/thesis/v2_source/make_figure.py node_modules/vazirmatn/fonts/ttf figs16/figure1.html && node ../docs/thesis/v2_source/shot.js "$PWD/figs16/figure1.html" figs16/figure1.png
python -c "from PIL import Image; Image.open('figs16/figure1.png').convert('RGB').save('figs16/figure1.jpg', quality=93)"
python ../docs/thesis/review/source/apply_no_hamza.py fixed figs16 ../docs/analysis/rq3_results 10
python ../docs/thesis/v2_source/tocfix_v2.py structure fixed
rm -f fixed.docx && (cd fixed && zip -qXrD ../fixed.docx .) && soffice --headless --convert-to pdf fixed.docx
python ../docs/thesis/v2_source/tocfix_v2.py pages fixed fixed.pdf
rm thesis_v2_chapters_1-5.docx && (cd fixed && zip -qXrD ../thesis_v2_chapters_1-5.docx .) && zip -d thesis_v2_chapters_1-5.docx '*/'
# 17) راهنمای نگارش دانشگاه: محتوا (17a)، قالب (17b)، پیوست ج (17c) و دو شکل خوانا در چاپ سیاه و سفید (17d)
#     17a یادداشت منابع و فایل RIS را در جای خودشان بازنویسی می‌کند. نسخه گام ۱۶ این دو فایل در کامیت d0d7e0d است.
python ../docs/thesis/v2_source/fa_figures.py ../docs/tables tpl/word/media ../docs/thesis/v2_source/figures node_modules/vazirmatn/fonts/ttf models comparisons
python ../docs/thesis/review/source/apply_guide_content.py fixed ../docs/thesis/references_notes_v2.md ../docs/thesis/references_v2.ris
python ../docs/thesis/review/source/apply_guide_format.py fixed
python ../docs/thesis/review/source/apply_chart_data.py fixed ../docs
python ../docs/thesis/review/source/apply_gray_figures.py fixed
python ../docs/thesis/v2_source/tocfix_v2.py structure fixed
python ../docs/thesis/v2_source/preview_docx.py fixed preview.docx w && soffice --headless --convert-to pdf preview.docx
python ../docs/thesis/v2_source/tocfix_v2.py pages fixed preview.pdf
rm thesis_v2_chapters_1-5.docx && (cd fixed && zip -qXrD ../thesis_v2_chapters_1-5.docx .) && zip -d thesis_v2_chapters_1-5.docx '*/'
```

**گام ۱۷: راهنمای نگارش دانشگاه (آذر ۱۴۰۵).** هر جا راهنما با قالب نمونه فرق داشت، راهنما ملاک شد. چهار اسکریپت در `docs/thesis/review/source/` هستند و هرکدام در آغاز فایل فهرست کامل کارش را دارد:

- **17a، `apply_guide_content.py`** (فقط نسخه اصلی): صفحه‌های آغازین به ترتیب راهنما (جلد، صفحه عنوان داخلی با جای نام استادان، بسم‌الله، تقدیم، تشکر، صورت‌جلسه داوران از قالب دانشگاه، صحت، مجوز، چکیده)، فهرست کوته‌نوشت‌ها، صفحه جلد انگلیسی؛ چکیده فارسی و انگلیسی در کمتر از ۳۰۰ واژه با همان عددها؛ فصل ۱ کوتاه‌تر و بی‌ارجاع با بخش تازه «مراحل پژوهش»؛ شهر هوشمند در فصل ۱، بخش ۲-۲، بخش تازه ۲-۳-۱۱، جدول (۲-۱)، ۲-۴ و فصل ۵؛ واژه کلیدی «شبیه‌سازی سیاست» جای خود را به «شهر هوشمند» داد؛ نام فصل ۵ «جمع‌بندی و پیشنهادها» شد. ده منبع تازه شهر هوشمند (همه با DOI در Crossref بررسی شدند؛ فهرستشان در `smart_city_refs.json` و `NEW_REFS`) و شماره‌گذاری دوباره ارجاع‌ها به ترتیب نخستین ارجاع: ۱۸۰ منبع.
- **17b، `apply_guide_format.py`** (هر دو نسخه): حاشیه‌ها، قلم و اندازه‌ها، فاصله خط ۱٫۲، عنوان‌ها، شماره‌گذاری شکل و جدول در هر فصل («شکل (۴-۲)»)، شماره معادله‌ها، فاصله پیرامون شکل و جدول، چکیده‌ها در یک صفحه، و تورفتگی فهرست مطالب.
- **17c، `apply_chart_data.py`** (فقط نسخه اصلی): پیوست ج «داده‌های نمودارهای فصل چهارم» با هفت جدول برای شکل‌های (۴-۱)، (۴-۲)، (۴-۳)، (۴-۴)، (۴-۶)، (۴-۸) و (۴-۹). همه عددها از همان فایل‌هایی خوانده می‌شوند که نمودارها از آن‌ها کشیده شده‌اند (`docs/tables` و `docs/analysis/rq3_results`). شکل (۴-۵) نقشه است و داده‌های شکل‌های (۴-۷) و (۴-۱۰) در جدول‌های (۴-۱۰) و (۴-۱۴) متن آمده‌اند.
- **17d، `apply_gray_figures.py`** (هر دو نسخه): شکل (۴-۳) با نشانه جدا برای هر سال، و شکل (۴-۶) با نقطه توخالی برای بازه‌ای که صفر را در بر دارد، از نو کشیده شدند تا در چاپ سیاه و سفید خوانا باشند (همان جدول‌ها، همان اندازه تصویر). بقیه نمودارها بدون تغییر خوانا بودند.

نسخه بازبینی از این گام به بعد دیگر با `build_rq12.py` ساخته نمی‌شود: گام‌های 17b و 17d و دو گام فهرست مستقیم روی خود آن اجرا شدند (راهنما در `docs/thesis/review/README.md`).

`reach_curve.csv` رونوشت `docs/paper/results_stageA/reach/reach_curve.csv` از شاخهٔ `paper_TC` است. شکل‌های ۱ و ۹ با کیفیت بالا برای اسلاید در پوشهٔ `figures/` هستند.

**نکتهٔ لیبره‌آفیس.** شمارهٔ پاورقی‌ها در قالب دانشگاه در هر صفحه از نو شروع می‌شود، و لیبره‌آفیس با برخی چیدمان‌های پاورقی در چنین سندی در حلقه می‌افتد و تبدیل به PDF تمام نمی‌شود. در این نسخه یک پاراگراف بخش ۲-۳-۱۰ (ناترر و همکاران) برای همین به دو پاراگراف تقسیم شد. اگر پس از ویرایش متن، تبدیل در گام ۵ بیش از یک دقیقه طول کشید، همین مشکل است: پاراگراف نزدیک محل گیر کردن را اندکی تغییر دهید. Word این مشکل را ندارد. از گام ۱۷، PDF شماره صفحه‌ها از رونوشتی ساخته می‌شود که `preview_docx.py` می‌سازد و خود فایل پایان‌نامه دست نمی‌خورد. این رونوشت سه گونه دارد: `w` (کنترل سطر تنها در سبک Normal خاموش؛ پیش‌فرض)، `n` (شماره پاورقی پیوسته) و `nw` (هر دو). اگر تبدیل با یکی تمام نشد، بعدی را امتحان کنید. جایگزینی قلم‌های B با Vazirmatn باید در fontconfig تعریف شده باشد (مثلاً `<alias><family>B Nazanin</family><prefer><family>Vazirmatn</family></prefer></alias>` و همین برای B Titr در `~/.config/fontconfig/fonts.conf`). بدون آن، قلم دیگری جای آن‌ها می‌نشیند و تبدیل نسخه اصلی هم ممکن است تمام نشود. لیبره‌آفیس پس از جلد یک صفحه خالی می‌گذارد که در Word نیست، و قلم‌های B را با Vazirmatn جایگزین می‌کند، پس شمار صفحه‌ها در Word کمی فرق دارد. با زدن **بله** هنگام باز شدن فایل، Word شماره صفحه‌های فهرست را خودش درست می‌کند.

**قلم شکل‌ها (د۱۵۳).** از د۱۵۳، نوشته شکل‌ها B Nazanin است (`fa_font.py`). پوشه قلمی که به `fa_figures.py`، `fig_reach.py`، `make_figure.py` و `thesis_rq34.py` داده می‌شود باید پرونده TrueType قلم B Nazanin را هم داشته باشد (هر نامی که «nazanin» در آن باشد؛ از `C:\Windows\Fonts` در ویندوز). این قلم در مخزن نیست. نشانه‌های لاتین و زیرنویس از FreeSerif می‌آیند (`apt install fonts-freefont-ttf`).
