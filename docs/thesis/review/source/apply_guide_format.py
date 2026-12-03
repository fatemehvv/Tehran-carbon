# -*- coding: utf-8 -*-
"""Step 17b of the rebuild: the page and type format of the university guide, for the main thesis and the review copy.

  python apply_guide_format.py <unpacked docx dir>

The guide (sections 5-2 to 5-6) and what this script sets:
  page      margins top and bottom 3 cm, right and left 2.5 cm in every section (text width 16 cm); tables and
            pictures wider than that are scaled down
  type      body B Nazanin 14 / Times New Roman 12, line spacing 1.2 (tables, the cover and form pages stay single);
            headings 18 / 16 / 14, bold, black, 30 pt before and 24 pt after; captions 12, black, upright;
            footnotes 10 (Persian) / 8 (English); page numbers 12
  numbers   section numbers 2-1- and 2-1-1-; figures and tables numbered per chapter and in parentheses, "شکل (۲-۱)"
            (in an appendix "جدول (الف-۱)"), in the captions, in the cross-references and in the text; equations
            "(n-chapter)" at the right end of their line, so the chapter shows on the right as in the guide's example
            (Persian digits keep their written order in a left-to-right line)
  spacing   about 30 pt between the text and figures, tables and equations; the abstracts stay on one page (single
            spaced, as the cover and form pages)
  lists     table of contents: sections 4 and subsections 8 characters in from the right; the empty paragraphs before
            the headings of the lists of figures, tables and abbreviations cannot open an empty page
The table of contents and the lists of figures and tables are rebuilt afterwards (tocfix_v2.py structure).
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "v2_source"))
from docxutil import body_elems, esc, ptext  # noqa: E402

FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
TEXT_W = 11906 - 1418 - 1418                    # A4 width minus the right and left margins (twips)
MAX_EMU = TEXT_W * 635
PPR_ORDER = ["pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl", "numPr", "suppressLineNumbers",
             "pBdr", "shd", "tabs", "suppressAutoHyphens", "kinsoku", "wordWrap", "overflowPunct", "topLinePunct",
             "autoSpaceDE", "autoSpaceDN", "bidi", "adjustRightInd", "snapToGrid", "spacing", "ind", "contextualSpacing",
             "mirrorIndents", "suppressOverlap", "jc", "textDirection", "textAlignment", "textboxTightWrap", "outlineLvl",
             "divId", "cnfStyle", "rPr", "sectPr", "pPrChange"]
RPR_ORDER = ["rStyle", "rFonts", "b", "bCs", "i", "iCs", "caps", "smallCaps", "strike", "dstrike", "outline", "shadow",
             "emboss", "imprint", "noProof", "snapToGrid", "vanish", "webHidden", "color", "spacing", "w", "kern",
             "position", "sz", "szCs", "highlight", "u", "effect", "bdr", "shd", "fitText", "vertAlign", "rtl", "cs",
             "em", "lang", "eastAsianLayout", "specVanish", "oMath"]


def fa(n):
    return str(n).translate(FA)


def children(inner):
    """direct child elements of an xml fragment: [(local name, xml)]"""
    out, depth, start, name = [], 0, None, None
    for m in re.finditer(r"<(/?)w:(\w+)[^>]*?(/?)>", inner):
        close, tag, empty = m.group(1), m.group(2), m.group(3)
        if not close:
            if depth == 0:
                start, name = m.start(), tag
            if empty:
                if depth == 0:
                    out.append((name, inner[start:m.end()]))
            else:
                depth += 1
        else:
            depth -= 1
            if depth == 0:
                out.append((name, inner[start:m.end()]))
    return out


def set_kids(block, changes, order):
    """block '<w:pPr>..</w:pPr>' (or rPr): each child named in changes replaced (None removes it), in schema order"""
    assert not block.endswith("/>"), block
    a = block.index(">") + 1
    b = block.rindex("</")
    kids = [(t, k) for t, k in children(block[a:b]) if t not in changes]
    for tag, new in changes.items():
        if new is None:
            continue
        pos = order.index(tag)
        j = next((j for j, (t, k) in enumerate(kids) if t in order and order.index(t) > pos), len(kids))
        kids.insert(j, (tag, new))
    return block[:a] + "".join(k for t, k in kids) + block[b:]


def set_ppr(p, **changes):
    """change children of the pPr of paragraph p (created if absent); keys are tag names"""
    m = re.match(r"<w:p(?: [^>]*)?>", p)
    q = m.end()
    if p.startswith("<w:pPr>", q):
        e = p.index("</w:pPr>", q) + len("</w:pPr>")
        return p[:q] + set_kids(p[q:e], changes, PPR_ORDER) + p[e:]
    return p[:q] + set_kids("<w:pPr></w:pPr>", changes, PPR_ORDER) + p[q:]


def spacing(p, **attrs):
    """set attributes of w:spacing in the pPr of p, keeping the others"""
    m = re.match(r"<w:p(?: [^>]*)?>(<w:pPr>.*?</w:pPr>)?", p, flags=re.S)
    old = re.search(r"<w:spacing [^>]*/>", m.group(1) or "")
    at = dict(re.findall(r'w:(\w+)="([^"]*)"', old.group(0))) if old else {}
    at.update({k: str(v) for k, v in attrs.items()})
    keys = [k for k in ("before", "beforeLines", "beforeAutospacing", "after", "afterLines", "afterAutospacing", "line",
                        "lineRule") if k in at]
    return set_ppr(p, spacing="<w:spacing " + " ".join(f'w:{k}="{at[k]}"' for k in keys) + "/>")


# ------------------------------------------------------------------ styles, numbering, sections
def style_edit(s, sid, ppr=None, rpr=None, must=True):
    m = re.search(r'<w:style [^>]*w:styleId="%s"[^>]*>.*?</w:style>' % sid, s, flags=re.S)
    if not m and not must:
        return s
    assert m, sid
    blk = m.group(0)
    for kind, changes, order in (("pPr", ppr, PPR_ORDER), ("rPr", rpr, RPR_ORDER)):
        if not changes:
            continue
        mm = re.search(rf"<w:{kind}>.*?</w:{kind}>", blk, flags=re.S)
        if mm:
            blk = blk[:mm.start()] + set_kids(mm.group(0), changes, order) + blk[mm.end():]
        else:
            new = set_kids(f"<w:{kind}></w:{kind}>", changes, order)
            at = blk.find("<w:rPr>") if kind == "pPr" else -1
            at = at if at >= 0 else blk.index("</w:style>")
            blk = blk[:at] + new + blk[at:]
    return s[:m.start()] + blk + s[m.end():]


def styles(s):
    tnr = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="B Nazanin"/>'
    sz = lambda a, b: {"sz": f'<w:sz w:val="{a}"/>', "szCs": f'<w:szCs w:val="{b}"/>'}
    s = style_edit(s, "Normal", ppr={"spacing": '<w:spacing w:before="200" w:line="288" w:lineRule="auto"/>'}, rpr=sz(24, 28))
    head = {"spacing": '<w:spacing w:before="600" w:after="480"/>'}
    for sid, (a, b) in {"Heading1": (32, 36), "Heading2": (28, 32), "Heading3": (24, 28)}.items():
        rp = {"rFonts": tnr, "b": "<w:b/>", "bCs": "<w:bCs/>", "color": None, **sz(a, b)}
        s = style_edit(s, sid, ppr=head, rpr=rp)
        s = style_edit(s, sid + "Char", rpr=rp, must=False)
    toc_tab = '<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="7938"/></w:tabs>'
    s = style_edit(s, "TOC1", ppr={"tabs": toc_tab, "spacing": '<w:spacing w:before="0" w:line="240" w:lineRule="auto"/>'},
                   rpr={"color": None})
    for sid, ind in (("TOC2", 567), ("TOC3", 1134)):                  # sections 4 and subsections 8 characters in
        s = style_edit(s, sid, ppr={"ind": f'<w:ind w:left="{ind}"/>'})    # (left = the leading edge in an RTL paragraph)
    s = style_edit(s, "TableofFigures", ppr={"spacing": '<w:spacing w:line="240" w:lineRule="auto"/>'})
    s = style_edit(s, "Caption", rpr={"i": None, "iCs": None, "color": None, **sz(20, 24)})
    s = style_edit(s, "FootnoteText", rpr={"rFonts": '<w:rFonts w:cs="B Nazanin"/>', **sz(16, 20)})
    s = style_edit(s, "Footer", ppr={"tabs": f'<w:tabs><w:tab w:val="center" w:pos="{TEXT_W // 2}"/><w:tab w:val="right" w:pos="{TEXT_W}"/></w:tabs>'},
                   rpr=sz(24, 24))
    s = style_edit(s, "PageNumber", rpr={"rFonts": tnr, **sz(24, 24)})
    s = style_edit(s, "Header", ppr={"tabs": f'<w:tabs><w:tab w:val="right" w:pos="{TEXT_W}"/></w:tabs>'},
                   rpr={"rFonts": '<w:rFonts w:cs="B Nazanin"/>'})
    return s


def numbering(n):
    """section numbers 2-1- and 2-1-1- (guide 5-2); level 1 stays hidden: the chapter page shows "فصل دوم" above the
    title, and Word's own table of contents then reads "فصل 2: ..." """
    a = re.search(r'<w:num w:numId="44">.*?</w:num>', n, flags=re.S).group(0)
    aid = re.search(r'w:abstractNumId w:val="(\d+)"', a).group(1)
    m = re.search(r'<w:abstractNum [^>]*w:abstractNumId="%s"[^>]*>.*?</w:abstractNum>' % aid, n, flags=re.S)
    blk = m.group(0)
    for lv, txt in ((0, "فصل %1:"), (1, "%1-%2-"), (2, "%1-%2-%3-")):
        blk, k = re.subn(r'(<w:lvl w:ilvl="%d"[^>]*>.*?<w:lvlText w:val=")[^"]*(")' % lv, r"\g<1>" + txt + r"\2", blk,
                         count=1, flags=re.S)
        assert k == 1
    start = re.search(r'<w:lvlOverride w:ilvl="0"><w:startOverride w:val="(\d+)"/>', a)
    return n[:m.start()] + blk + n[m.end():], int(start.group(1)) if start else 1


