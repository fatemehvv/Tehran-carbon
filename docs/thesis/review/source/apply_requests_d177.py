# -*- coding: utf-8 -*-
"""Request د۱۷۷ of the review (docs/thesis/review/requests.md): sections 1-2 and 1-3 rewritten so that the
statement of the problem names one main problem, gathers the six gaps of section 2-4 into two gaps (one for the
prediction layer, one for the decision layer) and ends with the aim; 1-3 says why the problem matters and lists the
contribution against the two gaps.

    python apply_requests_d177.py <unpacked main thesis> main

Chapter 1 is only in the main thesis. Built with the tools of d167 (chapter1() numbers the body items of chapter 1).
d177_text.py gives, for each changed item, the paragraphs that take its place ([] deletes it). Checked for the whole
chapter: the numbers are the old ones plus ADDED and minus REMOVED, the footnote is kept, there is no citation or
field, every section reference points to a section of the thesis, the house words are not used, and no new sentence
starts with «ولی» or «پس». Then tocfix_v2.py structure (and pages). The script refuses a file that already has d177.
"""
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply_requests_d165 as F  # noqa: E402
import apply_requests_d167 as C  # noqa: E402

L = C.L


def main():
    from d177_text import NEW, OLD, INSERT, ADDED, REMOVED  # noqa: E402

    D, which = Path(sys.argv[1]), sys.argv[2]
    assert which == "main", "chapter 1 is only in the main thesis"
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    assert "مسئله اصلی این پژوهش" not in L.ptext(x), "d177 is already applied"
    fnt = L.footnotes((D / "word/footnotes.xml").read_text(encoding="utf-8"))
    items, heads = C.chapter1(x)
    assert len(items) == 53, len(items)
    olds = {i: L.markup(L.pieces(x[a:b], fnt)) for i, a, b in items}
    assert set(OLD) == set(NEW), set(OLD) ^ set(NEW)
    for i in NEW:
        assert olds[i].startswith(OLD[i]), (i, "the old text is not the one d177 was written for", olds[i][:60])
    old_all = [olds[i] for i in range(53)]
    new_all = [t for i in range(53) for t in NEW.get(i, [olds[i]])] + [t for _, _, ts in INSERT for t in ts]
    for s in new_all:
        assert not L.CITE.findall(L.plain_text(s)) and "⟦" not in s, "citations or fields in chapter 1"
    got = sum((F.nums(s) for s in new_all), Counter())
    want = sum((F.nums(s) for s in old_all), Counter()) + Counter(ADDED) - Counter(REMOVED)
    assert got == want, ("numbers", dict(got - want), dict(want - got))
    fo = sorted(f for s in old_all for f in re.findall(r"\{FN:[^}]*\}", s))
    fn = sorted(f for s in new_all for f in re.findall(r"\{FN:[^}]*\}", s))
    assert fo == fn, ("footnotes", fo, fn)
    assert sum(s.count("‎") for s in new_all) == 0, "LRM marks"
    have = F.sections(x)
    new_texts = [t for i in sorted(NEW) for t in NEW[i]]
    refs = {r for s in new_texts for r in L.SECREF.findall(L.plain_text(s))}
    assert refs <= have, ("section references to no section", refs - have)
    for s in new_texts:
        p = L.plain_text(s)
        for w in F.HOUSE + ("تأ",):
            assert w not in p, ("house style", w, s[:40])
        assert not re.search(r"(?:^|[.؛:]\s)(?:ولی|پس)\s", p), ("sentence starting with ولی or پس", s[:40])
    edits = []
    for i, a, b in items:
        if i not in NEW:
            continue
        p = x[a:b]
        pcs = L.pieces(p, fnt)
        edits.append((a, b, "".join(L.rebuild(p, pcs, t, (i, k)) for k, t in enumerate(NEW[i]))))
    for a, b, newp in sorted(edits, reverse=True):
        x = x[:a] + newp + x[b:]
    DOC.write_text(x, encoding="utf-8")
    words = lambda ss: sum(len(L.plain_text(s).split()) for s in ss)  # noqa: E731
    old12 = [olds[i] for i in range(2, 13)]
    print("d177:", sum(1 for i in NEW if NEW[i]), "items of chapter 1 rewritten,", sum(1 for i in NEW if not NEW[i]),
          "deleted; chapter 1 now", len(new_all), "paragraphs; sections 1-2 and 1-3:", words(old12), "->",
          words(new_texts), "words; chapter 1:", words(old_all), "->", words(new_all), "words")


if __name__ == "__main__":
    main()
