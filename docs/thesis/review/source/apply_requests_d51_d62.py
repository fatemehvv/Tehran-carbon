# -*- coding: utf-8 -*-
"""Requests د۵۱ to د۶۲ of the review (docs/thesis/review/requests.md), on the main thesis and on the review copy:

    python apply_requests_d51_d62.py <unpacked dir> main|review <fig_3-3_four_step.png>

Run once on a file with د۴۵ to د۵۰ and without these (it stops with an error otherwise), then tocfix_v2.py structure
and pages. Texts are the same in both files except the citations, which each file keeps (read from the paragraphs).
  د۵۱  3-4-3, the two «نیم‌رخ ماهانه» paragraphs around equation (3-3)
  د۵۲  3-4-4, figure 3-3 (four-step model) after the first paragraph, its reference, and «تولید و جذب سفر»
  د۵۳  3-4-4, «توزیع سفر» and the paragraph after equation (3-4) (footnote Doubly Constrained Gravity kept)
  د۵۴  3-4-4, «تفکیک وسیله» (PCU footnote kept); «تاکسی اینترنتی» -> «تاکسی» in chapter 4 (and the simulator inputs, main)
  د۵۵  «مبدأ» -> «مبدا» everywhere
  د۵۶  3-4-4, «ناحیه‌بندی» (k-means footnote and the Lloyd citation kept)
  د۵۷  3-4-4, «شبکه» (REF field to table 3-4 kept, used twice)
  د۵۸  3-4-4, «تخصیص» and the paragraph after equation (3-5) (four footnotes and four citations kept)
  د۵۹  3-4-4, «واسنجی ساعت اوج» (Bisection footnote kept)
  د۶۰  3-4-4, «کاربرد خروجی‌ها» (the main file keeps its reference to section 3-4-15)
  د۶۱  3-3, the OCO-3 map paragraph (XCO₂ footnote kept)
  د۶۲  four sentences out: 3-1, stations, after equation (3-1), uncertainty (its Random Seed footnote goes too)
Bold lead-in runs are kept; the rest becomes plain runs.
"""
import re
import shutil
import sys
from pathlib import Path
from xml.sax.saxutils import escape, unescape

D, which, PNG = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
assert which in ("main", "review"), which
DOC, FN, RELS = D / "word/document.xml", D / "word/footnotes.xml", D / "word/_rels/document.xml.rels"
x = DOC.read_text(encoding="utf-8")
fn = FN.read_text(encoding="utf-8")
rels = RELS.read_text(encoding="utf-8")
PARA = re.compile(r"<w:p\b(?:(?!<w:p\b).)*?</w:p>", re.S)
TEXT = re.compile(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)")
RUN = re.compile(r"<w:r\b[^>]*>(?:(?!</w:r>).)*?</w:r>", re.S)
FIELD = re.compile(r'<w:r\b[^>]*>(?:(?!</w:r>).)*?w:fldCharType="begin".*?w:fldCharType="end"/></w:r>', re.S)
RPR = '<w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
FIG_N, FIG_BM = "۳-۳", "_Reff_fourstep"
assert FIG_BM not in x and "این گام مدل‌سازی نشد" not in x, "د۵۱-د۶۲ are already applied"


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


def fig_ref():
    """REF field to the number of figure 3-3, as the references to figures 3-1 and 3-2"""
    return ('<w:r><w:rPr><w:rtl/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r>'
            f'<w:r><w:rPr><w:rtl/></w:rPr><w:instrText xml:space="preserve"> REF {FIG_BM}_n \\h </w:instrText></w:r>'
            '<w:r><w:rPr><w:rtl/></w:rPr><w:fldChar w:fldCharType="separate"/></w:r>'
            f'<w:r>{RPR}<w:t xml:space="preserve">{FIG_N}</w:t></w:r>'
            '<w:r><w:rPr><w:rtl/></w:rPr><w:fldChar w:fldCharType="end"/></w:r>')


def cites(key):
    return re.findall(r"\[[۰-۹]+\]", ptext(the_para(key, start=True).group(0)))


