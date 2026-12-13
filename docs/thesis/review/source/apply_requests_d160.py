# -*- coding: utf-8 -*-
"""Request د۱۶۰ of the review (docs/thesis/review/requests.md): appendices الف and ب cut to what is needed.

    python apply_requests_d160.py <unpacked main thesis> main
    python apply_requests_d160.py <unpacked full ch3-4 copy (RQ1-RQ4)> full

Run after apply_requests_d159.py. The RQ1-RQ2 review copy is not changed. The author's decision (چت ۲۲ آذر ۱۴۰۵):
«پیوست ب بماند ولی با کوتاه‌ترین مقدار؛ پیوست الف هم همین‌طور، فقط ضروریات». Texts are in d160_text.py.

الف  stays in two parts (chapter 3 points to الف-1, chapter 4 to الف-2 and table الف-1). الف-1 keeps the statistics for
     few blocks, without how the threshold was found; the four paragraphs of method (leak, seeds, sectoral physics
     operator, target) become one paragraph «بررسی‌های دیگر». الف-2 keeps every number chapter 4 points to; what
     chapter 4 already says (effective sample size), the check of elevation, the overlap of hotspot sets, the number of
     TROPOMI pixels, the run times, the per-seed range of 1403 and the per-seed means against the plan's own models go.
     Table الف-1 stays as it is.
ب    keeps both earlier agents and what was learnt (chapters 1, 3, 4 and 5 point to them), without their training
     settings; its sub-headings ب-1 .. ب-3 become bold labels at the start of the paragraphs.
4-2-8 «جزئیات روش و همه عددها در پیوست الف آمده است» -> «جزئیات روش و عددها …».
The footnote marks of the paragraph on few blocks stay; no footnote goes. In the full file, which ends with appendix ب,
the empty paragraph left at the end by d159 goes (it made an empty last page).
"""
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape, unescape

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from d160_text import INTRO_A, A1, A2, B  # noqa: E402

D, which = Path(sys.argv[1]), sys.argv[2]
assert which in ("main", "full"), which
DOC = D / "word/document.xml"
x = DOC.read_text(encoding="utf-8")

PARA = re.compile(r"<w:p\b(?:(?!<w:p\b).)*?</w:p>", re.S)
TEXT = re.compile(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)")
LIST = re.compile(r'w:pStyle w:val="(?:TOC\d|TableofFigures)"')
FNREF = re.compile(r'<w:r\b[^>]*>(?:(?!</w:r>).)*?<w:footnoteReference w:id="(\d+)"/></w:r>', re.S)
PPR = '<w:pPr><w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>'
RB = '<w:rPr><w:rFonts w:hint="cs"/><w:b/><w:bCs/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
RN = '<w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
SIGN = re.compile(r"(?<=[\s(])([+-])(?=[۰-۹])")


def ptext(p):
    return unescape("".join(m.group(2) for m in TEXT.finditer(p)))


def body_paras():
    return [m for m in PARA.finditer(x) if not LIST.search(m.group(0)[:400])]


def the_para(key, style=None):
    ms = [m for m in body_paras() if ptext(m.group(0)).startswith(key)
          and (style is None or f'w:val="{style}"' in m.group(0)[:600])]
    assert len(ms) == 1, (key[:50], len(ms))
    return ms[0]


def run(t, rpr=RN):
    return f'<w:r>{rpr}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'


def para(label, body, fns):
    out = [f"<w:p>{PPR}"]
    if label:
        out.append(run(label, RB))
    if body:
        body = SIGN.sub("‎\\1", body)
        if label:
            out.append(run(" "))
        for piece in re.split(r"(\{FN\d+\})", body):
            if re.fullmatch(r"\{FN\d+\}", piece):
                out.append(fns[piece[3:-1]])
            elif piece:
                out.append(run(piece))
    out.append("</w:p>")
    return "".join(out)


def build(items, fns):
    return "".join(para(lab, body, fns) for lab, body in items)


def check_gone(chunk, label):
    s = re.findall(r'<w:bookmarkStart w:id="(\d+)"', chunk)
    e = re.findall(r'<w:bookmarkEnd w:id="(\d+)"', chunk)
    assert not s and not e, (label, "a bookmark in the text that goes")
    assert "fldChar" not in chunk and "<w:tbl>" not in chunk and "<w:drawing" not in chunk, label


assert any(ptext(m.group(0)).startswith("کنترل نشت.") for m in body_paras()), "d160 is already applied"
assert not any(ptext(m.group(0)).startswith("پیوست ج:") for m in body_paras()), "apply d159 first"
FN_BEFORE = re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x)

# ---------------------------------------------------------------- the spans
hA = the_para("پیوست الف: جزئیات بررسی‌های تکمیلی", "Heading2")
cap = the_para("جدول (الف-۱) اختلاف شبکه گراف", "CaptionforTables")
t1 = x.index("</w:tbl>", cap.end()) + len("</w:tbl>")
empty = PARA.match(x, t1)
assert empty and ptext(empty.group(0)) == ""
hB = the_para("پیوست ب: نسخه‌های پیشین عامل", "Heading2")
lastB = the_para("طرح نهایی بر سه درس این دو نسخه بنا شد")
assert hA.end() < cap.start() < empty.end() < hB.start() < lastB.end()

