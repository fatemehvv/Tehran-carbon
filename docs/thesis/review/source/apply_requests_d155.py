# -*- coding: utf-8 -*-
"""Requests د۱۵۵ and د۱۵۶ of the review (docs/thesis/review/requests.md): chapter 3 cut, and citations removed.

    python apply_requests_d155.py <unpacked main thesis> main
    python apply_requests_d155.py <unpacked full ch3-4 copy (RQ1-RQ4)> full

The RQ1-RQ2 review copy is not changed (the author's wish, چت ۲۲ آذر ۱۴۰۵). The full copy is changed here directly and
must no longer be rebuilt with build_full_ch34.py: that would rebuild it from the RQ1-RQ2 copy and lose these edits.

د۱۵۵ (cuts of chapter 3, agreed with the author section by section):
  3-1   the paragraph «پاسخ هر پرسش ...» keeps only its last two sentences.
  3-2   the paragraph on the development and holdout data in two sentences.
  3-3   «انتخاب متغیر هدف» with a shorter ppm sentence; the paragraph «با وجود این محدودیت‌ها» goes (its footnote
        XCO₂ too, and the row XCO₂ of the list of abbreviations); «پس از بررسی ...» and «NO₂ چنین آلاینده‌ای است» become
        one paragraph without the pointer to 3-4-8; the inventory paragraph and the evaluation paragraph shorter.
  3-4-1 section 3-6 (study area) moves to the start of 3-4-1, which is renamed «محدوده مطالعه و شبکه تحلیل»; the
        footnote Scope 1 moves with the first «(دامنه یک)»; two sentences of the frame paragraph go; the paragraph on
        cells and districts becomes one sentence.
  3-4-2 the processing details of NO₂, night lights, weather and stations shorter; the row of electricity of table 3-2
        goes.
  3-4-3 scope 2 (electricity: the paragraph, equation (3-2) and its explanation, footnote Scope 2) and «سوخت‌های مایع
        دیگر» go, with the rows of table 3-3 only they used (fuel oil, kerosene and LPG, grid losses, the adjustment
        factor); the units and the Monte Carlo paragraphs shorter; «پنج بخش» -> «چهار بخش». Everything removed is kept
        in docs/thesis/review/removed/ (written when the main thesis is processed).
  3-4-4 .. 3-4-13 shorter (texts in d155_text.py); the relative gap and its footnote go; the daily inputs paragraph moves
        from 3-4-6 to 3-4-12; 3-4-8 keeps its three measures in one paragraph and its rule; the hyperparameters move to a
        new table (3-6) after «آموزش» of 3-4-10, so tables 3-6 .. 3-9 become 3-7 .. 3-10.
  3-4-14 goes as a section: «شعاع دید» (shorter) and «بررسی‌های دیگر» (one line) move to 3-4-11; 3-4-15 .. 3-4-19
        become 3-4-14 .. 3-4-18 and every reference follows (chapters 1, 3, 4, appendices).
  3-4-15 .. 3-4-19 shorter; the paragraph on the first trial runs of the speed model goes; «انتخاب تنظیمات» in one
        sentence.
  3-5   the bullet «تکرارپذیری» goes («پنج سطح» -> «چهار سطح»); 3-6 goes (moved to 3-4-1).
  equations (3-3) .. (3-16) become (3-2) .. (3-15) with their references.
  chapter 4: the sentence of scope 2 in 4-2-2 goes; chapter 1 (main thesis): scope 2 is out of the scope of the thesis.
د۱۵۶ (citations): no citation for the NOx lifetime and TROPOMI in 3-3, PPO in 3-3 (it stays in 3-4-17), IDW (Shepard),
  the second Roberts (3-4-9), the second Ortúzar (user equilibrium), the second PM2.5-GNN and AirPhyNet (3-4-12), the
  pilot paragraph (BPR, TfL, Eliasson; TfL and Eliasson stay in the table of the simulator) and Shahbazi in 3-5; GPC
  goes with scope 2. Entries no longer cited are removed and the list is renumbered by first citation.
Then tocfix_v2.py structure (and pages).
"""
import re
import shutil
import sys
import tempfile
import difflib
from pathlib import Path
from xml.sax.saxutils import escape, unescape

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "v2_source"))
sys.path.insert(0, str(HERE))
from d155_text import NEW, PAIRS, PAIRS_CH1, TABLE_CAPTION, TABLE_HEAD, TABLE_ROWS  # noqa: E402

