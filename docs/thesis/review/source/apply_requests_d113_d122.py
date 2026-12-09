# -*- coding: utf-8 -*-
"""Requests د۱۱۳ to د۱۲۲ of the review (docs/thesis/review/requests.md), on the main thesis and on the review copy:

    python apply_requests_d113_d122.py <unpacked dir> main|review

Fixes from the technical review of chapters 3 and 4 (docs/thesis/review/technical_review.md) and from the
comments of the two outside reviews that held up. No new run: every number comes from files already in the
repository. Run once on a file with د۱۰۹ to د۱۱۲ and without these requests (it stops with an error otherwise),
then tocfix_v2.py structure and pages. Paragraphs are changed in place (morph): only the text of their runs
changes, so footnotes, fields, bookmarks and equations stay, and citations keep the number they have in each file.
"""
import difflib
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape, unescape

D, which = Path(sys.argv[1]), sys.argv[2]
assert which in ("main", "review"), which
DOC = D / "word/document.xml"
x = DOC.read_text(encoding="utf-8")
PARA = re.compile(r"<w:p\b(?:(?!<w:p\b).)*?</w:p>", re.S)
TEXT = re.compile(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)")
RUN = re.compile(r"<w:r\b[^>]*>(?:(?!</w:r>).)*?</w:r>", re.S)
FIELD = re.compile(r'<w:r\b[^>]*>(?:(?!</w:r>).)*?w:fldCharType="begin".*?w:fldCharType="end"/></w:r>', re.S)
LIST = re.compile(r'w:pStyle w:val="(?:TOC\d|TableofFigures)"')
RPR = '<w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'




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
        k2 = chars[m.end() - 1][1]
        between = p[ts[k].end():ts[k2].start()]
        assert "<w:footnoteReference" not in between and "fldChar" not in between, ("match spans a footnote/field", m.group(0)[:60])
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


def body_paras():
    """paragraphs of the text (entries of the table of contents and of the lists left out)"""
    return [m for m in PARA.finditer(x) if not LIST.search(m.group(0)[:400])]


def the_para(key, start=False, whole=False, after=None):
    def hit(t):
        return t == key if whole else (t.startswith(key) if start else key in t)
    ps = body_paras()
    if after:
        a = [m for m in ps if after in ptext(m.group(0))]
        assert len(a) == 1, (after, len(a))
        ps = [m for m in ps if m.start() > a[0].start()][:60]
    ms = [m for m in ps if hit(ptext(m.group(0)))]
    if after:
        ms = ms[:1]
    assert len(ms) == 1, (key, len(ms))
    return ms[0]


def replace_para(m, new):
    global x
    x = x[:m.start()] + new + x[m.end():]


def sub(old, new, after=None, inpara=None):
    """the one body paragraph containing old (or containing inpara, if given): old replaced by new"""
    m = the_para(inpara or old, after=after)
    p, k = para_sub(m.group(0), re.escape(old), new)
    assert k == 1, (old, k)
    replace_para(m, p)


def sub_tail(key, old_start, new):
    """paragraph containing key: everything from old_start to its end replaced by new"""
    m = the_para(key)
    p, k = para_sub(m.group(0), re.escape(old_start) + ".*$", new)
    assert k == 1, (old_start, k)
    replace_para(m, p)


def cell(old, new, after=None):
    """a table cell paragraph whose whole text is old (the first after a caption, if after): run formatting kept"""
    m = the_para(old, whole=True, after=after)
    p, k = para_sub(m.group(0), "^" + re.escape(old) + "$", new)
    assert k == 1, old
    replace_para(m, p)


def run(t, va=None):
    rpr = RPR if not va else RPR.replace("</w:rPr>", f'<w:vertAlign w:val="{va}"/></w:rPr>')
    return f'<w:r>{rpr}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'


def rewrite(key, old_end, body, lead=None, n_fn=0, n_ref=0):
    """paragraph starting with key: paragraph properties (and the bold lead-in, if lead) kept, the rest replaced by
    body, with «{fn}» where its footnote runs go (in order), «{ref}» where its REF fields go (in order),
    «{sup:..}» / «{sub:..}» for super- / subscript text and «{para}» where a new paragraph with the same paragraph
    properties starts."""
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
    out, fi, ri = [], iter(fns), iter(refs)
    for piece in re.split(r"(\{fn\}|\{ref\}|\{para\}|\{su[pb]:[^}]+\})", body):
        if piece == "{fn}":
            out.append(next(fi))
        elif piece == "{ref}":
            out.append(next(ri))
        elif piece == "{para}":
            out.append("</w:p>" + head2)
        elif piece.startswith("{sup:") or piece.startswith("{sub:"):
            out.append(run(piece[5:-1], "superscript" if piece[3] == "p" else "subscript"))
        elif piece:
            out.append(run(piece))
    assert next(fi, None) is None and next(ri, None) is None, key
    replace_para(m, head + lead_xml + "".join(out) + "</w:p>")



FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
CITE_MAIN = {3: 18, 17: 161, 18: 37, 32: 10, 36: 49, 37: 176, 38: 11, 39: 66, 41: 180}
REV = which == "review"


def cite(n):
    """a citation by its number in the review copy, written with the number it has in this file"""
    return "[" + str(n if REV else CITE_MAIN[n]).translate(FA) + "]"


RUNSTART = re.compile(r"<w:r(?:\s[^>]*)?>")
EVENT = re.compile(r'<w:footnoteReference|w:fldCharType="(begin|end)"')
GROUP = re.compile(r"\[[۰-۹]+\](?:،\s*\[[۰-۹]+\])*")
TOK = re.compile("\x00|[\\w‌]+|\\s+|[^\\w\\s\x00]")
LOG = []


def plain(p, tm):
    """True if the run of text tm has no bold / super- or subscript / italic of its own"""
    i = max(k.start() for k in RUNSTART.finditer(p, 0, tm.start()))
    rpr = p[i:tm.start()]
    return not re.search(r"<w:b/>|<w:vertAlign|<w:i/>", rpr)


def morph_para(p, target, label):
    """paragraph p with its text turned into target («{FN}» where its footnote marks stand, in their order);
    every footnote mark, field, bookmark and equation stays, only the text of its runs changes"""
    ts = list(TEXT.finditer(p))
    texts = [unescape(m.group(2)) for m in ts]
    chars, depth, last = [], 0, 0          # (char, text index or -1 for a footnote mark, protected)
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
    ga, gt = GROUP.findall(A), GROUP.findall(T)
    assert len(ga) == len(gt), (label, ga, gt)
    it = iter(ga)
    T = GROUP.sub(lambda m: next(it), T).replace("{C17}", cite(17))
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
        assert not any(pr for _, _, pr in old), (label, "a field changes", "".join(c for c, _, _ in old))
        if old:
            cand = [k for _, k, _ in old]
        else:
            nxt = [k for _, k, pr in chars[c1:c1 + 1] if k >= 0 and not pr]
            prv = [k for _, k, pr in chars[c1 - 1:c1] if k >= 0 and not pr] if c1 else []
            cand = nxt + prv
            assert cand, (label, "no run to insert into", new[:40])
        good = [k for k in cand if plain(p, ts[k])]
        k = good[0] if good else cand[0]
        if not good:
            LOG.append((label, new[:50]))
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


FLAT = []


def morph(key, target, whole=False, after=None):
    """paragraph key morphed into target; a REF field whose number the target no longer has becomes plain text"""
    m = the_para(key, start=not whole, whole=whole, after=after)
    p = m.group(0)
    for f in reversed(list(FIELD.finditer(p))):
        shown = ptext(f.group(0))
        if " REF " in f.group(0) and shown not in target.replace("⟦T33⟧", ""):
            rpr = re.search(r"<w:rPr>.*?</w:rPr>", f.group(0), re.S)
            p = p[:f.start()] + f'<w:r>{rpr.group(0) if rpr else ""}<w:t xml:space="preserve">{escape(shown)}</w:t></w:r>' + p[f.end():]
            FLAT.append((key[:30], shown))
    replace_para(m, morph_para(p, target, key[:30]))


def new_para_before(key, text):
    """a new paragraph, with the paragraph properties of the one starting with key, just before it"""
    m = the_para(key, start=True)
    head = re.sub(r' w14:(?:paraId|textId)="[^"]*"', "",
                  re.match(r"<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?", m.group(0), re.S).group(0))
    global x
    x = x[:m.start()] + head + run(text) + "</w:p>" + x[m.start():]




def new_para_after(m_end, head, text):
    """a new paragraph with paragraph properties head, at position m_end (just after a paragraph)"""
    global x
    x = x[:m_end] + head + run(text) + "</w:p>" + x[m_end:]


def para_head(p):
    return re.sub(r' w14:(?:paraId|textId)="[^"]*"', "", re.match(r"<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?", p, re.S).group(0))


TR = re.compile(r"<w:tr\b(?:(?!<w:tr\b).)*?</w:tr>", re.S)


