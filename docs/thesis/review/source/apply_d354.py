"""d354: chapter 2 after the outside review: two references out, two in, and the texts that follow from them.

    python3 docs/thesis/review/source/apply_d354.py <unpacked main thesis>

Only the main thesis has chapter 2. Lakens [39] and Holm [40] go out, so the old [41]-[62] become [39]-[60];
Conibear et al. [61] and Yang et al. [62] come in, so [63]-[78] keep their numbers. The review copies number
their references on their own and do not change.
"""
import re
import sys
from pathlib import Path

N, Z = "\u00a0", "\u200c"
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
EN = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
RTL = '<w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'


def z(s):
    return s.replace("~", Z).replace("_", N)


def once(x, old, new):
    assert x.count(old) == 1, (x.count(old), old[:90])
    return x.replace(old, new)


# ---- texts, with the new citation numbers. {fn:...} is a new footnote. An old text sits inside one run.
TEXT = [
    # 2-3-3
    ("انتشار شهرهای چین را با گرافی چندشاخه و نظارت ضعیف برآورد کردند_[۲۵].",
     "انتشار شهرهای چین را با گرافی چندشاخه و نظارت ضعیف برآورد کردند_[۲۵]. واحد این کار هم کل شهر است، نه سلولی درون شهر."),
    ("رقیب سنتی تنها ویژگی~های خود واحد را می~بیند. از این رو، روشن نیست برتری این مدل~ها از شیوه یادگیری همسایگی است یا تنها از دیدن آن.",
     "رقیب سنتی تنها ویژگی~های خود واحد را می~بیند. پیامد این نابرابری در بخش ۲-۳-۵ می~آید."),
    # 2-3-4
    ("آروالو", "کارهای این حوزه چهار دسته~اند: همجوشی داده~ها، روش~های سنتی مکانی، شبکه~های گراف و مدل~های درختی. آروالو"),
    (" و همکاران (۲۰۲۰) باد را در گراف ایستگاه~های ذرات معلق ریز به کار بردند_[۲۹]. هتیگه",
     " و همکاران (۲۰۲۰) باد را در گرافی برای پیش~بینی ذرات معلق ریز به کار بردند_[۲۹]. هتیگه"),
    ("شبکه~های گراف در نقشه~سازی ماهواره~ای آلودگی هم به~سرعت گسترش یافته~اند. وانگ",
     "گروهی دیگر داده ماهواره~ای را به شبکه گراف افزوده~اند. وانگ"),
    ("تا آلودگی هوا را پیش~بینی کنند_[۳۱]. گرینشتاین",
     "تا آلودگی هوا را پیش~بینی کنند_[۳۱]. دسته چهارم مدل~های درختی~اند. گرینشتاین"),
    ("بنابراین همجوشی دروازه~ای و شبکه گراف در نقشه~سازی آلودگی جا افتاده~اند. با این حال، هدف بیشتر این کارها غلظت سطحی "
     "ایستگاه~ها یا پیش~بینی زمانی است_[۲۸]. مدل گراف بیشتر با مدل~هایی سنجیده شده که همسایگی را نمی~بینند. رقیب~های سنتی "
     "مکانی کمتر به کار رفته~اند، هرچند مدل~های درختی روی داده جدولی قوی~اند_[۳۲].",
     "بنابراین همجوشی داده~ها و شبکه گراف هر دو در کارهای آلودگی هوا به کار رفته~اند. روش سنتی در تهران نقشه مکانی "
     "ساخت_[۲۸]، اما شبکه~های گراف مرورشده بیشتر غلظت آینده را پیش~بینی کردند_[۲۹]، [۳۰]، [۳۱]. هدف این کارها غلظت آلاینده "
     "است، نه الگوی انتشار درون شهر. مدل~های درختی هم روی داده جدولی قوی~اند_[۳۲]؛ از این رو، مدل گراف باید با رقیب~های "
     "ساده هم سنجیده شود. بخش بعد به این مقایسه می~پردازد."),
    # 2-3-5
    ("یک جستجوی ساختاریافته در ساینس~دایرکت با پنج پرسش ۱۹۱ رکورد یکتا داد. در این رکوردها و در یک جستجوی معنایی، پژوهشی دیده نشد",
     "در کارهای مرورشده، پژوهشی دیده نشد"),
    # 2-3-6
    ("کارهای تازه نقشه~سازی انتشار ارزیابی مکانی دارند_[۲۴]، اما خوش~بینی تقسیم تصادفی را کمتر اندازه گرفته~اند_[۳۸]، [۳۹].",
     "در کارهای نقشه~سازی مرورشده، شیوه ارزیابی یکسان نیست. در یکی ناحیه~ها کنار گذاشته شدند_[۲۴]، در دیگری مدل از نیمی از "
     "آمریکا به نیم دیگر برده شد_[۲۳]، و نقشه تلفیقی تهران با ایستگاه~هایی آزموده شد که تصادفی برگزیده شده بودند_[۲۸]. "
     "این کارها اندازه نگرفته~اند که تقسیم تصادفی دقت را چقدر بیش از واقع نشان می~دهد؛ خطری که پژوهش~های دیگر نشان "
     "داده~اند_[۳۸]، [۳۹]."),
    # 2-3-8
    ("این کار به پژوهش حاضر نزدیک است: مدل گراف درون حلقه بهینه~سازی به کار رفته است.",
     "در این کار هم مدل گراف درون حلقه بهینه~سازی است، اما اهرم آن طراحی راه و کاربری زمین است، نه محدودیت تردد."),
    ("و آلودگی و مواجهه جمعیت در آن نیست.",
     "و آلودگی و مواجهه جمعیت در آن نیست. عامل آن~ها با رقیب~هایی سنجیده شد که روی همان شبیه~ساز تنظیم شده بودند."),
    (" بود_[۵۴].",
     " بود_[۵۴]. عامل آن~ها با یک کنترل~گر بازخوردی{fn:Feedback controller} و با الگوی نرخی سنجیده شد که بهینه~سازی "
     "بیزی{fn:Bayesian optimization} از پیش روی همان شبیه~ساز یافته بود."),
    # 2-3-9
    ("مدل در معابر اصلی خوب بود و در سیاست~های کوچک ضعف داشت_[۶۰].",
     "مدل در معابر اصلی خوب بود و در سیاست~های کوچک ضعف داشت_[۶۰]. کانیبر{fn:Conibear et al.} و همکاران (۲۰۲۱) برای "
     "شبیه~ساز آلودگی هوای چین جانشینی ساختند که از تغییر انتشار پنج بخش، غلظت زمستانی ذرات معلق ریز را پیش~بینی "
     "می~کند_[۶۱]. یانگ{fn:Yang et al.} و همکاران (۲۰۲۱) راه دیگری رفتند. جنگل تصادفی آن~ها از اندازه~گیری~های ساعتی "
     "ایستگاه~های لس~آنجلس در سال~های ۲۰۱۹ و ۲۰۲۰ آموخت. سپس اثر تغییر انتشار ترافیک بر NO₂، ازن و ذرات معلق ریز در چند "
     "سناریو برآورد شد_[۶۲]."),
    ("و جانشین~های یادگیری عمیق هزینه آن را کم کرده~اند_[۶۰]. با این حال، این جانشین~ها از شبیه~ساز دیگری آموخته~اند و خطای آن را به ارث می~برند.",
     "و مدل~های جانشین هزینه شبیه~سازی را کم کرده~اند_[۶۰]، [۶۱]. با این حال، این دو جانشین از شبیه~ساز دیگری آموخته~اند و "
     "خطای آن را به ارث می~برند. مدل لس~آنجلس از اندازه~گیری آموخته است، اما تنها چند سناریوی ازپیش~تعیین~شده را سنجید و در "
     "جستجوی سیاست به کار نرفت_[۶۲]."),
    # 2-3-10
    ("بخشی از پژوهش~های تهران در حوزه~های پیشین مرور شد_[۱۳]، [۱۹]، [۲۱]، [۲۸]، [۴۸]، [۴۹]، [۵۲]، [۶۴]. بقیه در ادامه می~آید.",
     "پژوهش~های تهران شش گونه~اند: سیاهه~سازی، شبیه~سازی فیزیکی، ارزیابی و تلفیق داده ماهواره~ای، پیش~بینی آماری ایستگاه~ها، "
     "ارزیابی طرح~های ترافیکی برای چند سناریوی ازپیش~تعیین~شده، و کنترل چراغ راهنمایی با یادگیری تقویتی. بخشی از آن~ها در "
     "حوزه~های پیشین مرور شد_[۱۳]، [۱۹]، [۲۱]، [۲۸]، [۴۸]، [۴۹]، [۵۲]، [۶۴]. این بخش کارهای دیگر را مرور می~کند."),
    ("پژوهش~های تهران شش گونه~اند: سیاهه~سازی، شبیه~سازی فیزیکی، ارزیابی و تلفیق داده ماهواره~ای، پیش~بینی آماری ایستگاه~ها، "
     "ارزیابی طرح~های ترافیکی برای چند سناریوی ازپیش~تعیین~شده، و کنترل چراغ راهنمایی با یادگیری تقویتی. در کارهای مرورشده، کاری",
     "در کارهای مرورشده، کاری"),
    ("با شبکه گراف مکانی–زمانی سبکی پیش~بینی کردند_[۶۹]. کافی",
     "با شبکه گراف مکانی–زمانی سبکی پیش~بینی کردند. هدف این کار غلظت ایستگاه~هاست، نه نقشه شهر_[۶۹]. کافی"),
    (" و همکاران (۲۰۲۶) مناسب بودن داده~های ", " و همکاران (۲۰۲۶) داده~های "),
    (" را برای پایش کیفیت هوای تهران ارزیابی کردند_[۷۰].",
     " را در سال~های ۲۰۱۹ تا ۲۰۲۴ با ۲۲ ایستگاه تهران سنجیدند. در میان آلاینده~های بررسی~شده، NO₂ بیشترین هم~خوانی را با "
     "ایستگاه~ها داشت، هرچند تفاوت داده ماهواره و ایستگاه~ها زیاد بود_[۷۰]."),
    # 2-4, fifth and sixth gaps
    ("یادگیری باقی~مانده در کنترل خودروی خودران به کار رفته است_[۵۹]؛",
     "آموختن چنین سیاستی از صفر هم دشوار است: بودجه در طول سال مصرف می~شود و هزینه مصرف امروز دیر به عامل می~رسد. "
     "یادگیری باقی~مانده در کنترل خودروی خودران به کار رفته است_[۵۹]؛"),
    ("مدل~های جانشین برای سیاست ترافیک به کار رفته~اند_[۶۰]، [۶۳]. با این حال، جانشین~های مرورشده از شبیه~ساز دیگری آموخته~اند، نه از اندازه~گیری مستقل.",
     "مدل~های جانشین برای سیاست ترافیک و کیفیت هوا به کار رفته~اند_[۶۰]، [۶۱]، [۶۳]. با این حال، دو جانشین مرورشده از "
     "شبیه~ساز دیگری آموخته~اند_[۶۰]، [۶۱]. مدلی هم که از اندازه~گیری آموخته بود، تنها چند سناریوی ازپیش~تعیین~شده را سنجید "
     "و درون جستجوی سیاست نبود_[۶۲]."),
    # 2-4, last paragraph
    ("این پژوهش به نقطه~ای می~پردازد که این شکاف~ها در آن به هم می~رسند. در لایه پیش~بینی، هدف مدل اندازه~گیری مستقلی از جای احتراق "
     "است و ارزیابی روی مکان~ها و سالی انجام می~شود که مدل ندیده است. پرسش این است که آیا ادغام داده~های ترافیک، انرژی و آلودگی، و "
     "یادگیری ساختار همسایگی با شبکه عصبی گراف، کانون~های احتراق شهر را بهتر از مدل~های سنتی مکانی پیدا می~کند. اگر چنین است، برتری "
     "از یادگیری گراف است یا از دیدن همسایگی بزرگ~تر؟ این دو، پرسش~های اول و دوم~اند. در لایه تصمیم، همین مدل به~عنوان مدل مواجهه درون "
     "یک شبیه~ساز سیاست قرار می~گیرد. پرسش این است که آیا یادگیری تقویتی مداخلاتی بهتر از سیاست~های ایستای تنظیم~شده طراحی می~کند، و "
     "شبیه~سازی پیش از اجرا چه سیاست~هایی را پیشنهاد می~دهد و ریسک انتخاب سیاست را چقدر کم می~کند. این دو، پرسش~های سوم و چهارم~اند. "
     "در کارهای مرورشده، این پرسش~ها با هم پاسخ داده نشده~اند.",
     "این پژوهش به نقطه~ای می~پردازد که این شکاف~ها در آن به هم می~رسند، و دو محور دارد. محور نخست، ارزیابی مدل پیش~بینی است. هدف مدل "
     "اندازه~گیری مستقلی از جای احتراق است و آزمون روی مکان~ها و سالی انجام می~شود که مدل ندیده است. در این محور، اثر همجوشی داده~ها "
     "سنجیده می~شود و اثر یادگیری گراف از اثر دیدن همسایگی بزرگ~تر جدا می~شود. پرسش~های اول و دوم در این محورند. محور دوم، رساندن "
     "پیش~بینی به تصمیم است. همین مدل، مواجهه را درون یک شبیه~ساز سیاست برآورد می~کند. عامل یادگیرنده از بهترین سیاست ایستای "
     "تنظیم~شده آغاز می~کند و با همان بودجه سالانه در برابر آن سنجیده می~شود. ارزش شبیه~سازی هم با کاهش ریسک انتخاب سیاست سنجیده "
     "می~شود. پرسش~های سوم و چهارم در این محورند. در کارهای مرورشده، این پرسش~ها با هم پاسخ داده نشده~اند."),
    # table 2-1
    ("پشتوانه کشش تاخیر در شبیه~ساز", "پشتوانه رابطه کاهش ترافیک و تاخیر در شبیه~ساز"),
    ("ضعف در جابه~جایی ترافیک به بیرون محدوده", "ضعف در سیاست~های کوچک و در جابه~جایی ترافیک به بیرون محدوده"),
]
JOURNAL = {1: "Cities", 2: "Atmospheric Chemistry and Physics", 3: "Atmospheric Measurement Techniques",
           4: "Journal of Geophysical Research: Atmospheres", 5: "", 6: "Cities", 7: "AAAI",
           8: "IJCAI", 10: "Neural Networks", 11: "Ecological Informatics", 12: "Nature Communications",
           14: "Transport Reviews", 15: "NBER Working Paper", 17: "IJCAI",
           18: "International Journal of Sustainable Transportation", 19: "Sustainable Cities and Society",
           20: "Journal of Simulation", 21: "Transportation Research Part C", 22: "NeurIPS", 23: "arXiv",
           24: "Transport Policy", 25: "International Journal of Low-Carbon Technologies", 26: "Urban Climate"}
