# -*- coding: utf-8 -*-
"""Requests د۱۹ and د۲۰ of the review (docs/thesis/review/requests.md), on the main thesis and on the review copy:

    python apply_requests_d19_d20.py <unpacked dir> main|review

Run once on a file with د۵ to د۱۸ and without these two (it stops with an error otherwise), then tocfix_v2.py structure
and pages.
  د۱۹  3-3, "انتخاب متغیر هدف": first why CO2 itself cannot be the target, then the two OCO paragraphs, then why not the
       inventory, then why NO2 with the studies that used it; the old fourth paragraph is merged into these. The
       footnotes "Circular Reasoning", "TROPOMI" and "Orbiting Carbon Observatory" move with their words. The review
       copy gets the three references it lacks and its references are renumbered by first citation (IEEE); in the main
       thesis all cited references come before 3-3 and no number changes (checked). Footnote ids are renumbered in
       document order, since LibreOffice pairs footnote texts with references by their order in footnotes.xml.
  د۲۰  table text (paragraph style «جدول») in B Nazanin instead of B Mitra; size 11 unchanged
"""
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape, unescape

D, which = Path(sys.argv[1]), sys.argv[2]
assert which in ("main", "review"), which
DOC, FN, ST = D / "word/document.xml", D / "word/footnotes.xml", D / "word/styles.xml"
x = DOC.read_text(encoding="utf-8")
fn = FN.read_text(encoding="utf-8")
PARA = re.compile(r"<w:p\b(?:(?!<w:p\b).)*?</w:p>", re.S)
TEXT = re.compile(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)")
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
EN = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
MARK = ""


def esc(t):
    return escape(t)          # text nodes: quotes stay as they are, as in the rest of the document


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
        res.append(tag + esc(t) + tm.group(3))
        last = tm.end()
    res.append(p[last:])
    return "".join(res), len(ms)


def the_para(key):
    ms = [m for m in PARA.finditer(x) if key in ptext(m.group(0))]
    assert len(ms) == 1, (key, len(ms))
    return ms[0]


def footnote_text(i):
    return ptext(re.search(rf'<w:footnote [^>]*w:id="{i}".*?</w:footnote>', fn, re.S).group(0)).strip()


def fn_run(p, text):
    """the run of the footnote reference in p whose footnote reads text"""
    for m in re.finditer(r'<w:r(?: [^>]*)?>(?:(?!</w:r>).)*?<w:footnoteReference w:id="(\d+)"/></w:r>', p, re.S):
        if footnote_text(m.group(1)) == text:
            return m.group(0)
    raise AssertionError(text)


RPR = '<w:rPr><w:rFonts w:hint="cs"/>{}<w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'


def run(t, bold=False):
    return f'<w:r>{RPR.format("<w:b/><w:bCs/>" if bold else "")}<w:t xml:space="preserve">{esc(t)}</w:t></w:r>'


def para(*parts):
    return '<w:p><w:pPr><w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>' + "".join(parts) + "</w:p>"


# ---- reference list: number of each reference, by a piece of its text
heads = [m for m in PARA.finditer(x) if 'w:val="Heading1"' in m.group(0)[:600] and ptext(m.group(0)).strip() == "مراجع"]
assert len(heads) == 1
REFS = [m for m in PARA.finditer(x, heads[0].end()) if re.match(r"\[\d+\]", ptext(m.group(0)))]
assert REFS and all(re.search(r"<w:t>\[\d+\]</w:t>", m.group(0)) for m in REFS)
nref = len(REFS)
assert [int(re.match(r"\[(\d+)\]", ptext(m.group(0))).group(1)) for m in REFS] == list(range(1, nref + 1))
NEW = {   # references of د۱۹ that the review copy lacks: text as in the main thesis
    "reuter": 'M. Reuter et al., "Towards monitoring localized CO2 emissions from space: co-located regional CO2 and NO2 '
              'enhancements observed by the OCO-2 and S5P satellites," Atmospheric Chemistry and Physics, vol. 19, no. 14, '
              'pp. 9371–9383, 2019.',
    "goldberg": 'D. L. Goldberg et al., "Exploiting OMI NO2 satellite observations to infer fossil-fuel CO2 emissions from '
                'U.S. megacities," Science of the Total Environment, vol. 695, 133805, 2019.',
    "li": 'H. Li, J. Qiu, K. Zhang, and B. Zheng, "Monitoring fossil fuel CO2 emissions from co-emitted NO2 observed from '
          'space: progress, challenges, and future perspectives," Frontiers of Environmental Science & Engineering, '
          'vol. 19, no. 1, 2, 2025.',
}
KEY = {"lifetime": "A new method for estimating megacity NOx emissions and lifetimes",
       "tropomi": "TROPOMI on the ESA Sentinel-5 Precursor", "pinpoint": "Pinpointing nitrogen oxide emissions from space",
       "wuhan": "Quantifying daily NOx and CO2 emissions from Wuhan"} | {k: v.split('"')[1] for k, v in NEW.items()}
