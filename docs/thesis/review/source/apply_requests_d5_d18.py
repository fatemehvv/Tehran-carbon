# -*- coding: utf-8 -*-
"""Requests د۵ to د۱۸ of the review (docs/thesis/review/requests.md), on the main thesis and on the review copy:

    python apply_requests_d5_d18.py <unpacked dir> main|review

Run once on a file without these changes (it stops with an error otherwise), then tocfix_v2.py structure and pages.
  د۵   review cover: "نسخه بازبینی، آذر ۱۴۰۵" -> "آذر ۱۴۰۵"
  د۶   cover fits one page in Word: two empty paragraphs go, the others get a fixed 18 pt height, and the section-break
       paragraph a 1 pt one (with the B fonts Word's cover ran over its page and left page 2 blank)
  د۷   headings 1-3 in B Titr, same sizes, no extra bold; the numbers of headings 2 and 3 are written as text in
       Persian digits ("۳-۱- ") in place of Word's numbering, which shows them in Latin digits and in the Latin font
  د۸-د۱۳، د۱۵، د۱۶، د۱۸   text changes (the list below)
  د۱۴  "(شکل (۳-۱))" -> "(شکل ۳-۱)", the same for tables; a cross-reference field gets its own bookmark on the number
       of the caption, so that Word's field update keeps the new form
  د۱۷  the footnote "Held-out Evaluation" goes
"""
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape, unescape

D, which = Path(sys.argv[1]), sys.argv[2]
assert which in ("main", "review"), which
DOC, FN, ST = D / "word/document.xml", D / "word/footnotes.xml", D / "word/styles.xml"
x = DOC.read_text(encoding="utf-8")
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
PARA = re.compile(r"<w:p\b(?:(?!<w:p\b).)*?</w:p>", re.S)
TEXT = re.compile(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)")
RPR = r"(?:<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)?"


def esc(t):
    return escape(t, {'"': "&quot;"})


def ptext(p):
    return unescape("".join(m.group(2) for m in TEXT.finditer(p)))


def para_sub(p, pat, repl):
    """Every match of pat in the text of paragraph p replaced by repl (a string or a function of the match), even when
    a match runs over several runs: its new text goes into the run where it starts. (new paragraph, number of matches)"""
    ts = list(TEXT.finditer(p))
    texts = [unescape(m.group(2)) for m in ts]
    chars = [(ch, k) for k, t in enumerate(texts) for ch in t]           # each character with the run it is in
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


def replace(pat, repl, n):
    """every match of pat (a regular expression on paragraph text) replaced; there must be n in all"""
    global x
    out, last, done = [], 0, 0
    for pm in PARA.finditer(x):
        q, k = para_sub(pm.group(0), pat, repl)
        if k:
            out += [x[last:pm.start()], q]
            last = pm.end()
            done += k
    x = "".join(out) + x[last:]
    assert done == n, (pat, done, n)


def lit(s):
    return re.escape(s)


# ---- د۱۷: the footnote "Held-out Evaluation"
fn = FN.read_text(encoding="utf-8")
blocks = [m for m in re.finditer(r'<w:footnote (?:(?!</w:footnote>).)*?w:id="(\d+)"(?:(?!</w:footnote>).)*</w:footnote>', fn, re.S)
          if ptext(m.group(0)).strip() == "Held-out Evaluation"]
assert len(blocks) == 1, len(blocks)
fid = blocks[0].group(1)
fn = fn[:blocks[0].start()] + fn[blocks[0].end():]
x, k = re.subn(rf'<w:r(?: [^>]*)?>{RPR}<w:footnoteReference w:id="{fid}"/></w:r>', "", x, flags=re.S)
assert k == 1, k

RUN = re.compile(r"<w:r(?: [^>]*)?>(?:(?!</w:r>).)*?</w:r>", re.S)
RUNSTART = re.compile(r"<w:r[ >]")


def run_start(pos):
    """start of the run that holds position pos"""
    return max(m.start() for m in RUNSTART.finditer(x, 0, pos))