REFS = [
    'L. Conibear et al., "Statistical emulation of winter ambient fine particulate matter concentrations from emission changes '
    'in China," GeoHealth, vol. 5, no. 5, e2021GH000391, 2021.',
    'J. Yang et al., "From COVID-19 to future electrification: Assessing traffic impacts on air quality by a machine-learning '
    'model," Proceedings of the National Academy of Sciences, vol. 118, no. 26, e2102705118, 2021.',
]

D = Path(sys.argv[1]) / "word"
x = (D / "document.xml").read_text(encoding="utf-8")
f = (D / "footnotes.xml").read_text(encoding="utf-8")
assert "[61]" in x and "D. Lakens" in x, "not the thesis before d354"

# 1. Lakens (with its footnote) and Holm leave section 2-3-6
a = x.index(z(" لاکنز</w:t></w:r>"))
b = x.index(z("تعدیل هولم خطای مقایسه~های چندگانه را مهار می~کند_[۴۰]."), a)
b_end = b + len(z("تعدیل هولم خطای مقایسه~های چندگانه را مهار می~کند_[۴۰]."))
cut = x[a:b_end]
notes = re.findall(r'<w:footnoteReference w:id="(\d+)"/>', cut)
assert len(notes) == 1 and "</w:p>" not in cut
x = x[:a] + x[b_end:]
f, k = re.subn(rf'<w:footnote w:id="{notes[0]}">.*?</w:footnote>', "", f, flags=re.S)
assert k == 1