def table_after(caption):
    """span (start, end) of the first table after the caption paragraph that starts with caption"""
    m = the_para(caption, start=True)
    a = x.index("<w:tbl>", m.end())
    return a, x.index("</w:tbl>", a) + len("</w:tbl>")


def row(caption, first):
    """the row of the table after caption whose first cell starts with first"""
    a, b = table_after(caption)
    rs = [r for r in TR.finditer(x, a, b) if ptext(r.group(0)).startswith(first)]
    assert len(rs) == 1, (first, len(rs))
    return rs[0]


def set_cells(r, texts):
    """row XML r with the text of its cells replaced by texts (one run per cell, formatting kept)"""
    cells = re.findall(r"<w:tc>.*?</w:tc>", r, re.S)
    assert len(cells) == len(texts), (len(cells), texts)
    out = r
    for c, t in zip(cells, texts):
        assert len(TEXT.findall(c)) == 1, c[:200]
        out = out.replace(c, TEXT.sub(lambda m: '<w:t xml:space="preserve">' + escape(t) + "</w:t>", c), 1)
    return out


def insert_ref(placeholder, bookmark, shown):
    """the run holding placeholder split around a REF field to bookmark (same form as the fields of the file)"""
    global x
    m = the_para(placeholder)
    p = m.group(0)
    r = next(r for r in RUN.finditer(p) if placeholder in ptext(r.group(0)))
    rx = r.group(0)
    t = TEXT.search(rx)
    a, b = unescape(t.group(2)).split(placeholder)
    part = lambda s: rx[:t.start()] + '<w:t xml:space="preserve">' + escape(s) + "</w:t>" + rx[t.end():]
    rpr = re.search(r"<w:rPr>.*?</w:rPr>", rx, re.S)
    rpr = rpr.group(0) if rpr else ""
    fld = (f'<w:r>{rpr}<w:fldChar w:fldCharType="begin"/></w:r>'
           f'<w:r>{rpr}<w:instrText xml:space="preserve"> REF {bookmark} \\h </w:instrText></w:r>'
           f'<w:r>{rpr}<w:fldChar w:fldCharType="separate"/></w:r>'
           f'<w:r>{rpr}<w:t xml:space="preserve">{escape(shown)}</w:t></w:r>'
           f'<w:r>{rpr}<w:fldChar w:fldCharType="end"/></w:r>')
    replace_para(m, p[:r.start()] + part(a) + fld + part(b) + p[r.end():])


def rebold(key, phrases):
    """paragraph starting with key: exactly the given phrases bold, the rest of its text plain"""
    m = the_para(key, start=True)
    p = m.group(0)
    full = ptext(p)
    mask = [False] * len(full)
    for ph in phrases:
        assert full.count(ph) == 1, (key[:30], ph)
        i = full.index(ph)
        mask[i:i + len(ph)] = [True] * len(ph)

    def styled(rpr, bold):
        rpr = rpr.replace("<w:b/>", "").replace("<w:bCs/>", "")
        if not bold:
            return rpr
        if not rpr:
            return "<w:rPr><w:b/><w:bCs/></w:rPr>"
        f = re.search(r"<w:rFonts[^>]*/>", rpr)
        k = f.end() if f else len("<w:rPr>")
        return rpr[:k] + "<w:b/><w:bCs/>" + rpr[k:]

    out, last, pos, depth = [], 0, 0, 0
    for r in RUN.finditer(p):
        rx = r.group(0)
        ts = TEXT.findall(rx)
        if 'fldCharType="begin"' in rx:
            depth += 1
        if 'fldCharType="end"' in rx:
            depth -= 1
        if len(ts) != 1:
            continue
        t = unescape(ts[0][1])
        seg = mask[pos:pos + len(t)]
        pos += len(t)
        if depth > 0 or not t:
            continue
        o = re.match(r"<w:r\b[^>]*>", rx).group(0)
        rpr = re.search(r"<w:rPr>.*?</w:rPr>", rx, re.S)
        rpr = rpr.group(0) if rpr else ""
        pieces, j = [], 0
        while j < len(t):
            k = j
            while k < len(t) and seg[k] == seg[j]:
                k += 1
            pieces.append(f'{o}{styled(rpr, seg[j])}<w:t xml:space="preserve">{escape(t[j:k])}</w:t></w:r>')
            j = k
        out.append(p[last:r.start()])
        out.append("".join(pieces))
        last = r.end()
    out.append(p[last:])
    newp = "".join(out)
    assert ptext(newp) == full and pos == len(full), key[:30]
    replace_para(m, newp)


