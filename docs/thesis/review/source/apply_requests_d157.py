# -*- coding: utf-8 -*-
"""Requests د۱۵۷ and د۱۵۸ of the review (docs/thesis/review/requests.md): chapter 4 cut, and one citation removed.

    python apply_requests_d157.py <unpacked main thesis> main
    python apply_requests_d157.py <unpacked full ch3-4 copy (RQ1-RQ4)> full

The RQ1-RQ2 review copy is not changed (the author's wish, چت ۲۲ آذر ۱۴۰۵). Texts are in d157_text.py.

د۱۵۷ (cuts of chapter 4, agreed with the author section by section; every figure stays):
  4-2-1   goes as a section (its two bullets and the footnote Early Stopping); 4-2-2 .. 4-2-12 become 4-2-1 .. 4-2-11.
  4-2-13  joins 4-2-12 (new 4-2-11 «خلاصه یافته‌ها و بررسی فرضیه‌ها»); the short answers to the questions after the
          summary table go (the table has them).
  tables  the five rows «از آن: ...» of table 4-2 and the five rows of the supplementary checks of the summary table
          (4-15) go; table 4-10 moves to appendix ج as table ج-6, the data of figure 4-7 (ج-6, ج-7 -> ج-7, ج-8);
          tables 4-11 .. 4-17 become 4-10 .. 4-16 with their references.
  text    shorter paragraphs in 4-2-2 .. 4-2-11 and 4-3 (texts in d157_text.py); the paragraphs «مقایسه در سطح منطقه»
          (4-2-6), «یافته‌های دیگر» (4-2-9) and the one on the OCO-2/OCO-3 ratio (4-3-3) go; in 3-4-11 the comparison of
          the 22 districts (Dempster–Shafer, weighted kappa and its footnote) goes; 4-2-9 now says where the
          correlation of the target falls below 0.2 (about 20 km), which 3-4-9 refers to.
  sections are renumbered in every chapter: 4-2-k -> 4-2-(k-1), 4-2-13 -> 4-2-11.
د۱۵۸ (citations): no citation of Griffith for the effective sample size in 4-3-1; MacDonald goes with its paragraph
  (still cited in chapters 2 and 3); Shafer and Cohen go with 3-4-11. Entries no longer cited are removed and the
  list is renumbered by first citation.
Then tocfix_v2.py structure (and pages).
"""
import re
import sys
import difflib
from pathlib import Path
from xml.sax.saxutils import escape, unescape

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "v2_source"))
sys.path.insert(0, str(HERE))
from d157_text import NEW, PAIRS, GONE, ROWS_4_2, ROWS_4_15, MOVED_CAPTION  # noqa: E402

D, which = Path(sys.argv[1]), sys.argv[2]
assert which in ("main", "full"), which
MAIN = which == "main"
DOC, FNX = D / "word/document.xml", D / "word/footnotes.xml"
x = DOC.read_text(encoding="utf-8")
fx = FNX.read_text(encoding="utf-8")
assert "۴-۲-۱۳- بررسی فرضیه‌ها" in x, "d157 is already applied"

PARA = re.compile(r"<w:p\b(?:(?!<w:p\b).)*?</w:p>", re.S)
TEXT = re.compile(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)")
RUN = re.compile(r"<w:r\b[^>]*>(?:(?!</w:r>).)*?</w:r>", re.S)
ROW = re.compile(r"<w:tr\b(?:(?!<w:tr\b).)*?</w:tr>", re.S)
LIST = re.compile(r'w:pStyle w:val="(?:TOC\d|TableofFigures)"')
RPR = '<w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
FNREF = re.compile(r'<w:r\b[^>]*>(?:(?!</w:r>).)*?<w:footnoteReference w:id="(\d+)"/></w:r>', re.S)
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
EN = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
NBSP = re.compile(r"(?<!،) \[(?=[۰-۹]+\])")
CITE = re.compile(r"\[([۰-۹]+)\]")


def ptext(p):
    return unescape("".join(m.group(2) for m in TEXT.finditer(p)))


def fa(n):
    return str(n).translate(FA)


def body_paras():
    return [m for m in PARA.finditer(x) if not LIST.search(m.group(0)[:400])]