D, which = Path(sys.argv[1]), sys.argv[2]
assert which in ("main", "full"), which
MAIN = which == "main"
DOC, FNX = D / "word/document.xml", D / "word/footnotes.xml"
x = DOC.read_text(encoding="utf-8")
fx = FNX.read_text(encoding="utf-8")
assert "معرفی مطالعه موردی" in x, "d155 is already applied"
ORIG = tempfile.mkdtemp()
shutil.copytree(D, ORIG, dirs_exist_ok=True)          # for the file of what is removed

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
    "MacDonald": "C. G. MacDonald", "Roberts": "Cross-validation strategies for data with",
    "PPO": "Proximal policy optimization algorithms", "Ortuzar": "Modelling Transport",
    "BPR": "Traffic Assignment Manual", "IPCC": "2006 IPCC Guidelines", "Shahbazi18": "H. Shahbazi, A. M. Abolmaali",
    "Zeng": "Estimating on-road transportation carbon", "Shafer": "A Mathematical Theory of Evidence",
    "Cohen": "Weighted kappa", "Ng": "Policy invariance under reward", "Efron": "An Introduction to the Bootstrap",
    "MacKinnon": "Cluster-robust inference", "SLX": "The SLX model", "PM25GNN": "PM2.5-GNN", "AirPhyNet": "AirPhyNet",
    "Barth": "Real-world carbon dioxide impacts",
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


REMOVED = []          # (label, xml) of what goes, for docs/thesis/review/removed (main thesis only)


def take(key, label, start=True, keep=True):
    """remove the paragraph and return its xml"""
    m = the_para(key, start)
    chunk = m.group(0)
    bookmarks_ok(chunk, label)
    replace_span(m.start(), m.end(), "")
    if keep:
        REMOVED.append((label, chunk))
    return chunk


def insert_after(key, xml, start=True):
    m = the_para(key, start)
    replace_span(m.end(), m.end(), xml)


# ================================================================ 1. tables 3-6 .. 3-9 -> 3-7 .. 3-10
for k in (9, 8, 7, 6):
    cap = [m for m in body_paras() if 'w:val="CaptionforTables"' in m.group(0)[:600]
           and ptext(m.group(0)).startswith(f"جدول (۳-{fa(k)})")]
    assert len(cap) == 1, k
    p, n = para_sub(cap[0].group(0), rf"^جدول \(۳-{fa(k)}\)", f"جدول (۳-{fa(k + 1)})")
    assert n == 1
    replace_span(cap[0].start(), cap[0].end(), p)
for name, k in (("_Reft_comparisons_n", 9), ("_Reft_params", 7), ("_Reft_models", 6)):
    ms = [m for m in body_paras() if f"REF {name} " in m.group(0)]
    assert len(ms) == 1, name
    p, n = para_sub(ms[0].group(0), rf"(?<=[ (])۳-{fa(k)}(?=\))", f"۳-{fa(k + 1)}")
    assert n == 1, name
    replace_span(ms[0].start(), ms[0].end(), p)
m = the_para("شش خانواده سیاست ایستا تعریف شد (جدول ۳-۸)")
p, n = para_sub(m.group(0), r"\(جدول ۳-۸\)", "(جدول ۳-۹)")
replace_span(m.start(), m.end(), p)