L = "\u200e"   # left-to-right mark before a signed number, as in the rest of the file

def cell_morph(r, idx, text):
    """row XML r with the text of its cell idx morphed into text (formatting of the cell kept)"""
    cells = list(re.finditer(r"<w:tc>.*?</w:tc>", r, re.S))
    c = cells[idx].group(0)
    ps = PARA.findall(c)
    assert len(ps) == 1, (idx, len(ps))
    c2 = c.replace(ps[0], morph_para(ps[0], text, text[:20]), 1)
    return r[:cells[idx].start()] + c2 + r[cells[idx].end():]


def edit_row(caption, first, changes, copy_after=None):
    """the row of the table after caption starting with first: cells changed by {index: text}; with copy_after,
    the row is left as it is and a copy with the changes is put just after it"""
    global x
    m = row(caption, first)
    r = m.group(0)
    for i, t in changes.items():
        r = cell_morph(r, i, t)
    if copy_after:
        r = re.sub(r' w14:(?:paraId|textId)="[^"]*"', "", r)
        x = x[:m.end()] + r + x[m.end():]
    else:
        x = x[:m.start()] + r + x[m.end():]


def para_after(key, text, start=True):
    """a new paragraph with the paragraph properties of the one starting with key, just after it"""
    m = the_para(key, start=start)
    new_para_after(m.end(), para_head(m.group(0)), text)


def words(old, new):
    n = 0
    for m in reversed(list(body_paras())):
        if old in ptext(m.group(0)):
            p, k = para_sub(m.group(0), re.escape(old), new)
            n += k
            replace_para(m, p)
    return n


# ===BODY===
BEFORE = "\n".join(ptext(m.group(0)) for m in body_paras())
assert "همین ویژگی استفاده آن را به‌عنوان مدل مواجهه" in BEFORE, "د۱۱۳ to د۱۲۲ are already applied"
assert "دلیل سوم، ناپایداری بهترین تک‌حوزه است" in BEFORE and "باد روی یال‌ها امتیاز شبکه گراف را" in BEFORE, \
    "د۱۰۹ to د۱۱۲ are not applied"


FNTEXT = re.compile(r"<w:footnoteReference[^>]*/>|" + TEXT.pattern)


def cur(key):
    """text of the paragraph starting with key, with «{FN}» where its footnote marks stand"""
    p = the_para(key, start=True).group(0)
    return "".join("{FN}" if m.group(0).startswith("<w:footnoteReference") else unescape(m.group(2))
                   for m in FNTEXT.finditer(p))


def rep(key, *pairs):
    """paragraph starting with key: each old text (found exactly once) replaced by its new text"""
    t = cur(key)
    for old, new in pairs:
        assert t.count(old) == 1, (key[:30], old[:50], t.count(old))
        t = t.replace(old, new)
    morph(key, t)


S_UNC = "۳-۴-۱۵" if REV else "۳-۴-۱۹"     # comparisons and uncertainty
S_VAL = "۴-۳-۴" if REV else "۴-۳-۶"       # validity and generalization


def append(key, text):
    t = cur(key)
    morph(key, t + text)


# ================= د۱۱۳: 3-1, comparisons and the meaning of «hotspot» =================
rep("پاسخ هر پرسش از مقایسه کمی مدل‌ها",
    ("در هر مقایسه، اختلاف عملکرد همراه با بازه اطمینان ۹۵ درصد آن گزارش می‌شود.",
     "در مقایسه‌های اصلی، اختلاف عملکرد همراه با بازه اطمینان ۹۵ درصد آن گزارش می‌شود؛ برای انتقال‌های زمانی پرسش‌های اول و دوم "
     "بازه‌ای محاسبه نشد (بخش " + S_UNC + "). در پرسش دوم، «نقاط داغ انتشار کربن» به‌صورت عملیاتی کانون‌های NO₂ تعریف "
     "شدند، یعنی ۱۰ درصد سلول‌هایی که در هر ماه بیشترین ستون تروپوسفری NO₂ را دارند (بخش‌های ۳-۳ و ۳-۴-۷)؛ "
     "مقدار CO₂ این کانون‌ها جداگانه از سیاهه انتشار برآورد می‌شود."))
if REV:
    append("پاسخ هر پرسش از مقایسه کمی مدل‌ها",
           " این نسخه تنها روش و یافته‌های پرسش‌های اول و دوم را در بر دارد.")