def the_para(key, start=True):
    ms = [m for m in body_paras() if (ptext(m.group(0)).startswith(key) if start else key in ptext(m.group(0)))]
    assert len(ms) == 1, (key[:50], len(ms))
    return ms[0]


def replace_span(a, b, new):
    global x
    x = x[:a] + new + x[b:]


def para_sub(p, pat, repl):
    """every match of pat in the text of paragraph p replaced (also across runs and field results)"""
    ts = list(TEXT.finditer(p))
    texts = [unescape(m.group(2)) for m in ts]
    chars = [(ch, k) for k, t in enumerate(texts) for ch in t]
    ms = list(re.finditer(pat, "".join(texts)))
    for m in reversed(ms):
        new = repl(m) if callable(repl) else repl
        k = chars[m.start()][1] if m.start() < len(chars) else chars[-1][1]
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


# ---------------------------------------------------------------- morph (as in apply_requests_d154.py)
RUNSTART = re.compile(r"<w:r(?:\s[^>]*)?>")
EVENT = re.compile(r'<w:footnoteReference|w:fldCharType="(begin|end)"')
TOK = re.compile("\x00|[\\w‌]+|\\s+|[^\\w\\s\x00]")
FNTEXT = re.compile(r"<w:footnoteReference[^>]*/>|" + TEXT.pattern)


def plain(p, tm):
    i = max(k.start() for k in RUNSTART.finditer(p, 0, tm.start()))
    return not re.search(r"<w:b/>|<w:vertAlign|<w:i/>", p[i:tm.start()])


def morph_para(p, target, label):
    ts = list(TEXT.finditer(p))
    texts = [unescape(m.group(2)) for m in ts]
    chars, depth, last = [], 0, 0
    for k, tm in enumerate(ts + [None]):
        seg = p[last:tm.start() if tm else len(p)]
        for e in EVENT.finditer(seg):
            if e.group(1) == "begin":
                depth += 1
            elif e.group(1) == "end":
                depth -= 1
            else:
                chars.append(("\x00", -1, False))
        if tm is None:
            break
        chars.extend((ch, k, depth > 0) for ch in texts[k])
        last = tm.end()
    A = "".join(c for c, _, _ in chars)
    T = target.replace("{FN}", "\x00")
    assert A.count("\x00") == T.count("\x00"), (label, "footnote marks", A.count("\x00"), T.count("\x00"))
    ta, tb = TOK.findall(A), TOK.findall(T)
    oa = [0]
    for t in ta:
        oa.append(oa[-1] + len(t))
    out = []
    for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, ta, tb, autojunk=False).get_opcodes():
        c1, c2 = oa[a1], oa[a2]
        if op == "equal":
            out.extend(chars[c1:c2])
            continue
        new = "".join(tb[b1:b2])
        old = chars[c1:c2]
        assert "\x00" not in new and all(k >= 0 for _, k, _ in old), (label, "a footnote mark moves", new[:40])
        assert not any(pr for _, _, pr in old), (label, "a field changes", "".join(c for c, _, _ in old)[:40])
        if old:
            cand = [k for _, k, _ in old]
        else:
            nxt = [k for _, k, pr in chars[c1:c1 + 1] if k >= 0 and not pr]
            prv = [k for _, k, pr in chars[c1 - 1:c1] if k >= 0 and not pr] if c1 else []
            cand = prv + nxt
            assert cand, (label, "no run to insert into", new[:40])
        good = [k for k in cand if plain(p, ts[k])]
        k = good[0] if good else cand[0]
        out.extend((ch, k, False) for ch in new)
    res, last = [], 0
    for k, tm in enumerate(ts):
        t = "".join(c for c, j, _ in out if j == k)
        res.append(p[last:tm.start()])
        tag = tm.group(1)
        if t != texts[k] and "xml:space" not in tag:
            tag = '<w:t xml:space="preserve">'
        res.append(tag + escape(t) + tm.group(3))
        last = tm.end()
    res.append(p[last:])
    newp = "".join(res)
    assert ptext(newp) == T.replace("\x00", ""), (label, ptext(newp)[:80])
    return newp


def cur_of(p):
    return "".join("{FN}" if m.group(0).startswith("<w:footnoteReference") else unescape(m.group(2))
                   for m in FNTEXT.finditer(p))


