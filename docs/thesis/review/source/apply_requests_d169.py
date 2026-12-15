# -*- coding: utf-8 -*-
"""Request د۱۶۹ of the review (docs/thesis/review/requests.md): chapter 2 made consistent with chapters 1, 3, 4 and 5,
three repeats removed, sentences split, sentence openings «ولی» and «پس» made formal as in chapter 1 (d168), the rows
of table (2-1) put in the order of the chapter, and the alt text of figure (2-1) replaced (d4).

    python apply_requests_d169.py <unpacked main thesis> main

Chapter 2 is only in the main thesis. Texts are in d169_text.py. Each changed paragraph is rebuilt with the tools of
d161 (footnotes kept) and checked with the checks of d162 (numbers, with ADDED; citations; section, figure and table
references; footnotes; bold labels; house words). For the whole thesis, the order in which citations first appear
must not change, so the numbering of the references stays right. Then tocfix_v2.py structure (and pages).
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply_requests_d162 as A  # noqa: E402
import apply_requests_d165 as F  # noqa: E402

L = A.L


def chapter2(x):
    """the body items of chapter 2 as [(number, start, end)] and the end of its last item"""
    out, inside = [], False
    for m in L.ITEM.finditer(x):
        g = m.group(0)
        st = re.search(r'w:pStyle w:val="([^"]+)"', g[:800])
        st = st.group(1) if st else ""
        if g.startswith("<w:tbl>") or st.startswith("TOC") or st == "TableofFigures":
            continue
        t = L.ptext(g).strip()
        if st == "Heading1" and t:
            if inside:
                break
            inside = t == "مروری بر منابع"
            continue
        if not inside or not t or st.startswith("Heading"):
            continue
        if t == "فصل سوم":
            break
        out.append((len(out), m.start(), m.end()))
    return out


def first_cites(x):
    seen, order = set(), []
    for c in L.CITE.findall("".join(m.group(2) for m in L.TEXT.finditer(x))):
        if c not in seen:
            seen.add(c)
            order.append(c)
    return order


def nb(s):
    return L.NBSP.sub("\xa0[", s)


def main():
    from d169_text import NEW, REPL, ADDED, TABLE, ROWS, ALT  # noqa: E402

    D, which = Path(sys.argv[1]), sys.argv[2]
    assert which == "main", "chapter 2 is only in the main thesis"
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    fnt = L.footnotes((D / "word/footnotes.xml").read_text(encoding="utf-8"))
    assert ALT[0] in x, "d169 is already applied"
    cites0 = first_cites(x)
    items = chapter2(x)
    assert len(items) == 59, len(items)
    assert L.ptext(x[items[57][1]:items[57][2]]).startswith("شکل (۲-۱)")
    assert L.ptext(x[items[58][1]:items[58][2]]).startswith("جدول (۲-۱)")
    have = F.sections(x)
    touched = sorted(set(NEW) | {i for i, _, _ in REPL})
    cur, olds = {}, {}
    for i in touched:
        _, a, b = items[i]
        olds[i] = L.markup(L.pieces(x[a:b], fnt))
        cur[i] = olds[i]
    for i, old, new in REPL:
        o = nb(old)
        assert cur[i].count(o) == 1, (i, "old text", old[:50], cur[i].count(o))
        cur[i] = cur[i].replace(o, nb(new))
    for i, texts in NEW.items():
        assert not any(j == i for j, _, _ in REPL), i
        cur[i] = [nb(t) for t in texts]
    edits = []
    for i in touched:
        _, a, b = items[i]
        p = x[a:b]
        pcs = L.pieces(p, fnt)
        texts = cur[i] if isinstance(cur[i], list) else [cur[i]]
        if texts:
            A.check(olds[i], " ".join(texts), ("item", i), added=ADDED.get(i, ()))
        else:
            o = L.plain_text(olds[i])
            assert not L.CITE.findall(o) and "{FN:" not in olds[i], (i, "a deleted item has citations or footnotes")
        refs = {r for t in texts for r in L.SECREF.findall(L.plain_text(t))}
        assert refs <= have, (i, "section references to no section", refs - have)
        edits.append((a, b, "".join(L.rebuild(p, pcs, t, (i, k)) for k, t in enumerate(texts))))
    # table (2-1): the first table after its caption
    cap_end = items[58][2]
    j = x.index("<w:tbl>", cap_end)
    assert not x[cap_end:j].strip() or "<w:tbl>" not in x[cap_end:j]
    k = x.index("</w:tbl>", j) + len("</w:tbl>")
    tbl = x[j:k]
    for old, new in TABLE:
        assert tbl.count(old) == 1, ("table", old)
        q = tbl.index(old)
        assert tbl[tbl.rfind("<", 0, q):].startswith(("<w:t>", "<w:t ")) and tbl[tbl.find("<", q):].startswith("</w:t>")
        tbl = tbl.replace(old, new)
    rows = list(re.finditer(r"<w:tr[ >].*?</w:tr>", tbl, re.S))
    assert len(rows) == 23 and sorted(ROWS) == list(range(1, 23))
    digits = "۰۱۲۳۴۵۶۷۸۹"
    fa = lambda n: "".join(digits[int(c)] for c in str(n))  # noqa: E731
    body = []
    for new_no, old_no in enumerate(ROWS, 1):
        r = rows[old_no].group(0)
        tc = re.search(r"<w:tc>.*?</w:tc>", r, re.S)
        cell = tc.group(0)
        ts = L.TEXT.findall(cell)
        assert len(ts) == 1 and ts[0][1] == fa(old_no), (old_no, ts)
        cell2 = L.TEXT.sub(lambda m: m.group(1) + fa(new_no) + m.group(3), cell)
        body.append(r[:tc.start()] + cell2 + r[tc.end():])
    tbl = tbl[:rows[1].start()] + "".join(body) + tbl[rows[-1].end():]
    edits.append((j, k, tbl))
    for a, b, new in sorted(edits, reverse=True):
        x = x[:a] + new + x[b:]
    assert x.count(ALT[0]) == 2, x.count(ALT[0])
    x = x.replace(ALT[0], ALT[1])
    assert first_cites(x) == cites0, "the order in which citations first appear changed"
    DOC.write_text(x, encoding="utf-8")
    print("d169:", len(touched), "items of chapter 2 changed (", sum(1 for i in NEW if not NEW[i]), "deleted ),",
          len(REPL), "replacements,", len(TABLE), "table edits,", len(ROWS), "rows reordered, alt text of figure (2-1)")


if __name__ == "__main__":
    main()