def margins(x):
    def one(m):
        t = m.group(0)
        for k, v in (("top", 1701), ("bottom", 1701), ("right", 1418), ("left", 1418)):
            t = re.sub(rf'w:{k}="\d+"', f'w:{k}="{v}"', t)
        return t
    x, k = re.subn(r"<w:pgMar [^>]*/>", one, x)
    return x, k


# ------------------------------------------------------------------ body
def fields(seg):
    """complex fields of seg: (begin index, separate-run end, end-run start, instruction text)"""
    out = []
    for b in re.finditer(r'<w:fldChar w:fldCharType="begin"/>', seg):
        s = seg.find('<w:fldChar w:fldCharType="separate"/>', b.end())
        nb = seg.find('<w:fldChar w:fldCharType="begin"/>', b.end())
        if s < 0 or (0 <= nb < s):
            continue
        e = seg.find('<w:fldChar w:fldCharType="end"/>', s)
        instr = "".join(re.findall(r"<w:instrText[^>]*>([^<]*)</w:instrText>", seg[b.end():s])).strip()
        s_end = seg.index("</w:r>", s) + len("</w:r>")
        e_run = max(seg.rfind("<w:r>", s_end, e), seg.rfind("<w:r ", s_end, e))
        out.append((b.start(), s_end, e_run, instr))
    return out