def morph(key, target, start=True):
    m = the_para(key, start)
    ids = re.findall(r'<w:footnoteReference w:id="(\d+)"/>', m.group(0))
    target = re.sub(r"\{FN\?([^}]+)\}", lambda o: "{FN}" if any(FNTXT[i].strip().startswith(o.group(1)) for i in ids)
                    else "", target)
    replace_span(m.start(), m.end(), morph_para(m.group(0), target, key[:30]))


# ---------------------------------------------------------------- sources, footnotes, fields
def chapters():
    tag, out = "", []
    names = {"مقدمه": "1", "مروری بر منابع": "2", "روش پژوهش": "3", "یافته‌ها و تفسیر آن‌ها": "4",
             "جمع‌بندی و پیشنهادها": "5", "مراجع": "R", "پیوست‌ها": "A"}
    for m in body_paras():
        p = m.group(0)
        if 'w:val="Heading1"' in p[:600]:
            tag = names.get(ptext(p).strip(), tag)
        out.append((tag, m))
    return out


def entries():
    return {int(re.match(r"\[(\d+)\]", ptext(m.group(0))).group(1)): m
            for t, m in chapters() if t == "R" and re.match(r"\[\d+\]", ptext(m.group(0)))}


def cited():
    out = {}
    for t, m in chapters():
        if t != "R":
            out.setdefault(t, set()).update(int(c.translate(EN)) for c in CITE.findall(ptext(m.group(0))))
    return out


KEY = {
    "Griffith": "Effective geographic sample size", "Shafer": "A Mathematical Theory of Evidence",
    "Cohen": "Weighted kappa", "Mania": "Simple random search of static linear policies",
    "Zeng": "Estimating on-road transportation carbon",
}


def cnum(name):
    hits = [k for k, m in entries().items() if KEY[name] in ptext(m.group(0))]
    assert len(hits) == 1, (name, hits)
    return hits[0]


def conv(s):
    s = re.sub(r"\[#(\w+)\]", lambda m: "[" + fa(cnum(m.group(1))) + "]", s)
    return NBSP.sub("\xa0[", s)


FNTXT = {m.group(1): ptext(m.group(2)) for m in re.finditer(r'<w:footnote w:id="(-?\d+)">(.*?)</w:footnote>', fx, re.S)}
FN_BEFORE = set(re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x))
_T0 = [m for m in re.finditer(r"<w:tbl>.*?</w:tbl>", x, re.S) if "اختصار" in ptext(m.group(0))[:300]]
REST0 = (ptext(x[:_T0[0].start()] + x[_T0[0].end():]) if _T0 else "") + " " + ptext(fx)


def fn_run(p, start):
    """(run, id) of the footnote mark in paragraph p whose footnote text starts with start"""
    hits = [(m.group(0), m.group(1)) for m in FNREF.finditer(p) if FNTXT[m.group(1)].strip().startswith(start)]
    assert len(hits) == 1, (start, len(hits))
    return hits[0]


def unfield(p, k):
    """paragraph p with its k-th field made plain text (the result runs stay, the field characters and code go)"""
    begins = [m.start() for m in re.finditer(r'<w:r\b[^>]*>(?:(?!</w:r>).)*?w:fldCharType="begin"', p, re.S)]
    a = begins[k]
    e = re.compile(r'<w:r\b[^>]*>(?:(?!</w:r>).)*?w:fldCharType="end"(?:(?!</w:r>).)*?</w:r>', re.S).search(p, a)
    seg = RUN.sub(lambda r: "" if ("fldChar" in r.group(0) or "instrText" in r.group(0)) else r.group(0), p[a:e.end()])
    return p[:a] + seg + p[e.end():]


def insert_after_text(p, anchor, runxml):
    """runxml put in paragraph p right after the text anchor (which must end inside one run)"""
    ts = list(TEXT.finditer(p))
    full = "".join(unescape(t.group(2)) for t in ts)
    assert full.count(anchor) == 1, anchor
    end = full.index(anchor) + len(anchor)
    pos = 0
    for t in ts:
        s = unescape(t.group(2))
        if pos < end <= pos + len(s):
            off = end - pos
            r = [m for m in RUN.finditer(p) if m.start() < t.start() < m.end()][0]
            rx = r.group(0)
            if off == len(s):
                return p[:r.end()] + runxml + p[r.end():]
            tag = '<w:t xml:space="preserve">'
            i, j = t.start() - r.start(), t.end() - r.start()
            r1 = rx[:i] + tag + escape(s[:off]) + "</w:t>" + rx[j:]
            r2 = rx[:i] + tag + escape(s[off:]) + "</w:t>" + rx[j:]
            return p[:r.start()] + r1 + runxml + r2 + p[r.end():]
        pos += len(s)
    raise AssertionError(anchor)