# ================= د۱۱۴: 3-3, 3-4-7, 3-4-9 — validation design =================
rep("انتخاب روش ارزیابی. الگوی NO₂",
    ("و این وابستگی تا حدود ۲۰ کیلومتر ادامه دارد", "و همبستگی آن تا حدود ۲۰ کیلومتر بالای ۰٫۲ می‌ماند"))
append("در این رابطه y ستون NO₂",
       " میانگین و انحراف معیار هر ماه از همه سلول‌های معتبر دامنه، از جمله سلول‌های بلوک آزمون، گرفته شدند. "
       "این کار ترتیب سلول‌ها و کانون‌های هر ماه را تغییر نمی‌دهد، ولی مقدار هدف سلول‌های آموزشی را اندکی به "
       "آماره‌های بلوک آزمون وابسته می‌کند؛ اثر این وابستگی جداگانه سنجیده نشد (بخش " + S_VAL + ").")
append("اعتبارسنجی بلوکی مکانی. فاصله خودهمبستگی",
       " کانون‌ها تنها در ۵ بلوک از ۱۲ بلوک قرار دارند و بیشتر آن‌ها در دو بلوک‌اند (بخش ۴-۲-۴)؛ پس امتیاز کانون و "
       "بازه آن عملاً بر همین چند بلوک تکیه دارد (پیوست الف-۱). فاصله حذف ۲ کیلومتری نیز از برد همبستگی هدف بسیار "
       "کوتاه‌تر است؛ پس سلول‌های آموزشی نزدیک بلوک آزمون هنوز با آن همبسته‌اند و امتیازها ممکن است اندکی "
       "خوش‌بینانه باشند.")

# ================= د۱۱۵: 3-4-8, the third measure is a statistical relation =================
rep("NO₂ به ازای هر تن CO₂: برای هر ماه",
    ("NO₂ به ازای هر تن CO₂:", "رابطه آماری NO₂ با CO₂ هر بخش:"))
append("رابطه آماری NO₂ با CO₂ هر بخش:",
       " این ضریب رابطه آماری الگوی NO₂ با لایه هر بخش است، نه نسبت فیزیکی انتشار NOx به CO₂ آن بخش.")

# ================= د۱۱۶: 3-4-15, what «قطعی» means =================
append("بازه اطمینان. بازه‌های اطمینان ۹۵ درصد",
       " این بازه‌ها به روش صدکی ساخته شدند؛ پس دو سوی آن‌ها نسبت به اختلاف لزوماً برابر نیست.")
rep("شیوه خواندن نتایج. اختلاف",
    ("یعنی اختلاف در سطح ۹۵ درصد بزرگ‌تر از صفر است.",
     "یعنی اختلاف در سطح ۹۵ درصد بزرگ‌تر از صفر است. واژه «قطعی» در این پایان‌نامه تنها نام همین قاعده از پیش "
     "تعیین‌شده است. در مقایسه‌های پیش‌بینی، که بر ۱۲ بلوک تکیه دارند، بازه بوت‌استرپ ممکن است باریک‌تر از واقع باشد؛ از این رو در بررسی‌های تکمیلی، "
     "آزمون جایگشت و بازه جک‌نایف ویژه بلوک‌های کم نیز کنار آن گزارش شدند، و قاعده بوت‌استرپ، چون از پیش تعیین "
     "شده بود، کنار گذاشته نشد (بخش ۳-۴-۱۴ و پیوست الف-۱)."))

# ================= د۱۱۷: 4-2-2 to 4-2-4, inventory and traffic =================
rep("انتشار دامنه یک محدوده مرکزی به تفکیک بخش در جدول",
    ("زیرا زمستان ۱۴۰۳ سردتر بود و درجه–روز گرمایش آن بیشتر بود",
     "هم‌زمان با زمستانی سردتر: درجه–روز گرمایش از ۱۶۳۱ در ۱۴۰۲ به ۱۸۸۸ در ۱۴۰۳ رسید"))
append("واسنجی، سرعت مدل را به‌طور میانگین",
       " نسبت ۱٫۰۵ و ۱٫۰۷ دقیقاً به هدف واسنجی نمی‌رسد، زیرا واسنجی با ۱۵ تکرار تخصیص ترافیک انجام شد و اجرای "
       "نهایی با ۴۰ تکرار.")
append("کانون‌های NO₂ در ۱۴۰۲ و ۱۴۰۳ به ترتیب ۲۷٫۶",
       " جمع ستون‌های جدول (۴-۳) با وزن سهم بخش‌ها اندکی بیشتر است (۲۸٫۲ و ۲۸٫۹ درصد)، زیرا درصدهای آن جدول برای "
       "هر بخش جداگانه روی ماه‌ها میانگین گرفته شده‌اند و سهم بخش‌ها از ماهی به ماه دیگر تغییر می‌کند.")