def rewrite(key, old_end, body, lead=None, n_fn=0, drop_fn=0, n_ref=0):
    """paragraph starting with key: paragraph properties (and the bold lead-in, if lead) kept, the rest replaced by
    body, with «{fn}» where its footnote runs go (in order), «{ref}» where its REF fields go (in order, the last one
    reused) and «{fig}» for a REF field to figure 3-3. drop_fn: the last drop_fn footnotes go with their notes."""
    global fn
    m = the_para(key, start=True)
    p = m.group(0)
    assert ptext(p).endswith(old_end), ptext(p)[-80:]
    fns = [r for r in RUN.findall(p) if "<w:footnoteReference" in r]
    assert len(fns) == n_fn, (key, len(fns))
    refs = FIELD.findall(p)
    assert len(refs) == n_ref and all(" REF _Ref" in r for r in refs), (key, len(refs))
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
    out, fi, ri = [], iter(keep), 0
    for piece in re.split(r"(\{fn\}|\{ref\}|\{fig\})", body):
        if piece == "{fn}":
            out.append(next(fi))
        elif piece == "{ref}":
            out.append(refs[min(ri, len(refs) - 1)])
            ri += 1
        elif piece == "{fig}":
            out.append(fig_ref())
        elif piece:
            out.append(run(piece))
    assert next(fi, None) is None, key
    assert ri >= len(refs), (key, ri)
    replace_para(m, head + lead_xml + "".join(out) + "</w:p>")


# ================= 3-1 to 3-4-3 =================
# ---- د۶۲.۱: 3-1
sub_unique("این پرسش‌ها همان پرسش‌های طرح تحقیق‌اند. ", "")

# ---- د۶۱: OCO-3 maps
rewrite("با وجود این کمبودها", "این نقشه‌ها تنها نشان می‌دهند که اثر شهر در داده CO₂ وجود دارد.",
        "با وجود این کمبودها، شش نقشه از فصل‌های مختلف که اندازه‌گیری زیادی داشتند، پس از کنار گذاشتن "
        "اندازه‌گیری‌های کم‌کیفیت با نگاه بررسی شدند. در پنج نقشه، میانگین ستونی CO₂ (XCO₂){fn} روی شهر بیشتر از مناطق "
        "دورتر بود؛ یعنی اثر انتشار شهر در این داده دیده می‌شود. ولی برای دست‌کم هشت ماه از ۱۴۰۲ و ۱۴۰۳ هیچ نقشه‌ای "
        "نیست و زمستان ۱۴۰۲ هم در همین ماه‌هاست. جدا کردن اثر شهر از خطای گرد و غبار و ناهمواری زمین هم به مدل‌سازی "
        "جابه‌جایی CO₂ در جو نیاز دارد که خود پژوهشی جداگانه است. پس این نقشه‌ها هدف ماهانه مدل را نمی‌سازند و تحلیل "
        "عددی آن‌ها انجام نشد.", n_fn=1)

# ---- د۶۲.۲ and ۳: stations, after equation (3-1)
sub_unique("فاصله کمتر از ۰٫۱ کیلومتر هم ۰٫۱ حساب شد تا ایستگاهی که درست وسط سلول است، همه وزن را نگیرد. ", "")
sub_unique(" حاصل ضرب، پس از تقسیم بر ۱۰۰۰ برای تبدیل مگاژول به گیگاژول، کیلوگرم CO₂ را می‌دهد.", "")