def ref_fields():
    """REF fields: (start of the field's first run, end of its last run, bookmark, result text, rPr of the result)"""
    out = []
    for m in re.finditer(r'<w:fldChar w:fldCharType="begin"/>', x):
        sep = x.index('<w:fldChar w:fldCharType="separate"/>', m.end())
        end = x.index('<w:fldChar w:fldCharType="end"/>', m.end())
        instr = "".join(re.findall(r"<w:instrText[^>]*>([^<]*)</w:instrText>", x[m.end():sep]))
        r = re.fullmatch(r" REF (_Ref[ft]_\w+) \\h ", instr)
        if not r:
            continue
        assert '<w:fldChar w:fldCharType="begin"/>' not in x[m.end():end] and sep < end
        res = x[x.index("</w:r>", sep) + 6:run_start(end)]
        rpr = re.match(r"<w:r(?: [^>]*)?>(" + RPR + ")", res, re.S).group(1)
        out.append((run_start(m.start()), x.index("</w:r>", end) + 6, r.group(1), ptext(res), rpr))
    return out


def text_before(pos):
    """the text of the paragraph before position pos"""
    ps = max(x.rfind("<w:p>", 0, pos), x.rfind("<w:p ", 0, pos))
    return ptext(x[ps:pos])


def text_after(pos):
    return ptext(x[pos:x.index("</w:p>", pos)])


def field(name, result, rpr):
    e = "<w:rPr><w:rtl/></w:rPr>"
    return (f'<w:r>{e}<w:fldChar w:fldCharType="begin"/></w:r><w:r>{e}<w:instrText xml:space="preserve"> REF {name} \\h </w:instrText></w:r>'
            f'<w:r>{e}<w:fldChar w:fldCharType="separate"/></w:r><w:r>{rpr}<w:t xml:space="preserve">{esc(result)}</w:t></w:r>'
            f'<w:r>{e}<w:fldChar w:fldCharType="end"/></w:r>')


# ---- د۱۲: the reference to table (۳-۲) at the start of 3-1 goes, with its field
S12 = "شیوه پاسخ به هر کدام در این فصل آمده است و تفاوت‌های روش با طرح تحقیق، با دلیل هر کدام، در "
f12 = [f for f in ref_fields() if f[2] == "_Reft_proposal" and text_before(f[0]).endswith(S12)]
assert len(f12) == 1, len(f12)
x = x[:f12[0][0]] + x[f12[0][1]:]
replace(lit(S12 + " خلاصه شده است."), "شیوه پاسخ به هر کدام در این فصل آمده است.", 1)

# ---- د۱۴: "(شکل (۳-۱))" -> "(شکل ۳-۱)"
# a cross-reference field inside parentheses: "(" + field "شکل (۳-۱)" + ")" -> "(شکل " + field "۳-۱" + ")", the field
# pointing at a new bookmark on the number alone of the caption, so that Word's field update keeps this form
names, nfield = set(), 0
for s_, e_, name, res, rpr in reversed(ref_fields()):
    m = re.fullmatch(r"(شکل|جدول) \(([^()]+)\)", res)
    if not (m and text_before(s_).endswith("(") and text_after(e_).startswith(")")):
        continue
    x = x[:s_] + f'<w:r>{rpr}<w:t xml:space="preserve">{m.group(1)} </w:t></w:r>' + field(name + "_n", m.group(2), rpr) + x[e_:]
    names.add(name)
    nfield += 1
bid = max(int(i) for i in re.findall(r'<w:bookmarkStart w:id="(\d+)"', x)) + 1
for name in sorted(names):
    m = re.search(rf'<w:bookmarkStart w:id="(\d+)" w:name="{name}"/>', x)
    end = x.index(f'<w:bookmarkEnd w:id="{m.group(1)}"/>', m.end())
    inner = x[m.end():end]
    t = re.fullmatch(r"(شکل|جدول) \(([^()]+)\)", ptext(inner))
    assert t and "</w:p>" not in inner, (name, ptext(inner))
    rpr = re.match(r"<w:r(?: [^>]*)?>(" + RPR + ")", RUN.search(inner).group(0), re.S).group(1)
    tags = "".join(re.findall(r"<w:bookmark(?:Start|End) [^>]*/>", inner))
    inner2 = (tags + f'<w:r>{rpr}<w:t xml:space="preserve">{t.group(1)} (</w:t></w:r><w:bookmarkStart w:id="{bid}" w:name="{name}_n"/>'
              f'<w:r>{rpr}<w:t>{t.group(2)}</w:t></w:r><w:bookmarkEnd w:id="{bid}"/><w:r>{rpr}<w:t>)</w:t></w:r>')
    x = x[:m.end()] + inner2 + x[end:]
    bid += 1
