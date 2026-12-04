# -*- coding: utf-8 -*-
"""Requests د۳۲ to د۳۸ of the review (docs/thesis/review/requests.md), on the main thesis and on the review copy:

    python apply_requests_d32_d38.py <unpacked dir> main|review <figure png>

<figure png> is docs/thesis/review/source/fig_study_area/fig_3-2_study_area.png. Run once on a file with د۲۵ to د۳۱
and without these (it stops with an error otherwise), then tocfix_v2.py structure and pages.
  د۳۲  3-4, step four of the research steps: «… و ارزیابی نهایی روی سال ۱۴۰۴» removed
  د۳۳  «حدوداً» -> «حدودا» everywhere (after د۳۶: 2 in the review copy, 4 in the main thesis)
  د۳۴  3-4-1, new figure 3-2 (study box and analysis grid) after the paragraph on the core and the label domain,
       caption in the style of figure 3-1 (bookmarks _Reff_studyarea, _Reff_studyarea_n); its references in the text
       are REF fields to _Reff_studyarea_n, written by د۳۶ to د۳۸
  د۳۵  the sentence on the study box: done by the text of د۳۶
  د۳۶  3-4-1, the first two paragraphs rewritten (shorter, with references to the figure)
  د۳۷  3-4-1, the paragraph on the core and the label domain rewritten (its two footnotes kept)
  د۳۸  3-4-1, the paragraph on the district shares rewritten; its footnote (UTM) removed
Also a fix of د۳۱ (apply_requests_d25_d31.py): the four table captions with an "_n" bookmark that it renumbered got
their whole label «جدول (۳-k)» in the first run, so the bookmark held an empty run and every REF to it would show
«(جدول )» once fields are refreshed (LibreOffice already did). The label is split again as in the other captions, and
every REF to an "_n" bookmark is checked against the caption number.
Section numbers in these texts (3-4-9, 3-4-11, 3-4-13, 4-2-2) are the same in both files (checked). Footnote ids are
renumbered in document order and the unreferenced one removed (LibreOffice pairs footnotes by file order).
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
FNRUN = r'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/><w:rtl/></w:rPr><w:footnoteReference w:id="{}"/></w:r>'
RPR = '<w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
FIG_N, FIG_BM = "۳-۲", "_Reff_studyarea"
assert FIG_BM not in x, "د۳۴ is already applied"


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


def the_para(key, start=False):
    ms = [m for m in PARA.finditer(x) if (ptext(m.group(0)).startswith(key) if start else key in ptext(m.group(0)))]
    assert len(ms) == 1, (key, len(ms))
    return ms[0]


def replace_para(m, new):
    global x
    x = x[:m.start()] + new + x[m.end():]


def run(t):
    return f'<w:r>{RPR}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'


def fig_ref():
    """REF field to the number of figure 3-2, as the references to figure 3-1"""
    return ('<w:r><w:rPr><w:rtl/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r>'
            f'<w:r><w:rPr><w:rtl/></w:rPr><w:instrText xml:space="preserve"> REF {FIG_BM}_n \\h </w:instrText></w:r>'
            '<w:r><w:rPr><w:rtl/></w:rPr><w:fldChar w:fldCharType="separate"/></w:r>'
            f'<w:r>{RPR}<w:t xml:space="preserve">{FIG_N}</w:t></w:r>'
            '<w:r><w:rPr><w:rtl/></w:rPr><w:fldChar w:fldCharType="end"/></w:r>')


def runs(text, footnotes=()):
    """text with «{fig}» where the figure number goes and «{fn}» where the next footnote run goes"""
    out, fns = [], iter(footnotes)
    for k, piece in enumerate(re.split(r"(\{fig\}|\{fn\})", text)):
        if piece == "{fig}":
            out.append(fig_ref())
        elif piece == "{fn}":
            out.append(next(fns))
        elif piece:
            out.append(run(piece))
    assert next(fns, None) is None
    return "".join(out)


def rewrite(m, text, footnotes=()):
    """paragraph m with the same paragraph properties and new content"""
    p = m.group(0)
    head = re.match(r"<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?", p, re.S).group(0)
    replace_para(m, head + runs(text, footnotes) + "</w:p>")


# ---- د۳۲: step four of the research steps
m = the_para("آموزش و ارزیابی مدل‌های همجوشی و مدل‌های گراف و ارزیابی نهایی روی سال ۱۴۰۴", start=True)
p, k = para_sub(m.group(0), " و ارزیابی نهایی روی سال ۱۴۰۴", "")
assert k == 1 and ptext(p) == "آموزش و ارزیابی مدل‌های همجوشی و مدل‌های گراف", ptext(p)
replace_para(m, p)

# ---- د۳۶ (with د۳۵ and reference (1) of د۳۴): the first two paragraphs of 3-4-1
m = the_para("واحد تحلیل، یک سلول از یک شبکه منظم طول و عرض جغرافیایی در یک ماه شمسی است؛", start=True)
assert ptext(m.group(0)).endswith("به پیروی از آن، «یک‌کیلومتری» نامیده می‌شود.") and "<w:footnoteReference" not in m.group(0)
rewrite(m, "واحد تحلیل، یک سلول از یک شبکه منظم در یک ماه شمسی است؛ یعنی هر نمونه داده، مقدار یک سلول در یک ماه است. "
           "گام شبکه در هر دو جهت یک‌صدوبیستم درجه است و هر سلول در تهران حدود ۰٫۷۵ کیلومتر پهنا و ۰٫۹۳ کیلومتر ارتفاع "
           "دارد (شکل {fig} ب). پهنای سلول از ارتفاع آن کمتر است، چون نصف‌النهارها از استوا به سمت قطب به هم نزدیک "
           "می‌شوند. این همان شبکه ادیاک است و در این پایان‌نامه، به پیروی از آن، «یک‌کیلومتری» نامیده می‌شود.")
m = the_para("کادر مطالعه میان طول‌های ۵۰٫۸۵ تا ۵۱٫۹۰ و عرض‌های ۳۵٫۳۵ تا ۳۵٫۹۵ درجه است و سه شهرستان محدوده مرکزی را "
             "با حاشیه‌ای از پیرامون آن در بر می‌گیرد.", start=True)
assert ptext(m.group(0)).endswith("مقدار سلول‌های همسایه در متغیر هدف به هم وابسته است (بخش ۳-۴-۹).")
assert "<w:footnoteReference" not in m.group(0)
rewrite(m, "کادر مطالعه از طول ۵۰٫۸۵ تا ۵۱٫۹۰ و عرض ۳۵٫۳۵ تا ۳۵٫۹۵ درجه را می‌پوشاند و ۱۲۶ ستون و ۷۲ ردیف، یعنی "
           "۹۰۷۲ سلول، دارد (شکل {fig} الف). این پهنه حدود ۹۵ در ۶۷ کیلومتر است و همه ۲۲ منطقه شهرداری و بخش اصلی سه "
           "شهرستان محدوده مرکزی را در بر می‌گیرد. مرزهای کادر هم بر سلول‌های ادیاک منطبق‌اند؛ بنابراین سیاهه این "
           "پژوهش سلول‌به‌سلول با آن مقایسه‌پذیر است (بخش ۴-۲-۲). داده NO₂ ماهواره نیز روی همین شبکه آماده شد. هر "
           "پیکسل آن از یک سلول درشت‌تر است و این گاز در هوا جابه‌جا می‌شود؛ از این رو مقدار سلول‌های همسایه به هم "
           "وابسته است (بخش ۳-۴-۹).")

# ---- د۳۷: the core and the label domain (footnotes «محدوده مرکزی» and «دامنه برچسب» kept)
m = the_para("محدوده مرکزی شامل سه شهرستان تهران، ری و شمیرانات است", start=True)
assert ptext(m.group(0)).endswith("تا مدل نتواند تنها با تشخیص «شهر» از «غیرشهر» امتیاز بگیرد.")
f_core, f_dom = re.findall(r'<w:footnoteReference w:id="(\d+)"/>', m.group(0))
assert all(FNRUN.format(i) in m.group(0) for i in (f_core, f_dom))
rewrite(m, "محدوده مرکزی{fn} شامل سه شهرستان تهران، ری و شمیرانات است و هر ۲۲ منطقه شهرداری درون آن قرار دارند. سلولی "
           "از کادر جزو محدوده مرکزی شمرده شد که مرکز آن درون مرز این سه شهرستان باشد. دامنه برچسب{fn} از ۲۴۳۶ سلول "
           "محدوده مرکزی تشکیل می‌شود که سیاهه سطح دوم برای آن‌ها در هر دو سال ۱۴۰۲ و ۱۴۰۳ انتشاری بیش از صفر برآورد "
           "می‌کند (سلول‌های آبی شکل {fig} الف). کوه‌ها و بیابان بی‌انتشار از دامنه بیرون‌اند تا مدل نتواند تنها با "
           "تشخیص «شهر» از «غیرشهر» امتیاز بگیرد. برای ۱۴۰۴ سیاهه‌ای ساخته نشد و همین دامنه در آن سال هم به کار رفت "
           "(بخش ۳-۴-۱۳).", footnotes=(FNRUN.format(f_core), FNRUN.format(f_dom)))
core_end = the_para("محدوده مرکزی شامل سه شهرستان تهران، ری و شمیرانات است", start=True).end()

# ---- د۳۸ (with reference (2) of د۳۴): the district shares; the UTM footnote goes
m = the_para("برخی داده‌ها و مقایسه‌ها در سطح ۲۲ منطقه شهرداری‌اند، در حالی که مدل روی سلول‌ها کار می‌کند.", start=True)
assert ptext(m.group(0)).endswith("مقدار یک منطقه نیز با همین سهم‌ها به سلول‌های آن نسبت داده می‌شود.")
(f_utm,) = re.findall(r'<w:footnoteReference w:id="(\d+)"/>', m.group(0))
assert m.start() == core_end, "the district paragraph does not follow the core paragraph"
rewrite(m, "برخی داده‌ها، مانند ماتریس سفر، و برخی مقایسه‌ها، مانند رده‌بندی مناطق، در سطح ۲۲ منطقه شهرداری‌اند (بخش "
           "۳-۴-۱۱)، در حالی که مدل روی سلول‌ها کار می‌کند. برای رفت‌وبرگشت میان این دو مقیاس، مرز مناطق روی شبکه "
           "گذاشته شد و سهم مساحت هر سلول در هر منطقه به دست آمد (شکل {fig} ب). برای نمونه، سلول نارنجی روی مرز مناطق "
           "۷ و ۱۳ قرار دارد؛ ۷۳ درصد آن در منطقه ۱۳ و ۲۷ درصد آن در منطقه ۷ است. کمیت‌های جمع‌شدنی، مانند انتشار بر "
           "حسب تن، به همین نسبت میان مناطق تقسیم می‌شوند. برای کمیت‌هایی که جمع‌شدنی نیستند، مانند ستون NO₂ یا خروجی "
           "مدل، مقدار منطقه میانگین سلول‌های آن است و هر سلول به اندازه سهمش در این میانگین وزن دارد. در جهت عکس، "
           "مقدار هر منطقه با همین سهم‌ها به سلول‌های آن داده می‌شود.")

# ---- د۳۴: figure 3-2 after the core paragraph, in the style of figure 3-1
cap31 =[m for m in PARA.finditer(x) if 'w:val="Caption"' in m.group(0)
         and ptext(m.group(0)).startswith("شکل (۳-۱) چارچوب پژوهش")]
assert len(cap31) == 1
cap31 = cap31[0]
img31 = list(m for m in PARA.finditer(x[:cap31.start()]))[-1]
assert img31.end() == cap31.start() and "<w:drawing>" in img31.group(0)
rid = max(int(i) for i in re.findall(r'Id="rId(\d+)"', rels)) + 1
target = "media/fig_study_area.png"
assert target not in rels
shutil.copyfile(PNG, D / "word" / target)
rels = rels.replace("</Relationships>", f'<Relationship Id="rId{rid}" '
                    'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
                    f'Target="{target}"/></Relationships>')
w_px, h_px = __import__("PIL.Image", fromlist=["Image"]).open(PNG).size
cx = int(re.search(r'<wp:extent cx="(\d+)"', img31.group(0)).group(1))       # width of figure 3-1
cy = round(cx * h_px / w_px)
did = max(int(i) for i in re.findall(r'<wp:docPr id="(\d+)"', x) + re.findall(r'<pic:cNvPr id="(\d+)"', x)) + 1
img = img31.group(0)
img = re.sub(r'<wp:extent cx="\d+" cy="\d+"/>', f'<wp:extent cx="{cx}" cy="{cy}"/>', img)
img = re.sub(r'<a:ext cx="\d+" cy="\d+"/>', f'<a:ext cx="{cx}" cy="{cy}"/>', img)
img = re.sub(r'<wp:docPr id="\d+" name="[^"]*"/>', f'<wp:docPr id="{did}" name="Figure {did}"/>', img)
img = re.sub(r'<pic:cNvPr id="\d+" name="[^"]*"/>', f'<pic:cNvPr id="{did}" name="fig_study_area.png"/>', img)
img = re.sub(r'r:embed="rId\d+"', f'r:embed="rId{rid}"', img)
img = re.sub(r"<w:p\b[^>]*>", "<w:p>", img, count=1)
assert img.count(f"rId{rid}") == 1 and img.count(f'id="{did}"') == 2
bid = max(int(i) for i in re.findall(r'<w:bookmarkStart w:id="(\d+)"', x)) + 1
caption = ("کادر مطالعه و شبکه تحلیل: (الف) کادر مطالعه، مرز سه شهرستان محدوده مرکزی و مرز ۲۲ منطقه شهرداری را نشان "
           "می‌دهد؛ رنگ آبی دامنه برچسب و رنگ خاکستری بخش بی‌انتشار محدوده مرکزی است. (ب) چند سلول روی مرز مناطق ۷ و "
           "۱۳ را بزرگ‌تر نمایش می‌دهد؛ هر سلول حدود ۰٫۷۵ در ۰٫۹۳ کیلومتر است و سلول نارنجی ۷۳ درصد در منطقه ۱۳ و ۲۷ "
           "درصد در منطقه ۷ قرار دارد. مرزها از نقشه باز خیابان گرفته شده‌اند")
cap = ('<w:p><w:pPr><w:pStyle w:val="Caption"/><w:keepLines/><w:spacing w:after="400"/><w:jc w:val="center"/>'
       '<w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>'
       f'<w:bookmarkStart w:id="{bid}" w:name="{FIG_BM}"/>'
       '<w:r><w:rPr><w:rtl/></w:rPr><w:t xml:space="preserve">شکل (</w:t></w:r>'
       f'<w:bookmarkStart w:id="{bid + 1}" w:name="{FIG_BM}_n"/><w:r><w:rPr><w:rtl/></w:rPr><w:t>{FIG_N}</w:t></w:r>'
       f'<w:bookmarkEnd w:id="{bid + 1}"/><w:r><w:rPr><w:rtl/></w:rPr><w:t>)</w:t></w:r><w:bookmarkEnd w:id="{bid}"/>'
       f'{run(" " + caption)}</w:p>')
pp31 = re.search(r"<w:pPr>.*?</w:pPr>", cap31.group(0), re.S).group(0)
assert pp31 == re.search(r"<w:pPr>.*?</w:pPr>", cap, re.S).group(0).replace("<w:keepLines/>", ""), pp31
# same paragraph properties as figure 3-1, and the long caption is kept on one page (the image keeps with it)
x = x[:core_end] + img + cap + x[core_end:]
nref = x.count(f" REF {FIG_BM}_n \\h ")
assert nref == 4, nref                         # one in each paragraph of 3-4-1

# ---- د۳۳: «حدوداً» -> «حدودا» (after د۳۶)
nh = 0
for m in reversed(list(PARA.finditer(x))):
    if "حدوداً" in ptext(m.group(0)):
        p, k = para_sub(m.group(0), "حدوداً", "حدودا")
        nh += k
        replace_para(m, p)
assert nh == {"review": 2, "main": 4}[which], nh
assert "حدوداً" not in ptext(x)

# ---- fix of د۳۱: the number of a renumbered table caption back inside its "_n" bookmark
RPRX = r"((?:(?!</w:rPr>).)*)"
CAPFIX = re.compile(r'<w:r><w:rPr>' + RPRX + r'</w:rPr><w:t[^>]*>(جدول) \(([^)<]+)\)</w:t></w:r>'
                    r'(<w:bookmarkStart w:id="(\d+)" w:name="_Reft_[^"]+_n"/>)<w:r><w:rPr>' + RPRX +
                    r'</w:rPr><w:t[^>]*></w:t></w:r>(<w:bookmarkEnd w:id="\5"/>)<w:r><w:rPr>' + RPRX +
                    r'</w:rPr><w:t[^>]*></w:t></w:r>')
x, ncap = CAPFIX.subn(lambda m: f'<w:r><w:rPr>{m.group(1)}</w:rPr><w:t xml:space="preserve">{m.group(2)} (</w:t></w:r>'
                      f'{m.group(4)}<w:r><w:rPr>{m.group(6)}</w:rPr><w:t>{m.group(3)}</w:t></w:r>{m.group(7)}'
                      f'<w:r><w:rPr>{m.group(8)}</w:rPr><w:t>)</w:t></w:r>', x)
assert ncap == 4, ncap
num_of = {}
for m in PARA.finditer(x):
    p = m.group(0)
    for b in re.finditer(r'<w:bookmarkStart w:id="(\d+)" w:name="(_Ref[tf]_[^"]+_n)"/>', p):
        inner = ptext(p[b.end():p.index(f'<w:bookmarkEnd w:id="{b.group(1)}"/>', b.end())])
        lab = re.match(r"(?:جدول|شکل) \(([^)]+)\)", ptext(p))
        assert lab and inner == lab.group(1), (b.group(2), inner, ptext(p)[:40])
        num_of[b.group(2)] = inner
nfield = 0
for b in re.finditer(r'<w:fldChar w:fldCharType="begin"/>', x):
    sep = x.index('<w:fldChar w:fldCharType="separate"/>', b.end())
    end = x.index('<w:fldChar w:fldCharType="end"/>', sep)
    instr = "".join(re.findall(r"<w:instrText[^>]*>([^<]*)</w:instrText>", x[b.end():sep]))
    r = re.match(r"\s*REF (_Ref[tf]_\S+_n) ", instr)
    if r:
        assert ptext(x[sep:end]) == num_of[r.group(1)], (instr, ptext(x[sep:end]))
        nfield += 1

# ---- footnotes: the unreferenced one (UTM) removed, ids in document order
def footnote_text(i):
    return ptext(re.search(rf'<w:footnote [^>]*w:id="{i}".*?</w:footnote>', fn, re.S).group(0)).strip()


order_fn = re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x)
assert len(order_fn) == len(set(order_fn))
FNB = list(re.finditer(r"<w:footnote\b([^>]*)>.*?</w:footnote>", fn, re.S))
normal = [m for m in FNB if "w:type=" not in m.group(1)]
own = {re.search(r'w:id="(\d+)"', m.group(1)).group(1): m.group(0) for m in normal}
gone = set(own) - set(order_fn)
assert set(order_fn) <= set(own)
assert gone == {f_utm} and footnote_text(f_utm).startswith("Universal Transverse Mercator"), [footnote_text(i) for i in gone]
assert FNB[-1].end() == normal[-1].end() and all("w:type=" in m.group(1) for m in FNB if m.end() <= normal[0].start())
base = min(int(i) for i in own)
newid = {o: str(base + k) for k, o in enumerate(order_fn)}
x = re.sub(r'<w:footnoteReference w:id="(\d+)"/>', lambda m: f'<w:footnoteReference w:id="{newid[m.group(1)]}"/>', x)
fn = (fn[:normal[0].start()] + "".join(re.sub(r'w:id="\d+"', f'w:id="{newid[o]}"', own[o], count=1) for o in order_fn)
      + fn[normal[-1].end():])

DOC.write_text(x, encoding="utf-8")
FN.write_text(fn, encoding="utf-8")
RELS.write_text(rels, encoding="utf-8")
print(f"{which}: requests د۳۲-د۳۸; figure {FIG_N} ({cx}x{cy} EMU, rId{rid}, {nref} references); «حدوداً» {nh}; "
      f"footnotes {len(order_fn)} ({len(gone)} removed); captions fixed {ncap}; "
      f"REF fields checked {nfield} ({len(num_of)} caption numbers)")
