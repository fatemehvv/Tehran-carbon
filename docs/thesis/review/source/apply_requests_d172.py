# -*- coding: utf-8 -*-
"""Request د۱۷۲ of the review (docs/thesis/review/requests.md): chapter 4 shortened.

    python apply_requests_d172.py <unpacked main thesis> main
    python apply_requests_d172.py <unpacked full ch3-4 copy (RQ1-RQ4)> full

The RQ1-RQ2 review copy is not changed (the author's wish).

The texts are in d172_text.py (markup and numbering of the body items of chapter 4 as in apply_requests_d162). Here,
as in apply_requests_d171 for chapter 3:
  1. every changed paragraph is rebuilt from its markup; a field is taken from the same paragraph first, then from the
     paragraphs of chapter 4 that change or go; in the full copy a field the main thesis has and the full copy has not
     (table 4-5 in item 19) stays plain text there;
  2. items marked None go: a table caption with its table and the empty paragraph after it (tables 4-11 and 4-14), a
     figure caption with the drawing before it (figure 4-4; its picture leaves the package when nothing else shows it);
  3. tables and figures of chapter 4 are renumbered (captions, REF field results and plain mentions); no other chapter
     mentions them;
  4. main thesis: rows of the list of abbreviations no longer used anywhere go; the old chapter 4 is kept in
     docs/thesis/review/removed/d172_ch4_before.md.
Checks: no number that chapter 4 did not have; every citation of chapter 4 kept and the order of first citation
unchanged; every REF field has its bookmark; nothing outside chapter 4 changes (except the list of abbreviations);
house style of the new texts; every section a new text names exists.
Then tocfix_v2.py structure (and pages).
"""
import re
import sys
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape, unescape

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply_requests_d161 as L  # noqa: E402
import apply_requests_d162 as C4  # noqa: E402  (also registers the one run formatting of chapter 4)
from d172_text import NEW, CITE_FULL, TABLES, FIGURES, GONE_KIND  # noqa: E402

FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
EN = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
PARA = re.compile(r"<w:p\b(?:(?!<w:p\b).)*?</w:p>", re.S)
ROW = re.compile(r"<w:tr\b(?:(?!<w:tr\b).)*?</w:tr>", re.S)
BANNED = ("مانند", "برای نمونه", "مثلا", "مثلاً", "از جمله", "می‌گردد", "گردید", "از آنجا که", "أ", "إ")
CH4_SHA = "20cab27f34dd"     # C4.sha of the body items [0]..[85] of chapter 4 before d172 (same in both copies)
N4 = 86                      # body items of chapter 4; the main thesis has one more (the title page of chapter 5)


def fa(n):
    return str(n).translate(FA)


def num(s):
    return int(s.translate(EN))


def items4(x):
    it = C4.chapter4(x)
    assert len(it) >= N4 and all(k != "CAP" or not L.ptext(x[a:b]).startswith("فصل") for _, k, a, b in it[:N4])
    return it


def ch4_range(x, n):
    it = C4.chapter4(x)[:n]
    return it[0][2], it[-1][3]


def item_text(x, fnt, i, k, a, b):
    p = x[a:b]
    return L.markup(L.pieces(p, fnt)) if k == "P" else L.ptext(p)


def ref_names(s):
    """the bookmarks REF fields point to (an instruction can be split over runs)"""
    out = []
    for m in re.finditer(r'w:fldCharType="begin".*?w:fldCharType="(?:separate|end)"', s, re.S):
        instr = "".join(re.findall(r"<w:instrText[^>]*>([^<]*)<", m.group(0)))
        r = re.match(r"\s*REF (\S+)", instr)
        if r:
            out.append(r.group(1))
    return out


def first_cites(x):
    order = []
    for c in re.findall(r"\[([۰-۹]+)\]", L.ptext(x)):
        if num(c) not in order:
            order.append(num(c))
    return order


def plain(x, a, b):
    """the text of x[a:b] as Word shows it: body items and tables"""
    return L.ptext(x[a:b].replace("</w:p>", "</w:p><w:t> </w:t>"))