cell("۰٫۲۶ / ۰٫۲۶", "۰٫۲۶ / ۰٫۲۵")

# ================= د۱۱۸: 4-2-6, figure, persistence, graph variants, response test =================
rep("امتیاز همه مدل‌ها در شکل",
    ("نقطه‌های سبز این شکل", "مثلث‌های سبز این شکل"),
    ("یعنی نقشه مشاهده‌شده همان ماه در سال دیگر، بالاتر بود.",
     "یعنی نقشه مشاهده‌شده همان ماه در سال دیگر، بالاتر بود (۰٫۸۴ و ۰٫۸۲ در برابر ۰٫۷۸ در هر دو جهت)."))
append("اثر تعداد لایه‌ها در شکل",
       " در میان گونه‌های گراف، شبکه توجه گراف، که با یک بذر آموزش دید، در ۱۴۰۲ بالاترین امتیاز را گرفت (۰٫۸۲۶)، "
       "ولی در میانگین دو سال مدل اصلی (۰٫۸۰۰) اندکی از شبکه توجه گراف (۰٫۷۹۷) و شبکه کانولوشنی گراف (۰٫۷۸۷) "
       "بالاتر بود (جدول ۴-۶).")
rep("پاسخ مدل به کاهش انتشار. مدل نهایی",
    ("و در میانه مناطق اثر در ۲ کیلومتری مرز منطقه به کمتر از نصف رسید؛ یعنی پاسخ مدل در جهت درست و محلی بود.",
     "و در میانه مناطق اثر در نخستین حلقه، یعنی ۲ کیلومتری مرز منطقه، به کمتر از نصف رسید؛ ۲ کیلومتر کوچک‌ترین "
     "فاصله‌ای است که این آزمون می‌سنجد. پس جهت پاسخ مدل درست و اثر آن محلی بود."),
    ("یک بار تنها در چهار منطقه با بیشترین مقدار پیش‌بینی‌شده کم شد.",
     "یک بار تنها در چهار منطقه با بیشترین مقدار پیش‌بینی‌شده (مناطق ۳، ۶، ۷ و ۸) کم شد، که در این مناطق کاهشی "
     "۶۴ درصدی است."),
    ("کاهش هدفمند شاخص تمایز کانون را ۰٫۰۰۹۵ پایین آورد",
     "کاهش هدفمند شاخص تمایز کانون را ۰٫۰۰۹۵ پایین آورد، یعنی تنها ۰٫۷ درصد مقدار پیش از مداخله (۱٫۳۳۶)،"),
    ("در مقابل، مواجهه جمعیت با کاهش یکنواخت",
     "در مقابل، مواجهه جمعیت، که پیش از مداخله ۳۹٫۰ درصد بود، با کاهش یکنواخت"),
    ("با کاهش هدفمند ۰٫۰۵ واحد درصد بالا رفت.",
     "با کاهش هدفمند ۰٫۰۵ واحد درصد بالا رفت. پس اندازه پاسخ مدل حتی به کاهشی بزرگ در چند منطقه کوچک است، و در "
     "کاهش هدفمند دو شاخص هم‌جهت نیستند. این آزمون تنها سازگاری جهت و محل پاسخ را نشان می‌دهد، نه درستی اندازه "
     "آن؛ مدل الگوی ستون NO₂ را پیش‌بینی می‌کند، نه غلظت سطحی."))

# ================= د۱۱۹: 4-2-8, 4-2-9, table 4-11 — the 1404 verdict and equal reach =================
rep("بنابراین روی سالی که هیچ مدلی ندیده بود",
    ("از گزینه مقایسه از پیش تعیین‌شده بهتر بود (جدول ۴-۹).",
     "از گزینه مقایسه از پیش تعیین‌شده بهتر بود (جدول ۴-۹). این حکم بر پایه قاعده بوت‌استرپ فصل سوم است؛ با همان "
     "پیش‌بینی‌ها، بازه جک‌نایف حذف یک بلوک " + L + "-۰٫۰۱۹ تا " + L + "+۰٫۱۴۹ و احتمال آزمون جایگشت ۰٫۱۰ است، "
     "یعنی تنها می‌توان گفت شبکه گراف بدتر نیست (بخش ۴-۲-۹)."))
