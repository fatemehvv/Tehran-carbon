# -*- coding: utf-8 -*-
"""Request د۱۶۵ of the review (docs/thesis/review/requests.md): chapter 5 made consistent with chapters 3 and 4 as
they now are, restructured and rewritten for readability; two sentences of each abstract made consistent too.

    python apply_requests_d165.py <unpacked main thesis> main

Chapter 5 and the abstracts are only in the main thesis.

The body items of chapter 5 are its paragraphs from «جمع‌بندی و پیشنهادها» to «مراجع» (headings and empty paragraphs
not counted: 15 items). d165_text.py gives, for each item, the paragraphs that take its place: the first in its
place, the rest after it with the same paragraph properties (5-2 gains «کانون NO₂ و کربن» and «پیامد سیاستی», 5-4
goes from two paragraphs to five). The chapter has no citations, footnotes or fields. Checked for the whole chapter:
the numbers are the old ones plus ADDED and minus REMOVED (each listed in requests.md), the LRM marks are kept, every
section reference points to a section of the thesis and the house words are not used. ABSTRACT replaces a text that
occurs once, inside one text run, in the Persian or the English abstract. Then tocfix_v2.py structure (and pages).
"""
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply_requests_d162 as A  # noqa: E402

L = A.L
HOUSE = ("مانند", "برای نمونه", "مثلا", "مثلاً", "از جمله", "می‌گردد", "گردید", "از آنجا که", "أ", "إ")


def chapter5(x):
    """the body items of chapter 5 as [(number, start, end)]"""
    out, inside = [], False
    for m in L.ITEM.finditer(x):
        g = m.group(0)
        if g.startswith("<w:tbl>"):
            assert not inside, "a table in chapter 5"
            continue
        st = re.search(r'w:pStyle w:val="([^"]+)"', g[:800])
        st = st.group(1) if st else ""
        if st.startswith("TOC") or st == "TableofFigures":
            continue
        t = L.ptext(g).strip()
        if st == "Heading1" and t:
            inside = t == "جمع‌بندی و پیشنهادها"
            continue
        if inside and t and not st.startswith("Heading"):
            out.append((len(out), m.start(), m.end()))
    return out


def sections(x):
    """the numbers of all numbered headings of the thesis"""
    found = set()
    for m in L.ITEM.finditer(x):
        g = m.group(0)
        st = re.search(r'w:pStyle w:val="(Heading\d)"', g[:800])
        if st:
            n = re.match(r"\s*([۰-۹]+(?:-[۰-۹]+)*)-", L.ptext(g))
            if n:
                found.add(n.group(1))
    return found


def nums(s):
    return Counter(L.NUM.findall(L.SECREF.sub(" ", L.plain_text(s))))


def main():
    from d165_text import NEW, OLD, ADDED, REMOVED, ABSTRACT  # noqa: E402

    D, which = Path(sys.argv[1]), sys.argv[2]
    assert which == "main", "chapter 5 is only in the main thesis"
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    fnt = L.footnotes((D / "word/footnotes.xml").read_text(encoding="utf-8"))
    items = chapter5(x)
    olds = {i: L.markup(L.pieces(x[a:b], fnt)) for i, a, b in items}
    assert A.sha(olds[0]) != A.sha(NEW[0][0]), "d165 is already applied"
    assert len(items) == 15, len(items)
    for i in NEW:
        assert A.sha(olds[i]) == OLD[i], (i, "the old text is not the one d165 was written for", olds[i][:60])
    old_all = [olds[i] for i in range(15)]
    new_all = [t.replace("§", "‎") for i in range(15) for t in NEW.get(i, [olds[i]])]
    for s in old_all:
        assert not L.CITE.findall(L.plain_text(s)) and "{FN:" not in s and "⟦" not in s, "citations or fields"
    got = sum((nums(s) for s in new_all), Counter())
    want = sum((nums(s) for s in old_all), Counter()) + Counter(ADDED) - Counter(REMOVED)
    assert got == want, ("numbers", dict(got - want), dict(want - got))
    assert sum(s.count("‎") for s in new_all) == sum(s.count("‎") for s in old_all), "LRM marks"
    have = sections(x)
    refs = {r for s in new_all for r in L.SECREF.findall(L.plain_text(s))}
    assert refs <= have, ("section references to no section", refs - have)
    for s in new_all:
        for w in HOUSE:
            assert w not in L.plain_text(s), ("house style", w, s[:40])
    edits = []
    for i, a, b in items:
        if i not in NEW:
            continue
        p = x[a:b]
        pcs = L.pieces(p, fnt)
        texts = [L.NBSP.sub("\xa0[", t.replace("§", "‎")) for t in NEW[i]]
        edits.append((a, b, "".join(L.rebuild(p, pcs, t, (i, k)) for k, t in enumerate(texts))))
    for a, b, newp in reversed(edits):
        x = x[:a] + newp + x[b:]
    for old, new in ABSTRACT:
        assert x.count(old) == 1, ("abstract", old, x.count(old))
        k = x.index(old)
        before, after = x[x.rfind("<", 0, k):], x[x.find("<", k):]
        assert before.startswith(("<w:t>", "<w:t ")) and after.startswith("</w:t>"), ("abstract text not in one run", old)
        x = x.replace(old, new)
    DOC.write_text(x, encoding="utf-8")
    print("d165:", len(edits), "items of chapter 5 rewritten as", len(new_all), "paragraphs;", len(ABSTRACT),
          "abstract edits")


if __name__ == "__main__":
    main()