# ================================================================ 2. paragraphs that go, move or join
# 3-3: the paragraph on the OCO-3 maps goes; the two paragraphs on the choice of NO₂ join
take("با وجود این محدودیت‌ها، شش نقشه", "3-3", keep=False)
m2 = the_para("NO₂ چنین آلاینده‌ای است.")
p2 = m2.group(0)
replace_span(m2.start(), m2.end(), "")
m1 = the_para("پس از بررسی داده‌های ماهواره‌ای CO₂")
p1 = m1.group(0)
body2 = p2[len(re.match(r"<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?", p2, re.S).group(0)):-len("</w:p>")]
replace_span(m1.start(), m1.end(), p1[:-len("</w:p>")] + run(" ") + body2 + "</w:p>")

# 3-4-3: scope 2 and «سوخت‌های مایع دیگر»; the footnote Scope 1 moves to 3-4-1
take("سوخت‌های مایع دیگر: برای گازوئیل", "بخش ۳-۴-۳، بولت «سوخت‌های مایع دیگر»")
m = the_para("دامنه دو. انتشار ناشی از برق مصرفی")
scope1, _ = fn_run(m.group(0), "Scope 1")
eq = PARA.match(x, m.end())
assert eq and "<m:oMath" in eq.group(0) and ptext(eq.group(0)).strip() == "(۲-۳)", "equation (3-2)"
expl = the_para("در این رابطه G مقدار گاز طبیعی")
assert expl.start() == eq.end()
chunk = x[m.start():expl.end()]
bookmarks_ok(chunk, "scope 2")
REMOVED.append(("بخش ۳-۴-۳، دامنه دو: پاراگراف، رابطه (۲-۳) و توضیح آن", chunk))
replace_span(m.start(), expl.end(), "")
REMOVED.append(("بخش ۳-۴-۳، جمله آخر پاراگراف پس از رابطه (۳-۳)",
                run("برای انتشار دامنه دو و بخش «سوخت‌های مایع دیگر»، فقط مقدار سالانه گزارش شد.")))

# 3-4-8: the three bullets go (the measures are in the paragraph above them)
for k in ("سهم درون کانون:", "همبستگی الگو:", "رابطه آماری NO₂ با CO₂ هر بخش:"):
    take(k, "3-4-8", keep=False)

# 3-4-14 as a section goes: «شعاع دید» and «بررسی‌های دیگر» move to 3-4-11, after the paragraph on the SLX models
take("۳-۴-۱۴- بررسی‌های تکمیلی پرسش‌های اول و دوم", "3-4-14", keep=False)
take("نتایج پرسش دوم این سؤال را پیش آورد", "3-4-14", keep=False)
rf = take("شعاع دید. شعاع دید هر مدل", "", keep=False)
other = take("بررسی‌های دیگر. پنج بررسی", "", keep=False)
insert_after("مدل‌های وقفه مکانی متغیرهای توضیحی اطلاعات همسایگی", rf + other)

# 3-4-6: the daily inputs paragraph moves to 3-4-12, after the explanation of the wind on the edges
daily = take("طرح روزانه. برای ویژگی‌هایی", "", keep=False)
insert_after("در این رابطه ω مؤلفه باد", daily)

# 3-4-15: the paragraph on the first trial runs goes
take("در اجراهای آزمایشی اولیه، مدل سرعت", "3-4-15", keep=False)
# 3-5: the bullet on reproducibility goes
take("تکرارپذیری: عامل روزانه نسخه پیشین", "3-5", keep=False)
# 3-6 moves to the start of 3-4-1 (its heading goes)
take("۳-۶- معرفی مطالعه موردی", "3-6", keep=False)
s1 = take("مطالعه موردی این پژوهش، محدوده مرکزی", "", keep=False)
s2 = take("بر پایه سطح اول سیاهه این پژوهش", "", keep=False)
s2 = insert_after_text(s2, "(دامنه یک)", scope1)
insert_after("۳-۴-۱- شبکه تحلیل و محدوده مطالعه", s1 + s2)
morph("۳-۴-۱- شبکه تحلیل و محدوده مطالعه", "۳-۴-۱- محدوده مطالعه و شبکه تحلیل")

