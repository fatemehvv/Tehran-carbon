# -*- coding: utf-8 -*-
"""Request د۱۵۹ of the review (docs/thesis/review/requests.md): appendix ج goes.

    python apply_requests_d159.py <unpacked main thesis> main
    python apply_requests_d159.py <unpacked full ch3-4 copy (RQ1-RQ4)> full

The RQ1-RQ2 review copy is not changed (it has no appendix ج). The author's decision (چت ۲۲ آذر ۱۴۰۵): appendix ج,
the data of the chapter 4 charts as tables (ج-1 .. ج-8), goes whole; no table of it moves to chapter 4. The figures
of chapter 4 stay; 4-1, 4-2 and 4-8 print their values, and every number the text of chapter 4 argues with is in its
own tables or text. Two sentences of 4-2-8 pointed to table ج-6 (the data of figure 4-7):
  «… نشان می‌دهد و داده‌های آن در جدول (ج-۶) آمده است.» -> «… نشان می‌دهد.»
  «… در حد نوسان بذرها (جدول ج-۶).»                      -> «… در حد نوسان بذرها (پیوست الف-۲).» (the numbers at the
                                                             same radius are in the text of الف-2)
The table of contents after «مراجع» is not rebuilt by tocfix_v2.py: the entry of appendix ج goes here (main file).
The full file had entries for «پیوست‌ها» and appendix الف only; the entry of appendix ب is added (a copy of the entry
of الف pointing to the bookmark of the heading of ب; its page comes with tocfix_v2.py pages).
Then tocfix_v2.py structure (and pages).
"""
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape, unescape

D, which = Path(sys.argv[1]), sys.argv[2]
assert which in ("main", "full"), which
DOC = D / "word/document.xml"
x = DOC.read_text(encoding="utf-8")

PARA = re.compile(r"<w:p\b(?:(?!<w:p\b).)*?</w:p>", re.S)
TEXT = re.compile(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)")
LIST = re.compile(r'w:pStyle w:val="(?:TOC\d|TableofFigures)"')
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
HEAD = "پیوست ج: داده‌های نمودارهای فصل چهارم"


def ptext(p):
    return unescape("".join(m.group(2) for m in TEXT.finditer(p)))


def fa(n):
    return str(n).translate(FA)


def body_paras():
    return [m for m in PARA.finditer(x) if not LIST.search(m.group(0)[:400])]


def the_para(key):
    ms = [m for m in body_paras() if ptext(m.group(0)).startswith(key)]
    assert len(ms) == 1, (key[:50], len(ms))
    return ms[0]


def captions():
    return [ptext(m.group(0)) for m in body_paras() if 'w:val="CaptionforTables"' in m.group(0)[:600]]


def para_sub(p, pat, repl):
    """every match of pat in the text of paragraph p replaced (also across runs)"""
    ts = list(TEXT.finditer(p))
    texts = [unescape(m.group(2)) for m in ts]
    chars = [(ch, k) for k, t in enumerate(texts) for ch in t]
    ms = list(re.finditer(pat, "".join(texts)))
    for m in reversed(ms):
        k = chars[m.start()][1]
        chars[m.start():m.end()] = [(ch, k) for ch in repl]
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


heads = [m for m in body_paras() if 'w:val="Heading2"' in m.group(0)[:600] and ptext(m.group(0)).strip() == HEAD]
assert len(heads) == 1, "d159 is already applied" if not heads else len(heads)
n_tab0 = len(captions())

# ================================================================ 1. appendix ج: from its heading to the empty paragraph
# after its last table (the paragraph after that holds the section break in the main file, or is the last one)
a = heads[0].start()
cap8 = the_para("جدول (ج-۸) داده‌های شکل (۴-۹)")
t1 = x.index("</w:tbl>", cap8.end()) + len("</w:tbl>")
empty = PARA.match(x, t1)
assert empty and ptext(empty.group(0)) == "" and "<w:sectPr" not in empty.group(0)
b = empty.end()
tail = x[b:b + 4000]
assert ("<w:sectPr" in PARA.match(x, b).group(0)) if which == "main" else re.match(r"<w:p\b[^>]*>.*?</w:p><w:sectPr", tail, re.S)
chunk = x[a:b]
tables = re.findall(r"<w:tbl>.*?</w:tbl>", chunk, re.S)
assert len(tables) == 8 and "<w:tbl>" not in "".join(re.sub(r"<w:tbl>.*?</w:tbl>", "", chunk, flags=re.S))
rest = re.sub(r"<w:tbl>.*?</w:tbl>", "", chunk, flags=re.S)
texts = [ptext(p).strip() for p in PARA.findall(rest)]
texts = [t for t in texts if t]
assert texts[0] == HEAD and texts[1].startswith("این پیوست داده‌های نمودارهای فصل چهارم"), texts[:2]
assert [t[:10] for t in texts[2:]] == [f"جدول (ج-{fa(k)})" for k in range(1, 9)], texts[2:]
assert "fldChar" not in chunk and "footnoteReference" not in chunk and "<w:drawing" not in chunk
s = re.findall(r'<w:bookmarkStart w:id="(\d+)" w:name="([^"]+)"', chunk)
e = re.findall(r'<w:bookmarkEnd w:id="(\d+)"', chunk)
assert sorted(i for i, _ in s) == sorted(e), "half a bookmark"
others = x[:a] + x[b:]
for _, name in s:
    assert not re.search(rf"REF {re.escape(name)}\b", others), name