# the same in plain text
nplain = sum(len(re.findall(r"\((شکل|جدول) \(([^()]+)\)\)", ptext(p.group(0)))) for p in PARA.finditer(x))
replace(r"\((شکل|جدول) \(([^()]+)\)\)", lambda m: f"({m.group(1)} {m.group(2)})", nplain)
assert nfield + nplain == (17 if which == "review" else 18), (nfield, nplain)

# ---- text
if which == "review":
    replace(lit("نسخه بازبینی، آذر ۱۴۰۵"), "آذر ۱۴۰۵", 1)                                            # د۵
replace("کمّی", "کمی", 3 if which == "review" else 5)                                                # د۸
if which == "main":
    replace(lit("داده‌ها روی یک شبکه یک‌کیلومتری یکپارچه شدند"),
            "داده‌ها روی یک شبکه حدوداً یک‌کیلومتری یکپارچه شدند", 1)                                 # د۹
replace(lit("ابتدا داده‌های پراکنده شهری روی یک شبکه یکسان یک‌کیلومتری یکپارچه شدند و از آمار مصرف سوخت، "
            "یک سیاهه انتشار و یک مدل ترافیک برای تهران ساخته شد."),
        "ابتدا داده‌های پراکنده شهری روی یک شبکه یکسان حدوداً یک‌کیلومتری یکپارچه شدند. سپس یک سیاهه انتشار "
        "برای تهران ساخته شد. چون آمار سوخت در سطح شهر کامل نیست، جاهای خالی آن با برآورد پر شد و عدم قطعیت "
        "این برآوردها نیز سنجیده شد. مدل ترافیک نیز از آمار سفر مناطق و شبکه معابر ساخته شد.", 1)       # د۱۰
replace(lit(" از آمار مصرف سوخت تهران ساخته شد."), " از آمار و برآورد مصرف سوخت تهران ساخته شد.", 1)  # د۱۱
replace(lit("همه داده‌ها ثانویه‌اند:"), "تمام داده‌های پژوهش ثانویه هستند:", 1)                       # د۱۳
replace(lit(" سیاهه انتشار و مدل ترافیک به هر دو لایه داده می‌دهند."),
        " برآوردهای سیاهه انتشار و مدل ترافیک به هر دو لایه داده می‌دهند.", 1)                       # د۱۵
replace(lit("برای ارزیابی نهایی کنار گذاشته شد."),
        "برای ارزیابی نهایی کنار گذاشته شد. آمار انرژی و حمل‌ونقل ۱۴۰۴ در زمان انجام پژوهش هنوز منتشر "
        "نشده بود؛ از این رو ورودی‌های سیاهه انتشار و مدل ترافیک این سال از ۱۴۰۳ آمدند، ولی هدف و دیگر "
        "ورودی‌ها داده‌های خود ۱۴۰۴ بودند (بخش ۳-۴-۱۳).", 1)                                          # د۱۶
replace(lit("سامانه پردازش ابری تصاویر ماهواره‌ای"), "سامانه پردازش ابری گوگل", 1)                    # د۱۸

# ---- د۶: the cover (the paragraphs before the first section break)
P = list(PARA.finditer(x))
sec = next(i for i, m in enumerate(P) if "<w:sectPr" in m.group(0))
empty = [i for i in range(sec) if not ptext(P[i].group(0)).strip() and "<w:drawing" not in P[i].group(0)]
drop = {sec - 1} | {i for i in empty if i - 1 in empty}            # the spacer before the break, the second of a pair
assert sec - 1 in empty and len(drop) == 2, (sec, empty)
FIX = '<w:spacing w:before="0" w:after="0" w:line="{}" w:lineRule="exact"/>'
for i in sorted(set(empty) | {sec}, reverse=True):
    p = P[i].group(0)
    if i in drop:
        q = ""
    else:
        q, k = re.subn(r'<w:spacing w:line="240" w:lineRule="auto"/>', FIX.format(20 if i == sec else 360), p, count=1)
        assert k == 1, p[:300]
        if i == sec:
            q, k = re.subn(r"(<w:pPr>(?:(?!</w:pPr>).)*?<w:rPr>)<w:rtl/>", r'\1<w:sz w:val="2"/><w:szCs w:val="2"/><w:rtl/>', q, count=1, flags=re.S)
            assert k == 1
    x = x[:P[i].start()] + q + x[P[i].end():]

