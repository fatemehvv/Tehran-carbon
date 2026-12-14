# -*- coding: utf-8 -*-
"""Request د۱۶۴ of the review (docs/thesis/review/requests.md): appendices A and B rewritten for readability.

    python apply_requests_d164.py <unpacked main thesis> main
    python apply_requests_d164.py <unpacked full ch3-4 copy (RQ1-RQ4)> full

The RQ1-RQ2 review copy is not changed (the author's wish).

The method of d161 and d162 (apply_requests_d161.py, apply_requests_d162.py), for the appendices. The body items of
the appendices are numbered from the heading «پیوست‌ها» to the English abstract of the main thesis (or the end of
the full copy): paragraphs, equations and captions; headings, empty paragraphs and tables are not counted.
d164_text.py gives the new text of the paragraphs that change. Numbers, citations, footnotes, fields and bold labels
must be the same as before (checked). Then tocfix_v2.py structure (and pages).
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply_requests_d162 as A  # noqa: E402

L = A.L


def appendices(x):
    """the body items of the appendices as [(number, kind, start, end)], kind P, EQ or CAP"""
    out, inside, i = [], False, 0
    for m in L.ITEM.finditer(x):
        g = m.group(0)
        if g.startswith("<w:tbl>"):
            continue
        st = re.search(r'w:pStyle w:val="([^"]+)"', g[:800])
        st = st.group(1) if st else ""
        if st.startswith("TOC") or st == "TableofFigures":
            continue
        t = L.ptext(g).strip()
        if st == "Heading1" and t:
            inside = t == "پیوست‌ها"
            continue
        if inside and st.startswith("Heading") and t == "Abstract":
            break
        if not inside or st.startswith("Heading"):
            continue
        kind = "EQ" if "<m:oMath" in g else ("CAP" if st.startswith("Caption") else ("P" if t else None))
        if kind is None:
            continue
        out.append((i, kind, m.start(), m.end()))
        i += 1
    return out


def main():
    from d164_text import NEW, OLD, ADDED  # noqa: E402

    D, which = Path(sys.argv[1]), sys.argv[2]
    assert which in ("main", "full"), which
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    fnt = L.footnotes((D / "word/footnotes.xml").read_text(encoding="utf-8"))
    items = {i: (k, a, b) for i, k, a, b in appendices(x)}
    assert len(items) == 17, len(items)
    olds = {i: L.markup(L.pieces(x[items[i][1]:items[i][2]], fnt)) for i in NEW}
    assert not all(A.sha(olds[i]) == A.sha(NEW[i]) for i in NEW), "d164 is already applied"
    edits = []
    for i in sorted(NEW):
        kind, a, b = items[i]
        assert kind == "P", (i, kind)
        p = x[a:b]
        pcs = L.pieces(p, fnt)
        old = olds[i]
        assert A.sha(old) == OLD[i], (i, "the old text is not the one d164 was written for", old[:60])
        assert not L.CITE.findall(L.plain_text(old)), (i, "citations")
        new = L.NBSP.sub("\xa0[", NEW[i])
        A.check(old, new, i, ADDED.get(i, ()))
        edits.append((a, b, L.rebuild(p, pcs, new, i)))
    for a, b, newp in reversed(edits):
        x = x[:a] + newp + x[b:]
    DOC.write_text(x, encoding="utf-8")
    print("d164:", len(edits), "paragraphs of the appendices rewritten in", which)


if __name__ == "__main__":
    main()
