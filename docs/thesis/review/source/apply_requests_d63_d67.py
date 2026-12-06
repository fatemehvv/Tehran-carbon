# -*- coding: utf-8 -*-
"""Requests د۶۳ to د۶۷ of the review (docs/thesis/review/requests.md), on the main thesis and on the review copy:

    python apply_requests_d63_d67.py <unpacked dir> main|review

Run once on a file with د۵۱ to د۶۲ and without these (it stops with an error otherwise), then tocfix_v2.py structure
and pages. Texts are the same in both files except the citations, which each file keeps (read from the paragraphs).
  د۶۳  3-4-5, the opening paragraph of L2 and its four items (buildings, industry, power plants, road); the industry
       item refers to table 4-2 with a REF field (a number bookmark is added to its caption)
  د۶۴  3-4-5, the paragraph after equation (3-6) becomes three (Barth citation and Closure Ratio footnote kept)
  د۶۵  3-4-5, the two paragraphs around equation (3-7)
  د۶۶  3-4-6, the opening paragraph, four cells of table 3-5, «تبدیل‌ها» and «طرح روزانه»; «کیلومتر–وسیله» ->
       «کیلومتر–معادل سواری» in «کاربرد خروجی‌ها» (3-4-4)
  د۶۷  3-4-7, the sentence before equation (3-8) and the paragraph after it, which becomes two (Hotspot footnote kept)
Bold lead-in runs are kept; the rest becomes plain runs. w^OD, w^bg are written with a superscript and μ_t, σ_t with
a subscript, as in the equations.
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
FIELD = re.compile(r'<w:r\b[^>]*>(?:(?!</w:r>).)*?w:fldCharType="begin".*?w:fldCharType="end"/></w:r>', re.S)
RPR = '<w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
assert "کنتور گاز هر نیروگاه" not in x and "نسبت بستار" in x, "د۶۳-د۶۷ are already applied"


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


def the_para(key, start=False, whole=False):
    def hit(t):
        return t == key if whole else (t.startswith(key) if start else key in t)
    ms = [m for m in PARA.finditer(x) if hit(ptext(m.group(0)))]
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


def cell(old, new):
    """a table cell paragraph whose whole text is old: text replaced, run formatting kept"""
    m = the_para(old, whole=True)
    p, k = para_sub(m.group(0), "^" + re.escape(old) + "$", new)
    assert k == 1, old
    replace_para(m, p)


def run(t, va=None):
    rpr = RPR if not va else RPR.replace("</w:rPr>", f'<w:vertAlign w:val="{va}"/></w:rPr>')
    return f'<w:r>{rpr}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'


def tab_ref(bm, shown):
    """REF field to a table caption bookmark, as the other references to table 4-2"""
    return ('<w:r><w:rPr><w:rtl/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r>'
            f'<w:r><w:rPr><w:rtl/></w:rPr><w:instrText xml:space="preserve"> REF {bm} \\h </w:instrText></w:r>'
            '<w:r><w:rPr><w:rtl/></w:rPr><w:fldChar w:fldCharType="separate"/></w:r>'
            f'<w:r>{RPR}<w:t xml:space="preserve">{shown}</w:t></w:r>'
            '<w:r><w:rPr><w:rtl/></w:rPr><w:fldChar w:fldCharType="end"/></w:r>')


def cites(key):
    return re.findall(r"\[[۰-۹]+\]", ptext(the_para(key, start=True).group(0)))


def rewrite(key, old_end, body, lead=None, n_fn=0, n_ref=0):
    """paragraph starting with key: paragraph properties (and the bold lead-in, if lead) kept, the rest replaced by
    body, with «{fn}» where its footnote runs go (in order), «{ref}» where its REF fields go (in order, the last one
    reused), «{tab42}» for a REF field to table 4-2, «{sup:..}» / «{sub:..}» for super- / subscript text, and
    «{para}» where a new paragraph with the same paragraph properties starts."""
    m = the_para(key, start=True)
    p = m.group(0)
    assert ptext(p).endswith(old_end), ptext(p)[-80:]
    fns = [r for r in RUN.findall(p) if "<w:footnoteReference" in r]
    assert len(fns) == n_fn, (key, len(fns))
    refs = FIELD.findall(p)
    assert len(refs) == n_ref and all(" REF _Ref" in r for r in refs), (key, len(refs))
    head = re.match(r"<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?", p, re.S).group(0)
    head2 = re.sub(r' w14:(?:paraId|textId)="[^"]*"', "", head)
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
    out, fi, ri = [], iter(fns), 0
    for piece in re.split(r"(\{fn\}|\{ref\}|\{tab42\}|\{para\}|\{su[pb]:[^}]+\})", body):
        if piece == "{fn}":
            out.append(next(fi))
        elif piece == "{ref}":
            out.append(refs[min(ri, len(refs) - 1)])
            ri += 1
        elif piece == "{tab42}":
            out.append(tab_ref("_Reft_traffic_res_n", "۴-۲"))
        elif piece == "{para}":
            out.append("</w:p>" + head2)
        elif piece.startswith("{sup:") or piece.startswith("{sub:"):
            out.append(run(piece[5:-1], "superscript" if piece[3] == "p" else "subscript"))
        elif piece:
            out.append(run(piece))
    assert next(fi, None) is None, key
    assert ri >= len(refs), (key, ri)
    replace_para(m, head + lead_xml + "".join(out) + "</w:p>")


# table 4-2: a bookmark on the number of its caption, as table 3-5 has, so that «(جدول ۴-۲)» can be a REF field
assert x.count('w:name="_Reft_traffic_res"') == 1 and "_Reft_traffic_res_n" not in x
old_cap = '<w:r><w:rPr><w:rtl/></w:rPr><w:t xml:space="preserve">جدول (۴-۲)</w:t></w:r><w:bookmarkEnd w:id="93"/>'
bid = max(int(i) for i in re.findall(r'<w:bookmarkStart w:id="(\d+)"', x)) + 1
bm93 = re.search(r'<w:bookmarkStart w:id="(\d+)" w:name="_Reft_traffic_res"/>', x).group(1)
old_cap = old_cap.replace('w:id="93"', f'w:id="{bm93}"')
assert x.count(old_cap) == 1
x = x.replace(old_cap, '<w:r><w:rPr><w:rtl/></w:rPr><w:t xml:space="preserve">جدول (</w:t></w:r>'
              f'<w:bookmarkStart w:id="{bid}" w:name="_Reft_traffic_res_n"/>'
              '<w:r><w:rPr><w:rtl/></w:rPr><w:t>۴-۲</w:t></w:r>'
              f'<w:bookmarkEnd w:id="{bid}"/><w:r><w:rPr><w:rtl/></w:rPr><w:t>)</w:t></w:r><w:bookmarkEnd w:id="{bm93}"/>')

# ================= د۶۳: L2 opening paragraph and four items =================
rewrite("سطح دوم، انتشار سالانه هر بخش", "هر بخش به این شکل تخصیص یافت:",
        "سطح دوم، انتشار سالانه هر بخش در سطح اول را با لایه‌های مکانی میان سلول‌های شبکه پخش می‌کند. آمار گاز به "
        "تفکیک شهرستان منتشر می‌شود و همه شهر تهران را جزو شهرستان تهران می‌شمارد؛ ولی در نقشه مرز شهرستان‌ها، بخشی "
        "از منطقه ۱ در شمیرانات و بخشی از مناطق ۱۸ و ۱۹ در اسلامشهر می‌افتد. برای اینکه گاز هر شهرستان به همان پهنه‌ای "
        "برسد که آمار آن را شمرده است، در تخصیص ساختمان و صنعت همه ۲۲ منطقه جزو شهرستان تهران گرفته شدند. هر بخش "
        "این‌طور تخصیص یافت:")
rewrite("ساختمان مسکونی و تجاری: گاز هر شهرستان", "از سهم تجاری کنار گذاشته شدند.",
        " گاز خانگی هر شهرستان به نسبت حجم ساختمان مسکونی و گاز تجاری–عمومی به نسبت حجم ساختمان غیرمسکونی، روی "
        "پیکسل‌های ۱۰۰ متری لایه سکونتگاه همان شهرستان پخش شد. حجم مسکونی، حجم کل ساختمان منهای حجم غیرمسکونی است. "
        "پیکسل‌های درون چندضلعی‌های صنعتی و نیروگاهی سهمی از گاز تجاری نگرفتند، چون گاز آن‌ها در بخش صنعت شمرده شده "
        "است. هر پیکسل به سلولی رسید که مرکزش در آن است.", lead="ساختمان مسکونی و تجاری:")
rewrite("صنعت: گاز صنعتی هر شهرستان روی", "با سهم هم‌پوشانی به سلول‌ها رسانده شد.",
        " گاز صنعتی هر شهرستان میان چندضلعی‌های صنعتی نقشه باز خیابان در همان شهرستان، به نسبت مساحت آن‌ها، تقسیم "
        "شد؛ نیروگاه‌ها و پست‌های برق جزو این چندضلعی‌ها نیستند. سهم هر سلول، بخشی از مساحت چندضلعی است که در آن سلول "
        "قرار دارد. بخشی از چندضلعی‌های جنوب شهرستان ری بیرون از کادر مطالعه است و انتشار آن، ۰٫۴۵ میلیون تن در ۱۴۰۲ و "
        "۰٫۴۹ میلیون تن در ۱۴۰۳، روی شبکه نیامد (جدول {tab42}).", lead="صنعت:")
rewrite("نیروگاه: گاز نیروگاهی هر شهرستان", "دو لایه جدا می‌سازند.",
        " پنج نیروگاه حرارتی در نقشه باز خیابان پیدا شد. هر نیروگاه یک منبع نقطه‌ای است و همه انتشارش به سلولی می‌رسد "
        "که نقطه نماینده چندضلعی آن در آن است. گاز نیروگاهی شهرستان ری به نیروگاه گازی ری، پاکدشت به نیروگاه سیکل "
        "ترکیبی شهدای پاکدشت (دماوند) و رباط‌کریم به نیروگاه سیکل ترکیبی پرند رسید. گاز شهرستان تهران به نسبت ظرفیت "
        "اسمی میان نیروگاه حرارتی بعثت (۲۴۷٫۵ مگاوات) و نیروگاه شهید فیروزی (طرشت، ۵۰ مگاوات) تقسیم شد. برای "
        "نیروگاه‌ها شهرستانِ روی نقشه به کار رفت، چون کنتور گاز هر نیروگاه در همان شهرستان است. سه نیروگاه تهران و ری "
        "یک لایه و دو نیروگاه پاکدشت و رباط‌کریم، که بیرون از محدوده مرکزی‌اند، لایه‌ای جدا می‌سازند.", lead="نیروگاه:")
rewrite("جاده: انتشار خودروهای سبک", "در هر سلول است به سلول‌ها رسید.",
        " انتشار خودروهای سبک (بنزین و گاز فشرده) با رابطه (۳-۶) میان پیوندهایی پخش شد که نقطه میانی‌شان در محدوده "
        "مرکزی است. گازوئیل کامیون‌ها و دیگر وسایل سنگین فقط روی آزادراه‌ها، بزرگراه‌ها و شریانی‌های درجه یک همین "
        "پیوندها بار شد، به نسبت وزن w{sup:bg} رابطه (۳-۶)، یعنی ظرفیت ضرب در طول ضرب در ضریب مصرف سوخت. گازوئیل "
        "اتوبوس‌های شهرداری روی شریانی‌های درجه یک و دو درون ۲۲ منطقه، به نسبت طول پیوند، تقسیم شد. انتشار هر پیوند به "
        "نسبت طولی از آن که در هر سلول است، به سلول‌ها رسید.", lead="جاده:")

# ================= د۶۴: after equation (3-6), three paragraphs =================
c_bb = cites("در این رابطه w^OD")
assert len(c_bb) == 1, c_bb
rewrite("در این رابطه w^OD", "در بخش ۴-۲-۳ آمده است.",
        "رابطه (۳-۶) روش همین پژوهش برای پخش انتشار خودروهای سبک روی پیوندهاست. مبنای آن این است که بخشی از ترافیک "
        "شهر در ماتریس سفر آمده است و بخشی نیامده است. سهم α از انتشار، که به سفرهای ماتریس مربوط است، به نسبت حجم "
        "ترافیک تخصیص‌یافته هر پیوند پخش می‌شود (w{sup:OD}). سهم باقی‌مانده به نسبت ظرفیت هر پیوند پخش می‌شود "
        "(w{sup:bg})، چون جای این ترافیک معلوم نیست و از معبر پرظرفیت‌تر ترافیک بیشتری می‌گذرد. هر دو وزن در طول پیوند "
        "و ضریب مصرف سوخت آن هم ضرب می‌شوند: w{sup:OD} با سرعت روزانه پیوند و w{sup:bg} با ۸۵ درصد سرعت جریان آزاد "
        "(بخش ۳-۴-۴). هر سهم جداگانه بر جمع وزن‌های خود تقسیم می‌شود؛ پس جمع انتشار پیوندها همان انتشار سطح اول "
        "می‌ماند. حجم تخصیص‌یافته مربوط به ساعت اوج است؛ یعنی فرض شد الگوی مکانی ترافیک کل روز همان الگوی ساعت اوج "
        "است.{para}"
        "ضریب مصرف سوخت، CO₂ هر کیلومتر رانندگی در هر سرعت را نسبت به سرعت ۵۰ کیلومتر بر ساعت نشان می‌دهد. این ضریب از "
        f"منحنی CO₂ بر حسب میانگین سرعت خودروهای سبک گرفته شد {c_bb[0]}. این منحنی از الگوهای واقعی رانندگی و یک مدل "
        "انتشار به دست آمده و به شکل U است: در ترافیک سنگین بیشترین مقدار را دارد و در حدود ۷۰ کیلومتر بر ساعت به "
        "کمترین مقدار می‌رسد. ضریب در ۱۰ کیلومتر بر ساعت ۲٫۹۰، در ۳۰ کیلومتر بر ساعت ۱٫۳۱ و در ۱۲۰ کیلومتر بر ساعت ۱٫۱۰ "
        "است. سرعت‌ها میان ۸ و ۱۳۰ کیلومتر بر ساعت نگه داشته شدند، چون منحنی برای همین بازه ساخته شده است. فرض شد شکل "
        "این منحنی، که برای خودروهای سبک آمریکا به دست آمده، برای خودروهای بنزینی و گازسوز تهران و برای گازوئیل وسایل "
        "سنگین هم برقرار است. این ضریب جمع انتشار را تغییر نمی‌دهد، چون جمع از فروش سوخت می‌آید؛ فقط توزیع مکانی انتشار "
        "میان معابر را تعیین می‌کند.{para}"
        "α نسبت بستار{fn} است و نشان می‌دهد سفرهای ماتریس چه سهمی از سوخت سبک فروخته‌شده در محدوده مرکزی را مصرف "
        "می‌کنند. صورت آن، سوخت روزانه سفرهای ماتریس است: کیلومتر–وسیله این سفرها ضرب در مصرف میانگین ۹٫۵ لیتر در ۱۰۰ "
        "کیلومتر برای خودرو و تاکسی و ۳٫۵ لیتر برای موتورسیکلت. مخرج آن، فروش روزانه بنزین و گاز فشرده در محدوده مرکزی "
        "بر حسب لیتر معادل بنزین است. α در ۱۴۰۲ برابر ۰٫۵۸ و در ۱۴۰۳ برابر ۰٫۵۷ شد؛ یعنی سفرهای ماتریس ۵۷ تا ۵۸ درصد "
        "سوخت فروخته‌شده را پوشش می‌دهند. دو عدد مصرف سوخت فرض پژوهش‌اند. این هم فرض است که سوخت فروخته‌شده در محدوده "
        "مرکزی همان‌جا مصرف می‌شود. حساسیت α به مصرف ۸ تا ۱۲٫۵ لیتر در ۱۰۰ کیلومتر در بخش ۴-۲-۳ آمده است.", n_fn=1)

# ================= د۶۵: around equation (3-7) =================
sub_unique("در سهم ماهانه همان بخش در سطح اول به دست آمد:", "در سهم ماه t از نیم‌رخ همان بخش (بخش ۳-۴-۳) به دست آمد:")
rewrite("سهم ماهانه جاده از نیم‌رخ بنزین", "سیاهه هدف هیچ مدلی نیست.",
        "سهم ماهانه ساختمان‌های مسکونی از نیم‌رخ گاز خانگی و سهم ساختمان‌های تجاری از نیم‌رخ گاز تجاری آمد. صنعت و "
        "نیروگاه‌ها آمار ماهانه ندارند؛ پس سهم هر ماه آن‌ها به نسبت تعداد روزهای آن ماه گرفته شد. انتشار جاده در سطح "
        "دوم یک لایه است و کل آن، با گاز فشرده و گازوئیل، با نیم‌رخ بنزین میان ماه‌ها پخش شد؛ یعنی فرض شد الگوی ماهانه "
        "این سه سوخت یکی است. نیم‌رخ هر بخش برای همه سلول‌ها یکسان است؛ پس الگوی مکانی هر بخش در همه ماه‌ها ثابت می‌ماند "
        "و انتشار هر سلول از ماهی به ماه دیگر فقط به اندازه نیم‌رخ بخش‌های همان سلول تغییر می‌کند. سیاهه دو کاربرد دارد: "
        "ساخت ویژگی‌های ورودی و تعیین مقدار CO₂ در شبیه‌ساز. سیاهه هدف هیچ مدلی نیست؛ هدف مدل‌ها ستون NO₂ ماهواره است "
        "(بخش ۳-۴-۷).")

# ================= د۶۶: 3-4-6, and one phrase in 3-4-4 =================
sub_unique("کیلومتر–وسیله ساعت اوج و میانگین نسبت حجم به ظرفیت با وزن طول پیوندها",
           "کیلومتر–معادل سواری ساعت اوج و میانگین نسبت حجم به ظرفیت با وزن طول پیوندها")
rewrite("ویژگی‌ها در چهار شاخه قرار گرفتند (جدول ۳-۵). شاخه زمینه", "پرسش اول ترکیب آن‌ها را می‌سنجد.",
        "ویژگی‌ها در چهار شاخه قرار گرفتند (جدول {ref}). شاخه زمینه در همه مدل‌ها حاضر است و سه شاخه دیگر حوزه‌های "
        "داده‌اند که پرسش اول ترکیب آن‌ها را می‌سنجد. این حوزه‌ها از هم مستقل نیستند، زیرا همه از تراکم فعالیت شهری "
        "پیروی می‌کنند؛ پس نتیجه پرسش اول ارزش افزوده هر حوزه در پیش‌بینی را نشان می‌دهد، نه اثر مستقل آن.", n_ref=1)
cell("انتشار CO₂ جاده‌ای ماه؛ طول معابر آزادراه و بزرگراه، شریانی درجه یک، شریانی درجه دو و جمع‌کننده؛ "
     "کیلومتر–وسیله ساعت اوج؛ میانگین وزنی نسبت حجم به ظرفیت",
     "انتشار CO₂ جاده‌ای ماه؛ طول معابر در چهار رده (آزادراه و بزرگراه با هم، شریانی درجه یک، شریانی درجه دو، "
     "جمع‌کننده)؛ کیلومتر–معادل سواری ساعت اوج؛ میانگین نسبت حجم به ظرفیت با وزن طول")
cell("انتشار CO₂ مسکونی، تجاری، صنعتی و نیروگاهی ماه؛ درجه–روز گرمایش",
     "انتشار CO₂ مسکونی، تجاری، صنعتی و نیروگاهی ماه؛ درجه–روز گرمایش ماه")
cell("CO ایستگاه‌ها، درون‌یابی‌شده با وزن عکس فاصله",
     "میانگین ماهانه CO ایستگاه‌ها، درون‌یابی‌شده با وزن عکس فاصله (بخش ۳-۴-۲)")
cell("جمعیت، حجم کل ساختمان، حجم ساختمان غیرمسکونی، روشنایی شبانه، سهم کاربری صنعتی، دما و سرعت باد ماه",
     "جمعیت؛ حجم کل ساختمان؛ حجم ساختمان غیرمسکونی؛ روشنایی شبانه؛ سهم مساحت سلول با کاربری صنعتی؛ دما و سرعت باد ماه")
rewrite("تبدیل‌ها. متغیرهای انتشار", "به متغیر هدف نیاز ندارد و نشتی ایجاد نمی‌کند.",
        " متغیرهای انتشار، جمعیت، حجم ساختمان، روشنایی شبانه و کیلومتر–معادل سواری با تبدیل لگاریتم یک به علاوه "
        "مقدار{fn} فشرده شدند. در مدل‌های پرسش اول، میانگین هر ویژگی مکانی، پس از تبدیل لگاریتمی متغیرهای بالا، در دو "
        "پنجره مربعی به مرکز سلول و با خود سلول محاسبه و به ورودی افزوده شد (وقفه مکانی{fn}). نیم‌پهنای این پنجره‌ها ۳ "
        "و ۹ سلول (حدود ۲٫۵ و ۷٫۶ کیلومتر) است. متغیرهایی که در همه سلول‌های شهر یکسان‌اند (دما، باد و درجه–روز گرمایش) "
        "وقفه ندارند. در مدل‌های ماهانه و روزانه پرسش دوم این وقفه‌ها حذف شدند و اطلاعات سلول‌های اطراف فقط از راه گراف "
        "یا پنجره‌های مدل‌های وقفه مکانی (بخش ۳-۴-۱۱) به آن‌ها می‌رسد. همه ویژگی‌ها با میانگین و انحراف معیار همه "
        "سلول‌ها و ماه‌های سال‌های آموزشی، با سلول‌های بلوک آزمون، استاندارد شدند. این آماره‌ها و میانگین پنجره‌ها فقط "
        "از ویژگی‌های ورودی ساخته شدند، که هنگام پیش‌بینی نیز برای همه سلول‌ها در دسترس‌اند، و مقدار متغیر هدف در آن‌ها "
        "دخالتی ندارد.", lead="تبدیل‌ها.", n_fn=2)
rewrite("طرح روزانه. در طرح روزانه", "چرخه هفتگی و تعطیلات نوروز ترافیک را نشان می‌دهند.",
        " هر ویژگی ماهانه برای همه روزهای همان ماه تکرار شد؛ پس انتشار سیاهه در این طرح نیز در طول هر ماه ثابت می‌ماند. "
        "مقدار ماهانه دما، درجه–روز گرمایش، سرعت باد و CO ایستگاه‌ها با همتای روزانه خود جایگزین شد. مؤلفه‌های شرقی و "
        "شمالی باد و دو نشانگر تقویمی برای جمعه و ۱۳ روز نخست فروردین نیز به ورودی افزوده شدند؛ این دو نشانگر برای تغییر "
        "احتمالی الگوی ترافیک در تعطیلات گذاشته شدند. داده‌های باد به ساعت ۱۰ به وقت جهانی، نزدیک زمان گذر ماهواره، "
        "مربوط‌اند.", lead="طرح روزانه.")

# ================= د۶۷: 3-4-7 =================
sub_unique("در همان ماه روی کل دامنه استاندارد شد", "در همان ماه روی سلول‌های دامنه برچسب استاندارد شد")
rewrite("در این رابطه y ستون NO₂", "روی سلول‌های بدون ابر به کار رفت.",
        "در این رابطه y ستون NO₂ سلول c در ماه t، و μ{sub:t} و σ{sub:t} میانگین و انحراف معیار ln y روی سلول‌های معتبر "
        "دامنه در همان ماه است. لگاریتم، چولگی ستون NO₂ را کم می‌کند. مقادیر کمتر از ۰٫۱ میکرومول بر مترمربع (در طرح "
        "روزانه ۱ میکرومول بر مترمربع) پیش از لگاریتم به همین مقدار رسانده شدند. این حد بسیار کمتر از ستون معمول شهر است "
        "و از لگاریتم صفر یا منفی جلوگیری می‌کند؛ مقدار روزانه از یک گذر ماهواره است و نوفه بیشتری دارد، پس حد آن بالاتر "
        "گرفته شد. استانداردسازی، میانگین هر ماه را صفر و انحراف معیار آن را یک می‌کند و الگوی نسبی مکانی همان ماه را نگه "
        "می‌دارد؛ این الگو می‌تواند از فصلی به فصل دیگر تغییر کند.{para}"
        "کانون NO₂{fn} در هر ماه، ۱۰ درصد سلول‌های معتبر دامنه تعریف شد که بیشترین مقدار استانداردشده را دارند؛ این "
        "آستانه پیش از اجرای مدل‌ها تعیین شد. لگاریتم و استانداردسازی ترتیب سلول‌ها را در یک ماه تغییر نمی‌دهند و حد "
        "پایین فقط کمترین مقادیر را با هم برابر می‌کند؛ پس کانون‌ها همان ۱۰ درصد سلول‌های با بیشترین ستون NO₂ آن ماه‌اند. "
        "مدل‌ها مقدار استانداردشده را پیش‌بینی می‌کنند و برچسب کانون فقط در ارزیابی به کار می‌رود (بخش ۳-۴-۹). در طرح "
        "روزانه، استانداردسازی و تعیین کانون برای هر روز و روی سلول‌های بدون ابر دامنه انجام شد. این سلول‌ها از روزی به "
        "روز دیگر فرق می‌کنند؛ پس آماره‌ها و کانون‌های هر روز روی مجموعه متفاوتی از سلول‌ها به دست می‌آیند. شرط بدون ابر "
        "بودن دست‌کم نیمی از دامنه (بخش ۳-۴-۲) کمبود داده را محدود می‌کند، ولی سوگیری مکانی ناشی از ابر را از میان "
        "نمی‌برد.", n_fn=1)

# nothing of the old wording left
for gone in ("حلقه پیرامونی", "کیلومتر–وسیله ساعت اوج", "w^", "کانون انتشار", "شهرستان‌های آماری",
             "میانگین وزنی نسبت", "کجا داغ‌تر است", "نشتی ایجاد نمی‌کند", "از اندازه‌گیری‌های جاده‌ای",
             "از نیم‌رخ یکنواخت آمد", "خود شبکه گراف همسایگی را بیاموزد"):
    assert gone not in ptext(x), gone
DOC.write_text(x, encoding="utf-8")
FN.write_text(fn, encoding="utf-8")
print(f"{which}: requests د۶۳-د۶۷; paragraphs rewritten 15 (+3 new), table cells 4, phrases 3; Barth citation {c_bb}")