def main(D):
    W = D / "word"
    s = (W / "styles.xml").read_text(encoding="utf-8")
    (W / "styles.xml").write_text(styles(s), encoding="utf-8")
    n, ch0 = numbering((W / "numbering.xml").read_text(encoding="utf-8"))
    (W / "numbering.xml").write_text(n, encoding="utf-8")

    x = (W / "document.xml").read_text(encoding="utf-8")
    assert re.search(r"<w:instrText[^>]*>[^<]*SEQ", x), "already applied (no SEQ field left)"
    x, nmar = margins(x)
    E = body_elems(x)
    P = [x[a:b] for a, b, t in E]
    sty = [(re.search(r'<w:pStyle w:val="([^"]+)"', p[:500]) or [None, None])[1] if t == "p" else None for p, (a, b, t) in zip(P, E)]
    numbered = lambda i: '<w:numId w:val="0"/>' not in P[i][:600]
    new = {}

    # ---- chapters and captions
    ch, k1, caps, label, app = None, 0, [], {}, False
    count = {}
    for i, p in enumerate(P):
        if sty[i] == "Heading1":
            app = not numbered(i)                      # references and appendices have no number
            ch = None if app else fa(ch0 + k1)
            k1 += 0 if app else 1
        elif sty[i] == "Heading2" and app:
            m = re.match(r"پیوست ([آ-ی]+):", ptext(p).strip())
            ch = m.group(1) if m else None
        elif sty[i] in ("Caption", "CaptionforTables") and "SEQ" in p:
            m = re.match(r"(شکل|جدول) (\d+)- ?", ptext(p))
            assert m and ch, ptext(p)[:60]
            kind, old = m.group(1), m.group(2)
            assert (sty[i] == "Caption") == (kind == "شکل")
            count[(ch, kind)] = count.get((ch, kind), 0) + 1
            lab = f"({ch}-{fa(count[(ch, kind)])})"
            assert (kind, old) not in label
            label[(kind, old)] = lab
            caps.append((i, kind, old, lab))
    bm = {}
    for i, kind, old, lab in caps:
        p = P[i]
        for name in re.findall(r'<w:bookmarkStart w:id="\d+" w:name="([^"]+)"/>', p):
            bm[name] = f"{kind} {lab}"
        # caption: "<kind> (ch-n) title"; the _Ref bookmarks (targets of the cross-references) hold the label only
        fl = [f for f in fields(p) if f[3].startswith("SEQ")]
        assert len(fl) == 1
        b0, s_end, e_run, instr = fl[0]
        end_run = p.index("</w:r>", e_run) + len("</w:r>")
        head, tail = p[:b0], p[end_run:]
        head = head[:max(head.rfind("<w:r>"), head.rfind("<w:r "))]          # drop the run holding fldChar begin
        refs = re.findall(r'<w:bookmarkStart w:id="(\d+)" w:name="_Ref[^"]*"/>', p)
        pre = re.sub(r"<w:r(?: [^>]*)?>.*?</w:r>", "", head, flags=re.S)    # pPr and bookmark starts, without "شکل "
        assert ptext(head).strip() == kind, ptext(head)
        ends_ref = "".join(f'<w:bookmarkEnd w:id="{r}"/>' for r in refs)
        tail = re.sub(r'<w:bookmarkEnd w:id="(%s)"/>' % "|".join(refs), "", tail) if refs else tail
        tn = re.search(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)", tail)
        assert tn.group(2).startswith("-"), tn.group(2)
        tail = tail[:tn.start()] + tn.group(1).replace("<w:t>", '<w:t xml:space="preserve">') + " " + tn.group(2)[1:].lstrip() + tn.group(3) + tail[tn.end():]
        rpr = "<w:rPr><w:rtl/></w:rPr>"
        new[i] = pre.replace("</w:p>", "") + f'<w:r>{rpr}<w:t xml:space="preserve">{esc(kind)} {lab}</w:t></w:r>' + ends_ref + tail

    # ---- cross-references (REF fields) and the figure and table numbers written in the text
    lists = {"TOC1", "TOC2", "TOC3", "TableofFigures", "Caption", "CaptionforTables"}
    nref, nlit = 0, 0
    pat = re.compile(r"(شکل|جدول)([  ])([0-9]+)(?![0-9])")
    for i, p in enumerate(P):
        if sty[i] in lists or i in new:
            continue
        q = p
        for b0, s_end, e_run, instr in reversed(fields(q)):
            m = re.match(r"REF (\S+)", instr)
            if not m or (m.group(1) not in bm and not m.group(1).startswith("_Ref")):
                continue
            assert m.group(1) in bm, instr
            res = q[s_end:e_run]
            rp = re.search(r"<w:rPr>.*?</w:rPr>", res, flags=re.S)
            rp = re.sub(r"<w:noProof/>", "", rp.group(0)) if rp else "<w:rPr><w:rtl/></w:rPr>"
            q = q[:s_end] + f'<w:r>{rp}<w:t xml:space="preserve">{esc(bm[m.group(1)])}</w:t></w:r>' + q[e_run:]
            nref += 1
        # numbers written in the text (the field results were just replaced and no longer match)
        nlit += sum(len(pat.findall(t)) for t in re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", q))
        q, k = re.subn(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)",
                       lambda t: t.group(1) + pat.sub(lambda m: m.group(1) + m.group(2) + label[(m.group(1), m.group(3))], t.group(2)) + t.group(3), q)
        if q != p:
            new[i] = q
    left = [(i, m.group(0)) for i, p in enumerate(P) if sty[i] not in lists
            for m in pat.finditer(ptext(new.get(i, p)))]
    assert not left, left[:5]

    # ---- equations: "(n-chapter)" at the right end, the formula centred
    neq = 0
    for i, p in enumerate(P):
        if "<m:oMath" not in p or E[i][2] != "p":
            continue
        q = new.get(i, p)
        assert "<w:bookmarkStart" not in q, "equation with a bookmark"
        body = re.sub(r"<m:oMath>.*?</m:oMath>", "", q, flags=re.S)
        num = re.fullmatch(r"\(([۰-۹]+)-([۰-۹]+)\)", ptext(body).strip())
        assert num, ptext(body)
        maths = re.findall(r"<m:oMath>.*?</m:oMath>", q, flags=re.S)
        ppr = re.search(r"<w:pPr>.*?</w:pPr>", q, flags=re.S).group(0)
        rpr = '<w:rPr><w:rFonts w:hint="cs"/><w:lang w:bidi="fa-IR"/></w:rPr>'
        q = (q[:q.index("<w:pPr>")] + ppr + "<w:r><w:tab/></w:r>" + "".join(maths) + "<w:r><w:tab/></w:r>"
             + f"<w:r>{rpr}<w:t>({num.group(2)}-{num.group(1)})</w:t></w:r></w:p>")
        q = set_ppr(q, tabs=f'<w:tabs><w:tab w:val="center" w:pos="{TEXT_W // 2}"/><w:tab w:val="right" w:pos="{TEXT_W}"/></w:tabs>')
        new[i] = spacing(q, before=600, after=400)
        neq += 1

    # ---- about 30 pt between the text and figures and tables
    for i, kind, old, lab in caps:
        if kind == "شکل":
            j = i - 1
            assert "<w:drawing>" in P[j], ptext(P[i])[:40]
            new[j] = spacing(new.get(j, P[j]), before=600)
            new[i] = spacing(new[i], after=400)
        else:
            new[i] = spacing(new[i], before=600)
            t = next(j for j in range(i + 1, len(P)) if E[j][2] == "tbl")
            nx = t + 1
            if E[nx][2] == "p" and ptext(new.get(nx, P[nx])).strip():
                new[nx] = spacing(new.get(nx, P[nx]), before=600)

    # ---- tables (single line spacing inside, no wider than the text) and pictures
    ntb = nim = 0
    for i, p in enumerate(P):
        q = new.get(i, p)
        if E[i][2] == "tbl":
            assert q.count("<w:tbl>") == 1, "nested table"
            grid = [int(g) for g in re.findall(r'<w:gridCol w:w="(\d+)"/>', q)]
            if sum(grid) > TEXT_W:
                f = TEXT_W / sum(grid)
                q = re.sub(r'<w:gridCol w:w="(\d+)"/>', lambda m: f'<w:gridCol w:w="{int(int(m.group(1)) * f)}"/>', q)
                q = re.sub(r'<w:tcW w:w="(\d+)" w:type="dxa"/>', lambda m: f'<w:tcW w:w="{int(int(m.group(1)) * f)}" w:type="dxa"/>', q)
                q = re.sub(r'<w:tblW w:w="(\d+)" w:type="dxa"/>', lambda m: f'<w:tblW w:w="{min(int(m.group(1)), TEXT_W)}" w:type="dxa"/>', q)
                ntb += 1
            q = re.sub(r"<w:p(?: [^>]*)?>.*?</w:p>", lambda m: spacing(m.group(0), line=240, lineRule="auto"), q, flags=re.S)
        for d in re.findall(r"<w:drawing>.*?</w:drawing>", q, flags=re.S):
            cx, cy = map(int, re.search(r'<wp:extent cx="(\d+)" cy="(\d+)"', d).groups())
            if cx > MAX_EMU:
                f = MAX_EMU / cx
                d2 = d.replace(f'cx="{cx}" cy="{cy}"', f'cx="{MAX_EMU}" cy="{int(cy * f)}"')
                assert d2.count(f'cx="{MAX_EMU}"') >= 1
                q = q.replace(d, d2)
                nim += 1
        if q != p:
            new[i] = q

    # ---- the cover, form and English title pages keep single spacing
    i_first = next(i for i in range(len(P)) if sty[i] == "Heading2")          # abstract or contents heading
    en = [i for i in range(len(P)) if ptext(P[i]).startswith("Iran University of Science")]
    single = list(range(i_first)) + ([j for j in range(en[0] - 1, len(P))] if en else [])
    for i in single:
        if E[i][2] == "p":
            new[i] = spacing(new.get(i, P[i]), line=240, lineRule="auto")
    # English title pages: left to right ("By:", not ":By")
    for i in (range(en[0] - 1, len(P)) if en else []):
        if E[i][2] == "p":
            new[i] = set_ppr(new.get(i, P[i]), bidi='<w:bidi w:val="0"/>')
    # the abstract keeps to one page: its heading at the top of the page, less space between its paragraphs and single
    # line spacing, as on the other front pages (the approved text stays whole)
    for title, stop in (("چکيده", "واژگان کلیدی:"), ("Abstract", "Keywords:")):
        ia = next((i for i in range(len(P)) if sty[i] == "Heading2" and ptext(P[i]).strip() == title), None)
        if ia is None:
            continue
        new[ia] = spacing(new.get(ia, P[ia]), before=0, after=120)
        j = ia + 1
        while not ptext(P[j]).startswith(stop):
            if ptext(P[j]).strip():
                new[j] = spacing(new.get(j, P[j]), before=0 if j == ia + 1 else 120, line=240, lineRule="auto")
            else:
                assert not re.search(r"<w:drawing|<w:br |<w:sectPr|<w:bookmark", P[j])
                new[j] = ""                                    # the blank line before the keywords: space instead
            j += 1
            assert j < ia + 8, title
        new[j] = spacing(new.get(j, P[j]), before=240, line=240, lineRule="auto")      # the keywords
        n = j + 1                     # a page-break paragraph after a full page would open an empty page: the next
        if (E[n][2] == "p" and 'w:type="page"' in P[n] and not ptext(P[n]).strip()     # page starts with a break
                and not re.search(r"<w:drawing|<w:sectPr|<w:bookmark", P[n]) and E[n + 1][2] == "p"):
            new[n] = ""
            new[n + 1] = set_ppr(new.get(n + 1, P[n + 1]), pageBreakBefore="<w:pageBreakBefore/>")
    # the headings of the lists of figures, tables and abbreviations open with a page break, after the field end of the
    # list before them (and, after the contents, an empty paragraph). When that list fills its last page to the
    # bottom, these empty paragraphs move to a page of their own and the break leaves it blank: the empty paragraph
    # goes and the field-end paragraph is one point high
    for i in range(len(P)):
        if ptext(P[i]).strip() in ("فهرست اشکال", "فهرست جداول", "فهرست اختصارها") and 'w:type="page"' in P[i]:
            j = i - 1
            while E[j][2] == "p" and not ptext(P[j]).strip():
                assert not re.search(r"<w:drawing|<w:sectPr|<w:bookmark|<w:br ", P[j]), j
                if 'w:fldCharType="end"' in P[j]:
                    new[j] = spacing(new.get(j, P[j]), before=0, after=0, line=20, lineRule="exact")
                else:
                    new[j] = ""
                j -= 1
    # list entries: dot leader at the same place as in the styles
    for i in range(len(P)):
        if sty[i] in ("TOC1", "TOC2", "TOC3", "TableofFigures"):
            q = new.get(i, P[i]).replace('w:leader="dot" w:pos="9060"', 'w:leader="dot" w:pos="7938"')
            if q != P[i]:
                new[i] = q

    out, pos = [], 0
    for i in sorted(new):
        out += [x[pos:E[i][0]], new[i]]
        pos = E[i][1]
    x = "".join(out) + x[pos:]
    (W / "document.xml").write_text(x, encoding="utf-8")
    seq_left = sum(1 for i in re.findall(r"<w:instrText[^>]*>([^<]*)<", x) if "SEQ" in i)
    assert seq_left == 0, seq_left
    nf = sum(1 for c in caps if c[1] == "شکل")
    print(f"step 17b: {nmar} sections, {nf} figure and {len(caps) - nf} table captions, {nref} cross-references, "
          f"{nlit} numbers in the text, {neq} equations, {ntb} tables and {nim} pictures narrowed; chapters from {ch0}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