def run(t):
    return f'<w:r>{RPR}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'


def bookmarks_ok(chunk, label):
    """a removed chunk must not hold half a bookmark, or a bookmark a field points to"""
    s = re.findall(r'<w:bookmarkStart w:id="(\d+)" w:name="([^"]+)"', chunk)
    e = re.findall(r'<w:bookmarkEnd w:id="(\d+)"', chunk)
    assert sorted(i for i, _ in s) == sorted(e), (label, "half a bookmark")
    rest = x.replace(chunk, "", 1)
    for _, name in s:
        assert f"REF {name} " not in rest and f"REF {name}<" not in rest, (label, name)


def take(key, label, start=True):
    """remove the paragraph and return its xml"""
    m = the_para(key, start)
    chunk = m.group(0)
    bookmarks_ok(chunk, label)
    replace_span(m.start(), m.end(), "")
    return chunk


def insert_after(key, xml, start=True):
    m = the_para(key, start)
    replace_span(m.end(), m.end(), xml)


# ================================================================ 1. paragraphs that go, and two that join
for k in GONE:
    take(k, k[:30])
# 4-2-4: the two paragraphs after table (4-3) become one
m2 = the_para("با پهنای هموارسازی ۱۲ کیلومتر، که بهترین برازش")
p2 = m2.group(0)
replace_span(m2.start(), m2.end(), "")
m1 = the_para("بیشتر کانون‌ها در دو بلوک")
p1 = m1.group(0)
body2 = p2[len(re.match(r"<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?", p2, re.S).group(0)):-len("</w:p>")]
replace_span(m1.start(), m1.end(), p1[:-len("</w:p>")] + run(" ") + body2 + "</w:p>")

# ================================================================ 2. rows of tables (4-2) and (4-15)
def drop_rows(caption, keys, label):
    cap = the_para(caption)
    t0 = x.index("<w:tbl>", cap.end())
    t1 = x.index("</w:tbl>", t0) + len("</w:tbl>")
    tbl = x[t0:t1]
    rows = ROW.findall(tbl)
    gone = [r for r in rows if any(ptext(r).startswith(k) or k in ptext(r) for k in keys)]
    assert len(gone) == len(keys), (label, len(gone))
    new = tbl
    for r in gone:
        bookmarks_ok(r, label)
        new = new.replace(r, "", 1)
    replace_span(t0, t1, new)




drop_rows("جدول (۴-۲) نتایج مدل ترافیک", ROWS_4_2, "جدول (۴-۲)")
drop_rows("جدول (۴-۱۵) خلاصه مقایسه‌های اصلی", ROWS_4_15, "جدول (۴-۱۵)")


# ================================================================ 3. table (4-10) moves to appendix ج as table (ج-6)
def caption_para(prefix):
    ms = [m for m in body_paras() if 'w:val="CaptionforTables"' in m.group(0)[:600] and ptext(m.group(0)).startswith(prefix)]
    assert len(ms) == 1, (prefix, len(ms))
    return ms[0]


cap = caption_para("جدول (۴-۱۰) مهارت مدل‌ها")
t0 = x.index("<w:tbl>", cap.end())
assert x[cap.end():t0] == ""
t1 = x.index("</w:tbl>", t0) + len("</w:tbl>")
empty = PARA.match(x, t1)
assert empty and ptext(empty.group(0)) == ""
chunk = x[cap.start():empty.end()]
assert "instrText" not in chunk
replace_span(cap.start(), empty.end(), "")
for k in (7, 6):
    c = caption_para(f"جدول (ج-{fa(k)})")
    p, n = para_sub(c.group(0), rf"^جدول \(ج-{fa(k)}\)", f"جدول (ج-{fa(k + 1)})")
    assert n == 1
    replace_span(c.start(), c.end(), p)
assert not [ptext(m.group(0)) for m in body_paras() if 'w:val="CaptionforTables"' not in m.group(0)[:600]
            and re.search(r"ج-[۶۷](?![۰-۹])", ptext(m.group(0)))], "a reference to ج-6 or ج-7"
