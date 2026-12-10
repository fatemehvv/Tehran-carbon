# -*- coding: utf-8 -*-
"""Requests د۱۲۴ to د۱۳۱ of the review (docs/thesis/review/requests.md), on the main thesis and on the review copy:

    python apply_requests_d124_d131.py <unpacked dir> main|review

Round 1 of the plan in docs/thesis/review/content_review.md: the fixes of technical_review_rq34.md for questions 3 and
4 (main thesis only), the new section on the hypotheses (4-2-13 in the main thesis, 4-2-11 in the review copy, with
its table) and the links from the discussion to it, and the title of 4-3-1. No new run: every number comes from
docs/analysis/rq3_results, docs/tables/t05_hypotheses.csv, docs/design_rq3_residual.md and
docs/robustness_rq3_daily.md. Run once on a file with د۱۱۳ to د۱۲۲ (it stops with an error otherwise), then
tocfix_v2.py structure and pages. Paragraphs are changed in place (morph), so footnotes, fields and bookmarks stay.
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
BEFORE = "\n".join(ptext(m.group(0)) for m in body_paras())
assert "پایداری بیش از برتری" in BEFORE, "د۱۲۴ to د۱۳۱ are already applied"
assert "به معنای برابری دو گزینه نیست" in BEFORE or REV, "د۱۱۳ to د۱۲۲ are not applied"

S_HYP = "۴-۲-۱۱" if REV else "۴-۲-۱۳"     # the new section on the hypotheses
T_HYP = "۴-۱۲" if REV else "۴-۱۶"         # its table
S_RULE = "۳-۴-۱۵" if REV else "۳-۴-۱۹"    # decision rule
MAIN = not REV

if MAIN:
    # the table of policy instruments moves one number down: caption and its REF field
    k = x.count("جدول (۴-۱۶)</w:t>")
    assert k == 2, k      # caption and the REF field in 4-3-5 (the list of tables is rebuilt by tocfix_v2.py)
    x = x.replace("جدول (۴-۱۶)</w:t>", "جدول (۴-۱۷)</w:t>")

    # ================= د۱۲۴: budget pacing in the advantage of the agent =================
    rep("شش خانواده سیاست ایستا تعریف شد",
        ("باقی سال بی‌محدودیت می‌ماند.",
         "باقی سال بی‌محدودیت می‌ماند. شبکه این خانواده‌ها شدتی ندارد که بودجه را دقیقا تا پایان سال برساند؛ برای "
         "سه منطقه این شدت حدود ۰٫۱۸ است. در بررسی پیش از طرح روی دوره‌های تنظیم ۱۴۰۲، این شدت تقریبا همان بازده "
         "شدت ۰٫۲ را داد (بخش ۳-۴-۱۷)."))
    rep("خطای تقریب‌گر خطی مواجهه در برابر مدل کامل",
        ("بهترین سیاست ایستای سال آزمون در جدول", "بهترین سیاست ایستای این مجموعه در سال آزمون در جدول"))
    rep("بازه‌ها در هر دو انتقال کاملاً بالای صفرند؛ بنابراین عامل",
        ("بازده بهترین سیاست ایستاست.",
         "بازده بهترین سیاست ایستاست. در انتقال نخست، حدود نیمی از این برتری از پخش بودجه تا پایان سال آمد، نه از "
         "زمان‌بندی روزانه (آزمون تطبیق‌پذیری، پایین‌تر)."),
        # د۱۲۵
        ("+۰٫۶۳ بود.",
         "+۰٫۶۳ بود. بازه جدول (۴-۱۱) تنها تغییر میان دوره‌های ارزیابی را می‌سنجد و تغییر میان بذرها بزرگ‌تر است. "
         "بازه ۹۵ درصد میانگین سه بذر، با توزیع t، " + L + "+۰٫۷۹ تا " + L + "+۲٫۰۵ و " + L + "+۰٫۴۲ تا " + L
         + "+۱٫۱۲ است که آن هم بالای صفر است."),
        ("بهترین سیاست ایستای سال آزمون در هر دو انتقال همان",
         "بهترین سیاست ایستای این مجموعه در سال آزمون، در هر دو انتقال، همان"))
    rep("آزمون تطبیق‌پذیری.",
        ("از نسخه ثابت خود بهتر بود:",
         "از نسخه ثابت خود بهتر بود؛ در انتقال نخست نسخه ثابت هر سه بذر یکی است، چون هر سه کل بودجه را خرج کردند:"),
        ("همین تخصیص ثابت در سال ۱۴۰۲ سودی نداشت.",
         "همین تخصیص ثابت در سال ۱۴۰۲ سودی نداشت. پس در برابر قاعده ثابتی که بودجه را تا پایان سال پخش می‌کند، "
         "برتری عامل در انتقال نخست " + L + "+۰٫۶۵، یعنی ۲٫۲ درصد، است. شبکه جست‌وجوی سیاست‌های ایستا چنین "
         "قاعده‌ای ندارد (بخش ۳-۴-۱۶)."))
    old = "جلوتر با بازه بالای صفر در هر دو انتقال (" + L + "+۱٫۴۲ و " + L + "+۰٫۷۷)؛ هر سه بذر جلوتر"
    edit_row("جدول (۴-۱۵)", "سومعامل در برابر بهترین",
             {2: old + "؛ در انتقال نخست نیمی از برتری از پخش بودجه"})
    edit_row("جدول (۴-۱۵)", "سومعامل در برابر نسخه",
             {2: "جلوتر در هر شش مورد؛ میانگین " + L + "+۰٫۶۵ و " + L + "+۱٫۰۳"})
    rep("پرسش سوم: عامل یادگیری تقویتی که از",
        ("(۴٫۹ و ۲٫۷ درصد).",
         "(۴٫۹ و ۲٫۷ درصد). در انتقال نخست نیمی از این برتری از پخش بودجه تا پایان سال آمد؛ در برابر قاعده‌ای که "
         "بودجه را این‌گونه پخش می‌کند، برتری ۲٫۲ درصد است."))
    rep("سازوکار برتری همان بود",
        ("آن بررسی نشان داد که پخش یکنواخت‌تر بودجه سودی ندارد",
         "آن بررسی نشان داد که روی سال آموزش پخش یکنواخت‌تر بودجه سودی ندارد"),
        ("نه تنها از تخصیص ثابت بهتر.",
         "نه تنها از تخصیص ثابت بهتر. در سال آزمون ۱۴۰۳ اما نیمی از برتری از پخش بودجه تا پایان سال آمد."),
        ("اندازه برتری، حدود ۳ تا ۵ درصد،", "اندازه برتری، ۲ تا ۵ درصد بسته به انتقال و گزینه مقایسه،"))

    # ================= د۱۲۵: intervals measure episodes only =================
    rep("بازه اطمینان.",
        ("اثر این عامل به‌صورت جداگانه بررسی شد (بخش ۳-۴-۱۴).",
         "اثر این عامل به‌صورت جداگانه بررسی شد (بخش ۳-۴-۱۴). بازه سیاست‌ها نیز تنها دوره‌های ارزیابی را می‌سنجد؛ "
         "تغییر میان بذرهای عامل جداگانه گزارش شد (بخش ۴-۲-۱۰)."))
    rep("بازه‌ها در هر دو انتقال بالای صفرند؛ یعنی انتخاب سیاست",
        ("به‌طور قطعی بهتر کرد.", "به‌طور قطعی بهتر کرد. این بازه نیز تنها دوره‌های ارزیابی را می‌سنجد."),
        # ================= د۱۲۶: the calm-day rule =================
        ("حدود ۱۳٫۵ است.",
         "حدود ۱۳٫۵ است. این مجموعه «بدون اقدام» و شدت‌های ضعیف را هم دارد. در برابر قاعده روزهای کم‌باد، که به "
         "رویه کنونی محدودیت در روزهای آلوده نزدیک‌تر است، برتری ده درصد بدترین پیامدها " + L + "+۱۳٫۹ و " + L
         + "+۱۲٫۷ است. برای این دو عدد بازه حساب نشد."))

    # ================= د۱۲۷: the 28 percent =================
    rep("مقیاس اثر نیز باید درست فهمیده شود.",
        ("سقف بدون بودجه در طرح ماهانه (۲۸ درصد، پیوست ب) نشان می‌دهد که اثر بزرگ‌تر تنها با محدودیت گسترده و "
         "دائمی ممکن است،",
         "اثر بزرگ‌تر به محدودیت گسترده‌تر و طولانی‌تر نیاز دارد،"))

    # ================= د۱۲۸: reproducibility =================
    rep("تکرارپذیری:",
        ("عامل یادگیری تقویتی که با همان بذرها دوباره آموزش دید، همان بازده را داد.",
         "عامل روزانه نسخه پیشین (پیوست ب) که با همان بذر دوباره آموزش دید، تقریبا همان بازده را داد (۱۹٫۰۲ در "
         "برابر ۱۹٫۰۰). عامل نهایی دوباره آموزش داده نشد."))

    # ================= د۱۲۹: five measures =================
    rep("پرسش چهارم با جمع‌بندی نتایج شبیه‌سازی",
        ("شش معیار محاسبه شد:", "پنج معیار محاسبه شد:"),
        ("تغییر زمان سفر، تغییر مواجهه، و پایداری بین دو انتقال.",
         "تغییر زمان سفر و تغییر مواجهه. ترتیب سیاست‌ها در دو انتقال نیز مقایسه شد."))

    # ================= د۱۳۱ (main only): 4-3-4 and 4-3-5 =================
    rep("نسخه‌های پیشین عامل (پیوست ب) دو درس داشتند",
        ("از بهترین سیاست ایستا بهتر بود.",
         "از بهترین سیاست ایستا بهتر بود و فرضیه سوم تایید شد (بخش " + S_HYP + ")."))
    rep("مقایسه ریسک نشان داد",
        ("بدون شبیه‌سازی می‌کند.",
         "بدون شبیه‌سازی می‌کند و فرضیه چهارم تایید شد (بخش " + S_HYP + ")."))

# ================= د۱۳۱: 4-3-1 and 4-3-2 =================
rep("۴-۳-۱- همجوشی داده‌ها", ("پایداری بیش از برتری", "چرا برتری دیده نشد"))
rep("ایده پرسش اول این بود",
    ("یافته‌ها این ایده را تایید نکردند:",
     "یافته‌ها این ایده را تایید نکردند و فرضیه اول تایید نشد (بخش " + S_HYP + "):"))
append("بررسی‌های تکمیلی نشان دادند که بیشتر تفاوت شبکه گراف",
       " از این رو بخش نخست فرضیه دوم تنها بخشی تایید شد: برتری روی ۱۴۰۴ قطعی بود، ولی بیشتر آن از شعاع دید آمد، "
       "نه از ساختار گراف (بخش " + S_HYP + ").")
append("در طرح روزانه، باد روی یال‌ها امتیاز", " پس بخش دوم فرضیه دوم تایید نشد.")

# ================= د۱۳۰: the section on the hypotheses =================
ROWS = [
    ("اول", "تایید نشد",
     "برتری نه در دو سال توسعه قطعی بود و نه روی ۱۴۰۴ (" + L + "+۰٫۰۰۲، بازه شامل صفر)"),
    ("دوم، بخش الف", "بخشی تایید شد",
     "در دو سال توسعه برتری قطعی نبود؛ روی ۱۴۰۴ قطعی بود (" + L + "+۰٫۰۶۵)؛ بیشتر برتری از شعاع دید آمد و در "
     "برابر وقفه مکانی با همان شعاع دیده نشد"),
    ("دوم، بخش ب", "تایید نشد", "در طرح روزانه در هر دو سال عقب‌تر، با بازه شامل صفر"),
]
if MAIN:
    ROWS += [
        ("سوم", "تایید شد",
         "بازه هر دو انتقال بالای صفر (" + L + "+۱٫۴۲ و " + L + "+۰٫۷۷)؛ برتری از مواجهه آمد، نه از کاهش کربن"),
        ("چهارم", "تایید شد",
         "بازه هر دو انتقال بالای صفر (" + L + "+۱۳٫۱۶ و " + L + "+۱۲٫۰۱)؛ در برابر قاعده روزهای کم‌باد هم برتری "
         "همین اندازه است"),
    ]
INTRO = ("حکم هر فرضیه، با صورت آزمون‌پذیر آن (بخش ۱-۵) و قاعده تصمیمی که پیش از دیدن نتایج نوشته شد (بخش "
         + S_RULE + ")، در جدول (" + T_HYP + ") آمده است. «تایید نشد» یعنی شواهد کافی برای برتری به دست نیامد، نه "
         "اینکه خلاف فرضیه ثابت شد.")
AFTER_T = ("فرضیه سوم در طرح تحقیق از کاهش انتشار کربن می‌گوید. صورت آزمون‌پذیر آن بازده شبیه‌ساز است که کاهش "
           "CO₂، زمان سفر و مواجهه را با هم دارد. عامل در کاهش CO₂ از قاعده پایه خود بهتر نبود و برتری آن از مواجهه "
           "آمد (بخش ۴-۳-۴). پس آنچه تایید شد برتری در این هدف ترکیبی است، نه در کاهش کربن به تنهایی.")

S_SUM = "۴-۲-۱۰" if REV else "۴-۲-۱۲"
T_SUM = "۴-۱۱" if REV else "۴-۱۵"
h_sum = the_para(S_SUM + "- خلاصه یافته‌ها", start=True).group(0)
cap = the_para("جدول (" + T_SUM + ") خلاصه", start=True).group(0)
intro_sum = the_para("مقایسه‌های اصلی", start=True).group(0)
a = x.index("<w:tbl>", x.index(cap))
tbl = x[a:x.index("</w:tbl>", a) + len("</w:tbl>")]
rows = TR.findall(tbl)
hdr = rows[0]
body_row = next(r for r in reversed(rows[1:])
                if all(len(TEXT.findall(c)) == 1 for c in re.findall(r"<w:tc>.*?</w:tc>", r, re.S)))
tbl_head = tbl[:tbl.index("<w:tr")]

ids = [int(i) for i in re.findall(r'w:bookmarkStart w:id="(\d+)"', x)]
bid = max(ids) + 1


def with_text(p, text, bookmarks=()):
    """paragraph p with its runs replaced by one run of text (properties of its first run), and the given
    bookmarks (name) around it"""
    head = re.sub(r' w14:(?:paraId|textId)="[^"]*"', "", re.match(r"<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?", p, re.S).group(0))
    r0 = RUN.findall(p)
    r0 = next(r for r in r0 if TEXT.search(r))
    rpr = re.search(r"<w:rPr>.*?</w:rPr>", r0, re.S)
    rpr = rpr.group(0) if rpr else ""
    if isinstance(text, str):
        text = [(text, rpr)]
    runs = "".join(f'<w:r>{rp}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>' for t, rp in text)
    global bid
    bs, be = "", ""
    for name in bookmarks:
        bs += f'<w:bookmarkStart w:id="{bid}" w:name="{name}"/>'
        be = f'<w:bookmarkEnd w:id="{bid}"/>' + be
        bid += 1
    return head + bs + runs + be + "</w:p>"


hr = re.findall(r"<w:r\b[^>]*>(?:(?!</w:r>).)*?</w:r>", h_sum, re.S)
heading = with_text(h_sum, [(S_HYP + "- ", re.search(r"<w:rPr>.*?</w:rPr>", hr[0], re.S).group(0)),
                            ("بررسی فرضیه‌ها", re.search(r"<w:rPr>.*?</w:rPr>", hr[1], re.S).group(0))],
                    ["_Toc244939901"])
cr = re.findall(r"<w:r\b[^>]*>(?:(?!</w:r>).)*?</w:r>", cap, re.S)
cap_rprs = [re.search(r"<w:rPr>.*?</w:rPr>", r, re.S).group(0) for r in cr if TEXT.search(r)]
cap_head = re.match(r"<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?", cap, re.S).group(0)
caption = (cap_head + f'<w:bookmarkStart w:id="{bid}" w:name="_Reft_hypotheses"/>'
           f'<w:bookmarkStart w:id="{bid + 1}" w:name="_Toc244939902"/>'
           f'<w:r>{cap_rprs[0]}<w:t xml:space="preserve">جدول ({T_HYP})</w:t></w:r><w:bookmarkEnd w:id="{bid}"/>'
           f'<w:r>{cap_rprs[1]}<w:t xml:space="preserve"> حکم فرضیه‌های پژوهش</w:t></w:r><w:bookmarkEnd w:id="{bid + 1}"/></w:p>')
bid += 2


def fill(r, texts):
    cells = re.findall(r"<w:tc>.*?</w:tc>", r, re.S)
    assert len(cells) == len(texts) == 3
    out = r
    for c, t in zip(cells, texts):
        ts = TEXT.findall(c)
        assert len(ts) == 1, c[:200]
        out = out.replace(c, TEXT.sub(lambda m: '<w:t xml:space="preserve">' + escape(t) + "</w:t>", c), 1)
    return re.sub(r' w14:(?:paraId|textId)="[^"]*"', "", out)


table = tbl_head + fill(hdr, ("فرضیه", "حکم", "دلیل")) + "".join(fill(body_row, r) for r in ROWS) + "</w:tbl>"
block = heading + with_text(intro_sum, INTRO) + caption + table
if MAIN:
    block += with_text(intro_sum, AFTER_T)
last = the_para("پرسش دوم: شبکه گراف چندمقیاسی" if REV else "پرسش چهارم: محدودیت ملایم", start=True)
x = x[:last.end()] + block + x[last.end():]

# ================= checks =================
AFTER = "\n".join(ptext(m.group(0)) for m in body_paras())
for gone in ("پایداری بیش از برتری", "۲۸ درصد، پیوست ب", "پایداری بین دو انتقال", "حدود ۳ تا ۵ درصد"):
    assert gone not in AFTER or (REV and gone != "پایداری بیش از برتری"), gone
for new in ("بررسی فرضیه‌ها", "حکم فرضیه‌های پژوهش", "چرا برتری دیده نشد", "فرضیه اول تایید نشد"):
    assert new in AFTER, new
assert AFTER.count("تایید شد") >= (4 if MAIN else 1)
for label, new in LOG:
    print("format note:", label, "|", new)
for key, shown in FLAT:
    print("field removed:", key, "|", shown)
DOC.write_text(x, encoding="utf-8")
print("requests د۱۲۴ to د۱۳۱ applied on the", which, "file")