def main():
    D, which = Path(sys.argv[1]), sys.argv[2]
    assert which in ("main", "full"), which
    MAIN = which == "main"
    DOC, FNX = D / "word/document.xml", D / "word/footnotes.xml"
    RELS = D / "word/_rels/document.xml.rels"
    x0 = x = DOC.read_text(encoding="utf-8")
    fx = FNX.read_text(encoding="utf-8")
    fnt = L.footnotes(fx)
    allit = items4(x)
    assert len(allit) == (87 if MAIN else 86), ("d172 is already applied?", len(allit))
    items = allit[:N4]
    sha = C4.sha("\n".join(item_text(x, fnt, *t) for t in items))
    assert sha == CH4_SHA, ("chapter 4 is not the one d172 was written for", sha)
    kinds = {i: k for i, k, _, _ in items}
    for i, t in NEW.items():
        want = GONE_KIND.get(i, "P")
        assert kinds[i] == want and (t is None or want == "P"), (i, kinds[i], want)
    for i in GONE_KIND:
        assert NEW[i] is None, i

    # ------------------------------------------------------------ pieces of the paragraphs that change or go
    pcs = {i: L.pieces(x[a:b], fnt) for i, k, a, b in items if i in NEW and k == "P"}
    pool_fn = [(i, t, xml) for i in sorted(pcs) for k, xml, t in pcs[i] if k == "FN"]
    pool_fld = [(i, t, xml) for i in sorted(pcs) for k, xml, t in pcs[i] if k == "FLD"]
    assert not pool_fn, "chapter 4 has no footnotes in its body"
    used_fld = set()

    targets = {}
    for i, t in NEW.items():
        if t is None:
            continue
        assert "{FN:" not in t, i
        if not MAIN:
            t = re.sub(r"\[([۰-۹]+)\]", lambda m: "[" + fa(CITE_FULL[num(m.group(1))]) + "]", t)
        targets[i] = L.parse(L.NBSP.sub("\xa0[", t))

    # claim fields: own paragraph first, then the others that change or go
    claim, plain_fld = {}, []
    for rnd in (0, 1):
        for i, toks in targets.items():
            for j, (k, t) in enumerate(toks):
                if k != "FLD" or (i, j) in claim or (i, j) in plain_fld:
                    continue
                hit = [n for n, (o, tt, _) in enumerate(pool_fld) if n not in used_fld and (o == i or rnd == 1) and tt == t]
                if not hit:
                    if rnd == 1:
                        # the main thesis has a field here, the full copy plain text (table 4-5 in item 19)
                        assert not MAIN and (i, t) == (19, "جدول (۴-۵)"), (i, "no field", t)
                        plain_fld.append((i, j))
                    continue
                instr = {"".join(re.findall(r"<w:instrText[^>]*>([^<]*)<", pool_fld[n][2])) for n in hit}
                assert len(instr) == 1, (i, "fields of different targets", t, instr)
                used_fld.add(hit[0])
                claim[(i, j)] = pool_fld[hit[0]][2]
    for i, j in plain_fld:
        targets[i][j] = ("", targets[i][j][1])
    dropped_fld = [(o, t, "".join(re.findall(r"<w:instrText[^>]*>([^<]*)<", xml)).strip())
                   for n, (o, t, xml) in enumerate(pool_fld) if n not in used_fld]

    # ------------------------------------------------------------ edits (from the end)
    edits, pics = [], []
    for i, k, a, b in items:
        if i not in NEW:
            continue
        p = x[a:b]
        if NEW[i] is None:
            if k == "CAP" and L.ptext(p).startswith("جدول"):
                t0 = x.index("<w:tbl>", b)
                assert x[b:t0].strip() == "", (i, "something between the caption and its table")
                t1 = x.index("</w:tbl>", t0) + len("</w:tbl>")
                e = PARA.match(x, t1)
                assert e and L.ptext(e.group(0)) == "" and "<w:drawing" not in e.group(0), (i, "no empty paragraph")
                b = e.end()
            elif k == "CAP":
                assert L.ptext(p).startswith("شکل"), i
                d = [m for m in PARA.finditer(x, 0, a) if m.end() == a]
                assert len(d) == 1 and "<w:drawing" in d[0].group(0) and L.ptext(d[0].group(0)) == "", (i, "no drawing before")
                pics += re.findall(r'r:embed="(rId\d+)"', d[0].group(0))
                a = d[0].start()
            edits.append((a, b, ""))
            continue
        head = p[:p.index("</w:pPr>") + 8] if "</w:pPr>" in p else p[:p.index(">") + 1]
        body = []
        for j, (kk, t) in enumerate(targets[i]):
            if kk == "FLD":
                body.append(claim[(i, j)])
            elif t:
                body.append(L.run(kk, t))
        edits.append((a, b, head + "".join(body) + "</w:p>"))
    for a, b, new in sorted(edits, reverse=True):
        x = x[:a] + new + x[b:]

    # ------------------------------------------------------------ renumber tables and figures of chapter 4
    n_new = N4 - len([i for i in NEW if NEW[i] is None])
    A, B = ch4_range(x, n_new)
    for name in ref_names(x[:A] + x[B:]):
        assert not name.startswith(("_Reft_", "_Reff_")) or name not in x[A:B], ("a field outside chapter 4", name)
    PAT = re.compile(r"(جدول|شکل) \(?(۴-([۰-۹]+))(?![-۰-۹])")
    out, last, n_ren = [], A, Counter()
    for m in PARA.finditer(x, A, B):
        p = m.group(0)
        ts = list(L.TEXT.finditer(p))
        texts = [unescape(t.group(2)) for t in ts]
        starts, pos = [], 0
        for s in texts:
            starts.append(pos)
            pos += len(s)
        full = "".join(texts)
        subs = []
        for mm in PAT.finditer(full):
            table = mm.group(1) == "جدول"
            new = "۴-" + fa((TABLES if table else FIGURES)[num(mm.group(3))])
            subs.append((mm.start(2), mm.end(2), new, "table" if table else "figure"))
        if not subs:
            continue
        texts2 = list(texts)
        for s, e, new, kind in subs:
            w = [j for j in range(len(texts)) if starts[j] <= s and e <= starts[j] + len(texts[j])]
            assert len(w) == 1, ("a number across runs", full[:60])
            j = w[0]
            o = s - starts[j]
            assert texts2[j][o:o + e - s] == full[s:e]
            texts2[j] = texts2[j][:o] + new + texts2[j][o + e - s:]
            n_ren[kind] += full[s:e] != new
        q, k0 = [], 0
        for t, s in zip(ts, texts2):
            q.append(p[k0:t.start(2)] + escape(s))
            k0 = t.end(2)
        q.append(p[k0:])
        q = "".join(q)
        expect = full
        for s, e, new, _ in sorted(subs, reverse=True):
            expect = expect[:s] + new + expect[e:]
        assert L.ptext(q) == expect
        out.append(x[last:m.start()] + q)
        last = m.end()
    out.append(x[last:])
    x = x[:A] + "".join(out)
    A, B = ch4_range(x, n_new)

    # what chapter 4 now numbers: captions in order, every mention in range, no bare number left
    c4 = [(k, L.ptext(x[a:b])) for _, k, a, b in C4.chapter4(x)[:n_new]]
    caps_t = [re.match(r"جدول \((۴-[۰-۹]+)\)", t).group(1) for k, t in c4 if k == "CAP" and t.startswith("جدول")]
    caps_f = [re.match(r"شکل \((۴-[۰-۹]+)\)", t).group(1) for k, t in c4 if k == "CAP" and t.startswith("شکل")]
    assert caps_t == ["۴-" + fa(n) for n in range(1, 15)], caps_t
    assert caps_f == ["۴-" + fa(n) for n in range(1, 10)], caps_f
    body4 = plain(x, A, B)
    for mm in PAT.finditer(body4):
        assert 1 <= num(mm.group(3)) <= (14 if mm.group(1) == "جدول" else 9), mm.group(0)
    for mm in re.finditer(r"(?<![۰-۹]-)(?<![۰-۹])۴-[۰-۹]+(?![-۰-۹])", body4):
        before = body4[max(0, mm.start() - 8):mm.start()]
        assert re.search(r"(?:جدول|شکل) \(?$|بخش $|بخش‌های $|و $", before), ("a bare number of chapter 4", before + mm.group(0))
    assert len(C4.chapter4(x)) == len(allit) - (N4 - n_new)

    # ------------------------------------------------------------ checks
    A0, B0 = ch4_range(x0, N4)
    assert x[:A] == x0[:A0] and x[B:] == x0[B0:], "something outside chapter 4 changed"
    starts_ = re.findall(r'<w:bookmarkStart w:id="(\d+)" w:name="([^"]+)"', x)
    ends_ = re.findall(r'<w:bookmarkEnd w:id="(\d+)"', x)
    assert sorted(i for i, _ in starts_) == sorted(ends_), "half a bookmark"
    names = {n for _, n in starts_}
    for name in ref_names(x):
        assert name in names, ("a field without its bookmark", name)
    old_nums = Counter(L.NUM.findall(L.SECREF.sub(" ", plain(x0, A0, B0))))
    new_nums = Counter(L.NUM.findall(L.SECREF.sub(" ", plain(x, A, B))))
    assert not set(new_nums) - set(old_nums), ("new numbers", set(new_nums) - set(old_nums))
    gone_nums = sorted(set(old_nums) - set(new_nums), key=lambda s: float(s.translate(EN).replace("٫", ".")))
    assert set(re.findall(r"\[[۰-۹]+\]", plain(x0, A0, B0))) == set(re.findall(r"\[[۰-۹]+\]", plain(x, A, B))), "citations"
    assert first_cites(x0) == first_cites(x), "order of first citation"
    for i, toks in targets.items():
        t = "".join(tt for kk, tt in toks)
        for w in BANNED:
            assert w not in t, (i, "house style", w)
        assert "ي" not in t and "ك" not in t, (i, "Arabic letters")
        assert not re.search(r"(?:(?<=\s)|(?<=\())[+\-][۰-۹]", t), (i, "a signed number without its mark")
    heads = {L.ptext(m.group(0)).split(" ")[0].rstrip("-") for m in PARA.finditer(x)
             if re.search(r'w:pStyle w:val="Heading[1-4]"', m.group(0)[:500])}
    for i, toks in targets.items():
        pl = re.sub(r"(?:جدول|رابطه|شکل) \(?[۰-۹]+-[۰-۹]+", " ", "".join(tt for kk, tt in toks))
        for s in L.SECREF.findall(pl):
            if MAIN or s[0] in "۳۴":
                assert s in heads, (i, "no section", s)

    # ------------------------------------------------------------ the picture of figure 4-4
    pics_gone = []
    rels = RELS.read_text(encoding="utf-8")
    for rid in sorted(set(pics)):
        if f'"{rid}"' in x:
            continue
        r = re.search(rf'<Relationship Id="{rid}" [^>]*Target="([^"]+)"[^>]*/>', rels)
        assert r and "relationships/image" in r.group(0), rid
        rels = rels.replace(r.group(0), "")
        if f'Target="{r.group(1)}"' not in rels:
            (D / "word" / r.group(1)).unlink()
            pics_gone.append(r.group(1))
    RELS.write_text(rels, encoding="utf-8")

    # ------------------------------------------------------------ list of abbreviations (main thesis)
    abbr_gone = []
    tbs = [m for m in re.finditer(r"<w:tbl>.*?</w:tbl>", x, re.S) if "اختصار" in L.ptext(m.group(0))[:300]]
    if tbs:
        T = tbs[0]
        T0 = [m for m in re.finditer(r"<w:tbl>.*?</w:tbl>", x0, re.S) if "اختصار" in L.ptext(m.group(0))[:300]][0]
        rest0 = L.ptext(x0[:T0.start()] + x0[T0.end():]) + " " + L.ptext(fx)
        rest = L.ptext(x[:T.start()] + x[T.end():]) + " " + L.ptext(fx)
        tbl = T.group(0)
        for r in ROW.findall(tbl)[1:]:
            ab = L.ptext(re.findall(r"<w:tc>.*?</w:tc>", r, re.S)[-1]).strip()
            pat = rf"(?<![A-Za-z]){re.escape(ab)}(?![A-Za-z0-9₂])"
            if re.search(pat, rest0) and not re.search(pat, rest):
                tbl = tbl.replace(r, "", 1)
                abbr_gone.append(ab)
        x = x[:T.start()] + tbl + x[T.end():]
    assert MAIN or not tbs

    # ------------------------------------------------------------ the old chapter 4 (main thesis)
    if MAIN:
        md = ["# فصل ۴ پیش از کوتاه شدن (درخواست د۱۷۲، ۲۴ آذر ۱۴۰۵)", "",
              "متن نسخه اصلی پس از د۱۷۱، همان‌طور که پیش از د۱۷۲ بود. ارجاع‌های میدانی داخل ⟦…⟧ آمده‌اند و شکل‌ها تنها "
              "با زیرنویس.", ""]
        hs = [m for m in PARA.finditer(x0, 0, A0) if 'w:pStyle w:val="Heading1"' in m.group(0)[:500]]
        for m in re.finditer(r"<w:tbl>.*?</w:tbl>|<w:p\b(?:(?!<w:p\b).)*?</w:p>", x0[hs[-1].start():B0], re.S):
            g = m.group(0)
            if g.startswith("<w:tbl>"):
                for r in ROW.findall(g):
                    md.append("| " + " | ".join(L.ptext(c).strip() for c in re.findall(r"<w:tc>.*?</w:tc>", r, re.S)) + " |")
                md.append("")
                continue
            st = re.search(r'w:pStyle w:val="([^"]+)"', g[:800])
            st = st.group(1) if st else ""
            t = L.ptext(g).strip()
            if not t:
                continue
            if st.startswith("Heading"):
                md += ["#" * (int(st[-1]) + 1) + " " + t, ""]
            elif st.startswith("Caption"):
                md += ["**" + t + "**", ""]
            else:
                try:
                    t = L.markup(L.pieces(g, fnt))
                except AssertionError:
                    pass
                md += [t, ""]
        (HERE.parent / "removed" / "d172_ch4_before.md").write_text("\n".join(md), encoding="utf-8")

    DOC.write_text(x, encoding="utf-8")
    print(f"d172 applied on the {which} file: {len([i for i in NEW if NEW[i] is None])} items removed, "
          f"{len(targets)} rewritten; renumbered {dict(n_ren)}")
    print("  fields removed:", dropped_fld)
    print("  fields left as plain text (full copy):", plain_fld)
    print("  pictures removed:", pics_gone)
    print("  numbers no longer in chapter 4:", " ".join(gone_nums))
    print("  abbreviations removed:", abbr_gone)


if __name__ == "__main__":
    main()