sub("با بازه کاملاً بالای صفر؛ برتری قطعی", "با بازه بوت‌استرپ کاملاً بالای صفر؛ برتری قطعی (با جک‌نایف: بدتر نیست)")
append("سال ۱۴۰۴. روی سال ندیده ۱۴۰۴ همین الگو",
       " در شعاع دقیقاً برابر با شبکه گراف پنج‌لایه، یعنی ۳۷٫۸ کیلومتر، بهترین مدل وقفه مکانی، باز هم حداقل مربعات، "
       "امتیاز کانون ۰٫۷۳۹ گرفت، در برابر ۰٫۷۸۲ شبکه گراف. امتیاز ۰٫۷۸۵ مدل ۲۲٫۷ کیلومتری بهترین امتیاز در میان ۹ "
       "مدل با پنجره بزرگ‌تر است، و امتیاز مدل‌های وقفه مکانی با بزرگ‌تر شدن پنجره یکنواخت بالا نرفت.")
rep("یافته‌های دیگر. میانگین‌گیری پنج بذر",
    ("تنها می‌توان گفت شبکه گراف بیش از آستانه ۰٫۰۲ بدتر نیست", "تنها می‌توان گفت شبکه گراف بدتر نیست"))

# ================= د۱۲۰: 4-2-10 and 4-3, short answers and discussion =================
rep("پرسش اول: همجوشی دروازه‌ای بهترین شیوه",
    ("؛ مزیت آن پایداری است، نه دقت بیشتر.",
     "، و از آن به‌طور قطعی بدتر هم نبود؛ پس عملکرد آن هم‌سطح بهترین تک‌حوزه بود، و شواهد کافی برای برتری آن در "
     "دقت یا در پایداری به دست نیامد (بخش ۴-۳-۱)."))
rep("پرسش دوم: شبکه گراف چندمقیاسی",
    ("کانون‌های احتراق را با دقت بالا شناسایی کرد",
     "کانون‌های ستون NO₂، یعنی نشانگر جای کانون‌های احتراق، را با دقت بالا شناسایی کرد"))
append("پرسش دوم: شبکه گراف چندمقیاسی",
       " این کانون‌ها تنها بخشی از CO₂ را نشان می‌دهند: حدود ۲۸ درصد CO₂ دامنه در آن‌هاست، در برابر حدود ۴۵ درصد "
       "در ۱۰ درصد پرانتشارترین سلول‌های سیاهه (بخش ۴-۲-۴).")
rep("دلیل سوم، ناپایداری بهترین تک‌حوزه است",
    ("همجوشی سه حوزه در هیچ آزمونی به‌طور قطعی از بهترین تک‌حوزه بدتر نبود، یعنی بازه هیچ اختلافی کاملاً زیر صفر "
     "نبود؛ پس تصمیم‌گیرنده‌ای که از پیش نمی‌داند کدام حوزه در سال بعد بهترین است، با همجوشی ریسک کمتری می‌پذیرد. "
     "این مزیت کوچک است و نباید آن را برتری دقت خواند.",
     "در مقایسه‌های اصلی، همجوشی سه حوزه در هیچ آزمونی به‌طور قطعی از بهترین تک‌حوزه بدتر نبود؛ پس برای "
     "تصمیم‌گیرنده‌ای که از پیش نمی‌داند کدام حوزه در سال بعد بهترین است، همجوشی گزینه‌ای کم‌خطر به نظر می‌رسد. "
     "ولی این مزیت شکننده است: در بررسی تکمیلی با پنج بذر، امتیاز کانون همجوشی روی ۱۴۰۴، ۰٫۰۱۱ پایین‌تر از "
     "انرژی بود و بازه ۹۰ درصد آن اندکی زیر صفر ماند (پیوست الف-۲). پس شواهد این پژوهش پایداری بیشتر همجوشی را "
     "نیز ثابت نمی‌کند."))
rep("مهم‌ترین یافته پرسش دوم",
    ("عملگر فیزیکی با هسته گاوسی ثابت از همه مدل‌ها پایین‌تر بود",
     "در طرح ماهانه، عملگر فیزیکی با هسته گاوسی ثابت از همه مدل‌ها پایین‌تر بود"))
rep("بررسی‌های تکمیلی نشان دادند که بیشتر تفاوت",
    ("دقتی برابر داشتند", "دقتی قابل مقایسه داشتند"))