num, added = {}, []
for k, piece in KEY.items():
    hit = [i + 1 for i, m in enumerate(REFS) if piece in ptext(m.group(0))]
    assert len(hit) <= 1, k
    if hit:
        num[k] = hit[0]
    else:
        assert which == "review" and k in NEW, (which, k)
        num[k] = nref + len(added) + 1
        tmpl = REFS[-1].group(0)
        e = re.sub(r"<w:t>\[\d+\]</w:t>", f"<w:t>[{num[k]}]</w:t>", tmpl, count=1)
        e = re.sub(r'(<w:tab/></w:r><w:r(?: [^>]*)?>(?:<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)?<w:t xml:space="preserve">)[^<]*(</w:t>)',
                   lambda m: m.group(1) + esc(NEW[k]) + m.group(2), e, count=1, flags=re.S)
        assert ptext(e) == f"[{num[k]}]" + NEW[k], ptext(e)[:80]
        added.append(e)
if added:
    x = x[:REFS[-1].end()] + "".join(added) + x[REFS[-1].end():]
c = {k: f"[{str(n).translate(FA)}]" for k, n in num.items()}

# ---- د۱۹: the paragraphs of 3-3
pa = the_para("انتخاب متغیر هدف.")
assert ptext(pa.group(0)).startswith("انتخاب متغیر هدف. نقشه اندازه‌گیری‌شده CO₂ با تفکیک یک‌کیلومتری"), "already applied?"
f_circ = fn_run(pa.group(0), "Circular Reasoning")
f_trop = fn_run(pa.group(0), "TROPOMI (Sentinel-5P)")
pd = the_para("افزون بر این، CO₂ عمر طولانی دارد")
assert "footnoteReference" not in pd.group(0)
po = the_para("گزینه‌های مستقیم‌تر داده CO₂ نیز سنجیده شدند")
assert pa.end() <= po.start() and po.end() < pd.start()

P1 = para(run("انتخاب متغیر هدف.", bold=True),
          run(" هدف پرسش‌های اول و دوم الگوی مکانی انتشار CO₂ است، ولی این الگو را نمی‌توان مستقیم اندازه گرفت. CO₂ "
              "عمر طولانی دارد و در جو انباشته می‌شود؛ از این رو افزایشی که انتشار یک شهر در ستون CO₂ می‌سازد، در برابر "
              "غلظت زمینه کوچک است و جدا کردن انتشار محلی از اندازه‌گیری‌های ستونی دشوار است. ماهواره‌هایی هم که CO₂ را "
              "اندازه می‌گیرند، تهران را تنها در نوارهای باریک و گذرهای پراکنده می‌بینند. در نتیجه، نقشه "
              "اندازه‌گیری‌شده CO₂ با تفکیک یک‌کیلومتری برای تهران وجود ندارد."))