# rows of tables 3-2 and 3-3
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
    shell = tbl[:tbl.index(rows[0])] + rows[0] + "".join(gone) + "</w:tbl>"
    REMOVED.append((label, shell))


drop_rows("جدول (۳-۲) منابع داده", ["مصرف برق استان به تفکیک نوع مشترک"], "جدول (۳-۲)، ردیف برق")
drop_rows("جدول (۳-۳) پارامترهای سطح اول", ["نفت کوره: همان سه پارامتر", "نفت سفید؛ گاز مایع (ضریب ثابت)",
                                            "سهم تلفات شبکه برق", "ضریب تعدیل برآورد سوخت‌های مایع دیگر"],
          "جدول (۳-۳)، ردیف‌های نفت کوره، نفت سفید و گاز مایع، تلفات شبکه برق و ضریب تعدیل سوخت‌های مایع دیگر")

# ================================================================ 3. the new table of hyperparameters (3-6)
cap = the_para("جدول (۳-۸) پارامترهای رفتاری")
t0 = x.index("<w:tbl>", cap.end())
t1 = x.index("</w:tbl>", t0) + len("</w:tbl>")
empty = PARA.match(x, t1)
assert empty and ptext(empty.group(0)) == ""
tbl = x[t0:t1]
rows = ROW.findall(tbl)
c = cap.group(0)
c = re.sub(r"<w:bookmark(?:Start|End) [^>]*/>", "", c)
ts = TEXT.findall(c)
assert len(ts) == 2 and ts[0][1] == "جدول (۳-۸)", ts
c = c.replace(">" + ts[1][1] + "<", ">" + escape(" " + TABLE_CAPTION.split(" ", 2)[2]) + "<", 1)
c = c.replace(">جدول (۳-۸)<", ">جدول (۳-۶)<", 1)
assert ptext(c) == TABLE_CAPTION, ptext(c)
W = (1350, 2650, 1000)


def row(template, cells):
    tcs = re.findall(r"<w:tc>.*?</w:tc>", template, re.S)
    assert len(tcs) == 3
    out = template
    for tc, txt, w in zip(tcs, cells, W):
        t2, k = re.subn(r"(<w:t(?: [^>]*)?>)[^<]*(</w:t>)", lambda m: '<w:t xml:space="preserve">' + escape(txt) + "</w:t>",
                        tc, count=1)
        assert k == 1 and len(TEXT.findall(tc)) == 1
        t2 = re.sub(r'<w:tcW w:w="\d+" w:type="pct"/>', f'<w:tcW w:w="{w}" w:type="pct"/>', t2)
        out = out.replace(tc, t2, 1)
    return out