# 2. the reference list
def ref(n):
    i = x.index(f"<w:t>[{n}]</w:t>")
    return x.rindex("<w:p>", 0, i), x.index("</w:p>", i) + 6
s39, e39 = ref(39)
s40, e40 = ref(40)
assert e39 == s40 and "Lakens" in x[s39:e39] and "Holm" in x[s40:e40]
s62, e62 = ref(62)
model = x[s62:e62]
def entry(n, t):
    p = model.replace("[62]", f"[{n}]")
    return re.sub(r'(<w:t xml:space="preserve">)[^<]*(</w:t>)', lambda m: m[1] + t + m[2], p)
# "#" keeps the new numbers out of the renumbering below
x = x[:s39] + x[e40:e62] + entry("#61", REFS[0]) + entry("#62", REFS[1]) + x[e62:]

# 3. old [41]-[62] -> [39]-[60], in the text nodes read as one (Word splits some citations over two runs)
nodes = list(re.finditer(r"<w:t(?: [^>]*)?>([^<]*)</w:t>|</w:p>", x))
text, at = "", []
for m in nodes:
    t = m[1] if m[1] is not None else "\n"
    at += range(m.start(1), m.end(1)) if m[1] is not None else [-1]
    text += t
chars, moved = list(x), 0
for m in re.finditer(r"\[(\d\d|[۰-۹]{2})\]", text):
    n = int(m[1].translate(EN))
    if 41 <= n <= 62:
        new = str(n - 2) if m[1].isascii() else str(n - 2).translate(FA)
        for i, c in zip(range(m.start(1), m.end(1)), new):
            chars[at[i]] = c
        moved += 1