# ---- د۶۲.۴: uncertainty, without the seed sentence (its footnote goes)
c_unc = cites("عدم قطعیت. بازه")
assert len(c_unc) == 1, c_unc
rewrite("عدم قطعیت. بازه", "تا نتایج تکرارپذیر باشند.",
        " بازه انتشار با روش مونت‌کارلو{fn} برآورد شد. فصل سوم جلد اول راهنمای ۲۰۰۶ هیئت بین‌دولتی تغییر اقلیم این روش "
        f"را برای ترکیب عدم قطعیت پارامترهای سیاهه ارائه می‌کند {c_unc[0]}. برای هر پارامتر {{ref}} مقدار مرکزی، کمینه و "
        "بیشینه در دست بود؛ پس توزیع مثلثی برای آن به کار رفت و ۱۰۰۰۰ نمونه کشیده شد. هر نمونه یک پارامتر در همه "
        "خط‌هایی که آن را دارند به کار رفت. مقدار مرکزی گزارش‌شده، میانه نمونه‌هاست و بازه گزارش‌شده، فاصله صدک ۵ تا "
        "۹۵ آن‌هاست. داده‌های فعالیتی بیرون از {ref} ثابت ماندند؛ پس این بازه عدم قطعیت پارامترها را نشان می‌دهد و "
        "خطای آمار رسمی را در بر نمی‌گیرد.", lead="عدم قطعیت.", n_fn=2, drop_fn=1, n_ref=2)

# ---- د۵۱: monthly profiles
rewrite("نیم‌رخ ماهانه.", "متناسب با درجه–روز گرمایش است:",
        " انتشار سالانه هر بخش میان ماه‌های سال پخش شد. برای بنزین، سهم هر ماه از روی فروش ماهانه بنزین محدوده مرکزی در "
        "سال‌های ۱۳۹۵ تا ۱۳۹۸ (میانگین چهار سال) به دست آمد. مصرف گاز ساختمان‌ها دو جزء دارد: جزئی که هر روز تقریبا "
        "ثابت است و جزئی که برای گرمایش مصرف می‌شود و در ماه‌های سرد بالا می‌رود. جزء ثابت به نسبت تعداد روزهای هر ماه "
        "و جزء گرمایشی به نسبت سرمای هر ماه (درجه–روز گرمایش) میان ماه‌ها تقسیم شد:", lead="نیم‌رخ ماهانه.")
rewrite("در این رابطه d تعداد روزهای ماه", "متناسب با تعداد روزهای آن است.",
        "در این رابطه s سهم ماه t از انتشار سالانه، d تعداد روزهای ماه، HDD درجه–روز گرمایش ماه و b سهم جزء ثابت است. "
        "این سهم برای خانه‌ها ۰٫۲۵ و برای واحدهای تجاری–عمومی ۰٫۴۰ در نظر گرفته شد و فرض پژوهش است. جمع سهم دوازده ماه "
        "یک است؛ پس جمع ماه‌ها همان عدد سال را می‌دهد. برای گاز طبیعی فشرده، گازوئیل، صنعت و نیروگاه‌ها آمار ماهانه "
        "نبود؛ پس انتشار آن‌ها در همه روزهای سال یکسان گرفته شد. دامنه دو و سوخت‌های مایع دیگر ماهانه نشدند.")

# ================= 3-4-4 =================
# ---- د۵۲: first paragraph with the reference, figure 3-3, «تولید و جذب سفر»
c_4s = cites("مدل ترافیک دو خروجی دارد")
assert len(c_4s) == 1, c_4s
rewrite("مدل ترافیک دو خروجی دارد", "با آمار حمل‌ونقل همان سال ساخته شد.",
        "مدل ترافیک دو خروجی دارد که در این پژوهش به کار رفتند: ماتریس سفر یک روز معمول میان ۲۲ منطقه شهرداری، و حجم و "
        "نسبت حجم به ظرفیت معابر در ساعت اوج. این مدل در مرحله نخست پژوهش ساخته شد و خروجی‌های آن بدون تغییر در همه "
        f"گام‌های بعد به کار رفتند. ساختار آن از الگوی کلاسیک چهارمرحله‌ای{{fn}} پیروی می‌کند {c_4s[0]} و هر سال جداگانه "
        "با آمار حمل‌ونقل همان سال ساخته شد (شکل {fig}).", n_fn=1)
first_end = the_para("مدل ترافیک دو خروجی دارد", start=True).end()

cap32 = [m for m in PARA.finditer(x) if 'w:val="Caption"' in m.group(0)
         and ptext(m.group(0)).startswith("شکل (۳-۲) کادر مطالعه")]