P4 = para(run("دو راه دیگر برای ساختن هدف می‌ماند. راه نخست، سیاهه انتشار همین پژوهش است. ولی سیاهه از آمار سوخت و "
              "ضریب‌های انتشار ساخته شده و ویژگی‌های انتشار ورودی مدل نیز از همان می‌آیند؛ اگر سیاهه هدف باشد، مدل تنها "
              "فرمول‌های سیاهه را بازمی‌سازد و امتیاز آن چیزی درباره انتشار واقعی نمی‌گوید، یعنی استدلال دوری"),
          f_circ,
          run(" می‌شود. راه دوم، آلاینده‌ای است که همراه CO₂ منتشر شود و از فضا اندازه‌گیری شود."))
P5 = para(run(f"NO₂ چنین آلاینده‌ای است. هر احتراقی که CO₂ می‌سازد، NOx نیز منتشر می‌کند، و NOx تنها چند ساعت در جو "
              f"دوام می‌آورد {c['lifetime']}؛ پس برخلاف CO₂ نزدیک منبع می‌ماند و جای احتراق را نشان می‌دهد. ابزار تروپومی"),
          f_trop,
          run(f" ستون تروپوسفری NO₂ را هر روز با پیکسل ۳٫۵ در ۵٫۵ کیلومتر اندازه می‌گیرد {c['tropomi']}. از همین رو، "
              f"NO₂ ماهواره‌ای برای یافتن منابع انتشار {c['pinpoint']} و برای ردیابی و برآورد انتشار CO₂ شهرها "
              f"{c['reuter']}، {c['goldberg']}، {c['li']} بارها به کار رفته است؛ برای نمونه، انتشار روزانه NOx و CO₂ "
              f"شهر ووهان با ترکیب NO₂ تروپومی و CO₂ ابزار OCO-2 برآورد شده است {c['wuhan']}. بنابراین ستون NO₂ تروپومی "
              "هدف مدل‌ها قرار گرفت. این ستون مستقل از سیاهه اندازه‌گیری می‌شود، پس مدل نمی‌تواند با بازتولید فرمول‌های "
              "سیاهه امتیاز بگیرد. NO₂ جای احتراق را نشان می‌دهد، نه مقدار CO₂، و نسبت NOx به CO₂ میان سوخت‌ها یکسان "
              "نیست؛ این تفاوت در بخش ۳-۴-۸ بررسی شده است."))

# the first OCO paragraph: its first two sentences become one, the OCO footnote moves with "رصدخانه‌های مداری کربن"
p = po.group(0)
f_oco = fn_run(p, "Orbiting Carbon Observatory (OCO-2, OCO-3)")
p = p.replace(f_oco, "", 1)
p, k1 = para_sub(p, re.escape("گزینه‌های مستقیم‌تر داده CO₂ نیز سنجیده شدند ("),
                 f"داده رصدخانه‌های مداری کربن{MARK}، OCO-2 و OCO-3، برای تهران جداگانه سنجیده شد (")
p, k2 = para_sub(p, re.escape(". رصدخانه‌های مداری کربن (OCO-2 و OCO-3) CO₂ را واقعاً اندازه می‌گیرند، ولی در نوارهای "
                              "باریک و گذرهای پراکنده."), ".")
assert (k1, k2) == (1, 1), (k1, k2)
t = next(m for m in TEXT.finditer(p) if MARK in m.group(2))
r0 = max(p.rfind("<w:r>", 0, t.start()), p.rfind("<w:r ", 0, t.start()))
rpr = re.match(r"<w:r(?: [^>]*)?>((?:<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)?)", p[r0:], re.S).group(1)
a, b = t.group(2).split(MARK)
p = (p[:t.start()] + f'<w:t xml:space="preserve">{a}</w:t></w:r>' + f_oco + f'<w:r>{rpr}<w:t xml:space="preserve">{b}</w:t>'
     + p[t.end():])
assert ptext(p).startswith("داده رصدخانه‌های مداری کربن، OCO-2 و OCO-3، برای تهران جداگانه سنجیده شد (جدول ۳-۱). در مطالعه‌ای"), ptext(p)[:120]

x = x[:pa.start()] + P1 + x[pa.end():po.start()] + p + x[po.end():pd.start()] + P4 + P5 + x[pd.end():]