x = "".join(chars).replace("[#", "[")

# 4. the texts
def note(t):
    return ('</w:t></w:r><w:r><w:rPr><w:rStyle w:val="FootnoteReference"/><w:rtl/></w:rPr>'
            f'<w:footnoteReference w:id="new:{t}"/></w:r><w:r>RPR<w:t xml:space="preserve">')
ch2 = x.index(z("مدل جانشین و ریسک"))
head, x = x[:ch2], x[ch2:]
for old, new in TEXT:
    old, new = z(old), z(new)
    if old == "آروالو":
        old, new = ">" + old + "<", ">" + new + "<"
    assert x.count(old) == 1, (x.count(old), old[:90])
    i = x.index(old)
    r = max(x.rindex("<w:r>", 0, i), x.rfind("<w:r ", 0, i))
    rpr = re.match(r"<w:r(?: [^>]*)?>(<w:rPr>.*?</w:rPr>)?", x[r:i], re.S)[1] or ""
    new = re.sub(r"\{fn:([^}]*)\}", lambda m: note(m[1]).replace("RPR", rpr), new)
    x = x[:i] + new + x[i + len(old):]
x = once(x, z(">وانگ<") if x.count(z(">وانگ<")) == 1 else ">\u0648\u0627\u0646\u06af<",
         z(">شبکه~های گراف دو راه رفته~اند. گروهی دانش فیزیک را وارد مدل کرده~اند. وانگ<"))