rep("در انتقال زمانی، شبکه گراف در هر دو جهت",
    ("همین ویژگی استفاده آن را به‌عنوان مدل مواجهه در شبیه‌ساز سیاست موجه می‌کند.",
     "همین ویژگی استفاده از آن را به‌عنوان مدل مواجهه در شبیه‌ساز سیاست ممکن می‌کند، هرچند اندازه پاسخ آن به "
     "کاهش انتشار کوچک است (بخش ۴-۲-۶)."),
    ("در ۲ کیلومتری مرز منطقه", "در ۲ کیلومتری مرز منطقه، یعنی کوچک‌ترین فاصله سنجیده‌شده،"))
append("همه ارزیابی‌های پیش‌بینی بیرون از نمونه",
       " طرح اعتبارسنجی نیز سه محدودیت دارد: کانون‌ها تنها در ۵ بلوک از ۱۲ بلوک قرار دارند؛ فاصله حذف ۲ کیلومتری از "
       "برد همبستگی هدف بسیار کوتاه‌تر است؛ و میانگین و انحراف معیار استانداردسازی هدف از کل دامنه، از جمله بلوک "
       "آزمون، گرفته شدند (بخش‌های ۳-۴-۷ و ۳-۴-۹). هر سه ممکن است امتیازها را اندکی خوش‌بینانه کنند، ولی بر مقایسه "
       "مدل‌ها، که همه با همین طرح سنجیده شدند، اثر کمتری دارند.")

# ================= د۱۲۱: appendix A =================
append("استنباط با بلوک‌های کم.",
       " در امتیاز کانون، همین قاعده آستانه‌ای حدود ۰٫۰۷ می‌دهد، چون انحراف معیار آن میان بذرها بزرگ است. حکم‌ها با "
       "بازه ۹۰ درصد گرفته شدند، چنان‌که روش دو آزمون یک‌طرفه می‌خواهد، ولی بازه‌های گزارش‌شده در جدول‌ها ۹۵ "
       "درصدند.")
rep("مقایسه با شعاع برابر. در شعاع دقیقاً برابر",
    ("کاملاً بالای صفر، و",
     "کاملاً بالای صفر (برای میانگین پیش‌بینی‌های پنج بذر؛ میانگین امتیازهای تک‌بذرها تنها " + L + "+۰٫۰۰۸ و "
     + L + "+۰٫۰۱۳ جلوتر است)، و"))
rep("جدول (الف-", ("(میانگین پنج بذر)", "(میانگین پیش‌بینی‌های پنج بذر)"))
sub("بهترین وقفه مکانی با شعاع ۱۲٫۶ کیلومتر (طرح اصلی)",
    "وقفه مکانی با تقویت گرادیانی و شعاع ۱۲٫۶ کیلومتر (گزینه مقایسه طرح اصلی)")
rep("همجوشی با پنج بذر. در برابر بهترین حوزه تنها",
    ("روی ۱۴۰۴ دو مدل عملاً برابر بودند",
     "روی ۱۴۰۴ دو مدل در همبستگی رتبه‌ای عملاً برابر بودند"),
    ("+۰٫۰۰۷).",
     "+۰٫۰۰۷)، ولی در امتیاز کانون همجوشی ۰٫۰۱۱ عقب‌تر بود و بازه ۹۰ درصد آن (" + L + "-۰٫۰۲۲ تا " + L
     + "-۰٫۰۰۰۱) اندکی زیر صفر ماند، هرچند درون آستانه."))

# ================= د۱۲۲: references =================
sub('Zeng et al., "HENCE: Estimating', 'J. Zeng, Y. Liu, J. Ding, J. Yuan, and Y. Li, "Estimating')

# ================= checks =================
AFTER = "\n".join(ptext(m.group(0)) for m in body_paras())
for gone in ("نقطه‌های سبز", "مزیت آن پایداری است، نه دقت بیشتر", "دقتی برابر داشتند", "HENCE:",
             "زمستان ۱۴۰۳ سردتر بود و درجه", "بیش از آستانه ۰٫۰۲ بدتر نیست", "در مدل مواجهه در شبیه‌ساز سیاست موجه"):
    assert gone not in AFTER, gone
for new in ("۱۶۳۱ در ۱۴۰۲ به ۱۸۸۸", "۰٫۲۶ / ۰٫۲۵", "۳۷٫۸ کیلومتر، بهترین مدل وقفه مکانی", "تنها نام همین قاعده"):
    assert new in AFTER, new
for label, new in LOG:
    print("format note:", label, "|", new)
for key, shown in FLAT:
    print("field removed:", key, "|", shown)
DOC.write_text(x, encoding="utf-8")
print("requests د۱۱۳ to د۱۲۲ applied on the", which, "file")
