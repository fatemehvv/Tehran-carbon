# -*- coding: utf-8 -*-
"""Request د۱۶۸ of the review (docs/thesis/review/requests.md): Gemini's notes on chapter 1 after d167. Three
sentences that began with «ولی» or «پس» begin with «با این حال،», «از این رو،» or «در نتیجه،», and the lead of 1-9
gets its section reference in parentheses.

    python apply_requests_d168.py <unpacked main thesis> main

Chapter 1 is only in the main thesis. EDITS work as in d166 (each old text occurs once, in one body paragraph; no
number may be added).
"""
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply_requests_d163 as P  # noqa: E402

A, L = P.A, P.L

EDITS = [
    ("1-2 p2", "اندک است. پس حکم درباره", "اندک است. از این رو، حکم درباره"),
    ("1-2 p3 a", "در اختیار دارد. ولی روشن نیست", "در اختیار دارد. با این حال، روشن نیست"),
    ("1-2 p3 b", "(بخش ۳-۴-۱۴). پس انتخاب سیاست", "(بخش ۳-۴-۱۴). در نتیجه، انتخاب سیاست"),
    ("1-9", "پژوهش در هشت گام بخش ۳-۴ انجام شد:", "پژوهش در هشت گام (بخش ۳-۴) انجام شد:"),
]


def main():
    D, which = Path(sys.argv[1]), sys.argv[2]
    assert which == "main", "chapter 1 is only in the main thesis"
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    fnt = L.footnotes((D / "word/footnotes.xml").read_text(encoding="utf-8"))
    paras = [(a, b, L.ptext(x[a:b])) for a, b in P.body_paragraphs(x)]
    done = [e[0] for e in EDITS if not any(e[1] in t for _, _, t in paras)]
    assert not done, ("d168 is already applied or the text is not there", done)
    changed = {}
    for label, old, new in EDITS:
        hits = [(a, b) for a, b, t in paras if old in t]
        assert len(hits) == 1, (label, len(hits))
        a, b = hits[0]
        pcs = changed[(a, b)][0] if (a, b) in changed else L.pieces(x[a:b], fnt)
        cur = changed[(a, b)][1] if (a, b) in changed else L.markup(pcs)
        assert cur.count(old) == 1, label
        nxt = cur.replace(old, new)
        added = Counter(L.NUM.findall(L.SECREF.sub(" ", new))) - Counter(L.NUM.findall(L.SECREF.sub(" ", old)))
        assert not added, (label, dict(added))
        A.check(cur, nxt, label)
        changed[(a, b)] = (pcs, nxt)
    for (a, b), (pcs, new) in sorted(changed.items(), reverse=True):
        x = x[:a] + L.rebuild(x[a:b], pcs, new, (a, b)) + x[b:]
    DOC.write_text(x, encoding="utf-8")
    print("d168:", len(EDITS), "edits in", len(changed), "paragraphs")


if __name__ == "__main__":
    main()
