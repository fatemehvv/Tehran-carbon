# -*- coding: utf-8 -*-
"""Request د۱۶۱ of the review (docs/thesis/review/requests.md): chapter 3 rewritten for readability.

    python apply_requests_d161.py <unpacked main thesis> main
    python apply_requests_d161.py <unpacked full ch3-4 copy (RQ1-RQ4)> full

The RQ1-RQ2 review copy is not changed (the author's wish).

The body paragraphs of chapter 3 are numbered as below (paragraphs, equations and captions; headings, empty paragraphs
and tables are not counted). d161_text.py gives the new text of the paragraphs that change, written in the markup of
markup() below: **bold**, ^{superscript}, _{subscript}, {FN:footnote text} for a footnote mark and ⟦field result⟧ for a
REF field. A changed paragraph is rebuilt: its pPr is kept, every footnote run and every field is copied from the old
paragraph (matched by footnote text and field result), and the text gets the run formatting of the old paragraph
(plain, bold, superscript, subscript). Numbers, citations, footnotes and fields must be the same as before (checked);
the citation numbers of the main thesis are mapped from those of the full copy paragraph by paragraph, and a footnote
the main thesis already gave in an earlier chapter is left out there.
Then tocfix_v2.py structure (and pages).
"""
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape, unescape

HERE = Path(__file__).resolve().parent

ITEM = re.compile(r"<w:tbl>.*?</w:tbl>|<w:p\b(?:(?!<w:p\b).)*?</w:p>", re.S)
TEXT = re.compile(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)")
RUN = re.compile(r"<w:r(?:\s[^>]*)?>.*?</w:r>", re.S)
CITE = re.compile(r"\[[۰-۹]+\]")
NUM = re.compile(r"(?<![۰-۹٫])[۰-۹]+(?:٫[۰-۹]+)?(?![۰-۹])")
SECREF = re.compile(r"[۰-۹]-[۰-۹]+(?:-[۰-۹]+)?")
NBSP = re.compile(r"(?<!،) \[(?=[۰-۹]+\])")
RPR = {
    "": '<w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>',
    "b": '<w:rPr><w:rFonts w:hint="cs"/><w:b/><w:bCs/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>',
    "sub": '<w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/><w:vertAlign w:val="subscript"/></w:rPr>',
    "sup": '<w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/><w:vertAlign w:val="superscript"/></w:rPr>',
}
KIND = {v: k for k, v in RPR.items()}
KIND['<w:rPr><w:rFonts w:hint="cs"/><w:rtl/></w:rPr>'] = ""


def ptext(p):
    return unescape("".join(m.group(2) for m in TEXT.finditer(p)))


def chapter3(x):
    """[(index, kind, start, end)] for the body items of chapter 3; kind P, EQ or CAP (tables as None)."""
    out, tag, i = [], "", 0
    for m in ITEM.finditer(x):
        g = m.group(0)
        if g.startswith("<w:tbl>"):
            continue
        st = re.search(r'w:pStyle w:val="([^"]+)"', g[:800])
        st = st.group(1) if st else ""
        if st.startswith("TOC") or st == "TableofFigures":
            continue
        t = ptext(g).strip()
        if st == "Heading1":
            tag = "3" if t == "روش پژوهش" else ("x" if t else tag)
            continue
        if tag != "3" or st.startswith("Heading"):
            continue
        eq = "<m:oMathPara" in g or ("<m:oMath" in g and not t.replace(" ", "").strip("()۰۱۲۳۴۵۶۷۸۹-"))
        kind = "EQ" if eq else ("CAP" if st.startswith("Caption") else ("P" if t else None))
        if kind is None:
            continue
        out.append((i, kind, m.start(), m.end()))
        i += 1
    return out


def footnotes(fx):
    return {m.group(1): ptext(m.group(2)).strip()
            for m in re.finditer(r'<w:footnote w:id="(-?\d+)">(.*?)</w:footnote>', fx, re.S)}