OLDCAP = " مهارت مدل‌ها بر حسب شعاع دید (اعتبارسنجی بلوکی ۲۲ کیلومتری)"
head = chunk[:chunk.index("<w:tbl>")]
assert head.count(">جدول (۴-۱۰)<") == 1 and head.count(">" + OLDCAP + "<") == 1
chunk = chunk.replace(">جدول (۴-۱۰)<", ">" + MOVED_CAPTION[0] + "<", 1).replace(
    ">" + OLDCAP + "<", ">" + escape(MOVED_CAPTION[1]) + "<", 1)
nxt = caption_para("جدول (ج-۷) داده‌های شکل (۴-۸)")
replace_span(nxt.start(), nxt.start(), chunk)

# ================================================================ 4. text
# a field whose text goes is made plain first: «(جدول ۳-۳)» of the comparison with Shahbazi et al. (4-2-2)
m = the_para("سیاهه با سیاهه پایین‌به‌بالای شهبازی")
assert re.findall(r"REF (\S+)", m.group(0)) == ["_Reft_shahbazi_n", "_Reft_factors_n"]
replace_span(m.start(), m.end(), unfield(m.group(0), 1))
# the footnote mark of Weighted Kappa goes with its sentence (3-4-11)
m = the_para("تحلیل‌های ثانویه. این تحلیل‌ها")
r, _ = fn_run(m.group(0), "Weighted Kappa")
replace_span(m.start(), m.end(), m.group(0).replace(r, "", 1))


def find(t, s, frm=None):
    """s as it is in t, with a plain space before a citation if the text has one: once in t, or (frm given) at least
    once from frm on"""
    for v in (s, s.replace("\xa0[", " [")):
        if (t.count(v) == 1) if frm is None else (t.find(v, frm) >= 0):
            return v
    raise AssertionError((s[:50], t.count(s)))


for key, pairs in PAIRS:
    t = cur_of(the_para(key).group(0))
    for old, new in pairs:
        if isinstance(old, tuple):
            a = find(t, conv(old[0]))
            i = t.index(a)
            b = find(t, conv(old[1]), i)
            o = t[i:t.index(b, i) + len(b)]
        else:
            o = find(t, conv(old))
        t = t.replace(o, conv(new), 1)
    morph(key, t)
for key, target in NEW.items():
    morph(key, conv(target))

# ================================================================ 5. tables (4-11) .. (4-17) -> (4-10) .. (4-16)
TREF = r"(?:(?<=جدول \()|(?<=جدول ))۴-(۱[۰-۷])(?![۰-۹])"
left = [ptext(m.group(0))[:60] for m in body_paras() if re.search(TREF.replace("[۰-۷]", "۰"), ptext(m.group(0)))]
assert not left, left
out, last, n_tab = [], 0, 0
for m in body_paras():
    q, k = para_sub(m.group(0), TREF, lambda mm: "۴-" + fa(int(mm.group(1).translate(EN)) - 1))
    if k:
        n_tab += k
        out.append(x[last:m.start()] + q)
        last = m.end()
out.append(x[last:])
x = "".join(out)
caps4 = [re.match(r"جدول \(۴-[۰-۹]+\)", ptext(m.group(0))).group(0) for m in body_paras() if 'w:val="CaptionforTables"' in m.group(0)[:600]
         and ptext(m.group(0)).startswith("جدول (۴-")]
assert caps4 == [f"جدول (۴-{fa(k)})" for k in range(1, 17)], caps4

# ================================================================ 6. sections 4-2-2 .. 4-2-13 -> 4-2-1 .. 4-2-11
SEC = r"(?<![۰-۹-])۴-۲-([۰-۹]+)(?![۰-۹])"
left = [ptext(m.group(0))[:60] for m in body_paras() if re.search(r"(?<![۰-۹-])۴-۲-۱(?![۰-۹])", ptext(m.group(0)))]
assert not left, left


def sec(mm):
    k = int(mm.group(1).translate(EN))
    assert 2 <= k <= 13, k
    return "۴-۲-" + fa(min(k - 1, 11))


out, last, n_sec = [], 0, 0
for m in body_paras():
    q, k = para_sub(m.group(0), SEC, sec)
    if k:
        n_sec += k
        out.append(x[last:m.start()] + q)
        last = m.end()