assert len(cap32) == 1
cap32 = cap32[0]
img32 = list(PARA.finditer(x[:cap32.start()]))[-1]
assert img32.end() == cap32.start() and "<w:drawing>" in img32.group(0)
rid = max(int(i) for i in re.findall(r'Id="rId(\d+)"', rels)) + 1
target = "media/fig_four_step.png"
assert target not in rels
shutil.copyfile(PNG, D / "word" / target)
rels = rels.replace("</Relationships>", f'<Relationship Id="rId{rid}" '
                    'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
                    f'Target="{target}"/></Relationships>')
w_px, h_px = __import__("PIL.Image", fromlist=["Image"]).open(PNG).size
cx = round(int(re.search(r'<wp:extent cx="(\d+)"', img32.group(0)).group(1)) * 0.85)   # 85% of figure 3-2's width
cy = round(cx * h_px / w_px)
did = max(int(i) for i in re.findall(r'<wp:docPr id="(\d+)"', x) + re.findall(r'<pic:cNvPr id="(\d+)"', x)) + 1
img = img32.group(0)
img = re.sub(r'<wp:extent cx="\d+" cy="\d+"/>', f'<wp:extent cx="{cx}" cy="{cy}"/>', img)
img = re.sub(r'<a:ext cx="\d+" cy="\d+"/>', f'<a:ext cx="{cx}" cy="{cy}"/>', img)
img = re.sub(r'<wp:docPr id="\d+" name="[^"]*"/>', f'<wp:docPr id="{did}" name="Figure {did}"/>', img)
img = re.sub(r'<pic:cNvPr id="\d+" name="[^"]*"/>', f'<pic:cNvPr id="{did}" name="fig_four_step.png"/>', img)
img = re.sub(r'r:embed="rId\d+"', f'r:embed="rId{rid}"', img)
img = re.sub(r"<w:p\b[^>]*>", "<w:p>", img, count=1)
assert img.count(f"rId{rid}") == 1 and img.count(f'id="{did}"') == 2
bid = max(int(i) for i in re.findall(r'<w:bookmarkStart w:id="(\d+)"', x)) + 1
caption = "مدل ترافیک چهارمرحله‌ای: ورودی هر گام، دو واسنجی و دو خروجی"
pp32 = re.search(r"<w:pPr>.*?</w:pPr>", cap32.group(0), re.S).group(0)
cap = (f'<w:p>{pp32}<w:bookmarkStart w:id="{bid}" w:name="{FIG_BM}"/>'
       '<w:r><w:rPr><w:rtl/></w:rPr><w:t xml:space="preserve">شکل (</w:t></w:r>'
       f'<w:bookmarkStart w:id="{bid + 1}" w:name="{FIG_BM}_n"/><w:r><w:rPr><w:rtl/></w:rPr><w:t>{FIG_N}</w:t></w:r>'
       f'<w:bookmarkEnd w:id="{bid + 1}"/><w:r><w:rPr><w:rtl/></w:rPr><w:t>)</w:t></w:r><w:bookmarkEnd w:id="{bid}"/>'
       f'{run(" " + caption)}</w:p>')
x = x[:first_end] + img + cap + x[first_end:]
assert x.count(f" REF {FIG_BM}_n \\h ") == 1

rewrite("تولید و جذب سفر.", "مجموع جذب‌ها با مجموع تولیدها برابر شد.",
        " این گام مدل‌سازی نشد و از آمار گرفته شد. شهرداری برای هر منطقه دو عدد منتشر می‌کند: شمار سفرهای روزانه "
        "ساکنان که در آن منطقه تولید می‌شوند و شمار سفرهایی که آن منطقه جذب می‌کند. همین دو عدد برای هر سال ورودی گام "
        "توزیع شدند. در مدل، سفرهای تولیدشده هر منطقه از همان منطقه آغاز می‌شوند و سفرهای جذب‌شده به آن می‌رسند. جمع "
        "جذب‌ها در آمار کمی با جمع تولیدها فرق داشت؛ چون در ماتریس سفر این دو جمع باید یکی باشند، جذب همه مناطق در یک "
        "ضریب ضرب شد تا با جمع تولیدها برابر شود.", lead="تولید و جذب سفر.")

