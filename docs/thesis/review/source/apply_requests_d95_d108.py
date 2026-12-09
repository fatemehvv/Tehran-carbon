# -*- coding: utf-8 -*-
"""Requests د۹۵ to د۱۰۸ of the review (docs/thesis/review/requests.md), on the main thesis and on the review copy:

    python apply_requests_d95_d108.py <unpacked dir> main|review

Chapter 4 from 4-2-2 to 4-3-1 with fewer numbers in the text (د۱۰۱ to د۱۰۷, which replace the texts of د۹۵ to
د۱۰۰), the corrections of د۹۵ to د۱۰۰ that stay (table and figure captions, cells, a new row in tables 4-6 and
4-11/4-15, appendix A), the words of د۹۷, د۹۸ and د۱۰۰ («نویز», «سافت‌مکس», «بوت‌استرپ», «کورلوگرام», «بدتر
نیست», «عملاً برابر», «آستانه», «روش آماری») and 4-3-1 (د۱۰۸). Run once on a file with د۹۴ and without these
requests (it stops with an error otherwise), then tocfix_v2.py structure and pages. Paragraphs are changed in place
(morph): only the text of their runs changes, so footnotes, fields, bookmarks and equations stay. The cross
reference to table 3-3 in 4-2-2 becomes «(جدول ۳-۳)» with a new number-only bookmark (_Reft_factors_n).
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
BEFORE = "\n".join(ptext(m.group(0)) for m in body_paras())
assert "انتشار دامنه یک محدوده مرکزی در ۱۴۰۲ برابر ۴۰٫۰۳" in BEFORE, "د۱۰۱ is already applied"
assert "روش فصل سوم در مهر و آبان ۱۴۰۵" not in x, "د۹۴ is not applied"
T_SUM = "جدول (۴-۱۱) خلاصه مقایسه‌های اصلی" if REV else "جدول (۴-۱۵) خلاصه مقایسه‌های اصلی"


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


# ================= د۹۸ و د۹۷: words =================
def words(old, new):
    n = 0
    for m in reversed(list(body_paras())):
        if old in ptext(m.group(0)):
            p, k = para_sub(m.group(0), re.escape(old), new)
            n += k
            replace_para(m, p)
    return n

assert words("بسیار پرنوفه‌تر است", "نویز بسیار بیشتری دارد") == 1
assert words("نوفه", "نویز") == (1 if REV else 5)
assert words("نرم‌بیشینه", "سافت‌مکس") == 2
assert words("خودراه‌انداز", "بوت‌استرپ") == 1
assert words("همبستگی‌نگار", "کورلوگرام") == 3

# ================= د۱۰۱: 4-2-2 to 4-2-4 =================
morph("انتشار دامنه یک محدوده مرکزی در ۱۴۰۲ برابر",
      "انتشار دامنه یک محدوده مرکزی به تفکیک بخش در جدول (۴-۱) و شکل (۴-۱) آمده است. بازه صدک‌های ۵ تا ۹۵ مجموع "
      "انتشار در ۱۴۰۲ از ۳۸٫۶ تا ۴۱٫۵ و در ۱۴۰۳ از ۴۱٫۷ تا ۴۴٫۸ میلیون تن است. ساختمان‌ها بزرگ‌ترین بخش‌اند و حمل‌ونقل "
      "جاده‌ای پس از آن‌ها می‌آید. انتشار در ۱۴۰۳ بیشتر شد و بیشتر این افزایش از ساختمان‌ها بود (جدول ۴-۱)، زیرا "
      "زمستان ۱۴۰۳ سردتر بود و درجه–روز گرمایش آن بیشتر بود. انتشار دامنه دو، یعنی برق مصرفی استان، جداگانه گزارش "
      "می‌شود: ۲۲٫۰ و ۲۳٫۲ میلیون تن.")
# 4-2-2, paragraph 2: the field «جدول (۳-۳)» becomes «(جدول » + a number-only field + «)»
cap = the_para("جدول (۳-۳) پارامترهای سطح اول سیاهه انتشار", start=True)
cp = cap.group(0)
bid = max(int(i) for i in re.findall(r'w:bookmarkStart w:id="(\d+)"', x)) + 1
old_run = re.search(r"<w:r>(<w:rPr>(?:(?!</w:r>).)*?</w:rPr>)?<w:t xml:space=\"preserve\">جدول \(۳-۳\)</w:t></w:r>", cp, re.S)
assert old_run, "caption of table 3-3"
rp = old_run.group(1) or ""
newcap = (cp[:old_run.start()] + f'<w:r>{rp}<w:t xml:space="preserve">جدول (</w:t></w:r>'
          f'<w:bookmarkStart w:id="{bid}" w:name="_Reft_factors_n"/><w:r>{rp}<w:t>۳-۳</w:t></w:r>'
          f'<w:bookmarkEnd w:id="{bid}"/><w:r>{rp}<w:t>)</w:t></w:r>' + cp[old_run.end():])
replace_para(cap, newcap)
m = the_para("سیاهه با سیاهه پایین‌به‌بالای شهبازی", start=True)
p = m.group(0)
f = [g for g in FIELD.finditer(p) if "REF _Reft_factors " in g.group(0)]
assert len(f) == 1
rpr = re.search(r"<w:rPr>.*?</w:rPr>", f[0].group(0), re.S)
p = p[:f[0].start()] + run("⟦T33⟧").replace(RPR, rpr.group(0) if rpr else RPR) + p[f[0].end():]
replace_para(m, p)
morph("سیاهه با سیاهه پایین‌به‌بالای شهبازی",
      "سیاهه با سیاهه پایین‌به‌بالای شهبازی و همکاران برای سال ۱۳۹۶ [۱۸] مقایسه شد (جدول ۴-۱). انتشار ساختمان‌ها و "
      "حمل‌ونقل جاده‌ای در ۱۴۰۲ تنها ۴٫۱ و ۳٫۱ درصد بیشتر از برآورد ۱۳۹۶ آن پژوهش است. داده‌های دو سیاهه جدا هستند، "
      "جز انتشار گازوئیل سایر وسایل نقلیه سنگین که از همان پژوهش گرفته شده است (جدول ⟦T33⟧). صنعت و نیروگاه در این "
      "پژوهش کمترند و دلیل اصلی آن تفاوت تعریف است: آن سیاهه CO₂ تولید سیمان و سوخت مایع صنایع را هم در بر دارد، در "
      "حالی که این سیاهه تنها گاز مصرفی صنایع را می‌شمارد؛ و دامنه آن نیروگاه منتظر قائم در غرب تهران را هم می‌پوشاند "
      "که بیرون از محدوده مرکزی این پژوهش است.")
insert_ref("⟦T33⟧", "_Reft_factors_n", "۳-۳")
morph("جدول (۴-۱) مقایسه سطح اول سیاهه با سیاهه شهبازی",
      "جدول (۴-۱) مقایسه سطح اول سیاهه با سیاهه شهبازی و همکاران (میلیون تن CO₂؛ جمع، میانه مجموع بخش‌ها در "
      "شبیه‌سازی است)")
morph("در ۱۴۰۳، محصول ادیاک برای ۲۲ منطقه",
      "در ۱۴۰۳، محصول ادیاک برای ۲۲ منطقه شهرداری ۳۰٫۳ میلیون تن و سطح دوم این پژوهش ۳۳٫۶ میلیون تن می‌دهد؛ یعنی "
      "برآورد ادیاک ۹٫۸ درصد کمتر است. از فروردین تا آذر ۱۴۰۳، الگوی ماهانه انتشار این پژوهش با ادگار همبستگی ۰٫۹۷ و "
      "با ادیاک همبستگی " + L + "-۰٫۶۸ دارد؛ یعنی الگوی ماهانه ادیاک با دو سیاهه دیگر همخوان نیست.")
morph("نتایج مدل ترافیک و تخصیص مکانی انتشار در سطح دوم",
      "نتایج مدل ترافیک و تخصیص سطح دوم در جدول (۴-۲) آمده است. در ماتریس سفر ۱۴۰۳، میانگین طول سفر ۹٫۴ کیلومتر بود "
      "و ۲۲ درصد سفرها درون همان منطقه انجام شد؛ خودروی شخصی بیشترین سهم سفرها را داشت.")
morph("واسنجی، سرعت مدل را به‌طور میانگین",
      "واسنجی، سرعت مدل را به‌طور میانگین به سرعت گزارش‌شده مناطق نزدیک کرد، ولی سرعت تک‌تک مناطق فاصله زیادی با آمار "
      "دارد و ترتیب مناطق تنها تا حدی همخوان است (جدول ۴-۲). سرعت مدل در مناطق شمالی و هسته تجاری کمتر از آمار است و "
      "در مناطق جنوبی بیشتر. این خطا با شبکه ساده‌شده و ناحیه‌بندی درشت سازگار است. نسبت بستار در جدول (۴-۲) نشان "
      "می‌دهد که سفرهای ماتریس بیش از نیمی از سوخت سبک فروخته‌شده در محدوده مرکزی را مصرف می‌کنند؛ انتشار باقی‌مانده "
      "به‌صورت ترافیک زمینه، بر پایه ظرفیت و طول معابر و ضریب مصرف سوخت، روی شبکه پخش شد.")
morph("حدود ۹۵ درصد کانون‌ها در دو بلوک از ۱۲ بلوک",
      "بیشتر کانون‌ها در دو بلوک از ۱۲ بلوک قرار دارند و به همین دلیل بازه‌های اطمینان جدول (۴-۳) گسترده‌اند. درصد "
      "انتشار حمل‌ونقل جاده‌ای و ساختمان در کانون‌ها نزدیک به هم است، و اختلاف این دو در هر دو سال کمتر از دو واحد "
      "درصد است و بازه آن صفر را در بر می‌گیرد. سهم صنعت و نیروگاه در کانون‌ها بسیار کمتر است.")
morph("با پهنای هموارسازی ۱۲ کیلومتر، که بهترین برازش را داد",
      "با پهنای هموارسازی ۱۲ کیلومتر، که بهترین برازش را داد، اختلاف ضریب رگرسیون حمل‌ونقل جاده‌ای و ساختمان نیز در "
      "هر دو سال بازه‌ای داشت که صفر را در بر می‌گرفت. بنابراین بر اساس معیار از پیش نوشته‌شده در فصل سوم، شواهدی به "
      "دست نیامد که کانون‌های NO₂ انتشار ساختمان‌ها را کمتر از حمل‌ونقل جاده‌ای نشان دهند. این نتیجه نبود چنین اثری را "
      "ثابت نمی‌کند: لایه‌های این دو بخش پس از هموارسازی تقریباً یکسان می‌شوند (پیوست الف-۲)، و با چنین شباهتی رگرسیون "
      "این دو بخش را به‌خوبی از هم جدا نمی‌کند.")
morph("کانون‌های NO₂ در ۱۴۰۲ و ۱۴۰۳ به ترتیب ۲۷٫۶ و ۲۸٫۲",
      "کانون‌های NO₂ در ۱۴۰۲ و ۱۴۰۳ به ترتیب ۲۷٫۶ و ۲۸٫۲ درصد CO₂ سلول‌های دامنه را در بر گرفتند، در حالی که ۱۰ درصد "
      "سلول‌هایی که بر اساس خود سیاهه بیشترین انتشار را دارند، ۴۵٫۵ و ۴۴٫۷ درصد را در بر می‌گیرند؛ پس کانون‌های NO₂ "
      "تنها بخشی از کانون‌های انتشار CO₂ را می‌پوشانند.")

# ================= د۱۰۲ (و د۹۵): 4-2-5 =================
P1 = ("امتیاز سطح زیر منحنی دقت–بازیابی هر ۲۱ ترکیب حوزه‌های ورودی و شیوه‌های همجوشی در شکل (۴-۲) آمده است. "
      "شاخه زمینه در همه این مدل‌ها هست؛ از این رو «تک‌حوزه» مدلی است که جز زمینه تنها یکی از حوزه‌های ترافیک، انرژی "
      "یا آلودگی را دارد. این معیار برای حدس تصادفی ۰٫۱۰ و برای پیش‌بینی کامل یک است. امتیاز همه ۲۱ مدل میان ۰٫۵ و "
      "۰٫۸ بود، یعنی چندین برابر حدس تصادفی. بهترین مدل از سالی به سال دیگر عوض شد، ولی همجوشی دروازه‌ای سه حوزه در "
      "هر دو سال در میان سه مدل برتر بود و حداکثر ۰٫۰۲۱ با بهترین مدل همان سال فاصله داشت.")
morph("امتیاز سطح زیر منحنی دقت–بازیابی هر ۲۱ ترکیب", P1)
para_after(P1,
           "همجوشی دروازه‌ای در ۱۰ مورد از ۱۴ مورد، یعنی هفت ترکیب حوزه در دو سال، بهترین شیوه همجوشی بود و در بقیه "
           "همجوشی زودهنگام. مدل سه‌حوزه از هر سه گزینه مقایسه بالاتر بود: مدل فقط با شاخه زمینه ۰٫۵۸۰ و ۰٫۵۷۹، تقویت "
           "گرادیانی روی همان ویژگی‌ها در هر دو سال زیر ۰٫۶۵ ماند و عملگر فیزیکی ۰٫۳۴۵ و ۰٫۳۵۱ گرفت. افزودن NO₂ و NOx "
           "ایستگاه‌ها به CO در شاخه آلودگی امتیاز را بالا نبرد؛ یعنی افزودن خود آلاینده هدف از ایستگاه‌ها کمکی نکرد.",
           start=False)
morph("مقایسه همجوشی سه حوزه با بهترین تک‌حوزه در جدول",
      "مقایسه همجوشی سه حوزه با بهترین تک‌حوزه در جدول (۴-۴) آمده است. گزینه مقایسه، تک‌حوزه‌ای است که میانگین "
      "امتیازش در دو سال بیشترین است، یعنی همجوشی دروازه‌ای با حوزه انرژی. این گزینه پس از دیدن نتایج انتخاب شد و از "
      "این رو مقایسه برای همجوشی سخت‌گیرانه است. در ۱۴۰۳ حوزه آلودگی به‌تنهایی اندکی بهتر از انرژی بود، ولی اختلاف "
      "همجوشی با آن تقریباً همان اختلاف با انرژی است.")
morph("فقط انرژی", "تک‌حوزه انرژی", whole=True, after="جدول (۴-۴) مقایسه همجوشی سه حوزه")
morph("اختلاف در سه آزمون از چهار آزمون مثبت است",
      "در اعتبارسنجی بلوکی، همجوشی سه حوزه در ۱۴۰۲ عقب‌تر و در ۱۴۰۳ جلوتر از تک‌حوزه انرژی بود، و بازه هر دو سال صفر "
      "را در بر گرفت؛ در هر دو انتقال زمانی نیز همجوشی جلوتر بود (جدول ۴-۴). بنابراین بر اساس قاعده فصل سوم، برتری "
      "همجوشی سه حوزه در دو سال توسعه قطعی نبود؛ ولی در سه آزمون از چهار، جهت اختلاف به سود همجوشی بود و تنها اختلاف "
      "منفی کوچک بود.")

# ================= د۱۰۳ (و د۹۶): 4-2-6 =================
morph("امتیاز همه مدل‌ها در شکل (۴-۳) آمده است",
      "امتیاز همه مدل‌ها در شکل (۴-۳) آمده است؛ نقطه‌های سبز این شکل به ارزیابی سال ۱۴۰۴ مربوط‌اند که در بخش ۴-۲-۸ "
      "گزارش می‌شود. در اعتبارسنجی بلوکی، شبکه گراف سه‌لایه در هر دو سال از همه مدل‌های سنتی بالاتر بود؛ مقایسه آن با "
      "بهترین مدل سنتی، یعنی وقفه مکانی با تقویت گرادیانی، در جدول (۴-۵) آمده است. پرسپترون چندلایه، یعنی همان شبکه "
      "بدون گراف، تنها ۰٫۴۷۴ و ۰٫۴۴۷ گرفت؛ یعنی گراف امتیاز را ۰٫۲۹۵ و ۰٫۳۸۳ بالا برد. عملگر فیزیکی ۰٫۳۴۵ و ۰٫۳۵۱ "
      "گرفت. در انتقال زمانی، شبکه گراف در هر دو جهت از نقشه ماندگاری، یعنی نقشه مشاهده‌شده همان ماه در سال دیگر، "
      "بالاتر بود.")
morph("شکل (۴-۳) امتیاز مدل گراف و مدل‌های سنتی",
      "شکل (۴-۳) امتیاز مدل گراف و مدل‌های سنتی در دو سال توسعه و سال کنارگذاشته ۱۴۰۴؛ خط‌چین امتیاز حدس تصادفی است")
morph("اختلاف در هر دو سال به سود شبکه گراف است",
      "در اعتبارسنجی بلوکی، شبکه گراف در هر دو سال از مدل وقفه مکانی جلوتر بود، ولی مرز پایین بازه در هر دو سال اندکی "
      "زیر صفر بود. در انتقال از ۱۴۰۲ به ۱۴۰۳ شبکه گراف و در جهت معکوس مدل وقفه مکانی جلوتر بود. بنابراین بر اساس "
      "قاعده فصل سوم، برتری شبکه گراف بر بهترین مدل سنتی در طرح ماهانه دو سال توسعه قطعی نبود. اختلاف‌های جدول از "
      "امتیازهای گردنشده حساب شده‌اند.")
morph("اثر تعداد لایه‌ها در شکل (۴-۴) آمده است",
      "اثر تعداد لایه‌ها در شکل (۴-۴) آمده است. با افزایش لایه‌ها از یک به چهار، امتیاز در ۱۴۰۲ از ۰٫۶۷۹ به ۰٫۷۹۳ و "
      "در ۱۴۰۳ از ۰٫۶۷۴ به ۰٫۸۵۹ رسید. نتایج دیگر تحلیل‌های ثانویه در جدول (۴-۶) آمده است. با تقسیم تصادفی داده، "
      "امتیاز همه مدل‌ها بالا رفت و ترتیبشان هم برگشت: وقفه مکانی با تقویت گرادیانی از شبکه گراف جلو افتاد.")
morph("شکل (۴-۴) اثر تعداد لایه‌های شبکه گراف",
      "شکل (۴-۴) اثر تعداد لایه‌های شبکه گراف (شعاع دید) بر امتیاز مدل؛ خط‌های نقطه‌چین امتیاز وقفه مکانی با تقویت "
      "گرادیانی است")
T46 = "جدول (۴-۶) تحلیل‌های ثانویه پرسش دوم"
for old, new in [("گراف چندمقیاسی سه‌لایه (مدل اصلی)", "شبکه گراف چندمقیاسی سه‌لایه (مدل اصلی)"),
                 ("گراف تک‌مقیاس (فقط همسایه مجاور)", "شبکه گراف تک‌مقیاسی (فقط سلول‌های مجاور)"),
                 ("مدل اصلی با تقسیم تصادفی داده", "مدل اصلی با تقسیم تصادفی داده‌ها"),
                 ("پرسپترون چندلایه با تقسیم تصادفی داده", "پرسپترون چندلایه با تقسیم تصادفی داده‌ها")]:
    morph(old, new, whole=True, after=T46)
edit_row(T46, "مدل اصلی با تقسیم تصادفی داده‌ها",
         {0: "وقفه مکانی با تقویت گرادیانی با تقسیم تصادفی داده‌ها", 1: "۰٫۹۵۸", 2: "۰٫۹۶۱"}, copy_after=True)
morph(T46, "جدول (۴-۶) نتایج تحلیل‌های ثانویه پرسش دوم (امتیاز سطح زیر منحنی دقت–بازیابی)")
morph("پاسخ مدل به کاهش انتشار.",
      "پاسخ مدل به کاهش انتشار. مدل نهایی با همه سلول‌های دامنه برچسب در هر دو سال آموزش دید و با ورودی‌های سال ۱۴۰۳ "
      "آزموده شد. برای هر یک از ۲۲ منطقه، سناریوی جداگانه‌ای با کاهش ۳۰ درصدی انتشار همان منطقه ساخته شد. در هر ۲۲ "
      "سناریو، مقدار پیش‌بینی‌شده درون همان منطقه نسبت به بقیه دامنه پایین آمد، و در میانه مناطق اثر در ۲ کیلومتری "
      "مرز منطقه به کمتر از نصف رسید؛ یعنی پاسخ مدل در جهت درست و محلی بود. در آزمون سوم، ۱۰ درصد کل انتشار یک بار "
      "به‌صورت یکنواخت و یک بار تنها در چهار منطقه با بیشترین مقدار پیش‌بینی‌شده کم شد. کاهش هدفمند شاخص تمایز کانون "
      "را ۰٫۰۰۹۵ پایین آورد و کاهش یکنواخت آن را ۰٫۰۰۳۳ بالا برد. در مقابل، مواجهه جمعیت با کاهش یکنواخت ۰٫۵۶ واحد "
      "درصد کم شد و با کاهش هدفمند ۰٫۰۵ واحد درصد بالا رفت.")
morph("مقایسه در سطح منطقه.",
      "مقایسه در سطح منطقه. ضریب کاپای وزنی میان رده‌بندی سه‌سطحی مناطق بر اساس مدل گراف و رده‌بندی بر اساس NO₂ "
      "مشاهده‌شده در ۱۴۰۲ و ۱۴۰۳ به ترتیب ۰٫۷۰ و ۰٫۵۹ بود. این توافق در ۱۴۰۲ از بهترین مدل سنتی بیشتر و در ۱۴۰۳ با آن "
      "برابر بود، و در هر دو سال از رده‌بندی بر پایه CO₂ خود سیاهه بیشتر بود. ضریب میان مدل گراف و رده‌بندی ترکیب "
      "شواهد دمپستر–شفر [۴۱] ۰٫۴۴ و ۰٫۴۶ بود، که از توافق خود NO₂ مشاهده‌شده با همان رده‌بندی کمتر نیست.")

# ================= د۱۰۴ (و د۹۷): 4-2-7 =================
morph("نتایج طرح روزانه در جدول (۴-۷) آمده است",
      "نتایج طرح روزانه در جدول (۴-۷) آمده است. امتیاز هر روز جداگانه حساب شد و روی روزهای دارای داده معتبر (بخش "
      "۴-۲-۱) میانگین گرفته شد. همان‌طور که از پیش انتظار می‌رفت، امتیازها از طرح ماهانه کمترند، چون هدف روزانه با "
      "یک گذر ماهواره در روز نویز بسیار بیشتری دارد؛ با این حال بهترین مدل‌ها بیش از چهار برابر حدس تصادفی امتیاز "
      "گرفتند.")
T47 = "جدول (۴-۷) امتیاز مدل‌ها در طرح روزانه"
edit_row(T47, "تقویت گرادیانی / حداقل مربعات (خود سلول)", {3: "۰٫۴۲۶ / ۰٫۳۷۸", 4: "۰٫۴۲۸ / ۰٫۳۷۱"})
morph(T47, "جدول (۴-۷) امتیاز سطح زیر منحنی دقت–بازیابی مدل‌ها در طرح روزانه (حدس تصادفی ۰٫۱۰)")
P2 = ("در اعتبارسنجی بلوکی، امتیاز شبکه توجه گراف با باد در هر دو سال اندکی کمتر از بهترین مدل سنتی، یعنی وقفه "
      "مکانی با حداقل مربعات، بود و بازه اختلاف در هر دو سال صفر را در بر گرفت (شکل ۴-۶). در انتقال از ۱۴۰۲ به ۱۴۰۳ "
      "همین مدل سنتی و در جهت معکوس شبکه گراف جلوتر بود. بنابراین بر اساس قاعده فصل سوم، در طرح روزانه برتری شبکه "
      "گراف با باد بر بهترین مدل سنتی دیده نشد. با این حال، شبکه گراف با باد بهترین مدل عصبی بود و فاصله‌اش با بهترین "
      "مدل سنتی در هیچ آزمونی از ۰٫۰۵ بیشتر نشد.")
morph("اختلاف مدل پیشنهادی با بهترین مدل سنتی (وقفه مکانی با حداقل مربعات)", P2)
para_after(P2,
           "دو تحلیل ثانویه از پیش تعیین‌شده نیز انجام شد. گراف در طرح روزانه هم سهم بزرگی داشت: شبکه توجه گراف بدون "
           "باد در هر چهار آزمون بسیار بالاتر از پرسپترون چندلایه، یعنی همان شبکه بدون گراف، بود. باد روی یال‌ها امتیاز "
           "شبکه توجه گراف را در هر چهار آزمون بالا برد، در اعتبارسنجی بلوکی اندکی و در انتقال‌ها بیشتر (جدول ۴-۷).",
           start=False)

# ================= د۱۰۵ (و د۹۹): 4-2-8 =================
morph("در اجرای آزمایشی طرح با داده توسعه",
      "در اجرای آزمایشی طرح با داده توسعه، شبکه گراف پنج‌لایه با میانگین امتیاز ۰٫۷۹۹ بهترین مدل عصبی و جنگل تصادفی با "
      "وقفه مکانی با میانگین ۰٫۷۴۱ بهترین مدل سنتی بود؛ این دو، مدل پیشنهادی و گزینه مقایسه پرسش دوم شدند. برای پرسش "
      "اول، شبکه گراف چهارلایه با سه حوزه در برابر همان شبکه فقط با حوزه انرژی قرار گرفت که در اجرای آزمایشی بهترین "
      "تک‌حوزه بود. این انتخاب‌ها پیش از آموزش یا سنجش هر مدلی روی داده ۱۴۰۴ ثبت شدند؛ فایل‌های ۱۴۰۴ تا آن زمان تنها "
      "برای کنترل سلامت داده باز شده بودند. امتیاز همه مدل‌ها روی ۱۴۰۴ در جدول (۴-۸) و نتیجه مقایسه‌ها در جدول (۴-۹) "
      "آمده است. امتیاز شبکه گراف پنج‌لایه روی ۱۴۰۴ تنها ۰٫۰۱۷ کمتر از میانگین آن در اجرای آزمایشی بود، با آنکه "
      "ورودی‌های سیاهه و ترافیک ۱۴۰۴ همان ۱۴۰۳ بودند؛ یعنی مدل در سال تازه افت چندانی نداشت.")
morph("هم‌سطح؛ برتری قطعی نیست", "برتری قطعی نیست", whole=True, after="جدول (۴-۹) نتیجه مقایسه‌ها روی سال ۱۴۰۴")
morph("بنابراین روی سالی که هیچ مدلی ندیده بود",
      "بنابراین روی سالی که هیچ مدلی ندیده بود، شبکه گراف پنج‌لایه با بازه‌ای کاملاً بالای صفر از گزینه مقایسه از پیش "
      "تعیین‌شده بهتر بود (جدول ۴-۹). این برتری در برابر بهترین مدل سنتی روی خود ۱۴۰۴، یعنی وقفه مکانی با حداقل "
      "مربعات، هم برقرار ماند، با آنکه آن مدل پس از دیدن نتایج انتخاب شد و مقایسه به سود آن بود. نقش شعاع دید در این "
      "برتری در بخش ۴-۲-۹ بررسی می‌شود. همجوشی سه حوزه بالاترین امتیاز ۱۴۰۴ را گرفت، برابر با شبکه فقط ترافیک (جدول "
      "۴-۸)، ولی بازه اختلافش با گزینه مقایسه، یعنی حوزه انرژی تنها، صفر را در بر گرفت؛ پس برتری آن قطعی نیست. نقشه "
      "میانگین سالانه مشاهده و پیش‌بینی و هم‌پوشانی کانون‌ها در شکل (۴-۵) آمده است: از ۱۰ درصد سلول‌هایی که بیشترین "
      "میانگین سالانه NO₂ مشاهده‌شده را داشتند، ۸۰ درصد در ۱۰ درصد بالای نقشه پیش‌بینی شبکه گراف هم قرار گرفتند. همه "
      "مقایسه‌های پرسش‌های اول و دوم، همراه با بازه اطمینان، در شکل (۴-۶) کنار هم آمده است.")

# ================= د۱۰۶ (و د۱۰۰): 4-2-9 =================
morph("این بخش نتایج بررسی‌های تکمیلی بخش ۳-۴-۱۴",
      "این بخش نتایج بررسی‌های تکمیلی بخش ۳-۴-۱۴ را گزارش می‌کند. مدل‌های عصبی این بخش با پنج بذر دوباره آموزش دیدند، "
      "و لایه ایستگاه‌های پایش در هر دور اعتبارسنجی تنها از ایستگاه‌هایی ساخته شد که بیش از ۲ کیلومتر از بلوک آزمون "
      "فاصله دارند (لایه بدون نشت)؛ از این رو امتیازهای آن‌ها اندکی با بخش‌های ۴-۲-۵ تا ۴-۲-۸، که با سه بذر به دست "
      "آمده‌اند، فرق دارد. معیار اصلی این بخش همبستگی رتبه‌ای اسپیرمن است و امتیاز کانون، یعنی سطح زیر منحنی "
      "دقت–بازیابی، کنار آن آمده است. جزئیات روش، آزمون‌های آماری و همه عددهای این بخش در پیوست الف آمده است.")
morph("ویژگی‌های هدف. الگوی ماهانه هدف بسیار هموار است و",
      "ویژگی‌های هدف. الگوی ماهانه هدف بسیار هموار است و تا ۲۴ کیلومتر همبستگی دارد؛ از این رو، با وجود ۲۴۳۶ سلول، "
      "اندازه نمونه مؤثر آن در هر دو سال توسعه تنها ۴٫۹ است. یعنی داده شواهد مستقل کمی دارد و هر مقایسه بازه‌ای "
      "گسترده دارد. هدف به پالایش ابر حساس نیست و الگوی ستون NO₂ را نشان می‌دهد، نه غلظت سطحی در مقیاس خیابان "
      "(پیوست الف-۲).")
morph("مهارت بر حسب شعاع دید. شکل (۴-۷)",
      "مهارت بر حسب شعاع دید. شکل (۴-۷) و جدول (۴-۱۰) مهارت مدل‌ها را بر حسب شعاع دید نشان می‌دهند. الگو برای هر سه "
      "مدل سنتی و در هر دو سال یکسان است: مدل‌هایی که تنها خود سلول را می‌بینند مهارت کمتری دارند، با شعاع ۱۲٫۶ "
      "کیلومتر همبستگی همه مدل‌های وقفه مکانی از ۰٫۹ می‌گذرد، و پس از آن منحنی‌ها تخت می‌شوند. پس بیشتر افزایش مهارت "
      "پیش از برد همبستگی هدف رخ می‌دهد و دیدن دورتر از آن سود کمی دارد.")
T410 = "جدول (۴-۱۰) مهارت مدل‌ها بر حسب شعاع دید"
for old, new in [("پرسپترون چندلایه (میانگین پنج بذر)", "پرسپترون چندلایه (میانگین پیش‌بینی‌های پنج بذر)"),
                 ("شبکه گراف سه‌لایه (میانگین پنج بذر)", "شبکه گراف سه‌لایه (میانگین پیش‌بینی‌های پنج بذر)"),
                 ("شبکه گراف سه‌لایه (میانگین تک‌بذرها)", "شبکه گراف سه‌لایه (میانگین امتیازهای پنج بذر)")]:
    morph(old, new, whole=True, after=T410)
morph("مقایسه با شعاع برابر. در شعاع دقیقاً برابر، یعنی ۲۲٫۷ کیلومتر، میانگین تک‌بذرهای شبکه گراف تنها ۰٫۰۰۷ "
      "(۱۴۰۲) و ۰٫۰۰۸ (۱۴۰۳) در همبستگی رتبه‌ای از بهترین مدل وقفه مکانی جلوتر است. این",
      "مقایسه با شعاع برابر. در برابر مدل‌های وقفه مکانی طرح اصلی، با شعاع ۱۲٫۶ کیلومتر، شبکه گراف سه‌لایه در هر دو "
      "سال و هر دو معیار جلوتر بود. آمار ویژه بلوک‌های کم هم این برتری را پشتیبانی کرد: در امتیاز کانون بازه جک‌نایف و "
      "در همبستگی رتبه‌ای آزمون جایگشت پس از تعدیل هولم (جدول الف-۱). ولی وقتی پنجره‌های مدل وقفه مکانی تا شعاع شبکه "
      "گراف، یعنی ۲۲٫۷ کیلومتر، بزرگ شد، اختلاف همبستگی رتبه‌ای از آستانه ۰٫۰۲، یعنی اختلافی که از پیش بی‌اهمیت "
      "تعریف شده بود، کمتر شد. در امتیاز کانون هم شبکه گراف در ۱۴۰۲ پایین‌تر و در ۱۴۰۳ بالاتر از بهترین مدل وقفه "
      "مکانی با همان شعاع بود، در حد نوسان بذرها (جدول ۴-۱۰). پس بیشتر مزیت شبکه گراف بر طرح اصلی از شعاع دید "
      "بزرگ‌تر آن می‌آید: شبکه گراف این شعاع را با سه لایه به دست می‌آورد، و مدل سنتی تنها وقتی به آن رسید که "
      "پنجره‌هایش پس از دیدن نتایج بزرگ شد.")
morph("سال ۱۴۰۴. روی سال ندیده ۱۴۰۴ همین الگو",
      "سال ۱۴۰۴. روی سال ندیده ۱۴۰۴ همین الگو تکرار شد. شبکه گراف پنج‌لایه از گزینه مقایسه از پیش تعیین‌شده جلوتر بود، "
      "و در اجرای دوباره با پنج بذر و لایه بدون نشت هم بازه جک‌نایف اختلاف در هر دو معیار بالای صفر ماند، هرچند پس از "
      "تعدیل هولم قطعی نیست. ولی یک رگرسیون حداقل مربعات ساده با وقفه مکانی و شعاع ۲۲٫۷ کیلومتر به شبکه گراف رسید و "
      "اختلاف دو مدل در هر دو معیار کمتر از ۰٫۰۰۵ بود (پیوست الف-۲). این مدل پس از دیدن نتایج انتخاب شد؛ پس این مقایسه "
      "به سود آن است و تنها نقش تکمیلی دارد.")
morph("یافته‌های دیگر.",
      "یافته‌های دیگر. میانگین‌گیری پنج بذر امتیاز کانون شبکه عصبی را بالا می‌برد، امتیازی که مدل‌های سنتی قطعی "
      "ندارند. روش آماری هم اثر دارد: برتری قطعی ۱۴۰۴ در بخش ۴-۲-۸ با بوت‌استرپ بلوکی به دست آمد، ولی با آمار ویژه "
      "بلوک‌های کم بازه صفر را در بر می‌گیرد و تنها می‌توان گفت شبکه گراف بیش از آستانه ۰٫۰۲ بدتر نیست. در پرسش اول، با "
      "پنج بذر، همجوشی سه حوزه در امتیاز کانون در حد نوسان بذرها جلوتر و در همبستگی رتبه‌ای در هر پنج بذر عقب‌تر از "
      "حوزه انرژی بود، و روی ۱۴۰۴ دو مدل عملاً برابر بودند. عملگر فیزیکی با بهره جدا برای هر بخش بسیار بهتر از عملگر "
      "طرح اصلی شد، ولی از مدل‌های وقفه مکانی پایین‌تر ماند. حذف نشت لایه ایستگاه‌ها هم مهارت را پایین نیاورد (پیوست "
      "الف-۲).")

# ================= د۱۰۷: 4-2-10 (main: 4-2-12) =================
if REV:
    m = the_para("پاسخ کوتاه هر پرسش", start=True)
    head = para_head(m.group(0))
    c = the_para(T_SUM, start=True)
    x = (x[:c.start()] + head + run("مقایسه‌های اصلی پرسش‌های اول و دوم و نتیجه هر کدام در جدول (۴-۱۱) کنار هم "
                                    "آمده‌اند و پس از آن، پاسخ کوتاه هر پرسش آمده است.") + "</w:p>" + x[c.start():])
edit_row(T_SUM, "اولهمان مقایسه روی سال ۱۴۰۴", {2: L + "+۰٫۰۰۲؛ بازه شامل صفر؛ برتری قطعی نیست"})
edit_row(T_SUM, "دومشبکه گراف با باد در برابر بهترین مدل سنتی، روزانه",
         {2: "در هر دو سال عقب‌تر؛ بازه‌ها شامل صفر؛ برتری دیده نشد"})
edit_row(T_SUM, "دومهمان، در برابر بهترین مدل سنتی ۱۴۰۴",
         {1: "شبکه گراف در برابر وقفه مکانی طرح اصلی با آمار ویژه بلوک‌های کم، ۱۴۰۲ و ۱۴۰۳ (بررسی تکمیلی)",
          2: "جلوتر در هر دو سال و هر دو معیار؛ پشتیبانی با جک‌نایف در امتیاز کانون و با آزمون جایگشت پس از تعدیل "
             "هولم در اسپیرمن"}, copy_after=True)
edit_row(T_SUM, "دومشبکه گراف در برابر وقفه مکانی با همان شعاع دید",
         {2: "اختلاف اسپیرمن کمتر از آستانه ۰٫۰۲؛ بهتر نیست"})
edit_row(T_SUM, "دومشبکه گراف پنج‌لایه در برابر حداقل مربعات",
         {1: "شبکه گراف پنج‌لایه در برابر حداقل مربعات با پنجره ۲۲٫۷ کیلومتری روی ۱۴۰۴ (بررسی تکمیلی)",
          2: L + "+۰٫۰۰۴ اسپیرمن و " + L + "-۰٫۰۰۳ امتیاز کانون؛ بهتر نیست"})
edit_row(T_SUM, "دوممقایسه از پیش تعیین‌شده ۱۴۰۴ با آمار ویژه",
         {2: "بدتر نیست، ولی بهتر بودن قطعی نیست (احتمال ۰٫۱۰)؛ در اجرای پنج‌بذری بازه جک‌نایف بالای صفر، پیش از "
             "تعدیل هولم"})
edit_row(T_SUM, "اولهمجوشی سه حوزه در برابر فقط انرژی با پنج بذر",
         {2: "امتیاز کانون بدتر نیست؛ اسپیرمن در هر پنج بذر عقب‌تر"})
morph("پرسش اول: همجوشی دروازه‌ای بهترین شیوه همجوشی بود",
      "پرسش اول: همجوشی دروازه‌ای بهترین شیوه همجوشی بود و همجوشی سه حوزه در هر سه سال در میان بهترین مدل‌ها ماند، "
      "ولی در هیچ آزمونی به‌طور قطعی از بهترین تک‌حوزه بهتر نبود؛ مزیت آن پایداری است، نه دقت بیشتر.")
morph("پرسش دوم: شبکه گراف چندمقیاس با سه تا پنج لایه",
      "پرسش دوم: شبکه گراف چندمقیاسی با سه تا پنج لایه کانون‌های احتراق را با دقت بالا شناسایی کرد: امتیاز کانون آن "
      "در هر سه سال بالای ۰٫۷۶ بود، در برابر ۰٫۱۰ برای حدس تصادفی، و روی سال ندیده ۱۴۰۴، ۸۰ درصد سلول‌های کانون "
      "مشاهده‌شده را یافت. این مدل از مدل‌های سنتی طرح اصلی بهتر بود و روی ۱۴۰۴ این برتری بر پایه قاعده فصل سوم قطعی "
      "بود؛ ولی بیشتر این برتری از شعاع دید بزرگ‌تر آن آمد، و اختلاف آن با مدل وقفه مکانی با همان شعاع از آستانه "
      "بی‌اهمیت ۰٫۰۲ کمتر شد.")

# ================= د۱۰۸: 4-3-1 =================
morph("ایده پرسش اول این بود",
      "ایده پرسش اول این بود که ادغام سه حوزه، الگوی احتراق را بهتر از هر حوزه تنها پیش‌بینی کند. یافته‌ها این ایده را "
      "تأیید نکردند: برتری همجوشی نه در دو سال توسعه قطعی بود و نه روی ۱۴۰۴، که در آن تنها اندکی جلوتر بود؛ و در "
      "بررسی تکمیلی با پنج بذر، همجوشی در امتیاز کانون تنها در حد نوسان بذرها جلوتر و در همبستگی رتبه‌ای در هر پنج بذر "
      "عقب‌تر بود (بخش ۴-۲-۹). سه دلیل این نتیجه را توضیح می‌دهد.")
morph("دلیل نخست، کمبود مشاهدات مستقل است",
      "دلیل نخست، کمبود مشاهدات مستقل است. هر پیکسل تروپومی از سلول‌های شبکه بسیار بزرگ‌تر است و الگوی ماهانه NO₂ تا "
      "۲۴ کیلومتر همبستگی دارد؛ از این رو با وجود ۲۴۳۶ سلول، اندازه نمونه مؤثر هدف تنها ۴٫۹ است [۴۲] و بازه‌های "
      "اطمینان ناگزیر گسترده‌اند (بخش ۴-۲-۹). به همین دلیل در ۱۴۰۳، با آنکه همجوشی با اختلاف بزرگی جلوتر بود، مرز "
      "پایین بازه اختلاف باز هم اندکی زیر صفر بود (جدول ۴-۴).")
morph("دلیل دوم، همپوشانی اطلاعات حوزه‌ها است",
      "دلیل دوم، همپوشانی اطلاعات حوزه‌ها است. انتشار ساختمان‌ها در شاخه انرژی به نسبت حجم ساختمان پخش شده است، که "
      "خود در شاخه زمینه هست (بخش ۳-۴-۵)، و الگوی مکانی هر سه حوزه از تراکم فعالیت شهری پیروی می‌کند. لایه‌های جاده "
      "و ساختمان در مقیاس یک سلول همبستگی متوسطی دارند، ولی در مقیاسی که هدف در آن تغییر می‌کند، یعنی پس از "
      "هموارسازی در ۸ کیلومتر یا بیشتر، تقریباً یکسان می‌شوند (پیوست الف-۲). شکل شهر نیز بیشتر ترتیب کلی را می‌سازد: "
      "مدلی که تنها شاخه زمینه را می‌بیند به همبستگی رتبه‌ای ۰٫۹۱ رسید، هرچند امتیاز کانون آن پایین بود (پیوست "
      "الف-۲)؛ یعنی لایه‌های انتشار بیشتر رأس این ترتیب را تیز می‌کنند. افزون بر این، ورودی‌های سیاهه و مدل ترافیک "
      "۱۴۰۴ از آمار ۱۴۰۳ ساخته شدند و حوزه‌های ترافیک و انرژی نمی‌توانستند تغییرات واقعی آن سال را وارد کنند.")
morph("دلیل سوم، ناپایداری بهترین تک‌حوزه است",
      "دلیل سوم، ناپایداری بهترین تک‌حوزه است. بهترین تک‌حوزه در هر سال یکی دیگر بود: انرژی در ۱۴۰۲، آلودگی در ۱۴۰۳ و "
      "ترافیک در ۱۴۰۴، هرچند در دو سال آخر با اختلاف بسیار کم (شکل ۴-۲ و جدول ۴-۸). همجوشی سه حوزه در هیچ آزمونی "
      "به‌طور قطعی از بهترین تک‌حوزه بدتر نبود، یعنی بازه هیچ اختلافی کاملاً زیر صفر نبود؛ پس تصمیم‌گیرنده‌ای که از "
      "پیش نمی‌داند کدام حوزه در سال بعد بهترین است، با همجوشی ریسک کمتری می‌پذیرد. این مزیت کوچک است و نباید آن را "
      "برتری دقت خواند. همجوشی دروازه‌ای در بیشتر ترکیب‌ها از همجوشی زودهنگام و دیرهنگام بهتر بود؛ این با ایده "
      "واحدهای همجوشی دروازه‌ای سازگار است که وزن هر منبع را برای هر سلول در هر ماه جداگانه تعیین می‌کنند [۲۹]. هر "
      "حوزه، با بهترین شیوه همجوشی خود، در امتیاز کانون از مدل فقط زمینه بالاتر بود (بخش ۴-۲-۵)؛ پس داده‌های ترافیک، "
      "انرژی و آلودگی درباره جای کانون‌ها اطلاعاتی دارند که در شکل شهر نیست.")

# ================= د۱۰۰: 4-3 and appendix A, simple words =================
sub("اختلاف در همبستگی رتبه‌ای به کمتر از حاشیه هم‌ارزی رسید", "اختلاف در همبستگی رتبه‌ای به کمتر از آستانه ۰٫۰۲ رسید")
sub("در حالی که آزمون دقیق جایگشت آن را «عدم‌فروتر» خواند",
    "در حالی که آزمون دقیق جایگشت تنها نشان داد که شبکه گراف بدتر نیست")
sub("امتیازی که مدل‌های قطعی از آن بی‌بهره‌اند", "امتیازی که مدل‌های قطعی ندارند")
sub("و به شیوه استنباط حساس بود", "و به روش آماری حساس بود")
sub("حکم چهارحالتی برتر، هم‌ارز، عدم‌فروتر یا فروتر (و اگر هیچ‌کدام برقرار نباشد، نامعلوم)",
    "حکم در یکی از این حالت‌ها: بهتر، عملاً برابر، بدتر نیست (حداکثر ۰٫۰۲ پایین‌تر) یا بدتر؛ و اگر هیچ‌کدام برقرار "
    "نباشد، نامعلوم")
sub("با حاشیه هم‌ارزی ۰٫۰۲ در اسپیرمن؛ این حاشیه بزرگ‌ترِ دو مقدار است",
    "با آستانه ۰٫۰۲ در اسپیرمن؛ این آستانه بزرگ‌ترِ دو مقدار است")
sub("میانگین تک‌بذرهای شبکه گراف تنها", "میانگین امتیازهای پنج بذر شبکه گراف تنها")
sub("که کمتر از حاشیه هم‌ارزی ۰٫۰۲ است", "که کمتر از آستانه ۰٫۰۲ است")
sub("در امتیاز کانون، تک‌بذرهای شبکه گراف از بهترین مدل وقفه مکانی با همان شعاع بهتر نیستند (۰٫۷۷۱ در برابر ۰٫۸۰۳ "
    "در ۱۴۰۲ و ۰٫۸۰۴ در برابر ۰٫۷۹۷ در ۱۴۰۳).",
    "در امتیاز کانون، میانگین امتیازهای پنج بذر شبکه گراف در ۱۴۰۲ پایین‌تر و در ۱۴۰۳ اندکی بالاتر از بهترین مدل "
    "وقفه مکانی با همان شعاع بود (۰٫۷۷۱ در برابر ۰٫۸۰۳ و ۰٫۸۰۴ در برابر ۰٫۷۹۷)، که در حد نوسان بذرهاست.")
sub("با این حال، برتری آن بر شبکه گراف صفر است، نه بزرگ", "با این حال، اختلاف آن با شبکه گراف در هر دو معیار نزدیک به صفر است")
sub("امتیازی که مدل‌های قطعی مقایسه از آن بی‌بهره‌اند", "امتیازی که مدل‌های قطعی مقایسه ندارند")
sub("اثر شیوه استنباط.", "اثر روش آماری.")
sub("و حکم «عدم‌فروتر» می‌شود", "و حکم «بدتر نیست» می‌شود")
sub("انتخاب شیوه استنباط فنی و جزئی نیست", "انتخاب روش آماری فنی و جزئی نیست")
sub("که در حد نوسان بذرهاست (عدم‌فروتر)", "که در حد نوسان بذرهاست (بدتر نیست)")
sub("روی ۱۴۰۴ دو مدل هم‌ارز بودند (", "روی ۱۴۰۴ دو مدل عملاً برابر بودند (")

# ================= bold verdicts and lead-ins =================
rebold("در اعتبارسنجی بلوکی، همجوشی سه حوزه در ۱۴۰۲", ["برتری همجوشی سه حوزه در دو سال توسعه قطعی نبود"])
rebold("پاسخ مدل به کاهش انتشار.", ["پاسخ مدل به کاهش انتشار.", "هر ۲۲ سناریو"])
rebold("در اعتبارسنجی بلوکی، امتیاز شبکه توجه گراف با باد",
       ["برتری شبکه گراف با باد بر بهترین مدل سنتی دیده نشد"])
rebold("یافته‌های دیگر.", ["یافته‌های دیگر."])

# ================= checks =================
for label, t in LOG:
    print("  check the format of:", label, "|", t)
for label, t in FLAT:
    print("  field removed:", label, "|", t)
allt = "\n".join(ptext(m.group(0)) for m in body_paras())
for gone in ("داده های", "سال های", "می شود", "مدل های", "  ", "1402", "1403"):
    assert allt.count(gone) <= BEFORE.count(gone), gone
ch5 = allt.find("\nفصل پنجم\n")
ch4 = allt[:ch5] + allt[allt.find("\nمراجع\n", ch5):] if ch5 > 0 else allt      # chapter 5 is not in these requests
for gone in ("شیوه استنباط", "بی‌بهره", "حاشیه هم‌ارزی", "عدم‌فروتر"):
    assert gone not in ch4, gone
for gone in ("نوفه", "نرم‌بیشینه", "خودراه‌انداز", "همبستگی‌نگار",
             "پنجره ۲۳ کیلومتری روی", "میانگین تک‌بذرها", "به‌جای CO", "⟦", "جای CO نشست", "حدود ۵ است [",
             "هم‌سطح؛", "هم‌سطح یا عقب‌تر", "عدم‌فروتر، نه برتر"):
    assert gone not in allt, gone
DOC.write_text(x, encoding="utf-8")
print(f"{which}: requests د۹۵ to د۱۰۸ applied")