x = x[:a] + x[b:]

# ================================================================ 1b. table of contents: the entries of the appendices
TOC2 = [m for m in PARA.finditer(x) if 'w:val="TOC2"' in m.group(0)[:400] and ptext(m.group(0)).startswith("پیوست ")]
c_anchor = [n for _, n in s if re.match(r"_Toc\d+$", n)][0]          # the bookmark of the heading of ج
hits = [m for m in TOC2 if f'w:anchor="{c_anchor}"' in m.group(0)]
if which == "main":
    assert len(hits) == 1 and ptext(hits[0].group(0)).startswith(HEAD), hits
    p = hits[0].group(0)
    assert p.count('fldCharType="begin"') == 1 and p.count('fldCharType="end"') == 1
    x = x[:hits[0].start()] + x[hits[0].end():]
else:
    assert not hits and [ptext(m.group(0))[:7] for m in TOC2] == ["پیوست ا"], [ptext(m.group(0)) for m in TOC2]
    hb = [m.group(0) for m in body_paras() if 'w:val="Heading2"' in m.group(0)[:600] and ptext(m.group(0)).startswith("پیوست ب:")]
    assert len(hb) == 1
    b_anchor = re.search(r'<w:bookmarkStart w:id="\d+" w:name="(_Toc\d+)"/>', hb[0]).group(1)
    a_entry = TOC2[0].group(0)
    a_anchor = re.search(r'w:anchor="(_Toc\d+)"', a_entry).group(1)
    e = a_entry.replace(f'w:anchor="{a_anchor}"', f'w:anchor="{b_anchor}"', 1)
    e, k = re.subn(rf">{a_anchor[4:]} </w:instrText>", f">{b_anchor[4:]} </w:instrText>", e)
    assert k == 1
    old_t = re.search(r'<w:t xml:space="preserve">(پیوست الف:[^<]*)</w:t>', e)
    e = e[:old_t.start(1)] + escape(ptext(hb[0]).strip()) + e[old_t.end(1):]
    e = re.sub(r"(<w:fldChar w:fldCharType=\"separate\"/></w:r><w:r>(?:<w:rPr>.*?</w:rPr>)?<w:t>)\d+(</w:t>)", r"\g<1>0\2", e)
    assert ptext(e) == ptext(hb[0]).strip() + "0" and e.count(b_anchor[4:]) == 2
    x = x[:TOC2[0].end()] + e + x[TOC2[0].end():]

# ================================================================ 2. the two references to table ج-6 in 4-2-8
m = the_para("مهارت بر حسب شعاع دید. شکل (۴-۷)")
p, k = para_sub(m.group(0), r" و داده‌های آن در جدول \(ج-۶\) آمده است\.", ".")
assert k == 1
x = x[:m.start()] + p + x[m.end():]
m = the_para("مقایسه با شعاع برابر. در برابر مدل‌های وقفه مکانی طرح اصلی")
p, k = para_sub(m.group(0), r"\(جدول ج-۶\)", "(پیوست الف-۲)")
assert k == 1
x = x[:m.start()] + p + x[m.end():]

# ================================================================ checks
left = [ptext(m.group(0))[:60] for m in body_paras() if re.search(r"ج-[۰-۹]|پیوست ج(?![\u0600-\u06FF])", ptext(m.group(0)))]
assert not left, left
assert len(captions()) == n_tab0 - 8, (n_tab0, len(captions()))
assert [ptext(m.group(0)).strip() for m in body_paras() if 'w:val="Heading2"' in m.group(0)[:600]
        and ptext(m.group(0)).startswith("پیوست ")] == ["پیوست الف: جزئیات بررسی‌های تکمیلی پرسش‌های اول و دوم",
                                                       "پیوست ب: نسخه‌های پیشین عامل یادگیری تقویتی"]

DOC.write_text(x, encoding="utf-8")
print(f"request د۱۵۹ applied on the {which} file: appendix ج removed ({len(chunk)} chars, 8 tables), "
      f"tables {n_tab0} -> {len(captions())}, 2 references in 4-2-8 changed")
