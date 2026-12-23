# -*- coding: utf-8 -*-
"""The review copy with chapters 3, 4 and 5 (3 Dey 1405): the full ch3-4 copy (RQ1-RQ4) plus chapter 5 of the main thesis.

    python build_ch3-5.py <unpacked full ch3-4 copy> <unpacked main thesis>

Writes into the first directory. Chapter 5 of the main thesis (its cover, heading, sections 5-1 to 5-5 and the paragraph
that closes its section) is copied unchanged after the paragraph that closes chapter 4, before the references.
Chapter 5 has no citation, footnote, field or table (checked below); its only picture is the chapter-cover ornament
(rId16, media/image7.jpg), which the copy has too. So the references, footnotes and media of the copy stay as they
are; the drawing ids of the ornament are renumbered to stay unique. Its bookmarks are dropped; tocfix_v2.py structure gives the headings new ones.
The section of chapter 5 uses footer8.xml (rId36), which the copy still has. The header (STYLEREF) is inherited.
Run tocfix_v2.py structure afterwards (table of contents).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "v2_source"))
from docxutil import body_elems, ptext  # noqa: E402


def heading1(x, E, text):
    hits = [k for k, (a, b, t) in enumerate(E) if 'w:val="Heading1"' in x[a:b][:400] and ptext(x[a:b]).strip() == text]
    assert len(hits) == 1, (text, hits)
    return hits[0]


def section_end_before(x, E, k):
    """Index of the last paragraph before k that closes a section."""
    return max(i for i in range(k) if "<w:sectPr" in x[E[i][0]:E[i][1]])


def main(F: Path, M: Path) -> None:
    xf = (F / "word/document.xml").read_text(encoding="utf-8")
    xm = (M / "word/document.xml").read_text(encoding="utf-8")
    if "جمع‌بندی و پیشنهادها" in "".join(ptext(xf[a:b]) for a, b, t in body_elems(xf) if 'Heading1' in xf[a:b][:400]):
        raise SystemExit(f"{F}: chapter 5 is already there")
    Em, Ef = body_elems(xm), body_elems(xf)

    # chapter 5 of the main thesis: after the section end of chapter 4, up to the section end before the references
    h5 = heading1(xm, Em, "جمع‌بندی و پیشنهادها")
    s4 = section_end_before(xm, Em, h5)
    s5 = section_end_before(xm, Em, heading1(xm, Em, "مراجع"))
    assert s4 < h5 < s5
    block = xm[Em[s4][1]:Em[s5][1]]
    paras = Em[s4 + 1:s5 + 1]
    assert all(t == "p" for a, b, t in paras)
    for bad in ("footnoteReference", "endnoteReference", "<w:instrText", "<w:tbl>", "<w:fldSimple"):
        assert bad not in block, bad
    assert not re.search(r"\[[۰-۹0-9][۰-۹0-9،, ]*\]", "".join(ptext(xm[a:b]) for a, b, t in paras)), "citation in ch5"
    rids = set(re.findall(r'r:id="(rId\d+)"', block))
    assert rids == {"rId36"}, rids
    assert set(re.findall(r'r:embed="(rId\d+)"', block)) == {"rId16"}
    assert block.count("<w:drawing") == 1
    rels_f = (F / "word/_rels/document.xml.rels").read_text(encoding="utf-8")
    assert re.search(r'Id="rId36"[^>]*Target="footer8.xml"', rels_f)
    assert re.search(r'Id="rId16"[^>]*Target="media/image7.jpg"', rels_f)
    assert (F / "word/media/image7.jpg").read_bytes() == (M / "word/media/image7.jpg").read_bytes()
    n_bm = len(re.findall(r"<w:bookmarkStart ", block))
    block = re.sub(r'<w:bookmarkStart [^>]*/>|<w:bookmarkEnd [^>]*/>', "", block)

    top = max(int(i) for i in re.findall(r'<wp:docPr id="(\d+)"', xf))
    ids = iter(range(top + 1, top + 100))
    block = re.sub(r'(<wp:docPr id=")(\d+)', lambda m: m.group(1) + str(next(ids)), block)

    # into the copy: after the section end of chapter 4, before the references
    r = heading1(xf, Ef, "مراجع")
    s4f = section_end_before(xf, Ef, r)
    assert section_end_before(xf, Ef, heading1(xf, Ef, "یافته‌ها و تفسیر آن‌ها")) < s4f
    pos = Ef[s4f][1]
    x2 = xf[:pos] + block + xf[pos:]

    # checks
    E2 = body_elems(x2)
    h1 = [ptext(x2[a:b]).strip() for a, b, t in E2 if 'w:val="Heading1"' in x2[a:b][:400]]
    assert h1 == ["روش پژوهش", "یافته‌ها و تفسیر آن‌ها", "جمع‌بندی و پیشنهادها", "مراجع", "پیوست‌ها"], h1
    t_m = [ptext(xm[a:b]) for a, b, t in paras]
    k5 = heading1(x2, E2, "جمع‌بندی و پیشنهادها")
    s = section_end_before(x2, E2, k5)
    t_new = [ptext(x2[a:b]) for a, b, t in E2[s + 1:s + 1 + len(paras)]]
    assert t_new == t_m
    assert len(E2) == len(Ef) + len(paras)
    (F / "word/document.xml").write_text(x2, encoding="utf-8")
    print(f"{F}: chapter 5 added ({len(paras)} paragraphs, {n_bm} bookmarks dropped)")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