# ---- د۵۳: distribution
rewrite("توزیع سفر.", "ماتریس به کل سفرهای شهر مقیاس شد.",
        " در این گام معلوم می‌شود سفرهای هر منطقه به کدام مناطق می‌روند. برای این کار مدل جاذبه دوقیدی{fn} به کار رفت: "
        "سفر از منطقه i به منطقه j با تولید i و جذب j بیشتر و با دورتر شدن دو منطقه کمتر می‌شود (رابطه ۳-۴). فاصله دو "
        "منطقه، فاصله مستقیم نقطه نماینده آن‌ها ضرب در ۱٫۳ است. این ضریب، پیچ‌وخم مسیر واقعی را نسبت به خط مستقیم جبران "
        "می‌کند و فرض پژوهش است. برای سفرهای درون یک منطقه، نصف شعاع دایره‌ای با همان مساحت، ضرب در ۱٫۳، در نظر گرفته "
        "شد. β طوری انتخاب شد که میانگین طول سفر مدل با طول سفر گزارش‌شده شهر، حدود ۹٫۵ کیلومتر، برابر شود؛ مقدار آن "
        "۰٫۱۳۱ در ۱۴۰۲ و ۰٫۱۳۳ در ۱۴۰۳ بر کیلومتر است. آمار مناطق فقط سفرهای ساکنان را می‌شمارد، حدود ۸٫۵ میلیون سفر "
        "در روز، در حالی که کل سفرهای درون‌شهری حدود ۲۱ میلیون است. برای همین، ماتریس حدود ۲٫۴ برابر شد تا جمع آن با کل "
        "سفرهای شهر یکی شود. این کار فرض می‌کند سفرهای بیرون از آمار مناطق همان الگوی مکانی سفرهای ساکنان را دارند و "
        "سهم سفرها میان مناطق و میانگین طول سفر را تغییر نمی‌دهد.", lead="توزیع سفر.", n_fn=1)
rewrite("در این رابطه T سفرهای روز معمول", "با تولید و جذب آن برابر شود.",
        "در این رابطه T سفرهای روز معمول از منطقه i به j، O تولید منطقه مبدا، D جذب منطقه مقصد، c فاصله سفر و β شدت "
        "کم شدن سفر با فاصله است. a و b ضریب‌های توازن‌اند. این ضریب‌ها با تکرار طوری به دست می‌آیند که جمع سفرهای "
        "بیرون‌رونده هر منطقه با تولید آن و جمع سفرهای رسیده به آن با جذبش برابر شود.")

# ---- د۵۴: mode split
rewrite("تفکیک وسیله.", "هر کدام یک و موتورسیکلت نیم واحد.",
        " در این گام سفرهای افراد به سفر وسیله نقلیه تبدیل شد. شهرداری سهم هر وسیله از سفرهای درون‌شهری را منتشر "
        "می‌کند. در ۱۴۰۳ سهم خودروی شخصی ۴۸٫۷ درصد، تاکسی (تاکسی، آژانس و تاکسی اینترنتی با هم) ۱۹٫۶ درصد و موتورسیکلت "
        "۷٫۱ درصد بود (۱۴۰۲: ۴۸٫۶، ۱۹٫۹ و ۷٫۱ درصد). سهم هر سال برای سفرهای همه جفت مناطق یکسان به کار رفت. باقی سفرها "
        "با اتوبوس و مترو انجام می‌شود و روی شبکه معابر بار نشد. شمار سفر هر وسیله با تقسیم سفر افراد بر ضریب سرنشین به "
        "دست آمد: ۱٫۴ نفر برای خودروی شخصی، ۱٫۶ نفر برای تاکسی و ۱٫۱ نفر برای موتورسیکلت. برای بار کردن روی شبکه، "
        "وسیله‌ها به معادل سواری{fn} تبدیل شدند: خودروی شخصی و تاکسی هر کدام یک واحد و موتورسیکلت نیم واحد، چون جای کمتری "
        "از معبر را می‌گیرد. ضریب‌های سرنشین و معادل سواری فرض پژوهش‌اند.", lead="تفکیک وسیله.", n_fn=1)