head = tbl[:tbl.index(rows[0])]
grid = re.search(r"<w:tblGrid>.*?</w:tblGrid>", head).group(0)
tot = sum(int(g) for g in re.findall(r'w:w="(\d+)"', grid))
cols = [round(tot * w / 5000) for w in W]
cols[-1] = tot - sum(cols[:-1])
head = head.replace(grid, "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{g}"/>' for g in cols) + "</w:tblGrid>")
newtbl = head + row(rows[0], TABLE_HEAD) + "".join(row(rows[1], r) for r in TABLE_ROWS) + "</w:tbl>"
newtbl = re.sub(r' w14:(?:paraId|textId)="[^"]*"', "", newtbl)
insert_after("آموزش. همه مدل‌های عصبی با بهینه‌ساز آدام", c + newtbl + empty.group(0))

# ================================================================ 4. text
# a field whose text goes is made plain first: the first «(جدول ۳-۴)» of the paragraph on the road network
m = the_para("شبکه. شبکه معابر از نقشه باز خیابان")
replace_span(m.start(), m.end(), unfield(m.group(0), 0))
# a footnote mark that goes with its text: the relative gap
m = the_para("در این رابطه t⁰ زمان جریان آزاد")
r, _ = fn_run(m.group(0), "Relative Gap")
replace_span(m.start(), m.end(), m.group(0).replace(r, "", 1))

for key, target in NEW.items():
    morph(key, conv(target))
for key, pairs in PAIRS:
    if not any(ptext(mm.group(0)).startswith(key) for mm in body_paras()):
        raise AssertionError(("no paragraph", key))
    t = cur_of(the_para(key).group(0))
    for old, new in pairs:
        o, n = conv(old), conv(new)
        if t.count(o) != 1:
            o, n = o.replace("\xa0[", " ["), n.replace("\xa0[", " [")
        assert t.count(o) == 1, (key[:30], old[:50], t.count(o))
        t = t.replace(o, n)
    morph(key, t)
if MAIN:
    for key, pairs in PAIRS_CH1:
        m = the_para(key, start=False)
        t = cur_of(m.group(0))
        for old, new in pairs:
            assert t.count(old) == 1, (key, old)
            t = t.replace(old, new)
        replace_span(m.start(), m.end(), morph_para(m.group(0), t, key[:30]))
REMOVED.append(("بخش ۴-۲-۲، جمله آخر پاراگراف نخست", run("انتشار دامنه دو، یعنی برق مصرفی استان، جداگانه گزارش می‌شود: "
                                                 "۲۲٫۰ و ۲۳٫۲ میلیون تن.")))

# ================================================================ 5. sections 3-4-15 .. 3-4-19 -> 3-4-14 .. 3-4-18
assert not any("۳-۴-۱۴" in ptext(m.group(0)) for m in body_paras()), \
    [ptext(m.group(0))[:60] for m in body_paras() if "۳-۴-۱۴" in ptext(m.group(0))]
out, last, n_sec = [], 0, 0
for m in body_paras():
    q, k = para_sub(m.group(0), r"(?<![۰-۹-])۳-۴-۱([۵-۹])(?![۰-۹])",
                    lambda mm: "۳-۴-۱" + fa(int(mm.group(1).translate(EN)) - 1))
    if k:
        n_sec += k
        out.append(x[last:m.start()] + q)
        last = m.end()
out.append(x[last:])
x = "".join(out)

# ================================================================ 6. equations of chapter 3: (3-3) .. (3-16) -> (3-2) .. (3-15)
ch3 = [m for t, m in chapters() if t == "3"]
a3, b3 = ch3[0].start(), ch3[-1].end()
out, last, n_eq, labels = [], 0, 0, []
for m in PARA.finditer(x, a3, b3):
    p = m.group(0)
    if LIST.search(p[:400]):
        continue
    if "<m:oMath" in p and re.fullmatch(r"\s*\(([۰-۹]+)-۳\)\s*", ptext(p)):
        q, k = para_sub(p, r"\(([۰-۹]+)-۳\)", lambda mm: "(" + fa(int(mm.group(1).translate(EN)) - (
            1 if int(mm.group(1).translate(EN)) >= 3 else 0)) + "-۳)")
        labels.append(ptext(q).strip())
    else:
        q, k = para_sub(p, r"(?<=رابطه )(\(?)۳-([۰-۹]+)(?![۰-۹])", lambda mm: mm.group(1) + "۳-" + fa(
            int(mm.group(2).translate(EN)) - (1 if int(mm.group(2).translate(EN)) >= 3 else 0)))
    if q != p:
        n_eq += 1
        out.append(x[last:m.start()] + q)
        last = m.end()
out.append(x[last:])
x = "".join(out)
assert labels == [f"({fa(k)}-۳)" for k in range(1, 16)], labels
assert "رابطه (۳-۱)" not in x and "رابطه ۳-۱۶" not in x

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
if MAIN:
    assert abbr_gone == ["XCO₂"], abbr_gone

DOC.write_text(x, encoding="utf-8")
FNX.write_text(fx, encoding="utf-8")

# ================================================================ 10. what was removed (main thesis): Word file and text
if MAIN:
    OUT = HERE.parent / "removed"
    od = Path(ORIG)
    ox = (od / "word/document.xml").read_text(encoding="utf-8")
    body_a = ox.index("<w:body>") + len("<w:body>")
    sect = re.search(r"<w:sectPr\b(?:(?!<w:sectPr\b).)*?</w:sectPr>\s*</w:body>", ox, re.S).group(0)
    parts = []
    for label, xml in REMOVED:
        parts.append(f'<w:p><w:pPr><w:rPr><w:rtl/></w:rPr></w:pPr>{run("از " + label + ":")}</w:p>')
        parts.append(xml if xml.startswith(("<w:p", "<w:tbl")) else f"<w:p><w:pPr><w:rPr><w:rtl/></w:rPr></w:pPr>{xml}</w:p>")
        parts.append("<w:p/>")
    (od / "word/document.xml").write_text(ox[:body_a] + "".join(parts) + sect[:-len("</w:body>")].rstrip() + "</w:body></w:document>",
                                          encoding="utf-8")
    for f in ("word/settings.xml",):
        s = (od / f).read_text(encoding="utf-8")
        (od / f).write_text(s.replace('<w:updateFields w:val="true"/>', ""), encoding="utf-8")
    docx = OUT / "d155_scope2_liquid_fuels.docx"
    if docx.exists():
        docx.unlink()
    shutil.make_archive(str(docx.with_suffix("")), "zip", od)
    docx.with_suffix(".zip").rename(docx)
    md = ["# دامنه دو (برق) و «سوخت‌های مایع دیگر»: متن برداشته‌شده (درخواست د۱۵۵، ۲۲ آذر ۱۴۰۵)", "",
          "متن نسخه اصلی، همان‌طور که پیش از حذف بود (شماره مرجع‌ها شماره‌های نسخه اصلی پیش از د۱۵۶ است).", ""]
    for label, xml in REMOVED:
        md.append(f"## {label}")
        md.append("")
        if xml.startswith("<w:tbl"):
            for r in ROW.findall(xml):
                md.append("| " + " | ".join(ptext(cc) for cc in re.findall(r"<w:tc>.*?</w:tc>", r, re.S)) + " |")
        else:
            for pm in PARA.finditer(xml) if xml.startswith("<w:p") else [None]:
                t = ptext(pm.group(0)) if pm else ptext(xml)
                if "<m:oMath" in (pm.group(0) if pm else ""):
                    t = "[رابطه " + t.strip() + "]"
                ids = re.findall(r'<w:footnoteReference w:id="(\d+)"/>', pm.group(0) if pm else "")
                md.append(t + "".join(f" (پانویس: {FNTXT[i].strip()})" for i in ids))
                md.append("")
        md.append("")
    md += ["## فصل ۱ (فقط نسخه اصلی)", "", "این دو جمله تغییر کردند تا با حذف دامنه دو جور باشند:", ""]
    for key, pairs in PAIRS_CH1[:2]:
        for old, new in pairs:
            md += [f"- پیش از د۱۵۵: «{old.strip()}»", f"  پس از د۱۵۵: «{new.strip()}»"]
    md.append("")
    (OUT / "d155_scope2_liquid_fuels.md").write_text("\n".join(md), encoding="utf-8")
shutil.rmtree(ORIG)

print(f"requests د۱۵۵-د۱۵۶ applied on the {which} file: section references moved {n_sec}, equation paragraphs "
      f"changed {n_eq}, {len(gone)} entries removed {gone}, {len(entries())} left, {n_cit} citations renumbered; "
      f"footnotes removed {[(i, FNTXT[i].strip()[:30]) for i in DROP_FN]}; abbreviations removed {abbr_gone}")