# 5. journal names of table (2-1)
JOURNAL[5] = "Atmospheric Research" if '," Atmospheric Research,' in x else sys.exit("check the journal of row 5")
t0 = x.index("<w:tbl>", x.index(z("مقالات مرتبط با موضوع پژوهش")))
t1 = x.index("</w:tbl>", t0)
row_n = -1
def row(m):
    global row_n
    row_n += 1
    if row_n not in JOURNAL:
        return m[0]
    cells = list(re.finditer(r"<w:tc>.*?</w:tc>", m[0], re.S))
    c = cells[3]
    t = list(re.finditer(r'(<w:r(?: [^>]*)?>)<w:rPr>.*?</w:rPr>(<w:t[^>]*>)[^<]*(</w:t>)', c[0], re.S))
    assert len(t) == 1, row_n
    t = t[0]
    new = c[0][:t.start()] + t[1] + '<w:rPr><w:sz w:val="17"/><w:szCs w:val="17"/></w:rPr>' + t[2] + JOURNAL[row_n] + t[3] + c[0][t.end():]
    return m[0][:c.start()] + new + m[0][c.end():]
x = x[:t0] + re.sub(r"<w:tr[ >].*?</w:tr>", row, x[t0:t1], flags=re.S) + x[t1:]
assert row_n == 26
# the journal column a little wider, so that no English word breaks
t1 = x.index("</w:tbl>", t0)
WIDTH = {"330": 330, "750": 750, "870": 830, "650": 780, "850": 820, "800": 770}
def widths(m):
    n = -1
    def cell(q):
        nonlocal n
        n += 1
        return f'<w:tcW w:w="{720 if n == 4 else WIDTH[q[1]]}" w:type="pct"/>'
    out = re.sub(r'<w:tcW w:w="(\d+)" w:type="pct"/>', cell, m[0])
    assert n == 6
    return out