# ---- د۷: literal Persian numbers on headings 2 and 3 of the chapters
num = (D / "word/numbering.xml").read_text(encoding="utf-8")
st0 = re.search(r'<w:num w:numId="44">(?:(?!</w:num>).)*?<w:startOverride w:val="(\d+)"/>', num, flags=re.S)
c = [int(st0.group(1)) - 1 if st0 else 0, 0, 0]
P = list(PARA.finditer(x))
h1 = next(i for i, m in enumerate(P) if 'w:val="Heading1"' in m.group(0)[:600] and '<w:numId w:val="0"/>' not in m.group(0)[:600])
ref = next(i for i in range(h1, len(P)) if 'w:val="Heading1"' in P[i].group(0)[:600] and ptext(P[i].group(0)).strip() == "مراجع")
new, nh = {}, 0
for i in range(h1, ref):
    p = P[i].group(0)
    lv = re.search(r'<w:pStyle w:val="Heading([123])"/>', p[:600])
    if not lv:
        continue
    lv = int(lv.group(1))
    assert '<w:numId w:val="0"/>' not in p, ptext(p)
    c[lv - 1] += 1
    c[lv:] = [0] * (3 - lv)
    if lv == 1:
        continue
    label = ("-".join(str(n) for n in c[:lv]) + "- ").translate(FA)
    assert not re.match(r"[۰-۹]", ptext(p).strip()), ptext(p)
    ppr = re.search(r"<w:pPr>(?:(?!</w:pPr>).)*</w:pPr>", p, re.S).group(0)
    assert not re.search(r"<w:(keepNext|keepLines|pageBreakBefore|framePr|widowControl|numPr)\b", ppr), ppr
    ppr2 = ppr.replace(f'<w:pStyle w:val="Heading{lv}"/>',
                       f'<w:pStyle w:val="Heading{lv}"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="0"/></w:numPr>', 1)
    q = p.replace(ppr, ppr2, 1)
    r0 = re.search(r"<w:r(?: [^>]*)?>(?:(?!</w:r>).)*?<w:t[ >]", q, re.S)        # the first run with text
    lang = '<w:lang w:bidi="fa-IR"/>' if 'w:bidi="fa-IR"' in ppr else ""
    q = q[:r0.start()] + f'<w:r><w:rPr><w:rFonts w:hint="cs"/><w:rtl/>{lang}</w:rPr><w:t xml:space="preserve">{label}</w:t></w:r>' + q[r0.start():]
    new[i] = q
    nh += 1
for i in sorted(new, reverse=True):
    x = x[:P[i].start()] + new[i] + x[P[i].end():]

# ---- د۷: styles: B Titr for headings 1-3 and their character styles, no complex-script bold
s = ST.read_text(encoding="utf-8")
for sid in ("Heading1", "Heading2", "Heading3", "Heading1Char", "Heading2Char", "Heading3Char"):
    m = re.search(rf'<w:style [^>]*w:styleId="{sid}".*?</w:style>', s, re.S)
    blk = m.group(0)
    b2, k1 = re.subn(r'(<w:rFonts [^>]*w:cs=")B Nazanin(")', r"\1B Titr\2", blk)
    b2, k2 = re.subn(r"<w:bCs/>", "", b2)
    assert k1 == 1 and k2 == 1, sid
    s = s[:m.start()] + b2 + s[m.end():]

DOC.write_text(x, encoding="utf-8")
FN.write_text(fn, encoding="utf-8")
ST.write_text(s, encoding="utf-8")
print(f"{which}: footnote {fid} removed; nested parentheses {nfield} fields + {nplain} text; cover {len(drop)} paragraphs "
      f"removed, {len(empty) - len(drop) + 1} fixed; heading numbers {nh}")