# ---- د۵۶: zoning
c_zn = cites("ناحیه‌بندی.")
assert len(c_zn) == 1, c_zn
rewrite("ناحیه‌بندی.", "به سه گره نزدیک خود وصل است.",
        " ۲۲ منطقه برای بار کردن سفرها روی شبکه درشت‌اند؛ اگر همه سفرهای یک منطقه از یک نقطه شروع شوند، خیابان‌های "
        "اطراف همان نقطه بیش از واقع شلوغ می‌شوند. برای همین، هر منطقه با خوشه‌بندی کا–میانگین{fn} وزن‌دار "
        f"{c_zn[0]} روی گره‌های شبکه به حداکثر چهار زیرناحیه تقسیم شد و در مجموع ۸۸ زیرناحیه به دست آمد. وزن هر گره، "
        "جمعیت نزدیک‌ترین پیکسل لایه سکونتگاه به آن است؛ پس مرکز زیرناحیه‌ها به جاهای پرجمعیت نزدیک‌تر است. سفرهای هر "
        "جفت منطقه به نسبت جمعیت زیرناحیه‌های مبدا و وزن جذب زیرناحیه‌های مقصد میان آن‌ها پخش شد. وزن جذب، جمعیت به علاوه "
        "حجم ساختمان غیرمسکونی است و هر ۳۰۰ مترمکعب ساختمان غیرمسکونی هم‌وزن یک نفر گرفته شد. مرکز هر زیرناحیه با "
        "پیوندهای دسترسی به سه گره نزدیک خود وصل است و سرعت روی این پیوندها ۱۵ کیلومتر بر ساعت است. عدد ۳۰۰، سه گره و "
        "۱۵ کیلومتر بر ساعت فرض پژوهش‌اند. سفرهایی که در همان زیرناحیه آغاز و تمام می‌شوند، روی شبکه بار نشدند.",
        lead="ناحیه‌بندی.", n_fn=1)

# ---- د۵۷: network (the REF to table 3-4 used twice)
rewrite("شبکه. شبکه معابر", "و میان ۱ و ۶ محدود می‌شود.",
        " شبکه معابر از نقشه باز خیابان گرفته شد و پنج رده آزادراه تا جمع‌کننده و رمپ‌های میان آن‌ها را در بر دارد؛ این "
        "شبکه ۵۹۱۷۵ پیوند دارد (جدول {ref}). سرعت جریان آزاد هر پیوند، سرعت مجاز ثبت‌شده در نقشه است، اگر میان ۲۰ و ۱۳۰ "
        "کیلومتر بر ساعت باشد؛ وگرنه سرعت پیش‌فرض رده جای آن را می‌گیرد. هر دو سرعت در ۰٫۹ ضرب شدند، چون خودروها معمولا "
        "کمی کندتر از سرعت مجاز می‌رانند. ظرفیت هر پیوند، ظرفیت یک خط ضرب در تعداد خطوط است. تعداد خطوط از نقشه آمد و "
        "اگر ثبت نشده بود، پیش‌فرض رده به کار رفت؛ رمپ‌ها یک خط گرفتند و تعداد خطوط میان ۱ و ۶ نگه داشته شد. مقادیر "
        "پیش‌فرض جدول ({ref}) و ضریب ۰٫۹ فرض پژوهش‌اند.", lead="شبکه.", n_ref=1)