out.append(x[last:])
x = "".join(out)
assert "۴-۲-" not in ptext(fx)

# ================================================================ 7. the reference list
C = cited()
gone = []
for n, m in sorted(entries().items(), reverse=True):
    if n not in set().union(*C.values()):
        gone.append(ptext(m.group(0))[:70])
        replace_span(m.start(), m.end(), "")


def renumber_by_first_cite():
    global x
    order = []
    for t, m in chapters():
        if t != "R":
            for cc in CITE.findall(ptext(m.group(0))):
                n = int(cc.translate(EN))
                if n not in order:
                    order.append(n)
    es = entries()
    assert sorted(order) == sorted(es), ("cited set differs from the list", set(order) ^ set(es))
    new = {old: k for k, old in enumerate(order, 1)}
    ms = sorted(es.values(), key=lambda m: m.start())
    A, B = ms[0].start(), ms[-1].end()
    assert all(x[a.end():b.start()].strip() == "" for a, b in zip(ms, ms[1:])), "something between reference entries"
    parts = []
    for k, old in enumerate(order, 1):
        p2, cnt = re.subn(r"<w:t>\[\d+\]</w:t>", f"<w:t>[{k}]</w:t>", es[old].group(0), count=1)
        assert cnt == 1, old
        parts.append(p2)
    x = x[:A] + "".join(parts) + x[B:]
    A, B = A, A + len("".join(parts))
    out, last, n_cit = [], 0, 0
    for m in PARA.finditer(x):
        if A <= m.start() < B:
            continue
        q, k = para_sub(m.group(0), r"\[([۰-۹]+)\]", lambda mm: "[" + fa(new[int(mm.group(1).translate(EN))]) + "]")
        if k:
            n_cit += k
            out.append(x[last:m.start()] + q)
            last = m.end()
    out.append(x[last:])
    x = "".join(out)
    return n_cit


n_cit = renumber_by_first_cite()

# ================================================================ 8. footnotes no longer in the text
FN_AFTER = set(re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x))
assert len(FN_AFTER) == len(re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x)), "a footnote mark twice"
DROP_FN = sorted(FN_BEFORE - FN_AFTER, key=int)
assert not FN_AFTER - FN_BEFORE
for i in DROP_FN:
    fx, k = re.subn(rf'<w:footnote w:id="{i}">.*?</w:footnote>', "", fx, flags=re.S)
    assert k == 1, i

# ================================================================ 9. list of abbreviations (main thesis): rows no longer used
abbr_gone = []
tbs = [m for m in re.finditer(r"<w:tbl>.*?</w:tbl>", x, re.S) if "اختصار" in ptext(m.group(0))[:300]]
if tbs:
    T = tbs[0]
    rest = ptext(x[:T.start()] + x[T.end():]) + " " + ptext(fx)
    tbl = T.group(0)
    for r in ROW.findall(tbl)[1:]:
        cells = [ptext(cc) for cc in re.findall(r"<w:tc>.*?</w:tc>", r, re.S)]
        ab = cells[-1]
        pat = rf"(?<![A-Za-z]){re.escape(ab)}(?![A-Za-z0-9₂])"
        if re.search(pat, REST0) and not re.search(pat, rest):        # used before this request, no longer
            tbl = tbl.replace(r, "", 1)
            abbr_gone.append(ab)
    x = x[:T.start()] + tbl + x[T.end():]
gone_names = sorted(n for n in KEY if any(KEY[n] in g for g in gone))
assert len(gone_names) == len(gone) and gone_names == sorted(["Shafer", "Cohen"] + ([] if MAIN else ["Griffith"])), gone
assert sorted(FNTXT[i].strip() for i in DROP_FN) == ["Early Stopping", "Weighted Kappa"], DROP_FN

DOC.write_text(x, encoding="utf-8")
FNX.write_text(fx, encoding="utf-8")
print(f"requests د۱۵۷-د۱۵۸ applied on the {which} file: table references {n_tab}, section references {n_sec}, "
      f"{len(gone)} entries removed {gone_names}, {len(entries())} left, {n_cit} citations renumbered; "
      f"footnotes removed {[(i, FNTXT[i].strip()[:30]) for i in DROP_FN]}; abbreviations removed {abbr_gone}")