# ---- references in order of first citation (IEEE)
order = []
for m in PARA.finditer(x):
    for n in re.findall(r"\[([۰-۹]+)\]", ptext(m.group(0))):
        n = int(n.translate(EN))
        if n not in order:
            order.append(n)
total = nref + len(added)
assert sorted(order) == list(range(1, total + 1)), (sorted(set(range(1, total + 1)) - set(order)), [o for o in order if o > total])
cmap = {o: k + 1 for k, o in enumerate(order)}
moved = sum(1 for o, n in cmap.items() if o != n)
assert which == "review" or moved == 0, ("main thesis: reference numbers would change", moved)
if moved:
    out, last = [], 0
    for m in PARA.finditer(x):
        q, k = para_sub(m.group(0), r"\[([۰-۹]+)\]", lambda mm: f"[{str(cmap[int(mm.group(1).translate(EN))]).translate(FA)}]")
        if k:
            out += [x[last:m.start()], q]
            last = m.end()
    x = "".join(out) + x[last:]
    heads = [m for m in PARA.finditer(x) if 'w:val="Heading1"' in m.group(0)[:600] and ptext(m.group(0)).strip() == "مراجع"]
    R = [m for m in PARA.finditer(x, heads[0].end()) if re.match(r"\[\d+\]", ptext(m.group(0)))]
    assert len(R) == total and R[-1].end() - R[0].start() == sum(len(m.group(0)) for m in R)     # one block
    new = sorted((cmap[int(re.match(r"\[(\d+)\]", ptext(m.group(0))).group(1))], m.group(0)) for m in R)
    block = "".join(re.sub(r"<w:t>\[\d+\]</w:t>", f"<w:t>[{n}]</w:t>", e, count=1) for n, e in new)
    x = x[:R[0].start()] + block + x[R[-1].end():]

# ---- footnotes numbered in the order of their references: two footnotes moved after the OCO one, and LibreOffice
# pairs footnote texts with references by their order in footnotes.xml rather than by id
order_fn = re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x)
assert len(order_fn) == len(set(order_fn))
FNB = list(re.finditer(r"<w:footnote\b([^>]*)>.*?</w:footnote>", fn, re.S))
normal = [m for m in FNB if "w:type=" not in m.group(1)]
own = {re.search(r'w:id="(\d+)"', m.group(1)).group(1): m.group(0) for m in normal}
assert set(own) == set(order_fn), (set(own) ^ set(order_fn))
assert all("w:type=" in m.group(1) for m in FNB if m.end() <= normal[0].start()) and FNB[-1].end() == normal[-1].end()
base = min(int(i) for i in own)
newid = {o: str(base + k) for k, o in enumerate(order_fn)}
x = re.sub(r'<w:footnoteReference w:id="(\d+)"/>', lambda m: f'<w:footnoteReference w:id="{newid[m.group(1)]}"/>', x)
fn = (fn[:normal[0].start()] + "".join(re.sub(r'w:id="\d+"', f'w:id="{newid[o]}"', own[o], count=1) for o in order_fn)
      + fn[normal[-1].end():])
nfn_moved = sum(1 for o, n in newid.items() if o != n)

# ---- د۲۰: table text in B Nazanin
s = ST.read_text(encoding="utf-8")
m = re.search(r'<w:style [^>]*w:styleId="a1".*?</w:style>', s, re.S)
assert '<w:name w:val="جدول"/>' in m.group(0)
b2, k = re.subn(r'<w:rFonts w:cs="B Mitra"/>', '<w:rFonts w:cs="B Nazanin"/>', m.group(0))
assert k == 1
s = s[:m.start()] + b2 + s[m.end():]

DOC.write_text(x, encoding="utf-8")
FN.write_text(fn, encoding="utf-8")
ST.write_text(s, encoding="utf-8")
print(f"{which}: 3-3 rewritten; references {nref} -> {total} ({len(added)} added, {moved} renumbered); "
      f"footnotes {len(order_fn)} ({nfn_moved} renumbered); table text B Nazanin")
