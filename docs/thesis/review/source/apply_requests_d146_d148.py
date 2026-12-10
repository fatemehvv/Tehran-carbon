# -*- coding: utf-8 -*-
"""Requests د۱۴۶ to د۱۴۸ of the review (docs/thesis/review/requests.md), on the main thesis only:

    python apply_requests_d146_d148.py <unpacked dir> main

Round 4 of the plan in docs/thesis/review/content_review.md, first part (the shortening of 2-3 comes apart):
* د۱۴۶: five sources whose bibliographic data and claims were checked against their abstracts (DOI given): residual
  RL for traffic signals (2-3-9), RL for regional mobility limits under a budget and for cyclic lockdowns in the
  pandemic (2-3-8), cross-city transfer with TROPOMI for station NO2 (2-3-4), and a data/prediction/event framework
  for pollution-triggered traffic restrictions in Madrid (2-3-11); each as a new paragraph, the author's name with
  an English footnote as elsewhere in chapter 2
* د۱۴۷: gaps 3 and 5 of 2-4 narrowed to match
* د۱۴۸: the paragraph before table (4-17) cites the Tehran studies of the schemes and the clean air plan
Every citation is then renumbered by first citation and the reference list reordered (renumber_by_first_cite).
Run once on a file with د۱۴۵, then tocfix_v2.py structure and pages.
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
EN_D = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
BEFORE = "\n".join(ptext(m.group(0)) for m in body_paras())


def ref_span():
    a = the_para("مراجع", whole=True).end()
    b = [m for m in body_paras() if ptext(m.group(0)) == "پیوست‌ها" and m.start() > a][0].start()
    return a, b


def renumber_by_first_cite():
    """citations [n] (Persian digits) of the text renumbered in order of first citation; the reference list ([n] in
    Latin digits, one paragraph each, back to back) reordered and relabelled to match. Every entry must be cited."""
    global x
    A, B = ref_span()
    order = []
    for m in body_paras():
        if m.start() >= A:
            break
        for c in re.findall(r"\[([۰-۹]+)\]", ptext(m.group(0))):
            n = int(c.translate(EN_D))
            if n not in order:
                order.append(n)
    seg = x[A:B]
    entries = {}
    for m in PARA.finditer(seg):
        lab = re.match(r"\[(\d+)\]", ptext(m.group(0)))
        if lab:
            entries[int(lab.group(1))] = m
    N = len(entries)
    assert sorted(entries) == list(range(1, N + 1)), "reference labels not 1..N"
    assert sorted(order) == list(range(1, N + 1)), ("cited set differs from the list", set(range(1, N + 1)) ^ set(order))
    new = {old: k for k, old in enumerate(order, 1)}
    if all(new[k] == k for k in new):
        return 0
    # text (entries of the lists too, outside the reference list)
    out, last, n_cit = [], 0, 0
    for m in PARA.finditer(x):
        if A <= m.start() < B:
            continue
        q, k = para_sub(m.group(0), r"\[([۰-۹]+)\]",
                        lambda mm: "[" + str(new[int(mm.group(1).translate(EN_D))]).translate(FA) + "]")
        if k:
            n_cit += k
            out.append(x[last:m.start()] + q)
            last = m.end()
    out.append(x[last:])
    x = "".join(out)
    A, B = ref_span()
    seg = x[A:B]
    ms = sorted((m for m in PARA.finditer(seg) if re.match(r"\[\d+\]", ptext(m.group(0)))), key=lambda m: m.start())
    assert all(seg[a.end():b.start()].strip() == "" for a, b in zip(ms, ms[1:])), "something between reference entries"
    by = {int(re.match(r"\[(\d+)\]", ptext(m.group(0))).group(1)): m.group(0) for m in ms}
    parts = []
    for k, old in enumerate(order, 1):
        p2, c = re.subn(r"<w:t>\[\d+\]</w:t>", f"<w:t>[{k}]</w:t>", by[old], count=1)
        assert c == 1, old
        parts.append(p2)
    x = x[:A] + seg[:ms[0].start()] + "".join(parts) + seg[ms[-1].end():] + x[B:]
    return n_cit



BEFORE = "\n".join(ptext(m.group(0)) for m in body_paras())
assert "سهم شهرها از انتشار CO₂ و متان جهان در سال ۲۰۲۰" in BEFORE, "د۱۴۵ is not applied"
assert "Ruiz de Gauna" not in BEFORE, "د۱۴۶ to د۱۴۸ are already applied"

FNX = D / "word/footnotes.xml"
fx = FNX.read_text(encoding="utf-8")
next_fn = [max(map(int, re.findall(r'<w:footnote w:id="(\d+)"', fx))) + 1]
new_fns = []


def fn_run(text):
    i = next_fn[0]
    next_fn[0] += 1
    new_fns.append(f'<w:footnote w:id="{i}"><w:p><w:pPr><w:pStyle w:val="FootnoteText"/><w:bidi w:val="0"/></w:pPr>'
                   f'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/></w:rPr><w:footnoteRef/></w:r>'
                   f'<w:r><w:t xml:space="preserve"> {escape(text)}</w:t></w:r></w:p></w:footnote>')
    return f'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/><w:rtl/></w:rPr><w:footnoteReference w:id="{i}"/></w:r>'


def build(head, text):
    """paragraph with properties head; «{fn:English}» puts a footnote there"""
    out = []
    for piece in re.split(r"(\{fn:[^}]+\})", text):
        if piece.startswith("{fn:"):
            out.append(fn_run(piece[4:-1]))
        elif piece:
            out.append(run(piece))
    return head + "".join(out) + "</w:p>"


def insert_after(key, text):
    global x
    m = the_para(key, start=True)
    x = x[:m.end()] + build(para_head(m.group(0)), text) + x[m.end():]


def insert_before(key, text):
    global x
    m = the_para(key, start=True)
    x = x[:m.start()] + build(para_head(m.group(0)), text) + x[m.start():]


# ---- new reference entries, appended with temporary labels 182..186 (renumbered below) ----
NEW = [
    'F. Janku, F. Mauro, L. Russo, B. Memar, A. Sebastianelli, P. Gamba, and S. L. Ullo, "Cross-city transfer learning for Sentinel-5P-driven NO2 prediction in data-sparse urban environments," ISPRS Annals of the Photogrammetry, Remote Sensing and Spatial Information Sciences, vol. XI-3-2026, pp. 633–640, 2026, doi: 10.5194/isprs-annals-XI-3-2026-633-2026.',
    'S. Roy, R. Dutta, and P. Ghosh, "Towards dynamic lockdown strategies controlling pandemic spread under healthcare resource budget," Applied Network Science, vol. 6, Art. no. 2, 2021, doi: 10.1007/s41109-020-00349-0.',
    'M. Arango and L. Pelov, "COVID-19 pandemic cyclic lockdown optimization using reinforcement learning," arXiv preprint arXiv:2009.04647, 2020.',
    'M. Aslani, S. Seipel, and M. Wiering, "Continuous residual reinforcement learning for traffic signal control optimization," Canadian Journal of Civil Engineering, vol. 45, no. 8, pp. 690–702, 2018, doi: 10.1139/cjce-2017-0408.',
    'D. E. Ruiz de Gauna, L. E. Sánchez, and A. Ruiz-Iniesta, "Design of a pollution ontology-based event generation framework for the dynamic application of traffic restrictions," PeerJ Computer Science, vol. 9, Art. no. e1534, 2023, doi: 10.7717/peerj-cs.1534.',
]
A, B = ref_span()
refs = [m for m in body_paras() if A <= m.start() < B and re.match(r"\[\d+\]", ptext(m.group(0)))]
N0 = len(refs)
assert N0 == 181, N0
tmpl = refs[0].group(0)
add = ""
for k, t in enumerate(NEW, N0 + 1):
    e = re.sub(r"<w:t>\[\d+\]</w:t>", f"<w:t>[{k}]</w:t>", tmpl, count=1)
    e = re.sub(r'(<w:t xml:space="preserve">)[^<]*(</w:t>)', lambda q: q.group(1) + escape(t) + q.group(2), e, count=1)
    add += e
x = x[:refs[-1].end()] + add + x[refs[-1].end():]
C = {k: "[" + str(k).translate(FA) + "]" for k in range(N0 + 1, N0 + 6)}
J, RO, AR, AS, GA = (C[N0 + i] for i in range(1, 6))

# NBSP before a citation, as everywhere in the thesis (د۱۴۵ put a plain space before [۱] in 2-1)
sub("برآورد شده است [۱]. برای کاهش", "برآورد شده است [۱]. برای کاهش")

# ---- د۱۴۶ ----
insert_after("گوتربوک و همکاران (۲۰۲۵) با شبکه گراف نمونه‌گیری",
             "یانکو{fn:F. Janku et al.} و همکاران (۲۰۲۶) با ستون NO₂ تروپومی، هواشناسی و مختصات، NO₂ سطحی ایستگاه‌های پنج شهر را پیش‌بینی کردند؛ مدلی که با کنار گذاشتن هر شهر به آن منتقل شد، از مدل‌های ویژه هر شهر بهتر بود " + J + ".")
insert_before("کاربرد یادگیری تقویتی در حمل‌ونقل و برنامه‌ریزی شهری گسترده است",
              "در مدیریت همه‌گیری، روی{fn:S. Roy et al.} و همکاران (۲۰۲۱) با یادگیری تقویتی تحرک میان مناطق را پویا تنظیم کردند تا بستری‌های هر منطقه از بودجه منابع درمانی آن فراتر نرود " + RO + ". "
              "آرانگو و پلوف{fn:M. Arango and L. Pelov} (۲۰۲۰) زمان‌بندی دوره‌های باز و بسته قرنطینه چرخه‌ای را با یک عامل یادگیری تقویتی و یک شبیه‌ساز همه‌گیری آموختند " + AR + ". "
              "این دو کار محدودیت تحرک را در مناطق یا در زمان می‌آموزند، ولی هدفشان مهار همه‌گیری است، نه ترافیک و آلودگی.")
sub("با یادگیری تقویتی طراحی نشده است.",
    "با یادگیری تقویتی طراحی نشده است؛ نزدیک‌ترین کارها محدودیت تحرک در همه‌گیری‌اند " + RO + "، " + AR + ".",
    inpara="کاربرد یادگیری تقویتی در حمل‌ونقل و برنامه‌ریزی شهری گسترده است")
insert_after("یک راه برای رویارویی با رقیب قوی، کنار نگذاشتن آن است.",
             "یادگیری باقی‌مانده در حمل‌ونقل نیز به کار رفته است. اسلانی{fn:M. Aslani et al.} و همکاران (۲۰۱۸) کنترل‌گر چراغ راهنمایی را با یادگیری تقویتی باقی‌مانده پیوسته ساختند و در شبیه‌سازی خرد، زمان سفر میانگین را حدود ۱۵ درصد کمتر از کنترل زمان‌ثابت بهینه‌شده کردند " + AS + ".")
insert_before("کارهای این حوزه هدف شهر هوشمند را یکپارچه کردن",
              "روئیس دِ گائونا{fn:D. E. Ruiz de Gauna et al.} و همکاران (۲۰۲۳) چارچوبی با سه لایه داده، پیش‌بینی و تولید رویداد ساختند که بر پایه پروتکل آلودگی شهر مادرید، اعمال پویای محدودیت تردد را پیشنهاد می‌کند؛ این چارچوب با داده‌های واقعی مادرید آزموده شد " + GA + ".")

# ---- د۱۴۷: gaps 3 and 5 ----
sub("ترکیب بلوک مکانی، سال ندیده [۹۱] و قاعده تصمیم ثبت‌شده پیش از نتایج [۹۲] در کارهای مرورشده دیده نشد",
    "ترکیب بلوک مکانی و سال ندیده [۹۱]، و نوشتن قاعده تصمیم پیش از دیدن نتایج [۹۲]، در کارهای مرورشده دیده نشد",
    inpara="سوم، اعتبارسنجی تصادفی دقت را بیش از واقع نشان می‌دهد")
sub("اهرم محدودیت ورود به مناطق با بودجه سالانه روزهای محدودیت، و با هدفی که کربن، زمان سفر و مواجهه را با هم بسنجد، در کارهای مرورشده دیده نشد.",
    "یادگیری تقویتی برای محدودیت تحرک منطقه‌ای در همه‌گیری به کار رفته است " + RO + "، " + AR + "، ولی اهرم محدودیت ورود خودرو به مناطق با بودجه سالانه روزهای محدودیت، و با هدفی که کربن، زمان سفر و مواجهه را با هم بسنجد، در کارهای مرورشده دیده نشد.",
    inpara="پنجم، یادگیری تقویتی در حمل‌ونقل")
sub("عاملی که از بهترین سیاست ایستا آغاز کند و تنها اصلاح آن را بیاموزد [۱۳۴]، [۱۳۵]، و به این ترتیب برتری بر همین رقیب قوی را هدف بگیرد، نیز در آن کارها دیده نشد.",
    "یادگیری باقی‌مانده در کنترل چراغ راهنمایی به کار رفته است " + AS + "؛ ولی عاملی که از بهترین سیاست ایستای تنظیم‌شده محدودیت ورود آغاز کند و تنها اصلاح آن را بیاموزد [۱۳۴]، [۱۳۵]، و به این ترتیب برتری بر همین رقیب قوی را هدف بگیرد، در کارهای مرورشده دیده نشد.",
    inpara="پنجم، یادگیری تقویتی در حمل‌ونقل")

# ---- د۱۴۸: sources for table (4-17) ----
sub("اطلاعات ابزارها و نهادها از گزارش‌های رسمی و خبری ۱۳۹۵ تا ۱۴۰۵ گرفته شده",
    "طرح‌های ترافیکی تهران و محدوده آن‌ها در [۱۵۲]، [۱۵۳] و برنامه هوای پاک تهران در [۱۵۴] بررسی شده‌اند؛ اطلاعات دیگر ابزارها و نهادها از گزارش‌های رسمی و خبری ۱۳۹۵ تا ۱۴۰۵ گرفته شده")

# names of the cited works must match what the paragraph says (checked by hand once): 152 Shahbazi 2017, 153 Kabiri, 154 Shahbazi 2019
A, B = ref_span()
lab = {int(re.match(r"\[(\d+)\]", ptext(m.group(0))).group(1)): ptext(m.group(0)) for m in body_paras() if A <= m.start() < B and re.match(r"\[\d+\]", ptext(m.group(0)))}
assert "traffic emission reduction plans on Tehran" in lab[152] and "RZ model" in lab[153] and "clean air action plan" in lab[154]

n_cit = renumber_by_first_cite()

# ================= checks =================
assert renumber_by_first_cite() == 0
A, B = ref_span()
labels = [ptext(m.group(0)) for m in body_paras() if A <= m.start() < B and re.match(r"\[\d+\]", ptext(m.group(0)))]
assert len(labels) == 186, len(labels)
AFTER = "\n".join(ptext(m.group(0)) for m in body_paras())
for k in ("یانکو", "آرانگو و پلوف", "اسلانی", "روئیس دِ گائونا", "نوشتن قاعده تصمیم پیش از دیدن نتایج", "برنامه هوای پاک تهران در\u00a0["):
    assert k in AFTER, k
fx = fx.replace("</w:footnotes>", "".join(new_fns) + "</w:footnotes>")
assert len(new_fns) == 5
FNX.write_text(fx, encoding="utf-8")
DOC.write_text(x, encoding="utf-8")
print("requests د۱۴۶ to د۱۴۸ applied on the main file;", n_cit, "citations renumbered;",
      {t[:25]: re.match(r"\[(\d+)\]", t).group(1) for t in labels if any(s in t for s in ("Janku", "Roy", "Arango", "Aslani", "Ruiz de Gauna"))})