def pieces(p, fnt):
    """the body of a paragraph as [(kind, xml, text)]: kind '', 'b', 'sub', 'sup' (text runs), 'FN', 'FLD'."""
    body = p[p.index("</w:pPr>") + 8:] if "</w:pPr>" in p else p[p.index(">") + 1:]
    body = body[:body.rindex("</w:p>")]
    out, pos, fld = [], 0, None
    body = re.sub(r"<w:proofErr [^>]*/>", "", body)
    for m in RUN.finditer(body):
        assert not body[pos:m.start()].strip(), ("unexpected element", body[pos:m.start()][:80])
        pos = m.end()
        r = m.group(0)
        if fld is not None:
            fld.append(r)
            if 'w:fldCharType="end"' in r:
                xml = "".join(fld)
                out.append(("FLD", xml, ptext(xml)))
                fld = None
            continue
        if 'w:fldCharType="begin"' in r:
            fld = [r]
            continue
        fn = re.search(r'<w:footnoteReference w:id="(\d+)"/>', r)
        if fn:
            out.append(("FN", r, fnt[fn.group(1)]))
            continue
        if "<w:t" not in r:
            assert re.fullmatch(r"<w:r(?:\s[^>]*)?>(?:<w:rPr>.*?</w:rPr>)?<w:lastRenderedPageBreak/></w:r>", r, re.S), r
            continue
        rp = re.search(r"<w:rPr>.*?</w:rPr>", r, re.S)
        k = KIND[rp.group(0) if rp else RPR[""]]
        assert re.fullmatch(r"<w:r(?:\s[^>]*)?>(?:<w:rPr>.*?</w:rPr>)?(?:<w:lastRenderedPageBreak/>)?"
                            r"<w:t(?: [^>]*)?>[^<]*</w:t></w:r>", r, re.S), r[:200]
        out.append((k, r, ptext(r)))
    assert not body[pos:].strip() and fld is None, body[pos:][:80]
    return out


def markup(pcs):
    s = []
    for k, _, t in pcs:
        s.append({"": t, "b": "**%s**" % t, "sup": "^{%s}" % t, "sub": "_{%s}" % t,
                  "FN": "{FN:%s}" % t, "FLD": "⟦%s⟧" % t}[k])
    return "".join(s).replace("****", "")


TOKEN = re.compile(r"\*\*(.+?)\*\*|\^\{(.+?)\}|_\{(.+?)\}|\{FN:(.+?)\}|⟦(.+?)⟧", re.S)


def parse(s):
    """markup -> [(kind, text)]; a field inside bold is not used."""
    out, pos = [], 0
    for m in TOKEN.finditer(s):
        if m.start() > pos:
            out.append(("", s[pos:m.start()]))
        b, sup, sub, fn, fld = m.groups()
        if b is not None:
            for k2, t2 in parse(b):
                out.append(("b" if k2 == "" else k2, t2))
        else:
            out.append(("sup", sup) if sup is not None else ("sub", sub) if sub is not None
                       else ("FN", fn) if fn is not None else ("FLD", fld))
        pos = m.end()
    if pos < len(s):
        out.append(("", s[pos:]))
    return out


def run(kind, text):
    sp = ' xml:space="preserve"' if text != text.strip() or "  " in text else ""
    return "<w:r>%s<w:t%s>%s</w:t></w:r>" % (RPR[kind], sp, escape(text))


def rebuild(p, pcs, target, label):
    """paragraph p rebuilt with the text of target; footnote runs and fields copied from pcs."""
    fns = [(t, xml) for k, xml, t in pcs if k == "FN"]
    flds = [(t, xml) for k, xml, t in pcs if k == "FLD"]
    used_fn, used_fld, body = set(), set(), []
    for k, t in parse(target):
        if k == "FN":
            hit = [j for j, (tt, _) in enumerate(fns) if tt == t and j not in used_fn]
            assert hit, (label, "footnote not in the paragraph", t)
            used_fn.add(hit[0])
            body.append(fns[hit[0]][1])
        elif k == "FLD":
            hit = [j for j, (tt, _) in enumerate(flds) if tt == t and j not in used_fld]
            assert hit, (label, "field not in the paragraph", t)
            used_fld.add(hit[0])
            body.append(flds[hit[0]][1])
        elif t:
            body.append(run(k, t))
    assert len(used_fn) == len(fns), (label, "footnotes left out")
    assert len(used_fld) == len(flds), (label, "fields left out")
    head = p[:p.index("</w:pPr>") + 8] if "</w:pPr>" in p else p[:p.index(">") + 1]
    return head + "".join(body) + "</w:p>"


