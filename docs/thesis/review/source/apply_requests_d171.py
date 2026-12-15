# -*- coding: utf-8 -*-
"""Request د۱۷۱ of the review (docs/thesis/review/requests.md): chapter 3 shortened (about half its length).

    python apply_requests_d171.py <unpacked main thesis> main
    python apply_requests_d171.py <unpacked full ch3-4 copy (RQ1-RQ4)> full

The RQ1-RQ2 review copy is not changed (the author's wish).

The texts are in d171_text.py (markup and numbering of the body items of chapter 3 as in apply_requests_d161). Here:
  1. every changed paragraph is rebuilt from its markup; a footnote or a field is taken from the same paragraph first,
     then from the paragraphs of chapter 3 that change or go (so a footnote can move with its term); footnotes no
     paragraph takes any more are removed from footnotes.xml;
  2. paragraphs, equations and captions marked None go (a caption with its table and the empty paragraph after it):
     tables 3-4 (road classes), 3-6 (hyperparameters) and 3-10 (main comparisons); equations 3-2, 3-3, 3-4, 3-6,
     3-11, 3-12 and 3-13 (said in words where they are needed); the symbol φ of table 3-8 goes with equation 3-12;
  3. tables and equations of chapter 3 are renumbered (captions, equation labels, REF field results and plain
     mentions); no other chapter mentions them;
  4. main thesis: rows of the list of abbreviations no longer used anywhere go; the old chapter 3 is kept in
     docs/thesis/review/removed/d171_ch3_before.md.
Checks: no number that chapter 3 did not have; every citation of chapter 3 kept and the order of first citation
unchanged (so the reference list keeps its numbers); every REF field has its bookmark; nothing outside chapter 3
changes (except the list of abbreviations); house style of the new texts.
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
from d171_text import NEW, CITE_FULL, OPTIONAL_FN, TABLES, EQUATIONS, GONE_KIND  # noqa: E402

FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
EN = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
PARA = re.compile(r"<w:p\b(?:(?!<w:p\b).)*?</w:p>", re.S)
ROW = re.compile(r"<w:tr\b(?:(?!<w:tr\b).)*?</w:tr>", re.S)
BANNED = ("مانند", "برای نمونه", "مثلا", "مثلاً", "از جمله", "می‌گردد", "گردید", "از آنجا که", "أ", "إ")
CH3_SHA = "416aace70d77"     # norm()ed text of the body items of chapter 3 before d171 (same in both copies)


def fa(n):
    return str(n).translate(FA)


def num(s):
    return int(s.translate(EN))


def ch3_range(x):
    it = L.chapter3(x)
    return it[0][2], it[-1][3]


def item_text(x, fnt, i, k, a, b):
    p = x[a:b]
    if k == "P":
        return L.markup(L.pieces(p, fnt))
    return L.ptext(p)


def ch3_sha(x, fnt):
    return L.sha("\n".join(item_text(x, fnt, *t) for t in L.chapter3(x)))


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


def ch3_plain(x):
    """the text of chapter 3 as Word shows it: body items and tables"""
    a, b = ch3_range(x)
    return L.ptext(x[a:b].replace("</w:p>", "</w:p><w:t> </w:t>"))


def main():
    D, which = Path(sys.argv[1]), sys.argv[2]
    assert which in ("main", "full"), which
    MAIN = which == "main"
    DOC, FNX = D / "word/document.xml", D / "word/footnotes.xml"
    x0 = x = DOC.read_text(encoding="utf-8")
    fx = FNX.read_text(encoding="utf-8")
    fnt = L.footnotes(fx)
    items = L.chapter3(x)
    assert len(items) == 164, ("d171 is already applied?", len(items))
    sha = ch3_sha(x, fnt)
    assert sha == CH3_SHA, ("chapter 3 is not the one d171 was written for", sha)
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
    used_fn, used_fld = set(), set()
    have_fn = {t for _, t, _ in pool_fn}

    def fn_match(want, have):
        return have == want or (want.endswith("…") and have.startswith(want[:-1]))

    targets = {}
    for i, t in NEW.items():
        if t is None:
            continue
        if not MAIN:
            t = re.sub(r"\[([۰-۹]+)\]", lambda m: "[" + fa(CITE_FULL[num(m.group(1))]) + "]", t)
        t = re.sub(r"\{FN:(.+?)\}", lambda m: m.group(0) if m.group(1) not in OPTIONAL_FN or m.group(1) in have_fn else "", t)
        targets[i] = L.parse(L.NBSP.sub("\xa0[", t))

    # claim footnotes and fields: own paragraph first, then the others that change or go
    claim = {}
    for rnd in (0, 1):
        for i, toks in targets.items():
            for j, (k, t) in enumerate(toks):
                if k not in ("FN", "FLD") or (i, j) in claim:
                    continue
                pool, used = (pool_fn, used_fn) if k == "FN" else (pool_fld, used_fld)
                hit = [n for n, (o, tt, _) in enumerate(pool) if n not in used and (o == i or rnd == 1)
                       and (fn_match(t, tt) if k == "FN" else tt == t)]
                if not hit:
                    assert rnd == 0, (i, "no", k, t)
                    continue
                if k == "FLD":
                    instr = {re.search(r"<w:instrText[^>]*>([^<]*)<", pool[n][2]).group(1) for n in hit}
                    assert len(instr) == 1, (i, "fields of different targets", t, instr)
                used.add(hit[0])
                claim[(i, j)] = pool[hit[0]][2]
    dropped_fn = [t for n, (o, t, _) in enumerate(pool_fn) if n not in used_fn]
    dropped_fld = [(o, t, re.search(r"<w:instrText[^>]*>([^<]*)<", xml).group(1).strip())
                   for n, (o, t, xml) in enumerate(pool_fld) if n not in used_fld]

    # ------------------------------------------------------------ edits (from the end)
    edits = []
    for i, k, a, b in items:
        if i not in NEW:
            continue
        p = x[a:b]
        if NEW[i] is None:
            if k == "CAP":
                t0 = x.index("<w:tbl>", b)
                assert x[b:t0].strip() == "", (i, "something between the caption and its table")
                t1 = x.index("</w:tbl>", t0) + len("</w:tbl>")
                e = PARA.match(x, t1)
                assert e and L.ptext(e.group(0)) == "" and "<w:drawing" not in e.group(0), (i, "no empty paragraph")
                b = e.end()
            edits.append((a, b, ""))
            continue
        head = p[:p.index("</w:pPr>") + 8] if "</w:pPr>" in p else p[:p.index(">") + 1]
        body = []
        for j, (kk, t) in enumerate(targets[i]):
            if kk in ("FN", "FLD"):
                body.append(claim[(i, j)])
            elif t:
                body.append(L.run(kk, t))
        edits.append((a, b, head + "".join(body) + "</w:p>"))
    for a, b, new in sorted(edits, reverse=True):
        x = x[:a] + new + x[b:]

    # the symbol φ of table 3-8 was defined only by equation 3-12, which goes
    a3, b3 = ch3_range(x)
    assert x.count("(φ)") == 1 and x.index("(φ)") in range(a3, b3) and " (φ)</w:t>" in x, "φ"
    x = x.replace(" (φ)</w:t>", "</w:t>", 1)

    # ------------------------------------------------------------ renumber tables and equations of chapter 3
    A, B = ch3_range(x)
    for name in ref_names(x[:A] + x[B:]):
        assert not name.startswith(("_Reft_", "_Refe_")) or name not in x[A:B], ("a field outside chapter 3", name)
    PAT = re.compile(r"(جدول|رابطه) \(?(۳-([۰-۹]+))")
    EQL = re.compile(r"\((([۰-۹]+)-۳)\)")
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
        is_eq = "<m:oMath" in p and EQL.fullmatch(full.strip())
        subs = []
        if is_eq:
            mm = EQL.search(full)
            subs.append((mm.start(1), mm.end(1), fa(EQUATIONS[num(mm.group(2))]) + "-۳", "eq"))
        else:
            for mm in PAT.finditer(full):
                table = mm.group(1) == "جدول"
                new = "۳-" + fa((TABLES if table else EQUATIONS)[num(mm.group(3))])
                subs.append((mm.start(2), mm.end(2), new, "table" if table else "eq-mention"))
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
    A, B = ch3_range(x)

    # what chapter 3 now numbers
    c3 = [(k, L.ptext(x[a:b])) for _, k, a, b in L.chapter3(x)]
    caps = [t for k, t in c3 if k == "CAP" and t.startswith("جدول")]
    assert [re.match(r"جدول \((۳-[۰-۹]+)\)", t).group(1) for t in caps] == ["۳-" + fa(n) for n in range(1, 8)], caps
    eqs = [t.strip() for k, t in c3 if k == "EQ"]
    assert eqs == [f"({fa(n)}-۳)" for n in range(1, 9)], eqs
    for k, t in c3:
        for mm in PAT.finditer(t):
            assert 1 <= num(mm.group(3)) <= (7 if mm.group(1) == "جدول" else 8), mm.group(0)

    # ------------------------------------------------------------ checks
    A0, B0 = ch3_range(x0)
    assert x[:A] == x0[:A0] and x[B:] == x0[B0:], "something outside chapter 3 changed"
    # bookmarks and fields
    starts_ = re.findall(r'<w:bookmarkStart w:id="(\d+)" w:name="([^"]+)"', x)
    ends_ = re.findall(r'<w:bookmarkEnd w:id="(\d+)"', x)
    assert sorted(i for i, _ in starts_) == sorted(ends_), "half a bookmark"
    names = {n for _, n in starts_}
    for name in ref_names(x):
        assert name in names, ("a field without its bookmark", name)
    # numbers: none that chapter 3 did not have
    old_nums = Counter(L.NUM.findall(L.SECREF.sub(" ", ch3_plain(x0))))
    new_nums = Counter(L.NUM.findall(L.SECREF.sub(" ", ch3_plain(x))))
    assert not set(new_nums) - set(old_nums), ("new numbers", set(new_nums) - set(old_nums))
    gone_nums = sorted(set(old_nums) - set(new_nums), key=lambda s: float(s.translate(EN).replace("٫", ".")))
    # citations: all kept, first-citation order the same
    assert set(re.findall(r"\[[۰-۹]+\]", ch3_plain(x0))) == set(re.findall(r"\[[۰-۹]+\]", ch3_plain(x))), "citations"
    assert first_cites(x0) == first_cites(x), "order of first citation"
    # house style of the new texts
    for i, toks in targets.items():
        t = "".join(tt for kk, tt in toks if kk not in ("FN", "FLD"))
        for w in BANNED:
            assert w not in t, (i, "house style", w)
        assert "ي" not in t and "ك" not in t, (i, "Arabic letters")
    # section references of the new texts exist (main thesis: every heading; full copy: chapters 3 and 4)
    heads = {L.ptext(m.group(0)).split(" ")[0].rstrip("-") for m in PARA.finditer(x)
             if re.search(r'w:pStyle w:val="Heading[1-4]"', m.group(0)[:500])}
    for i, toks in targets.items():
        plain = re.sub(r"(?:جدول|رابطه|شکل) \(?[۰-۹]+-[۰-۹]+", " ", "".join(tt for kk, tt in toks if kk not in ("FN", "FLD")))
        for s in L.SECREF.findall(plain):
            if MAIN or s[0] in "۳۴":
                assert s in heads, (i, "no section", s)

    # ------------------------------------------------------------ footnotes no paragraph uses
    fn_before = re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x0)
    fn_after = re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x)
    assert len(fn_after) == len(set(fn_after)), "a footnote mark twice"
    gone_fn = sorted(set(fn_before) - set(fn_after), key=int)
    assert not set(fn_after) - set(fn_before)
    assert sorted(fnt[i] for i in gone_fn) == sorted(dropped_fn), (sorted(fnt[i] for i in gone_fn), sorted(dropped_fn))
    for i in gone_fn:
        fx, k = re.subn(rf'<w:footnote w:id="{i}">.*?</w:footnote>', "", fx, flags=re.S)
        assert k == 1, i

    # ------------------------------------------------------------ list of abbreviations (main thesis)
    abbr_gone = []
    tbs = [m for m in re.finditer(r"<w:tbl>.*?</w:tbl>", x, re.S) if "اختصار" in L.ptext(m.group(0))[:300]]
    if tbs:
        T = tbs[0]
        T0 = [m for m in re.finditer(r"<w:tbl>.*?</w:tbl>", x0, re.S) if "اختصار" in L.ptext(m.group(0))[:300]][0]
        rest0 = L.ptext(x0[:T0.start()] + x0[T0.end():]) + " " + L.ptext(FNX.read_text(encoding="utf-8"))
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

    # ------------------------------------------------------------ the old chapter 3 (main thesis)
    if MAIN:
        md = ["# فصل ۳ پیش از کوتاه شدن (درخواست د۱۷۱، ۲۴ آذر ۱۴۰۵)", "",
              "متن نسخه اصلی پس از د۱۷۰، همان‌طور که پیش از د۱۷۱ بود. پانویس‌ها داخل {FN:…}، ارجاع‌های میدانی داخل ⟦…⟧ "
              "و رابطه‌ها تنها با شماره آمده‌اند.", ""]
        a0, b0 = ch3_range(x0)
        hs = [m for m in PARA.finditer(x0, 0, a0) if 'w:pStyle w:val="Heading1"' in m.group(0)[:500]]
        for m in re.finditer(r"<w:tbl>.*?</w:tbl>|<w:p\b(?:(?!<w:p\b).)*?</w:p>", x0[hs[-1].start():b0], re.S):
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
            elif "<m:oMath" in g and not t.replace(" ", "").strip("()۰۱۲۳۴۵۶۷۸۹-"):
                md += ["[رابطه " + t + "]", ""]
            elif st.startswith("Caption"):
                md += ["**" + t + "**", ""]
            else:
                try:
                    t = L.markup(L.pieces(g, fnt))
                except AssertionError:
                    pass
                md += [("- " if "<w:numPr>" in g else "") + t, ""]
        (HERE.parent / "removed" / "d171_ch3_before.md").write_text("\n".join(md), encoding="utf-8")

    DOC.write_text(x, encoding="utf-8")
    FNX.write_text(fx, encoding="utf-8")
    print(f"d171 applied on the {which} file: {len([i for i in NEW if NEW[i] is None])} items removed, "
          f"{len(targets)} rewritten; renumbered {dict(n_ren)}")
    print("  footnotes removed:", dropped_fn)
    print("  fields removed:", dropped_fld)
    print("  numbers no longer in chapter 3:", " ".join(gone_nums))
    print("  abbreviations removed:", abbr_gone)


if __name__ == "__main__":
    main()
