# -*- coding: utf-8 -*-
"""The review copy with chapters 1, 3, 4 and 5 (d352): the ch3-5 copy plus chapter 1 of the main thesis.

    python build_ch1-3-4-5.py <unpacked ch3-5 copy> <unpacked main thesis>

Writes into the first directory. Chapter 1 of the main thesis (its cover, sections 1-1 to 1-11 and the paragraph that
closes its section) is copied unchanged before chapter 3. Three things follow from that:
  - its four footnotes come first and the ids of the others move up;
  - its one reference (Lwasa et al.) becomes [1], so every citation and reference of the copy moves up by one;
  - the headings of chapters 3 to 5 take a numbering that starts at 3, and the page numbers start at chapter 1.
The line on the cover names the chapters. The bookmarks of chapter 1 are dropped; tocfix_v2.py structure gives the
headings new ones. Run tocfix_v2.py structure and pages afterwards.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "v2_source"))
from docxutil import EN, body_elems, fa, ptext  # noqa: E402

CITE = re.compile(r"\[([۰-۹]+)\]")
H = ["روش پژوهش", "یافته‌ها و تفسیر آن‌ها", "جمع‌بندی و پیشنهادها", "مراجع", "پیوست‌ها"]


def heads(x, E):
    return {ptext(x[a:b]).strip(): k for k, (a, b, t) in enumerate(E) if 'w:val="Heading1"' in x[a:b][:400]}


def section_end_before(x, E, k):
    return max(i for i in range(k) if "<w:sectPr" in x[E[i][0]:E[i][1]])


def up_one(x):
    """Every citation number plus one. Word splits some citations over several runs, so the text nodes are read as one."""
    nodes = list(re.finditer(r"<w:t(?: [^>]*)?>([^<]*)</w:t>|</w:p>", x))
    text, at = "", []                      # the joined text (a paragraph ends with a newline) and the place of each character
    for m in nodes:
        t = m.group(1) if m.group(1) is not None else "\n"
        at += range(m.start(1), m.end(1)) if m.group(1) is not None else [-1]
        text += t
    out, pos = [], 0
    for m in CITE.finditer(text):
        a, b = at[m.start(1)], at[m.end(1) - 1] + 1
        assert b - a == len(m.group(1)), "a number split over two runs"
        out += [x[pos:a], fa(int(m.group(1).translate(EN)) + 1)]
        pos = b
    return "".join(out) + x[pos:]


def main(F: Path, M: Path) -> None:
    rd = lambda d, n: (d / "word" / n).read_text(encoding="utf-8")
    xf, xm = rd(F, "document.xml"), rd(M, "document.xml")
    Ef, Em = body_elems(xf), body_elems(xm)
    hf, hm = heads(xf, Ef), heads(xm, Em)
    if list(hf) != H:
        raise SystemExit(f"{F}: not the ch3-5 copy: {list(hf)}")

    # the copy still says what the thesis says in chapters 3 to 5 (citation numbers aside)
    same = lambda x, E, h: [CITE.sub("[]", ptext(x[a:b])) for a, b, t in E[h[H[0]]:h[H[3]]]]
    bad = [(p, q) for p, q in zip(same(xm, Em, hm), same(xf, Ef, hf)) if p != q]
    assert not bad and hm[H[3]] - hm[H[0]] == hf[H[3]] - hf[H[0]], bad[:3]

    # chapter 1 of the main thesis
    s0, s1 = section_end_before(xm, Em, hm["مقدمه"]), section_end_before(xm, Em, hm["مروری بر منابع"])
    paras = Em[s0 + 1:s1 + 1]
    block = xm[Em[s0][1]:Em[s1][1]]
    text1 = [ptext(xm[a:b]) for a, b, t in paras]
    assert all(t == "p" for a, b, t in paras)
    for w in ("endnoteReference", "<w:instrText", "<w:fldSimple", "<w:hyperlink"):
        assert w not in block, w
    rels = [dict(re.findall(r'Id="(rId\d+)"[^>]*?Target="([^"]+)"', rd(d, "_rels/document.xml.rels"))) for d in (F, M)]
    for r in set(re.findall(r'r:(?:id|embed)="(rId\d+)"', block)):
        assert rels[0][r] == rels[1][r] and (F / "word" / rels[0][r]).read_bytes() == (M / "word" / rels[1][r]).read_bytes(), r
    assert CITE.findall("".join(text1)) == ["۱"]
    block = re.sub(r"<w:bookmarkStart [^>]*/>|<w:bookmarkEnd [^>]*/>", "", block)
    top = max(int(i) for i in re.findall(r'<wp:docPr id="(\d+)"', xf))
    block = re.sub(r'(<wp:docPr id=")\d+', lambda m: f"{m.group(1)}{top + 1}", block)
    assert block.count("<wp:docPr ") == 1

    # its footnotes
    nf, nm = rd(F, "footnotes.xml"), rd(M, "footnotes.xml")
    note = lambda n, i: re.search(rf'<w:footnote w:id="{i}">.*?</w:footnote>', n, flags=re.S).group(0)
    REFN = r'(<w:footnoteReference [^>]*?w:id=")(\d+)'
    new = [note(nm, i) for _, i in re.findall(REFN, block)]
    old_notes = old = re.findall(r'<w:footnote w:id="\d+">.*?</w:footnote>', nf, flags=re.S)
    n1 = len(new)
    assert not any("r:id=" in t for t in new)
    assert [i for _, i in re.findall(REFN, xf)] == [str(i) for i in range(1, len(old) + 1)]
    assert old == [note(nf, i) for i in range(1, len(old) + 1)]
    # ids and order follow the text, because LibreOffice pairs notes by their order and Word by their id
    seq = iter(range(1, n1 + 1))
    block = re.sub(REFN, lambda m: f"{m.group(1)}{next(seq)}", block)
    xf_notes = lambda t: re.sub(REFN, lambda m: f"{m.group(1)}{int(m.group(2)) + n1}", t)
    first = nf.index(old[0])
    assert nf[first:] == "".join(old) + "</w:footnotes>"
    nf = nf[:first] + "".join(re.sub(r'w:id="\d+"', f'w:id="{i}"', t, count=1) for i, t in enumerate(new + old, 1)) + "</w:footnotes>"

    # citations and references of the copy: one up
    refs = [k for k in range(hf[H[3]], hf[H[4]]) if re.match(r"\[\d+\]", ptext(xf[Ef[k][0]:Ef[k][1]]))]
    n = len(refs)
    assert [int(re.match(r"\[(\d+)\]", ptext(xf[Ef[k][0]:Ef[k][1]])).group(1)) for k in refs] == list(range(1, n + 1))
    ref1 = next(xm[a:b] for a, b, t in Em if ptext(xm[a:b]).startswith("[1]"))
    b0 = Ef[hf[H[0]]][0]
    before = CITE.findall("".join(ptext(xf[a:b]) for a, b, t in Ef[hf[H[0]]:]))
    assert {int(c.translate(EN)) for c in before} == set(range(1, n + 1))
    body = xf_notes(up_one(xf[b0:]))
    body = re.sub(r"(<w:t(?: [^>]*)?>)\[(\d+)\](</w:t>)", lambda m: f"{m.group(1)}[{int(m.group(2)) + 1}]{m.group(3)}", body)
    i = body.index(">[2]</w:t>")
    i = max(body.rfind("<w:p>", 0, i), body.rfind("<w:p ", 0, i))
    body = body[:i] + ref1 + body[i:]

    # chapter 3 goes on with the page numbers of chapter 1; headings of chapters 3 to 5 count from 3
    assert body.count('<w:pgNumType w:start="1"/>') == 1
    body = body.replace('<w:pgNumType w:start="1"/>', "")
    num = rd(F, "numbering.xml")
    ov = '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="3"/></w:lvlOverride>'
    assert num.count(ov) == 1
    num = num.replace(ov, "")
    N = max(int(i) for i in re.findall(r'<w:num w:numId="(\d+)"', num)) + 1
    k = num.rindex("</w:num>") + len("</w:num>")
    num = num[:k] + f'<w:num w:numId="{N}"><w:abstractNumId w:val="40"/>{ov}</w:num>' + num[k:]
    a = '<w:pStyle w:val="Heading1"/><w:rPr>'
    assert body.count(a) == 3
    body = body.replace(a, f'<w:pStyle w:val="Heading1"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="{N}"/></w:numPr><w:rPr>')

    # put together: front matter of the copy, chapter 1, chapters 3 to 5, references, appendices
    p = Ef[section_end_before(xf, Ef, hf[H[0]])][1]
    front = xf[:p]
    c = "<w:t>فصل‌های سوم، چهارم و پنجم</w:t>"
    assert front.count(c) == 1
    x2 = front.replace(c, "<w:t>فصل‌های اول، سوم، چهارم و پنجم</w:t>") + block + xf[p:b0] + body

    # checks
    E2 = body_elems(x2)
    h2 = heads(x2, E2)
    assert list(h2) == ["مقدمه"] + H, list(h2)
    s = section_end_before(x2, E2, h2["مقدمه"])
    assert [ptext(x2[a:b]) for a, b, t in E2[s + 1:s + 1 + len(paras)]] == text1
    assert len(E2) == len(Ef) + len(paras) + 1
    after = CITE.findall("".join(ptext(x2[a:b]) for a, b, t in E2[h2[H[0]]:]))
    assert [int(c.translate(EN)) for c in after] == [int(c.translate(EN)) + 1 for c in before]
    strip = lambda t: re.sub(r"^\[\d+\]", "", t)
    old = [strip(ptext(xf[Ef[k][0]:Ef[k][1]])) for k in refs]
    got = [ptext(x2[a:b]) for a, b, t in E2[h2[H[3]]:h2[H[4]]] if re.match(r"\[\d+\]", ptext(x2[a:b]))]
    assert [strip(t) for t in got] == [strip(ptext(ref1))] + old
    assert [int(re.match(r"\[(\d+)\]", t).group(1)) for t in got] == list(range(1, n + 2))
    ids = re.findall(r'<w:footnoteReference [^>]*?w:id="(\d+)"', x2)
    assert ids == re.findall(r'<w:footnote w:id="(\d+)">', nf) == [str(i) for i in range(1, len(old_notes) + n1 + 1)]
    for name, t in (("document.xml", x2), ("footnotes.xml", nf), ("numbering.xml", num)):
        (F / "word" / name).write_text(t, encoding="utf-8")
    print(f"{F}: chapter 1 added ({len(paras)} paragraphs, {len(new)} footnotes); {n + 1} references, {len(after) + 1} citations")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
