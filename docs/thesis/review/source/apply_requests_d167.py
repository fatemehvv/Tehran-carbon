# -*- coding: utf-8 -*-
"""Request د۱۶۷ of the review (docs/thesis/review/requests.md): chapter 1 made consistent with chapters 2 to 5 as
they now are, two repeated passages removed, and the text made easier to read.

    python apply_requests_d167.py <unpacked main thesis> main

Chapter 1 is only in the main thesis. The approved text of the objectives, hypotheses and questions is not changed.

The body items of chapter 1 are its paragraphs from the Heading1 «مقدمه» to the next chapter title (headings and empty
paragraphs not counted: 53 items). d167_text.py gives, for each changed item, the paragraphs that take its place
([] deletes it; more than one keeps the paragraph properties of the item), and INSERT puts new paragraphs before a
heading. Checked for the whole chapter: the numbers are the old ones plus ADDED and minus REMOVED, the footnote is
kept, every section reference points to a section of the thesis, and the house words are not used. Then
tocfix_v2.py structure (and pages).
"""
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply_requests_d162 as A  # noqa: E402
import apply_requests_d165 as F  # noqa: E402

L = A.L


def chapter1(x):
    """the body items of chapter 1 as [(number, start, end)], and the headings as {text: start}"""
    out, heads, inside = [], {}, False
    for m in L.ITEM.finditer(x):
        g = m.group(0)
        if g.startswith("<w:tbl>"):
            assert not inside, "a table in chapter 1"
            continue
        st = re.search(r'w:pStyle w:val="([^"]+)"', g[:800])
        st = st.group(1) if st else ""
        if st.startswith("TOC") or st == "TableofFigures":
            continue
        t = L.ptext(g).strip()
        if st == "Heading1" and t:
            if inside:
                break
            inside = t == "مقدمه"
            continue
        if not inside or not t:
            continue
        if st.startswith("Heading"):
            heads[t] = m.start()
        elif t == "فصل دوم":
            break
        else:
            out.append((len(out), m.start(), m.end()))
    return out, heads


def main():
    from d167_text import NEW, OLD, INSERT, ADDED, REMOVED  # noqa: E402

    D, which = Path(sys.argv[1]), sys.argv[2]
    assert which == "main", "chapter 1 is only in the main thesis"
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    fnt = L.footnotes((D / "word/footnotes.xml").read_text(encoding="utf-8"))
    items, heads = chapter1(x)
    olds = {i: L.markup(L.pieces(x[a:b], fnt)) for i, a, b in items}
    assert olds[0] != NEW[0][0], "d167 is already applied"
    assert len(items) == 53, len(items)
    assert set(OLD) == set(NEW), set(OLD) ^ set(NEW)
    for i in NEW:
        assert olds[i].startswith(OLD[i]), (i, "the old text is not the one d167 was written for", olds[i][:60])
    old_all = [olds[i] for i in range(53)]
    new_all = [t for i in range(53) for t in NEW.get(i, [olds[i]])] + [t for _, _, ts in INSERT for t in ts]
    for s in old_all:
        assert not L.CITE.findall(L.plain_text(s)) and "⟦" not in s, "citations or fields in chapter 1"
    got = sum((F.nums(s) for s in new_all), Counter())
    want = sum((F.nums(s) for s in old_all), Counter()) + Counter(ADDED) - Counter(REMOVED)
    assert got == want, ("numbers", dict(got - want), dict(want - got))
    fo = sorted(f for s in old_all for f in re.findall(r"\{FN:[^}]*\}", s))
    fn = sorted(f for s in new_all for f in re.findall(r"\{FN:[^}]*\}", s))
    assert fo == fn, ("footnotes", fo, fn)
    assert sum(s.count("‎") for s in new_all) == sum(s.count("‎") for s in old_all) == 0, "LRM marks"
    have = F.sections(x)
    refs = {r for s in new_all for r in L.SECREF.findall(L.plain_text(s))}
    assert refs <= have, ("section references to no section", refs - have)
    for s in new_all:
        for w in F.HOUSE:
            assert w not in L.plain_text(s), ("house style", w, s[:40])
    edits = []
    for i, a, b in items:
        if i not in NEW:
            continue
        p = x[a:b]
        pcs = L.pieces(p, fnt)
        edits.append((a, b, "".join(L.rebuild(p, pcs, t, (i, k)) for k, t in enumerate(NEW[i]))))
    for head, src, texts in INSERT:
        k = heads[head]
        _, a, b = items[src]
        p = x[a:b]
        pcs = L.pieces(p, fnt)
        edits.append((k, k, "".join(L.rebuild(p, pcs, t, ("insert", j)) for j, t in enumerate(texts))))
    for a, b, newp in sorted(edits, reverse=True):
        x = x[:a] + newp + x[b:]
    DOC.write_text(x, encoding="utf-8")
    print("d167:", sum(1 for i in NEW if NEW[i]), "items of chapter 1 rewritten,", sum(1 for i in NEW if not NEW[i]),
          "deleted,", sum(len(t) for _, _, t in INSERT), "inserted; chapter 1 now", len(new_all), "paragraphs")


if __name__ == "__main__":
    main()
