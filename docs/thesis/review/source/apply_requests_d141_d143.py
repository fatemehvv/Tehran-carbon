# -*- coding: utf-8 -*-
"""Requests د۱۴۱ to د۱۴۳ of the review (docs/thesis/review/requests.md), on the main thesis only:

    python apply_requests_d141_d143.py <unpacked dir> main

Round 3 of the plan in docs/thesis/review/content_review.md, cut to its three main items: a list of contributions in
1-3, each tied to a gap of 2-4; two sources in chapter 1 (IPCC AR6 WGIII chapter 8, new, for the urban share of
emissions in 1-1, and Huber et al. 2026, now [32], for the NO2 column of Tehran in 1-3); the scope of the decision
layer in 1-7. Chapter 1 had no citation, and the references are numbered by first citation (IEEE), so every citation
of the thesis is renumbered: the new source becomes [1], Huber et al. [2], old [1] to [31] move up by two and old [33]
to [180] by one. The reference list is reordered to match. Run once on a file with د۱۳۲ to د۱۴۰ (it stops with an
error otherwise), then tocfix_v2.py structure and pages.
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




# ===BODY===
assert which == "main", "chapter 1 and the references are only in the main thesis"
BEFORE = "\n".join(ptext(m.group(0)) for m in body_paras())
assert "آزمون تاییدی یافته‌ها روی سالی تازه" in BEFORE, "د۱۳۲ to د۱۴۰ are not applied"
assert "سهم این پژوهش در برابر شش شکاف" not in BEFORE, "د۱۴۱ to د۱۴۳ are already applied"
EN_D = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")

# ---- د۱۴۲ (part 1): renumber every citation (first citation order after two new ones in chapter 1) ----
OLD_N = 180


def newnum(n):
    assert 1 <= n <= OLD_N, n
    return 2 if n == 32 else (n + 2 if n < 32 else n + 1)


ref_h = the_para("مراجع", whole=True)
app_h = [m for m in body_paras() if ptext(m.group(0)) == "پیوست‌ها" and m.start() > ref_h.start()][0]
REF_A, REF_B = ref_h.end(), app_h.start()
n_cit = 0
out, last = [], 0
for m in PARA.finditer(x):
    p = m.group(0)
    if REF_A <= m.start() < REF_B:
        continue
    q, k = para_sub(p, r"\[([۰-۹]+)\]", lambda mm: "[" + str(newnum(int(mm.group(1).translate(EN_D)))).translate(FA) + "]")
    if k:
        n_cit += k
        out.append(x[last:m.start()] + q)
        last = m.end()
out.append(x[last:])
x = "".join(out)
assert n_cit == len(re.findall(r"\[[۰-۹]+\]", re.sub(r"<[^>]+>", "", DOC.read_text(encoding="utf-8")))), n_cit

# reference list: labels renumbered, [32] moved to second place, the new source first
seg = x[REF_A:REF_B]
entries = {}
for m in PARA.finditer(seg):
    lab = re.match(r"\[(\d+)\]", ptext(m.group(0)))
    if lab:
        entries[int(lab.group(1))] = m
assert sorted(entries) == list(range(1, OLD_N + 1)), len(entries)
first, lastm = entries[1], entries[OLD_N]
NEW_REF = ('S. Lwasa et al., "Urban systems and other settlements," in Climate Change 2022: Mitigation of Climate Change. '
           'Contribution of Working Group III to the Sixth Assessment Report of the Intergovernmental Panel on Climate Change, '
           'P. R. Shukla et al., Eds. Cambridge, UK: Cambridge University Press, 2022, ch. 8, doi: 10.1017/9781009157926.010.')
tmpl = entries[1].group(0)
new_entry = re.sub(r"(<w:t xml:space=\"preserve\">)[^<]*(</w:t>)", lambda t: t.group(1) + escape(NEW_REF) + t.group(2), tmpl, count=1)
order = [None, 32] + [n for n in range(1, OLD_N + 1) if n != 32]
parts = []
for k, n in enumerate(order, 1):
    p = new_entry if n is None else entries[n].group(0)
    p2, c = re.subn(r"<w:t>\[\d+\]</w:t>", f"<w:t>[{k}]</w:t>", p, count=1)
    assert c == 1, n
    parts.append(p2)
# entries are consecutive paragraphs: check nothing else sits between them
gaps = [seg[a.end():b.start()] for a, b in zip(sorted(entries.values(), key=lambda m: m.start()), sorted(entries.values(), key=lambda m: m.start())[1:])]
assert all(g.strip() == "" for g in gaps), "something between reference entries"
x = x[:REF_A] + seg[:first.start()] + "".join(parts) + seg[lastm.end():] + x[REF_B:]

# ---- د۱۴۲ (part 2): the two citations in chapter 1 ----
# (sub, not morph: morph keeps the citation groups of a paragraph unchanged)
sub("بیشتر انتشار CO₂ ناشی از سوخت‌های فسیلی در شهرها رخ می‌دهد، و",
    "بیشتر انتشار گازهای گلخانه‌ای جهان به شهرها نسبت داده می‌شود: سهم شهرها از انتشار CO₂ و متان در سال ۲۰۲۰ حدود ۶۷ تا ۷۲ درصد برآورد شده است [۱]. از سوی دیگر،")
sub("که بیشترین ستون NO₂ را در میان شهرهای بزرگ دارد،", "که بیشترین ستون NO₂ را در میان شهرهای بزرگ دارد [۲]،",
    inpara="مرور پژوهش‌های پیشین در فصل دوم نشان می‌دهد که مدل‌های یادگیری ماشین")

# ---- د۱۴۱: contributions in 1-3, each tied to a gap of 2-4 ----
m = the_para("بنابراین هنوز چارچوبی وجود ندارد", start=True)
intro_head = para_head(m.group(0))
list_head = para_head(the_para("فرضیه اول: همگرایی", start=True).group(0))
ITEMS = [
    "شکاف یکم، بازتولید محصول مدل‌شده: هدف مدل‌ها ستون NO₂ ماهواره‌ای است که از سیاهه مستقل است، و فاصله این هدف از کربن نیز سنجیده شده است (بخش‌های ۳-۴-۷ و ۴-۳-۳).",
    "شکاف دوم، شعاع دید نابرابر رقیب‌ها: شبکه گراف با مدل‌های وقفه مکانی با شعاع دید برابر مقایسه شده است (بخش‌های ۳-۴-۱۴ و ۴-۲-۹).",
    "شکاف سوم، ارزیابی تصادفی: ارزیابی با بلوک مکانی، انتقال زمانی و سال کنارگذاشته ۱۴۰۴، با قاعده تصمیمی که پیش از دیدن نتایج نوشته شد و آمار ویژه بلوک‌های کم انجام شده است (بخش‌های ۳-۴-۹ و ۳-۴-۱۹).",
    "شکاف چهارم، نبود الگوی یک‌کیلومتری احتراق تهران: سیاهه یک‌کیلومتری انتشار از پایین به بالا با عدم قطعیت ساخته شده است (بخش‌های ۳-۴-۳ تا ۳-۴-۵).",
    "شکاف پنجم، یادگیری تقویتی برای محدودیت ورود با بودجه: عاملی که از بهترین قاعده ایستا آغاز می‌کند، زمان‌بندی محدودیت را با بودجه سالانه می‌آموزد و با سیاست‌های ایستای تنظیم‌شده سنجیده می‌شود (بخش‌های ۳-۴-۱۵ تا ۳-۴-۱۷).",
    "شکاف ششم، سنجیده نشدن ارزش شبیه‌سازی: کاهش ریسک انتخاب سیاست با شبیه‌سازی پیش از اجرا اندازه‌گیری شده است (بخش‌های ۳-۴-۱۸ و ۴-۲-۱۱).",
]
block = intro_head + run("سهم این پژوهش در برابر شش شکاف فصل دوم (بخش ۲-۴) در زیر آمده است. این سهم‌ها در چارچوبی سه‌لایه، یعنی داده، پیش‌بینی و تصمیم، به هم پیوسته‌اند.") + "</w:p>"
block += "".join(list_head + run(t) + "</w:p>" for t in ITEMS)
x = x[:m.end()] + block + x[m.end():]

# ---- د۱۴۳: scope of the decision layer in 1-7 ----
append("محدوده موضوعی.",
       " لایه تصمیم تنها اهرم ترافیکی را می‌سنجد، زیرا داده ترافیک و مدل سفر شبیه‌سازی آن را ممکن می‌کنند. ساختمان‌ها، که بیشترین سهم انتشار دامنه یک را دارند، در سیاهه و پیش‌بینی هستند، ولی اهرمی در شبیه‌ساز ندارند.")

# ================= checks =================
AFTER = "\n".join(ptext(mm.group(0)) for mm in body_paras())
for new in ("سهم این پژوهش در برابر شش شکاف", "۶۷ تا ۷۲ درصد برآورد شده است [۱]", "در میان شهرهای بزرگ دارد [۲]",
            "اهرمی در شبیه‌ساز ندارند", "[181]S. Lwasa" if False else "Urban systems and other settlements"):
    assert new in AFTER, new
seen = []
REF_AT = the_para("مراجع", whole=True).start()
for mm in body_paras():
    if mm.start() >= REF_AT:
        break
    for c in re.findall(r"\[([۰-۹]+)\]", ptext(mm.group(0))):
        n = int(c.translate(EN_D))
        if n not in seen:
            seen.append(n)
assert seen == list(range(1, OLD_N + 2)), [(i, n) for i, n in enumerate(seen, 1) if i != n][:5]
RA = the_para("مراجع", whole=True).end()
RB = [mm for mm in body_paras() if ptext(mm.group(0)) == "پیوست‌ها" and mm.start() > RA][0].start()
labels = [int(re.match(r"\[(\d+)\]", ptext(mm.group(0))).group(1)) for mm in body_paras() if RA <= mm.start() < RB and re.match(r"\[\d+\]", ptext(mm.group(0)))]
assert labels == list(range(1, OLD_N + 2)), labels[:5]
for label, new in LOG:
    print("format note:", label, "|", new)
DOC.write_text(x, encoding="utf-8")
print("requests د۱۴۱ to د۱۴۳ applied on the main file;", n_cit, "citations renumbered")