s1, s2, s3 = x[hA.end():cap.start()], x[empty.end():hB.start()], x[hB.end():lastB.end()]
def pre(L):
    return [e[:12] for e in L]


t_1 = [ptext(p).strip()[:12] for p in PARA.findall(s1)]
t_2 = [ptext(p).strip()[:12] for p in PARA.findall(s2)]
t_3 = [ptext(p).strip()[:12] for p in PARA.findall(s3)]
assert t_1 == pre(["این پیوست جز", "الف-۱. روش ب", "کنترل نشت. د", "بذرها. هر مد", "عملگر فیزیکی", "استنباط با ب",
               "ویژگی‌های هدف", "الف-۲. نتایج", "ویژگی‌های هدف", "مقایسه با شع"]), t_1
assert t_2 == pre(["سال ۱۴۰۴. رو", "نوسان میان ب", "اثر روش آمار", "همجوشی با پن", "فیزیک و نشت."]), t_2
assert t_3 == pre(["پیش از طرح ن", "ب-۱. طرح ماه", "در نسخه نخست", "عامل به حدود", "ب-۲. عامل رو", "نسخه دوم همان",
               "برای فهم این", "ب-۳. درس‌ها ب", "طرح نهایی بر"]), t_3
for c, lab in ((s1, "الف-1"), (s2, "الف-2"), (s3, "ب")):
    check_gone(c, lab)
assert re.fullmatch(r"(?:<w:p\b(?:(?!<w:p\b).)*?</w:p>)+", s1 + s2 + s3, re.S), "something else than paragraphs"

# the footnote marks of «استنباط با بلوک‌های کم.»
stat = [p for p in PARA.findall(s1) if ptext(p).startswith("استنباط با بلوک‌های کم.")][0]
fns = {m.group(1): m.group(0) for m in FNREF.finditer(stat)}
assert len(fns) == 2, fns
# the marks {FN324}/{FN325} of the text are the ids in the main file; the full file has other ids (same order)
order = [m.group(1) for m in FNREF.finditer(stat)]
fns_by_mark = {"324": fns[order[0]], "325": fns[order[1]]}
assert "{FN324}" in A1[1][1] and A1[1][1].index("{FN324}") < A1[1][1].index("{FN325}")
assert sum(len(ptext(p).split()) for p in PARA.findall(s1 + s2)) > 1000

new1 = build([INTRO_A] + A1, fns_by_mark)
new2 = build(A2, fns_by_mark)
new3 = build(B, fns_by_mark)
w_old = {k: sum(len(ptext(p).split()) for p in PARA.findall(v)) for k, v in (("A", s1 + s2), ("B", s3))}
w_new = {k: sum(len(ptext(p).split()) for p in PARA.findall(v)) for k, v in (("A", new1 + new2), ("B", new3))}
x = x[:hA.end()] + new1 + x[cap.start():empty.end()] + new2 + x[hB.start():hB.end()] + new3 + x[lastB.end():]

# the full file ends with appendix ب: its empty last paragraph (left by d159) went to a page of its own
if which == "full":
    lb = the_para("درس‌ها برای طرح نهایی.")
    tail = PARA.match(x, lb.end())
    assert tail and ptext(tail.group(0)) == "" and x[tail.end():].startswith("<w:sectPr") and "<w:sectPr" not in tail.group(0)
    x = x[:tail.start()] + x[tail.end():]

# ---------------------------------------------------------------- 4-2-8
m = the_para("این بخش نتایج بررسی‌های تکمیلی بخش ۳-۴-۱۱")
p = m.group(0)
old = "جزئیات روش و همه عددها در پیوست الف آمده است"
assert ptext(p).count(old) == 1
tm = [t for t in TEXT.finditer(p) if "و همه عددها" in unescape(t.group(2))]
assert len(tm) == 1
t = tm[0]
p = p[:t.start()] + t.group(1) + escape(unescape(t.group(2)).replace("و همه عددها", "و عددها", 1)) + t.group(3) + p[t.end():]
x = x[:m.start()] + p + x[m.end():]

# ---------------------------------------------------------------- checks
assert re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x) == FN_BEFORE, "footnote marks changed"
txt = [ptext(mm.group(0)) for mm in body_paras()]
for k in ("الف-۱. روش بررسی‌ها", "الف-۲. نتایج"):
    assert sum(t.strip() == k for t in txt) == 1, k
assert not [t for t in txt if re.match(r"ب-[۰-۹]\. ", t)]
assert not re.search(r"مانند|برای نمونه|مثلا|از جمله|[أإ]", ptext(new1 + new2 + new3)), "house style"
s = re.findall(r'<w:bookmarkStart w:id="(\d+)"', x)
e = re.findall(r'<w:bookmarkEnd w:id="(\d+)"', x)
assert sorted(s) == sorted(e), "bookmarks unbalanced"

DOC.write_text(x, encoding="utf-8")
print(f"request د۱۶۰ applied on the {which} file: appendix الف {w_old['A']} -> {w_new['A']} words, "
      f"appendix ب {w_old['B']} -> {w_new['B']} words; 4-2-8 changed")