# ---- د۵۸: assignment
c_as = cites("تخصیص. تقاضای")
assert len(c_as) == 4, c_as
rewrite("تخصیص. تقاضای", "محاسبه شد:",
        " در این گام سفرهای ساعت اوج روی خیابان‌ها بار شد. تقاضای ساعت اوج، سفرهای روزانه بر حسب معادل سواری ضرب در "
        "ضریبی است که در پاراگراف بعد واسنجی می‌شود. تخصیص با روش تعادل کاربر{fn} "
        f"{c_as[0]} انجام شد؛ در این روش هر راننده سریع‌ترین مسیر را برمی‌گزیند و تعادل وقتی برقرار است که هیچ راننده‌ای "
        f"با عوض کردن مسیر زودتر نرسد. این تعادل با الگوریتم فرانک–وولف{{fn}} {c_as[1]} در ۴۰ تکرار به دست آمد. در هر "
        f"تکرار، سریع‌ترین مسیرها با الگوریتم دایکسترا {c_as[2]} پیدا شدند و زمان عبور از هر پیوند با تابع تاخیر اداره "
        f"راه‌های عمومی آمریکا{{fn}} {c_as[3]} حساب شد؛ این تابع زمان عبور را با شلوغ‌تر شدن پیوند بیشتر می‌کند:",
        lead="تخصیص.", n_fn=3)
rewrite("در این رابطه t⁰ زمان جریان آزاد", "۰٫۰۰۵۶ در ۱۴۰۳ بود.",
        "در این رابطه t⁰ زمان جریان آزاد، x حجم و C ظرفیت پیوند l بر حسب معادل سواری در ساعت است و ضریب‌های ۰٫۱۵ و ۴ "
        f"مقادیر استاندارد همین تابع‌اند {c_as[3]}. شکاف نسبی{{fn}}، اختلاف کل زمان سفر روی مسیرهای بار شده با کل زمان سفر "
        "روی سریع‌ترین مسیرها، نسبت به کل زمان سفر است؛ صفر یعنی تعادل کامل. این شکاف در پایان ۰٫۰۰۵۹ در ۱۴۰۲ و ۰٫۰۰۵۶ "
        "در ۱۴۰۳ بود.", n_fn=1)

# ---- د۵۹: peak-hour calibration
rewrite("واسنجی ساعت اوج.", "۸۵ درصدِ سرعت جریان آزاد است.",
        " ضریب ساعت اوج عددی است که سفرهای روزانه را به تقاضای ساعت اوج تبدیل می‌کند. این ضریب با روش دوبخشی{fn} در هفت "
        "گام طوری انتخاب شد که سرعت ساعت اوج مدل با سرعت گزارش‌شده مناطق بخواند؛ یعنی میانگین هندسی نسبت این دو سرعت در "
        "۲۲ منطقه به یک نزدیک شود. سرعت گزارش‌شده مناطق فقط برای ۱۴۰۳ در دسترس بود و برای هر دو سال به کار رفت. ضریب "
        "حاصل ۰٫۰۴۰۷ در ۱۴۰۲ و ۰٫۰۳۸۸ در ۱۴۰۳ است. این ضریب سهم واقعی ساعت اوج از سفرهای روزانه نیست. اگر سفرها یکنواخت "
        "در ۲۴ ساعت پخش شوند، سهم هر ساعت ۰٫۰۴۲ است و ضریب واسنجی‌شده از این هم کمتر شد. دلیلش این است که ضریب کمبودهای "
        "مدل را هم جبران می‌کند: شبکه مدل خیابان‌های محلی را ندارد و ظرفیت رده‌ها فرضی است. سرعت روزانه هر پیوند، که "
        "ضریب مصرف سوخت بخش ۳-۴-۵ از آن حساب می‌شود، میانگین هارمونیک سرعت ساعت اوج مدل با وزن ۳۵ درصد و سرعت بیرون از "
        "اوج با وزن ۶۵ درصد است. سرعت بیرون از اوج ۸۵ درصد سرعت جریان آزاد گرفته شد و این سه عدد فرض پژوهش‌اند.",
        lead="واسنجی ساعت اوج.", n_fn=1)

