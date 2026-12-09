# -*- coding: utf-8 -*-
"""Requests د۱۰۹ to د۱۱۲ of the review (docs/thesis/review/requests.md), on the main thesis and on the review copy:

    python apply_requests_d109_d112.py <unpacked dir> main|review

Chapter 4, discussion: 4-3-2 (د۱۰۹), 4-3-3 (د۱۱۰), the section on validity and generalization (د۱۱۱; 4-3-4 in the
review copy, 4-3-6 in the main thesis, where it keeps a paragraph on the simulator), and د۱۱۲ (the short answer to
question 2 in 4-2-10, and two words of 4-3-1 written without hamza). Run once on a file with د۹۵ to د۱۰۸ and without
these requests (it stops with an error otherwise), then tocfix_v2.py structure and pages. Paragraphs are changed in
place (morph): only the text of their runs changes, so footnotes, fields, bookmarks and equations stay, and citations
keep the number they have in each file.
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
assert "در طرح روزانه، باد روی یال‌ها کمک کرد" in BEFORE, "د۱۰۹ is already applied"
assert "دلیل سوم، ناپایداری بهترین تک‌حوزه است" in BEFORE, "د۱۰۸ is not applied"


def cur(key):
    return ptext(the_para(key, start=True).group(0))


# ================= د۱۰۹: 4-3-2 =================
morph("مهم‌ترین یافته پرسش دوم، فاصله بزرگ",
      "مهم‌ترین یافته پرسش دوم، فاصله بزرگ میان مدل‌های با و بدون اطلاعات همسایگی است: پرسپترون چندلایه، یعنی همان "
      "شبکه بدون گراف، بسیار پایین‌تر از شبکه گراف ماند، و گراف تک‌مقیاسی نیز بسیار از گراف چندمقیاسی عقب ماند (بخش "
      "۴-۲-۶ و جدول ۴-۶). این نتیجه مورد انتظار بود، زیرا NO₂ پس از انتشار جابه‌جا می‌شود و مقدار هر سلول افزون بر "
      "منابع خود آن، به منابع سلول‌های اطراف وابسته است. عملگر فیزیکی با هسته گاوسی ثابت از همه مدل‌ها پایین‌تر بود؛ "
      "پس پخش ساده انتشار با یک هسته ثابت و یکسان در همه جهت‌ها برای بازنمایی الگوی NO₂ کافی نیست.")
morph("بررسی‌های تکمیلی نشان دادند که آنچه شبکه گراف را بهتر کرد",
      "بررسی‌های تکمیلی نشان دادند که بیشتر تفاوت شبکه گراف با مدل‌های سنتی طرح اصلی از تفاوت شعاع دید آن‌ها می‌آید، "
      "نه از خود ساختار گراف. مدل‌های وقفه مکانی طرح اصلی تنها تا ۱۲٫۶ کیلومتر را می‌دیدند، در حالی که شبکه گراف "
      "سه‌لایه تا ۲۲٫۷ و پنج‌لایه تا ۳۷٫۸ کیلومتر را می‌بیند؛ بالا رفتن امتیاز با تعداد لایه‌ها (شکل ۴-۴) نیز همین را "
      "نشان می‌داد. وقتی پنجره مدل‌های وقفه مکانی به همان شعاع رسید، اختلاف همبستگی رتبه‌ای از آستانه ۰٫۰۲ کمتر شد، "
      "و روی ۱۴۰۴ یک رگرسیون حداقل مربعات ساده با شعاع ۲۲٫۷ کیلومتر به شبکه گراف پنج‌لایه رسید، هرچند این مدل پس از "
      "دیدن نتایج انتخاب شد (بخش ۴-۲-۹). این یافته با شواهد دیگری همخوان است: در برلین، جنگل تصادفی و شبکه گراف "
      "مکانی برای NO₂ شهری دقتی برابر داشتند [۴۳]، و شبکه‌های گراف را می‌توان گونه‌ای رگرسیون مکانی تعمیم‌یافته "
      "دانست [۴۴]، [۴۵]. نتیجه با این یافته کلی نیز سازگار است که مدل‌های ساده و درختی روی داده‌های جدولی رقیبانی "
      "جدی‌اند [۱۳].")
morph("شعاع لازم را خود هدف و فیزیک تعیین می‌کنند",
      "شعاع دید مناسب به ویژگی‌های مکانی هدف و جابه‌جایی آلاینده در جو بستگی دارد. الگوی ماهانه NO₂ تهران میدانی "
      "هموار است: همبستگی آن در ۲۴ کیلومتر به صفر می‌رسد (پیوست الف-۲) و پیکسل تروپومی ۳٫۵ در ۵٫۵ کیلومتر است. NOx "
      "در طول عمر چندساعته‌اش در روز، که در ۱۰۰ شهر به‌طور میانگین ۲٫۴ ساعت برآورد شده است [۲]، با بادهای چند متر بر "
      "ثانیه ده‌ها کیلومتر جابه‌جا می‌شود. پس مقدار هر سلول را انتشار و شکل شهر در شعاعی از همین مرتبه تعیین می‌کند، "
      "و هر مدلی که این همسایگی را ببیند، چه با میانگین ساده و چه با میانگین آموخته‌شده شبکه گراف، به پاسخی نزدیک "
      "می‌رسد. منحنی‌های مهارت بر حسب شعاع دید (شکل ۴-۷ و جدول ۴-۱۰) همین را نشان می‌دهند: مهارت مدل‌ها تا شعاع "
      "۱۲٫۶ کیلومتر به‌سرعت بالا رفت و بزرگ‌تر کردن شعاع پس از آن اثر کمی داشت. گراف می‌تواند جایی ارزش افزوده داشته "
      "باشد که یال‌های آن اطلاعاتی بیش از فاصله داشته باشند، مانند جریان سفر روی شبکه حمل‌ونقل [۴۶]؛ در این پژوهش، "
      "یال‌های سفر میان مناطق امتیاز را بهتر نکردند (جدول ۴-۶).")
morph("این نتیجه نشان می‌دهد که برتری‌های گزارش‌شده شبکه گراف",
      "پس برتری‌های گزارش‌شده شبکه گراف، از جمله برتری بر جنگل تصادفی در برآورد انتشار حمل‌ونقل در انتقال مکانی و "
      "زمانی [۱۲]، باید با رقیبی با همان شعاع دید دوباره سنجیده شود. شیوه ارزیابی نیز بر حکم اثر دارد. تقسیم تصادفی "
      "داده‌ها امتیاز شبکه گراف را ۰٫۰۸ تا ۰٫۱۴ و امتیاز پرسپترون چندلایه را ۰٫۱۴ تا ۰٫۱۸ بیشتر از اعتبارسنجی بلوکی "
      "نشان داد (جدول ۴-۶)، که با هشدار پژوهش‌های اعتبارسنجی مکانی سازگار است [۱۴]، [۲۸]. با اندازه نمونه مؤثر ۴٫۹، "
      "روش آماری هم حکم را عوض کرد: بازنمونه‌گیری بلوکی مقایسه ۱۴۰۴ را «برتری قطعی» نشان داد، ولی آمار ویژه بلوک‌های "
      "کم تنها نشان داد که شبکه گراف بدتر نیست [۴۷]، [۴۸]. میانگین‌گیری پیش‌بینی‌های پنج بذر نیز امتیاز کانون شبکه "
      "عصبی را حدود ۰٫۰۳ تا ۰٫۰۴ بالا برد، امتیازی که مدل‌های قطعی ندارند [۴۹]. بنابراین در مقایسه امتیازهای این "
      "پژوهش با پژوهش‌های دیگر، باید تفاوت در شیوه اعتبارسنجی، شعاع دید مدل‌های مقایسه و میانگین‌گیری بذرها را در "
      "نظر گرفت.")
K5 = "در انتقال زمانی، شبکه گراف (۰٫۸۴ و ۰٫۸۲)"
t5 = cur(K5)
END5 = "محلی‌تر از واقعیت فیزیکی باشد."
tail5 = t5[t5.index(END5) + len(END5):]
assert tail5.startswith(" اثر این موضوع") if REV else tail5.startswith(" این نکته برای پرسش سوم مهم است"), tail5[:40]
morph(K5,
      "در انتقال زمانی، شبکه گراف در هر دو جهت از نقشه ماندگاری (۰٫۷۸) بهتر بود؛ مدل وقفه مکانی با تقویت گرادیانی "
      "نیز همین‌طور (جدول ۴-۵). این مهم است، زیرا نقشه سال قبل به سناریو پاسخ نمی‌دهد، ولی در مدل گراف، در هر ۲۲ "
      "منطقه، کاهش انتشار مقدار پیش‌بینی‌شده NO₂ همان منطقه را نسبت به بقیه دامنه پایین آورد. همین ویژگی استفاده آن "
      "را به‌عنوان مدل مواجهه در شبیه‌ساز سیاست موجه می‌کند. با این حال، در میانه مناطق اثر کاهش انتشار در ۲ "
      "کیلومتری مرز منطقه به کمتر از نصف می‌رسد، در حالی که همبستگی هدف تا ۲۴ کیلومتر ادامه دارد؛ پس پاسخ مدل به "
      "سناریو ممکن است " + END5 + tail5)
morph("در طرح روزانه، باد روی یال‌ها کمک کرد",
      "در طرح روزانه، باد روی یال‌ها امتیاز شبکه گراف را در هر چهار آزمون بالا برد، هرچند اندک (جدول ۴-۷)، که با "
      "ایده پژوهش‌های پیش‌بینی آلودگی با گراف وابسته به باد سازگار است [۱۰]، [۱۱]. با این حال، شبکه گراف با باد از "
      "بهترین مدل وقفه مکانی بهتر نشد. دو دلیل محتمل است: هدف روزانه به دلیل یک گذر ماهواره در روز، ابر و خطای "
      "بازیابی نویز بسیار بیشتری دارد، و باد تنها یک بردار برای کل شهر است، پس مدل تغییرات محلی سرعت و جهت باد را "
      "نمی‌بیند.")

# ================= د۱۱۰: 4-3-3 =================
morph("پیش از تحلیل انتظار می‌رفت که چون گاز طبیعی",
      "پیش از تحلیل انتظار می‌رفت که چون گاز طبیعی به ازای هر تن CO₂، NOx کمتری می‌دهد، کانون‌های NO₂ انتشار "
      "ساختمان‌ها را کمتر از جاده نشان دهند. این انتظار در داده‌ها دیده نشد: حدود یک‌سوم انتشار هر یک از دو بخش "
      "ساختمان و حمل‌ونقل جاده‌ای در کانون‌های NO₂ قرار دارد، و همبستگی الگوی NO₂ با ساختمان در همه پهناهای "
      "هموارسازی آزموده‌شده اندکی بیشتر از جاده است (جدول ۴-۳). با این حال، از این نتیجه نمی‌توان برداشت کرد که NO₂ "
      "انتشار هر دو بخش را به یک اندازه بازتاب می‌دهد. الگوی مکانی انتشار جاده و ساختمان پس از هموارسازی بسیار مشابه "
      "است (بخش ۴-۳-۱)، پس داده‌های مکانی نمی‌توانند سهم آن‌ها را جدا کنند. همین همپوشانی می‌تواند توضیح دهد که چرا "
      "در سال ۱۴۰۴ مدل‌های فقط ترافیک و فقط انرژی تقریباً امتیاز یکسانی گرفتند (جدول ۴-۸).")
morph("یافته پیش‌بینی‌نشده درباره صنعت و نیروگاه‌هاست",
      "یافته پیش‌بینی‌نشده درباره صنعت و نیروگاه‌هاست. این دو بخش با هم حدود یک‌ششم CO₂ دامنه‌اند، ولی سهم بسیار "
      "کمی از انتشار آن‌ها در کانون‌های NO₂ قرار می‌گیرد؛ بازه صنعت در هر دو سال کاملاً زیر ۱۰ درصد است، یعنی کمتر از "
      "سهمی که کانون‌ها از سلول‌ها دارند (جدول ۴-۳). بنابراین کانون‌های NO₂ در این پژوهش نواحی متراکم احتراق شهری را "
      "نشان می‌دهند، نه جای هر منبع بزرگ CO₂؛ این با یافته بخش ۴-۲-۴ هم می‌خواند که کانون‌های NO₂ تنها بخشی از CO₂ "
      "پرانتشارترین سلول‌های سیاهه را در بر می‌گیرند. این یافته به تخصیص مکانی انتشار در سیاهه وابسته است و باید با "
      "احتیاط خوانده شود. از این رو، در این پژوهش از NO₂ برای یافتن جای کانون‌های احتراق و از سیاهه برای برآورد مقدار "
      "CO₂ استفاده شد، و این دو نباید با هم اشتباه شوند.")
rebold("یافته پیش‌بینی‌نشده درباره صنعت", ["نواحی متراکم احتراق شهری"])   # the bold of «هسته متراکم احتراق شهری»
morph("اندازه‌گیری مستقیم نیز تصویر را کامل‌تر می‌کند",
      "مشاهده‌های ماهواره‌ای CO₂ نیز تصویر را کامل‌تر می‌کنند. مک‌دونالد و همکاران از ۲۷ شهر بررسی‌شده، برای ۲۲ شهر "
      "نسبت افزایش NO₂ به CO₂ را با گذرهای هم‌زمان ماهواره‌های OCO-2 و OCO-3 و تروپومی برآورد کردند. در میان آن‌ها، "
      "تهران پس از ژوهانسبورگ بیشترین نسبت را داشت (۱٫۷۸ ppb بر ppm، پیش از تصحیح عمر NO₂) و پس از این تصحیح نیز "
      "دوم ماند [۱]. آن پژوهش نسبت را برای کل شهر می‌دهد، نه به تفکیک بخش؛ بنابراین به پرسش سهم ساختمان و جاده پاسخ "
      "نمی‌دهد.")

# ================= د۱۱۱: validity and generalization =================
V1 = ("همه ارزیابی‌های پیش‌بینی بیرون از نمونه انجام شدند: با اعتبارسنجی بلوکی، در انتقال میان دو سال توسعه و روی "
      "سال ندیده ۱۴۰۴. یافته اصلی، یعنی وابستگی مهارت به شعاع دید، در دو سال توسعه، در سال ۱۴۰۴ و برای هر سه مدل "
      "سنتی تکرار شد. در مقابل، برتری شبکه گراف بر مدل‌های سنتی به شعاع دید گزینه مقایسه، به میانگین‌گیری بذرها و به "
      "روش آماری حساس بود، و مدل‌های وقفه مکانی با شعاع بزرگ‌تر پس از دیدن نتایج افزوده شدند (بخش ۴-۲-۹). دو "
      "محدودیت دیگر نیز هست. با اندازه نمونه مؤثر ۴٫۹، آزمون‌ها توان کمی برای جدا کردن اختلاف‌های کوچک دارند (بخش "
      "۴-۳-۱). هدف نیز الگوی ستون NO₂ است، نه غلظت سطحی، و ترتیب سلول‌های آن با ترتیب ایستگاه‌های پایش ضعیف "
      "می‌خواند (پیوست الف-۲).")
V2 = ("رتبه‌بندی سیاست‌ها در هر دو انتقال و در برابر عدم قطعیت رفتاری یکسان ماند. در مقابل، مقدار مطلق اثر "
      "سیاست‌ها به فرض‌های شبیه‌ساز وابسته است: پارامترهای رفتاری از ادبیات یا فرض پژوهش آمده‌اند، ماتریس سفر از "
      "مدل جاذبه آمده است، شبیه‌ساز در سطح مناطق شهرداری است و جابه‌جایی ترافیک به معابر دیگر را نمی‌بیند، و مواجهه "
      "با تقریب‌گری با خطای نسبی ۱۶ تا ۱۸ درصد محاسبه شده است. این نکته برای پرسش سوم اهمیت دارد، زیرا برتری عامل "
      "بیشتر از جمله مواجهه می‌آید؛ اندازه برتری با مدل مواجهه دقیق‌تر ممکن است تغییر کند، هرچند جهت آن در هر دو "
      "انتقال و هر سه بذر یکسان بود.")
V3 = ("همه یافته‌ها از یک شهر است؛ برد همبستگی NO₂، و در نتیجه شعاع دید لازم، در شهرهای دیگر ممکن است متفاوت "
      "باشد. به‌کارگیری این چارچوب در شهرهای دیگر به داده‌های مشابه نیاز دارد: NO₂ ماهواره‌ای و داده بازتحلیل هوا در "
      "همه‌جا رایگان‌اند، ولی سیاهه انتشار و مدل ترافیک باید برای هر شهر ساخته شوند.")
morph("ارزیابی یافته‌های پیش‌بینی در همه‌جا بیرون از نمونه بود", V1)
para_after("همه ارزیابی‌های پیش‌بینی بیرون از نمونه انجام شدند", V3)
if not REV:
    para_after("همه ارزیابی‌های پیش‌بینی بیرون از نمونه انجام شدند", V2)

# ================= د۱۱۲: final read of 4-2-10 to 4-3 =================
morph("پرسش دوم: شبکه گراف چندمقیاسی با سه تا پنج لایه",
      "پرسش دوم: شبکه گراف چندمقیاسی با سه تا پنج لایه کانون‌های احتراق را با دقت بالا شناسایی کرد: امتیاز کانون آن "
      "در هر سه سال بالای ۰٫۷۶ بود، در برابر ۰٫۱۰ برای حدس تصادفی، و روی سال ندیده ۱۴۰۴، از ۱۰ درصد سلول‌هایی که "
      "بیشترین میانگین سالانه NO₂ را داشتند، ۸۰ درصد را یافت. این مدل از مدل‌های سنتی طرح اصلی بهتر بود؛ روی ۱۴۰۴ "
      "این برتری بر پایه قاعده فصل سوم قطعی بود، ولی آمار ویژه بلوک‌های کم تنها نشان داد که بدتر نیست (بخش ۴-۲-۹). "
      "بیشتر این برتری از شعاع دید بزرگ‌تر آن آمد، و اختلاف آن با مدل وقفه مکانی با همان شعاع از آستانه بی‌اهمیت "
      "۰٫۰۲ کمتر شد.")
assert words("این ایده را تأیید نکردند", "این ایده را تایید نکردند") == 1
assert words("رأس این ترتیب", "راس این ترتیب") == 1

# ================= checks =================
AFTER = "\n".join(ptext(m.group(0)) for m in body_paras())
for gone in ("هم‌سطح شبکه گراف پنج‌لایه شد. پس", "اندازه‌گیری مستقیم نیز تصویر", "مدل‌های فقط ترافیک و فقط انرژی هم‌سطح",
             "۲۲ منطقه از ۲۲ منطقه", "شعاع دید مهارت را تعیین می‌کند", "بی‌طرفی NO₂", "باد روی یال‌ها کمک کرد"):
    assert gone not in AFTER, gone
for new in (V1, V3) + (() if REV else (V2,)):
    assert new in AFTER, new[:40]
order = [AFTER.index(V1), AFTER.index(V3)] if REV else [AFTER.index(V1), AFTER.index(V2), AFTER.index(V3)]
assert order == sorted(order)
for label, new in LOG:
    print("format note:", label, "|", new)
for key, shown in FLAT:
    print("field removed:", key, "|", shown)
DOC.write_text(x, encoding="utf-8")
print("requests د۱۰۹ to د۱۱۲ applied on the", which, "file")
