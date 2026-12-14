# -*- coding: utf-8 -*-
"""Request د۱۶۲ of the review (docs/thesis/review/requests.md): chapter 4 rewritten for readability.

    python apply_requests_d162.py <unpacked main thesis> main
    python apply_requests_d162.py <unpacked full ch3-4 copy (RQ1-RQ4)> full

The RQ1-RQ2 review copy is not changed (the author's wish).

The same method as d161 (apply_requests_d161.py, whose helpers are used here), for chapter 4. The body paragraphs of
chapter 4 are numbered as below (paragraphs, equations and captions; headings, empty paragraphs and tables are not
counted). d162_text.py gives the new text of the paragraphs that change. Numbers, citations, fields and bold labels
must be the same as before (checked); a text may add only the numbers listed in ADDED there. The texts carry the REF
fields of the main thesis; where the full copy has plain text in place of a field, the field mark is dropped there.
Then tocfix_v2.py structure (and pages).
"""
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply_requests_d161 as L  # noqa: E402

# chapter 4 has one empty run with this formatting
L.KIND['<w:rPr><w:rtl/></w:rPr>'] = ""
FLD = re.compile(r"⟦(.+?)⟧")


def chapter4(x):
    """the body items of chapter 4 as [(number, kind, start, end)], kind P, EQ or CAP"""
    out, tag, i = [], "", 0
    for m in L.ITEM.finditer(x):
        g = m.group(0)
        if g.startswith("<w:tbl>"):
            continue
        st = re.search(r'w:pStyle w:val="([^"]+)"', g[:800])
        st = st.group(1) if st else ""
        if st.startswith("TOC") or st == "TableofFigures":
            continue
        t = L.ptext(g).strip()
        if st == "Heading1":
            tag = "4" if t == "یافته‌ها و تفسیر آن‌ها" else ("x" if t else tag)
            continue
        if tag != "4" or st.startswith("Heading"):
            continue
        eq = "<m:oMathPara" in g or ("<m:oMath" in g and not t.replace(" ", "").strip("()۰۱۲۳۴۵۶۷۸۹-"))
        kind = "EQ" if eq else ("CAP" if st.startswith("Caption") else ("P" if t else None))
        if kind is None:
            continue
        out.append((i, kind, m.start(), m.end()))
        i += 1
    return out


def sha(s):
    """as in d161, and a REF field counts as its text (the two copies differ there)"""
    return L.sha(FLD.sub(r"\1", s))


def check(old, new, label, added=()):
    """the checks of L.check; new may add the numbers in added, and «از آنجا که» is not added either"""
    po, pn = L.plain_text(old), L.plain_text(new)
    no = Counter(L.NUM.findall(L.SECREF.sub(" ", po))) + Counter(added)
    nn = Counter(L.NUM.findall(L.SECREF.sub(" ", pn)))
    assert no == nn, (label, "numbers", dict(no - nn), dict(nn - no))
    assert Counter(L.CITE.findall(po)) == Counter(L.CITE.findall(pn)), (label, "citations")
    assert Counter(L.SECREF.findall(po)) - Counter(L.SECREF.findall(pn)) == Counter(), (label, "a reference is lost")
    for k in ("FN", "FLD", "sup", "sub"):
        assert Counter(t for kk, t in L.parse(old) if kk == k) == Counter(t for kk, t in L.parse(new) if kk == k), (label, k)
    assert [t for k, t in L.parse(old) if k == "b"] == [t for k, t in L.parse(new) if k == "b"], (label, "bold")
    assert po.count("‎") == pn.count("‎"), (label, "LRM")
    for w in ("مانند", "برای نمونه", "مثلا", "مثلاً", "از جمله", "می‌گردد", "گردید", "از آنجا که", "أ", "إ"):
        assert w not in pn or w in po and pn.count(w) <= po.count(w), (label, "house style", w)
    for t in re.findall(r"(?:جدول|شکل|رابطه) \(?[۰-۹]+-[۰-۹]+\)?", po):
        assert t in pn, (label, "lost", t)


def main():
    from d162_text import NEW, OLD, CITES_FULL, ADDED  # noqa: E402

    D, which = Path(sys.argv[1]), sys.argv[2]
    assert which in ("main", "full"), which
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    fnt = L.footnotes((D / "word/footnotes.xml").read_text(encoding="utf-8"))
    items = {i: (k, a, b) for i, k, a, b in chapter4(x)}
    # the main thesis ends chapter 4 with the title page of chapter 5
    assert len(items) == {"main": 87, "full": 86}[which], len(items)
    olds = {i: L.markup(L.pieces(x[items[i][1]:items[i][2]], fnt)) for i in NEW}
    assert not all(sha(olds[i]) == sha(NEW[i]) for i in NEW), "d162 is already applied"
    edits = []
    for i in sorted(NEW):
        kind, a, b = items[i]
        assert kind == "P", (i, kind)
        p = x[a:b]
        pcs = L.pieces(p, fnt)
        old = olds[i]
        assert sha(old) == OLD[i], (i, "the old text is not the one d162 was written for", old[:60])
        new = NEW[i]
        # citation numbers of this copy (the texts are written with those of the full copy)
        cites_here = L.CITE.findall(L.plain_text(old))
        assert len(cites_here) == len(CITES_FULL.get(i, [])), (i, "citations", cites_here)
        cmap = {}
        for f, h in zip(CITES_FULL.get(i, []), cites_here):
            assert cmap.setdefault(f, h) == h, (i, "citation map", f, h)
        new = L.CITE.sub(lambda m: cmap[m.group(0)], new)
        # the fields this copy has here (the full copy has plain text for some)
        have = Counter(t for k, _, t in pcs if k == "FLD")

        def keep(m):
            if have[m.group(1)] > 0:
                have[m.group(1)] -= 1
                return m.group(0)
            return m.group(1)
        new = FLD.sub(keep, new)
        new = L.NBSP.sub("\xa0[", new)
        check(old, new, i, ADDED.get(i, ()))
        edits.append((a, b, L.rebuild(p, pcs, new, i)))
    for a, b, newp in reversed(edits):
        x = x[:a] + newp + x[b:]
    DOC.write_text(x, encoding="utf-8")
    print("d162:", len(edits), "paragraphs of chapter 4 rewritten in", which)


if __name__ == "__main__":
    main()