# ---- د۶۰: outputs
SIM = " (بخش ۳-۴-۱۵)" if which == "main" else ""      # the simulator section is not in the review copy
rewrite("کاربرد خروجی‌ها.", f"از سرعت گزارش‌شده گرفته شد{SIM}.",
        " خروجی‌های مدل ترافیک در چهار جا به کار رفتند. نخست، طول معابر هر رده، کیلومتر–وسیله ساعت اوج و میانگین نسبت "
        "حجم به ظرفیت با وزن طول پیوندها برای هر سلول حساب شد و ویژگی‌های شاخه ترافیک را ساخت؛ هر پیوند به سلولی رسید که "
        "نقطه میانی آن در آن است. دوم، انتشار جاده‌ای با همین خروجی‌ها روی سلول‌ها پخش شد (بخش ۳-۴-۵). سوم، ماتریس سفر "
        "خودروی شخصی و تاکسی، فاصله مناطق و سرعت جریان آزاد معابر هر منطقه به شبیه‌ساز رفت. چهارم، یال‌های سفر میان "
        "مناطق در یکی از تحلیل‌های ثانویه پرسش دوم استفاده شد. مقایسه سرعت مدل با آمار در بخش ۴-۲-۳ آمده است. مدل در "
        "هفت منطقه از ۲۲ منطقه کندتر و در باقی مناطق تندتر از آمار است؛ برای همین، شبیه‌ساز زمان سفر پایه هر منطقه را "
        f"از سرعت گزارش‌شده می‌گیرد{SIM}.", lead="کاربرد خروجی‌ها.")

# ================= elsewhere =================
# ---- د۵۴: «تاکسی اینترنتی» -> «تاکسی» outside the mode-split paragraph
sub_unique("سهم سفرها برای خودروی شخصی ۴۸٫۷، تاکسی اینترنتی ۱۹٫۶", "سهم سفرها برای خودروی شخصی ۴۸٫۷، تاکسی ۱۹٫۶")
sub_unique("سفرهای خودروی شخصی و تاکسی اینترنتی (میلیون سفر وسیله در روز)",
           "سفرهای خودروی شخصی و تاکسی (میلیون سفر وسیله در روز)")
if which == "main":
    sub_unique("سفرهای روزانه خودروی شخصی و تاکسی اینترنتی میان مناطق", "سفرهای روزانه خودروی شخصی و تاکسی میان مناطق")
left = [ptext(m.group(0))[:50] for m in PARA.finditer(x) if "تاکسی اینترنتی" in ptext(m.group(0))]
assert left == [m for m in left if m.startswith("تفکیک وسیله.")] and len(left) == 1, left

# ---- د۵۵: «مبدأ» -> «مبدا» everywhere
nm = 0
for m in reversed(list(PARA.finditer(x))):
    if "مبدأ" in ptext(m.group(0)):
        p, k = para_sub(m.group(0), "مبدأ", "مبدا")
        nm += k
        replace_para(m, p)
assert "مبدأ" not in ptext(x) and "مبدأ" not in fn, "مبدأ left"
assert nm == {"review": 1, "main": 5}[which], nm

# nothing of the old wording left
for gone in ("کوتاه‌ترین مسیرها", "یعنی سهم ساعت اوج از سفرهای روزانه", "راه‌های ارتباطی", "بازنشر کرده است",
             "به‌عنوان ویژگی‌های شاخه ترافیک", "تقسیم بر ۳۰۰)", "در نقشه ششم", "با بذر تصادفی",
             "این پرسش‌ها همان پرسش‌های طرح تحقیق‌اند", "حاصل ضرب، پس از تقسیم بر ۱۰۰۰", "فاصله کمتر از ۰٫۱ کیلومتر"):
    assert gone not in ptext(x), gone
DOC.write_text(x, encoding="utf-8")
FN.write_text(fn, encoding="utf-8")
RELS.write_text(rels, encoding="utf-8")
print(f"{which}: requests د۵۱-د۶۲; paragraphs rewritten 17, figure {FIG_N} ({cx}x{cy} EMU, rId{rid}), «مبدأ» {nm}; "
      f"citations unc {c_unc}, four-step {c_4s}, zoning {c_zn}, assignment {c_as}")