def plain_text(s):
    """markup -> the text Word shows (footnote marks dropped)"""
    return "".join(t for k, t in parse(s) if k != "FN")


def norm(s):
    """for the old-text checks: citations without numbers, no footnote marks, NBSP as space"""
    s = re.sub(r"\{FN:.+?\}", "", s)
    return CITE.sub("[]", s).replace("\xa0", " ")


def sha(s):
    return hashlib.sha1(norm(s).encode("utf-8")).hexdigest()[:12]


def check(old, new, label):
    """numbers, citations, fields, footnotes, bold labels and marks the same; house style kept"""
    po, pn = plain_text(old), plain_text(new)
    no = Counter(NUM.findall(SECREF.sub(" ", po)))
    nn = Counter(NUM.findall(SECREF.sub(" ", pn)))
    assert no == nn, (label, "numbers", dict(no - nn), dict(nn - no))
    assert Counter(CITE.findall(po)) == Counter(CITE.findall(pn)), (label, "citations")
    assert Counter(SECREF.findall(po)) - Counter(SECREF.findall(pn)) == Counter(), (label, "a reference is lost",
                                                                                     Counter(SECREF.findall(po)) - Counter(SECREF.findall(pn)))
    for k in ("FN", "FLD", "sup", "sub"):
        assert Counter(t for kk, t in parse(old) if kk == k) == Counter(t for kk, t in parse(new) if kk == k), (label, k)
    ob = [t for k, t in parse(old) if k == "b"]
    nb = [t for k, t in parse(new) if k == "b"]
    assert ob == nb, (label, "bold", ob, nb)
    assert po.count("‎") == pn.count("‎"), (label, "LRM")
    for w in ("مانند", "برای نمونه", "مثلا", "مثلاً", "از جمله", "می‌گردد", "گردید", "أ", "إ"):
        assert w not in pn or w in po and pn.count(w) <= po.count(w), (label, "house style", w)
    for t in re.findall(r"(?:جدول|شکل|رابطه) \(?[۰-۹]+-[۰-۹]+\)?", po):
        assert t in pn, (label, "lost", t)


def main():
    sys.path.insert(0, str(HERE))
    from d161_text import NEW, OLD, CITES_FULL  # noqa: E402

    D, which = Path(sys.argv[1]), sys.argv[2]
    assert which in ("main", "full"), which
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    fnt = footnotes((D / "word/footnotes.xml").read_text(encoding="utf-8"))
    items = {i: (k, a, b) for i, k, a, b in chapter3(x)}
    assert len(items) == 164, len(items)
    olds = {i: markup(pieces(x[items[i][1]:items[i][2]], fnt)) for i in NEW}
    assert not all(sha(olds[i]) == sha(NEW[i]) for i in NEW), "d161 is already applied"
    edits = []
    for i in sorted(NEW):
        kind, a, b = items[i]
        assert kind == "P", (i, kind)
        p = x[a:b]
        pcs = pieces(p, fnt)
        old = olds[i]
        assert sha(old) == OLD[i], (i, "the old text is not the one d161 was written for", old[:60])
        new = NEW[i]
        # citation numbers of this copy (the texts are written with those of the full copy)
        cites_here = CITE.findall(plain_text(old))
        assert len(cites_here) == len(CITES_FULL.get(i, [])), (i, "citations", cites_here)
        cmap = {}
        for f, h in zip(CITES_FULL.get(i, []), cites_here):
            assert cmap.setdefault(f, h) == h, (i, "citation map", f, h)
        new = CITE.sub(lambda m: cmap[m.group(0)], new)
        # the footnotes this copy gives here (the main thesis gave some in an earlier chapter)
        have = Counter(t for k, _, t in pcs if k == "FN")

        def keep(m):
            if have[m.group(1)] > 0:
                have[m.group(1)] -= 1
                return m.group(0)
            return ""
        new = re.sub(r"\{FN:(.+?)\}", keep, new)
        new = NBSP.sub("\xa0[", new)
        check(old, new, i)
        edits.append((a, b, rebuild(p, pcs, new, i)))
    for a, b, newp in reversed(edits):
        x = x[:a] + newp + x[b:]
    DOC.write_text(x, encoding="utf-8")
    print("d161:", len(edits), "paragraphs of chapter 3 rewritten in", which)


if __name__ == "__main__":
    main()
