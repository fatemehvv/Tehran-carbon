# -*- coding: utf-8 -*-
"""Requests د۱۳۲ to د۱۴۰ of the review (docs/thesis/review/requests.md), on the main thesis only:

    python apply_requests_d132_d140.py <unpacked dir> main

Round 2 of the plan in docs/thesis/review/content_review.md: chapter 5 (answers in 5-2 made to agree with chapter 4
after round 1, the novelties of 5-3 from strongest to weakest, two items added to 5-4, 5-5 cut to two suggestions)
and the Persian and English abstracts and keywords. The review copy has no chapter 5 and no abstract. No new number:
all come from chapter 4 as it stands after د۱۲۴ to د۱۳۱. Run once on a file with د۱۲۴ to د۱۳۱ (it stops with an
error otherwise), then tocfix_v2.py structure and pages. Paragraphs are changed in place (morph), so footnotes,
fields and bookmarks stay.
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
assert which == "main", "chapter 5 and the abstracts are only in the main thesis"
BEFORE = "\n".join(ptext(m.group(0)) for m in body_paras())
assert "بررسی فرضیه‌ها" in BEFORE, "د۱۲۴ to د۱۳۱ are not applied"
assert "ابزاری برای کاهش ریسک انتخاب داده" in BEFORE, "د۱۳۲ to د۱۴۰ are already applied"


def delete_para(key):
    m = the_para(key, start=True)
    replace_para(m, "")


# د۱۳۹: Persian abstract, second paragraph
morph("همجوشی سه حوزه برتری قطعی بر بهترین حوزه تنها نداشت. شبکه گراف",
      "مهارت پیش‌بینی کانون‌ها را شعاع دید مدل تعیین کرد، نه معماری آن: روی سال ندیده ۱۴۰۴ شبکه گراف همبستگی رتبه‌ای ۰٫۹۳۳ گرفت و یک رگرسیون خطی با پنجره ۲۳ کیلومتری ۰٫۹۲۹. "
      "کانون‌های NO₂ حدود ۲۸ درصد CO₂ سیاهه را در بر داشتند، در برابر حدود ۴۵ درصد در ۱۰ درصد پرانتشارترین سلول‌ها؛ پس کانون آلودگی همان کانون کربن نیست. "
      "با بودجه ۳۰ روز محدودیت، عامل در هر دو انتقال زمانی و با هر سه بذر از همه سیاست‌های ایستای تنظیم‌شده بهتر بود (۴٫۹ و ۲٫۷ درصد بازده بیشتر از بهترین آن‌ها؛ در انتقال نخست نیمی از برتری از پخش بودجه تا پایان سال آمد). "
      "برتری از زمان‌بندی آمد: عامل بودجه را به روزهای آلوده‌تر پاییز و زمستان برد و با تقریباً همان کاهش CO₂، مواجهه جمعیت را بیشتر کم کرد. "
      "بهترین سیاست‌ها حدود ۵ درصد انتشار جاده‌ای ۲۲ منطقه را کم کردند. "
      "انتخاب سیاست با شبیه‌سازی، ده درصد بدترین پیامدها را بهتر از انتخاب بدون شبیه‌سازی کرد. "
      "همجوشی سه حوزه برتری قطعی بر بهترین حوزه تنها نداشت. "
      "در سیاست ترافیکی، بهترین گزینه محدودیت ملایم و پیوسته در مناطق پرترافیک ۲، ۳ و ۶ است که در روزهای آلوده‌تر شدیدتر شود، و یادگیری تقویتی تنها با آغاز از بهترین قاعده ساده برتر شد.")

# د۱۴۰: keywords and English abstract
rep("واژگان کلیدی: کانون‌های احتراق شهری", ("یادگیری تقویتی، شهر هوشمند", "یادگیری تقویتی، شهر هوشمند، تهران، همجوشی داده، ردپای کربن"))
rep("Cutting carbon emissions in a smart city", ("on the held-out year 1404.", "on the held-out year 1404 (2025/26)."))
morph("Fusing the three data domains gave no conclusive gain",
      "A model's reach, not its architecture, set its skill at predicting hotspots: on the unseen year 1404 the graph network reached a Spearman correlation of 0.933 and a linear regression with a 23-km window 0.929. "
      "NO2 hotspots held about 28% of inventory CO2, against about 45% in the top 10% emitting cells, so pollution hotspots are not carbon hotspots. "
      "With a budget of 30 restriction days, the agent beat every tuned static policy in both temporal transfers and with all three seeds (4.9% and 2.7% above the best one; in the first transfer, half of the gain came from spreading the budget to the end of the year). "
      "The gain came from timing: the agent moved the budget to the more polluted autumn and winter days and, at about the same CO2 reduction, cut population exposure more. "
      "The best policies cut road emissions of the 22 districts by about 5%. "
      "Choosing a policy by simulation improved the worst 10% of outcomes over choosing without simulation. "
      "Fusing the three data domains gave no conclusive gain over the best single domain. "
      "In traffic policy, the best option is a mild, continuous restriction in the high-traffic districts 2, 3 and 6 that tightens on more polluted days, and reinforcement learning beat simple rules only by starting from the best of them.")
rep("Keywords: Urban combustion hotspots", ("reinforcement learning, smart city", "reinforcement learning, smart city, Tehran, data fusion, carbon footprint"))

# د۱۳۲: 5-2, question 1
morph("پرسش اول. بهترین معماری همجوشی",
      "پرسش اول. بهترین شیوه همجوشی داده‌های ناهمگن ترافیک، انرژی و آلودگی، همجوشی دروازه‌ای بود که وزن هر حوزه را برای هر مکان و زمان یاد می‌گیرد. "
      "ادغام سه حوزه در هیچ آزمونی از بهترین حوزه تنها به‌طور قطعی بهتر یا بدتر نبود، و در بررسی تکمیلی با پنج بذر، در همبستگی رتبه‌ای اندکی عقب‌تر بود. "
      "پس فرضیه اول تایید نشد (بخش ۴-۲-۱۳). "
      "دلیل آن تکرار اطلاعات حوزه‌ها در مقیاس هدف است: لایه‌های جاده و ساختمان پس از هموارسازی تقریباً یک نقشه‌اند و شکل شهر بیشتر ترتیب کلی را می‌سازد. "
      "این نتیجه کاربردی هم دارد: داده انرژی به تنهایی به همان دقت رسید، پس برای نقشه کانون‌ها گردآوری هر سه حوزه لازم نبود.")

# د۱۳۳: 5-2, question 2
rep("پرسش دوم. شبکه عصبی گراف چندمقیاس",
    ("با شعاع برابر، اختلاف شبکه گراف و مدل وقفه مکانی کمتر از حاشیه هم‌ارزی بود، و روی ۱۴۰۴ یک رگرسیون خطی با پنجره ۲۳ کیلومتری، با هزینه‌ای بسیار کمتر، هم‌سطح شبکه گراف پنج‌لایه شد. حکم برتری روی ۱۴۰۴ نیز با آمار ویژه بلوک‌های کم از «برتر» به «عدم‌فروتر» تغییر کرد.",
     "با شعاع برابر، اختلاف شبکه گراف و مدل وقفه مکانی از آستانه بی‌اهمیت ۰٫۰۲ کمتر بود، و روی ۱۴۰۴ یک رگرسیون خطی با پنجره ۲۳ کیلومتری، با هزینه‌ای بسیار کمتر، به همبستگی رتبه‌ای ۰٫۹۲۹ رسید، در برابر ۰٫۹۳۳ شبکه گراف پنج‌لایه. برتری روی ۱۴۰۴ با قاعده فصل سوم قطعی بود، ولی آمار ویژه بلوک‌های کم تنها نشان داد که شبکه گراف بدتر نیست. پس فرضیه دوم بخشی تایید شد و بخش باد آن تایید نشد (بخش ۴-۲-۱۳)."),
    ("۱۰ تا ۲۵ کیلومتر است. مدل گراف",
     "۱۰ تا ۲۵ کیلومتر است. این کانون‌ها حدود ۲۸ درصد CO₂ سیاهه را در بر دارند، در برابر حدود ۴۵ درصد در ۱۰ درصد پرانتشارترین سلول‌ها؛ پس کانون NO₂ همان کانون کربن نیست (بخش ۴-۲-۴). مدل گراف"))

# د۱۳۴: 5-2, question 3
rep("پرسش سوم. یادگیری تقویتی می‌تواند",
    ("برتری ۴٫۹ و ۲٫۷ درصد بازده بود و بازه‌ها کاملاً بالای صفر بودند.",
     "برتری ۴٫۹ و ۲٫۷ درصد بازده بود و بازه‌ها، چه روی دوره‌ها و چه روی بذرها، بالای صفر بودند. در انتقال نخست نیمی از این برتری از پخش بودجه تا پایان سال آمد؛ در برابر قاعده‌ای که بودجه را این‌گونه پخش می‌کند، برتری ۲٫۲ درصد است."))
append("پرسش سوم. یادگیری تقویتی می‌تواند",
       " فرضیه سوم در هدف ترکیبی شبیه‌ساز تایید شد، نه در کاهش کربن به تنهایی (بخش ۴-۲-۱۳).")

# د۱۳۵: 5-2, question 4
rep("پرسش چهارم. شبیه‌سازی پیش از اجرا",
    ("در هر دو انتقال عامل یادگیری تقویتی بود. ",
     "در هر دو انتقال عامل یادگیری تقویتی بود. در برابر قاعده روزهای کم‌باد، که به رویه کنونی نزدیک‌تر است، این برتری ‎+۱۳٫۹ و ‎+۱۲٫۷ بود. هیچ سیاستی در این مجموعه بدتر از بدون اقدام نبود؛ پس کاهش ریسک در اینجا پرهیز از سیاست‌های ضعیف است، نه مضر. فرضیه چهارم تایید شد (بخش ۴-۲-۱۳). "))

# د۱۳۶: 5-3, novelties from strongest to weakest (the six list paragraphs keep their places; their texts move)
N_OLD = ["پیوند سه لایه شهر هوشمند، یعنی داده",
         "ساخت سیاهه انتشار از پایین به بالای تهران",
         "ارزیابی سخت‌گیرانه و منصفانه",
         "نشان دادن این‌که مهارت نقشه‌سازی",
         "استفاده از ستون NO₂ ماهواره‌ای به‌عنوان هدف مستقل",
         "نشان دادن این‌که عامل یادگیری تقویتی باقی‌مانده"]
old_texts = [cur(k) for k in N_OLD]
N_NEW = [
    "نشان دادن این‌که مهارت نقشه‌سازی کانون‌های NO₂ را شعاع دید مدل تعیین می‌کند، نه معماری گراف، با مقایسه شبکه گراف و مدل‌های وقفه مکانی با شعاع دید برابر؛ و پیوند شعاع لازم با برد همبستگی هدف و مقیاس ترابرد NOx. مدل‌های هم‌شعاع پس از طرح اصلی افزوده شدند؛ پس این یافته اکتشافی است و آزمون تاییدی آن در بخش ۵-۵ پیشنهاد شده است.",
    "استفاده از ستون NO₂ ماهواره‌ای به‌عنوان هدف مستقل از سیاهه، که از استدلال دوری در برآورد مکانی انتشار جلوگیری می‌کند، و سنجیدن فاصله این هدف از کربن: کانون‌های NO₂ حدود ۲۸ درصد CO₂ سیاهه را در بر دارند، در برابر حدود ۴۵ درصد در پرانتشارترین سلول‌ها.",
    "ارزیابی سخت‌گیرانه: اعتبارسنجی بلوکی مکانی، انتقال زمانی و ارزیابی روی سال کنارگذاشته ۱۴۰۴ با قاعده تصمیمی که پیش از اجرای اصلی نوشته شد، و آمار ویژه بلوک‌های کم. این طرح نشان داد که تقسیم تصادفی امتیاز مدل‌ها را بیش از واقع نشان می‌دهد و با اندازه نمونه مؤثر ۴٫۹، روش آماری حکم را عوض می‌کند.",
    "به‌کارگیری یادگیری تقویتی باقی‌مانده برای زمان‌بندی محدودیت تردد شهری با بودجه سالانه: عاملی که از بهترین قاعده ایستا آغاز می‌کند و تنها شدت روزانه آن را تنظیم می‌کند، از همه سیاست‌های ایستای تنظیم‌شده بهتر بود، ولی عاملی که از صفر می‌آموخت از یک قاعده ساده عقب ماند. ارزش این زمان‌بندی در کاهش مواجهه در روزهای آلوده بود، نه در کاهش بیشتر کربن.",
    old_texts[1],
    old_texts[0],
]
for t in old_texts:
    assert "{FN}" not in t
# morph each list paragraph (found by its old start) in turn; positions are found before any change
spans = [the_para(k, start=True) for k in N_OLD]
assert [s.start() for s in spans] == sorted(s.start() for s in spans)
for s, t in reversed(list(zip(spans, N_NEW))):
    replace_para(s, morph_para(s.group(0), t, "۵-۳"))

# د۱۳۷: 5-4
rep("محدودیت‌های بیرونی.",
    ("مدل وقفه مکانی هم‌شعاعی که روی ۱۴۰۴ هم‌سطح شبکه گراف شد،", "مدل وقفه مکانی هم‌شعاعی که روی ۱۴۰۴ به امتیاز شبکه گراف رسید،"))
append("محدودیت‌های ذاتی.",
       " لایه تصمیم تنها اهرم‌های ترافیکی را می‌سنجد، در حالی که ساختمان‌ها حدود نیمی از انتشار دامنه یک را دارند. "
       "چند تقریب پردازشی نیز در کار است. طول هر پیوند بلندتر از یک کیلومتر، که ۲۳ درصد طول شبکه است، به سلول نقطه میانی آن رسید. "
       "ضریب مصرف سوخت در سرعت میانگین روزانه حساب شد و چون منحنی آن غیرخطی است، با میانگین ضریب‌های ساعتی یکی نیست. "
       "نیم‌رخ درجه–روز از میانگین پنج نقطه اوپن‌متئو ساخته شد، نه از دمای ارا۵–لند؛ اثر آن تنها در سهم ماهانه گاز ساختمان است. "
       "در طرح روزانه، کانون‌های هر روز تنها روی سلول‌های بدون ابر ساخته شدند؛ شرط نیمه بدون ابر کمبود داده را محدود می‌کند، ولی سوگیری مکانی ابر را از میان نمی‌برد.")

# د۱۳۸: 5-5, two suggestions
morph("واسنجی شبیه‌ساز با یک آزمایش طبیعی",
      "واسنجی لایه تصمیم با داده‌های مشاهده‌شده تهران. ماتریس سفر از مدل جاذبه آمده، پارامترهای رفتاری فرضی‌اند و مواجهه شاخصی نسبی است (بخش ۵-۴). "
      "مدل ترافیک با شمارش‌های ترافیکی و ماتریس سفر مشاهده‌شده واسنجی شود و تخصیص منطقه‌ای شبیه‌ساز جای خود را به تخصیص شبکه‌ای بدهد. "
      "پارامترهای رفتاری با یک آزمایش طبیعی برآورد شوند: مقایسه ترافیک و انتشار پیش و پس از یک تغییر واقعی در طرح‌های ورود تهران، با داده‌های دوربین‌های ترافیکی و کارت بلیت. "
      "مواجهه نیز با غلظت و میدان باد مکانی از یک مدل هواشناسی منطقه‌ای سنجیده شود، تا منفعت سلامت زمان‌بندی محدودیت، که برتری عامل از آن آمد، با غلظت برآورد شود.")
morph("واسنجی مدل ترافیک با شمارش‌های ترافیکی",
      "آزمون تاییدی یافته‌ها روی سالی تازه. مدل وقفه مکانی هم‌شعاع و طرح نهایی عامل پس از دیدن نتایج انتخاب شدند (بخش ۵-۴). "
      "قاعده شعاع دید روی ۱۴۰۵ با مدل وقفه مکانی‌ای آزموده شود که شعاع آن از پیش تعیین شده باشد، و در شهرهای دیگری با برد همبستگی متفاوت هم آزموده شود. "
      "طرح نهایی عامل نیز بی‌تغییر روی همان سال آزموده شود. "
      "جستجوی ابرپارامترهای شبکه گراف، که شعاع دید را هم در بر بگیرد، روشن می‌کند که مدل مواجهه به اندازه کافی غیرمحلی است یا نه.")
for k in ("ساخت مدل مواجهه مطلق (غلظت", "گسترش عامل باقی‌مانده به انتخاب مناطق",
          "آزمون تأییدی قاعده شعاع دید روی سال ۱۴۰۵", "جستجوی ابرپارامترهای شبکه گراف، از جمله"):
    delete_para(k)


# ================= checks =================
AFTER = "\n".join(ptext(m.group(0)) for m in body_paras())
for gone in ("ابزاری برای کاهش ریسک", "حاشیه هم‌ارزی", "عدم‌فروتر", "هم‌سطح شبکه گراف", "گسترش عامل باقی‌مانده"):
    assert gone not in AFTER, gone
for new in ("فرضیه اول تایید نشد (بخش ۴-۲-۱۳)", "فرضیه چهارم تایید شد (بخش ۴-۲-۱۳)", "1404 (2025/26)",
            "ردپای کربن", "carbon footprint", "آزمون تاییدی یافته‌ها روی سالی تازه"):
    assert new in AFTER, new
for label, new in LOG:
    print("format note:", label, "|", new)
for key, shown in FLAT:
    print("field removed:", key, "|", shown)
DOC.write_text(x, encoding="utf-8")
print("requests د۱۳۲ to د۱۴۰ applied on the", which, "file")