t = re.sub(r"<w:tr[ >].*?</w:tr>", widths, x[t0:t1], flags=re.S)
g = iter([330, 750, 830, 780, 720, 820, 770])
t = re.sub(r'<w:gridCol w:w="\d+"/>', lambda m: f'<w:gridCol w:w="{round(9060 * next(g) / 5000)}"/>', t)
x = x[:t0] + t + x[t1:]
x = head + x

# 6. footnotes: new ones in the order of the text, all ids counted again (LibreOffice pairs by order, Word by id)
old = {m[1]: m[0] for m in re.finditer(r'<w:footnote w:id="(\d+)">.*?</w:footnote>', f, re.S) if int(m[1]) > 0}
body, count = [], 0
def number(m):
    global count
    count += 1
    if m[1].startswith("new:"):
        p = old["1"]
        p = re.sub(r'(<w:t xml:space="preserve">)[^<]*(</w:t>)', lambda q: q[1] + " " + m[1][4:] + q[2], p)
    else:
        p = old.pop(m[1]) if m[1] != "1" else old["1"]
    body.append(re.sub(r'w:id="\d+"', f'w:id="{count}"', p, count=1))
    return f'<w:footnoteReference w:id="{count}"/>'
x = re.sub(r'<w:footnoteReference w:id="([^"]+)"/>', number, x)
assert list(old) == ["1"], list(old)
i = f.index('<w:footnote w:id="1">')
f = f[:i] + "".join(body) + f[f.rindex("</w:footnote>") + len("</w:footnote>"):]
(D / "document.xml").write_text(x, encoding="utf-8")
(D / "footnotes.xml").write_text(f, encoding="utf-8")
print("applied d354;", moved, "citations moved;", count, "footnotes")
