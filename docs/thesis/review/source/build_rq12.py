# -*- coding: utf-8 -*-
"""Review copy of thesis version 2 with only research questions 1 and 2 of chapters 3 and 4.

  python build_rq12.py build <unpacked thesis_v2_chapters_1-5.docx> <out dir>
  python build_rq12.py pages <out dir> <rendering.pdf>

build:
  * keeps the cover page (with a subtitle and the date), the table of contents and the two lists, chapter 3,
    chapter 4, the reference list and the appendices (Appendix A: details of the supplementary checks); drops the
    forms, abstracts, chapters 1, 2 and 5 and the English pages
  * drops what belongs only to questions 3 and 4: sections 3-4-15 to 3-4-18 (simulator, policies, daily simulator,
    scorecard), the paragraph on choosing simulation and reinforcement learning in 3-3, sections 4-2-10 to 4-2-12,
    sections 4-3-4 and 4-3-5, the rows of questions 3 and 4 in the comparisons table, the summary table and the table
    of differences from the proposal, and the short answers to questions 3 and 4 under the summary table
  * the text of every kept paragraph is the text of version 2; only numbers change: figures, tables, section
    references, citations (renumbered by first appearance, IEEE) and footnotes; chapter numbers stay 3 and 4
  * rebuilds the table of contents and the lists of figures and tables (page numbers come from the pages step)
pages: page numbers of every entry, taken from a LibreOffice rendering (Word refreshes them on opening).
"""
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "v2_source"))
from docxutil import EN, body_elems, esc, fa, ptext  # noqa: E402

FA_DIGITS = set("۰۱۲۳۴۵۶۷۸۹")
SUBTITLE = "فصل‌های سوم و چهارم: پرسش‌های اول و دوم"
DATE = "نسخهٔ بازبینی، آذر ۱۴۰۵"


def elems(x):
    return [(s, e, t, x[s:e]) for s, e, t in body_elems(x)]


def is_h(p, level, text=None):
    return f'w:val="Heading{level}"' in p and (text is None or ptext(p).strip() == text)


def has_sect(p):
    return "<w:sectPr" in p


def splice(x, E, edits):
    out, pos = [], 0
    for i in sorted(edits):
        out += [x[pos:E[i][0]], edits[i]]
        pos = E[i][1]
    return "".join(out) + x[pos:]


def replace_text(seg, old, new):
    """replace one occurrence of old in the visible text of seg, also across runs (formatting of the first run kept)"""
    nodes = list(re.finditer(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)", seg))
    full = "".join(n.group(2) for n in nodes)
    i = full.find(old)
    assert i >= 0 and full.find(old, i + 1) < 0, (old, full[:200])
    j, acc, out = i + len(old), 0, []
    for n in nodes:
        a, b = acc, acc + len(n.group(2))
        acc = b
        if b <= i or a >= j:
            continue
        lo, hi = max(i, a) - a, min(j, b) - a
        out.append((n.start(2), n.end(2), n.group(2)[:lo] + (new if a <= i < b else "") + n.group(2)[hi:]))
    for s0, e0, t in reversed(out):
        seg = seg[:s0] + t + seg[e0:]
    return seg


def map_text_numbers(par, pattern, fn):
    """apply fn(match) -> new string for the number group (group 'n') of every match of pattern in the visible text of
    one paragraph; the matched number must sit inside one text node"""
    nodes = list(re.finditer(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)", par))
    full = "".join(n.group(2) for n in nodes)
    owner = [(k, j) for k, n in enumerate(nodes) for j in range(len(n.group(2)))]
    edits = {}
    for m in re.finditer(pattern, full):
        new = fn(m)
        if new is None or new == m.group("n"):
            continue
        s0, e0 = m.start("n"), m.end("n")
        first = owner[s0][0]
        assert all(owner[k][0] == first for k in range(s0, e0)), ("number split across runs", m.group(0))
        edits.setdefault(first, []).append((owner[s0][1], owner[e0 - 1][1] + 1, new))
    if not edits:
        return par
    out, pos = [], 0
    for k, n in enumerate(nodes):
        if k not in edits:
            continue
        t = n.group(2)
        for a, b, new in sorted(edits[k], reverse=True):
            t = t[:a] + new + t[b:]
        out += [par[pos:n.start(2)], t]
        pos = n.end(2)
    return "".join(out) + par[pos:]


def paragraphs_of(el):
    return list(re.finditer(r"<w:p[ >].*?</w:p>", el, flags=re.S))


def map_paragraphs(el, fn):
    return re.sub(r"<w:p[ >].*?</w:p>", lambda m: fn(m.group(0)), el, flags=re.S)


def same_digits(old, n):
    return fa(n) if old[0] in FA_DIGITS else str(n)


# ================================================================================================= table of contents
def set_entry(p, anchor=None, text=None, page=None):
    if anchor:
        p = re.sub(r'w:anchor="[^"]+"', f'w:anchor="{anchor}"', p)
        p, k = re.subn(r"(<w:instrText[^>]*>)(\d{6,})( </w:instrText>)", r"\g<1>" + anchor.replace("_Toc", "") + r"\3", p)
        assert k == 1, "PAGEREF target not found"
    if text is not None:                  # all text runs before the tab -> one run with the new text
        a = p.index("<w:hyperlink")
        a = p.index(">", a) + 1
        b = p.index("<w:tab/>", a)
        b = max(p.rfind("<w:r>", a, b), p.rfind("<w:r ", a, b))
        rpr = re.search(r"<w:rPr>.*?</w:rPr>", p[a:b], flags=re.S)
        p = p[:a] + f'<w:r>{rpr.group(0) if rpr else ""}<w:t xml:space="preserve">{esc(text)}</w:t></w:r>' + p[b:]
    if page is not None:                  # cached result of the PAGEREF field (the last field result in the entry)
        h = p.index("<w:hyperlink")
        m = list(re.finditer(r'(<w:fldChar w:fldCharType="separate"/></w:r>\s*<w:r(?: [^>]*)?>(?:<w:rPr>.*?</w:rPr>)?<w:t(?: [^>]*)?>)[^<]*(</w:t>)',
                             p[h:], flags=re.S))[-1]
        p = p[:h + m.start()] + m.group(1) + page + m.group(2) + p[h + m.end():]
    return p


def is_entry(p):
    return re.search(r'w:pStyle w:val="(TOC\d|TableofFigures)"', p) and "w:anchor=" in p


def toc_structure(x):
    E = elems(x)
    bid = max(int(i) for i in re.findall(r'<w:bookmarkStart w:id="(\d+)"', x)) + 1
    edits = {}

    def anchor_of(i):
        nonlocal bid
        p = edits.get(i, E[i][3])
        m = re.search(r'<w:bookmarkStart w:id="\d+" w:name="(_Toc\d+)"/>', p)
        if m:
            return m.group(1)
        name = f"_Toc8{bid:08d}"
        a = p.index("</w:pPr>") + len("</w:pPr>")
        edits[i] = p[:a] + f'<w:bookmarkStart w:id="{bid}" w:name="{name}"/>' + p[a:].replace("</w:p>", f'<w:bookmarkEnd w:id="{bid}"/></w:p>', 1)
        bid += 1
        return name

    # ---- headings of chapters 3 and 4
    h1 = next(i for i, (s, e, t, p) in enumerate(E) if is_h(p, 1, "روش پژوهش"))
    ref = next(i for i in range(h1, len(E)) if is_h(E[i][3], 1, "مراجع"))
    heads, c = [], [2, 0, 0]
    for i in range(h1, ref):
        p = E[i][3]
        lv = re.search(r'w:pStyle w:val="Heading([123])"', p)
        if not lv:
            continue
        lv = int(lv.group(1))
        assert '<w:numId w:val="0"/>' not in p, ptext(p)
        c[lv - 1] += 1
        c[lv:] = [0] * (3 - lv)
        heads.append((lv, anchor_of(i), " ـ ".join(str(n) for n in c[:lv]) + ") " + ptext(p).strip()))
    T = [i for i, (s, e, t, p) in enumerate(E) if re.search(r'w:pStyle w:val="TOC\d"', p) and "w:anchor=" in p]
    first = T[0]
    assert "instrText xml:space=\"preserve\"> TOC " in E[first][3]           # the entry that opens the TOC field
    def label(p):                         # text of the entry before its tab (the page number follows the tab)
        return ptext(p[:p.index("<w:tab/>", p.index("<w:hyperlink"))]).strip()
    by_text = {label(E[i][3]): i for i in T}
    want_front = ["فهرست مطالب", "فهرست اشکال", "فهرست جداول"]
    front = [by_text[t] for t in want_front]
    refs_entry = by_text["مراجع"]
    tmpl = {lv: next(E[i][3] for i in T if f'w:val="TOC{lv}"' in E[i][3] and ptext(E[i][3])[:1].isdigit()) for lv in (1, 2, 3)}
    new = [set_entry(E[first][3], anchor=re.search(r'w:anchor="([^"]+)"', E[front[0]][3]).group(1), text=want_front[0], page="0")]
    new += [set_entry(E[i][3], page="0") for i in front[1:]]
    new += [set_entry(tmpl[lv], anchor=a, text=label, page="0") for lv, a, label in heads]
    new += [set_entry(E[refs_entry][3], page="0")]
    new += [set_entry(E[i][3], page="0") for i in T if label(E[i][3]).startswith(("پیوست", "پيوست"))]
    edits[first] = "".join(new)
    for i in T[1:]:
        edits[i] = ""

    # ---- lists of figures and tables, from the captions in document order
    def rebuild(prefix, style):
        caps = [i for i, (s, e, t, p) in enumerate(E) if f'w:pStyle w:val="{style}"' in p and ptext(p).startswith(prefix)]
        items = [(anchor_of(i), ptext(E[i][3]).strip()) for i in caps]
        nums = [int(re.match(prefix + r" (\d+)-", t).group(1)) for a, t in items]
        assert nums == list(range(1, len(nums) + 1)), (prefix, nums)
        L = [i for i, (s, e, t, p) in enumerate(E) if 'w:val="TableofFigures"' in p and "w:anchor=" in p and ptext(p).startswith(prefix)]
        assert L == list(range(L[0], L[-1] + 1)) and len(L) >= 3
        head = E[L[0]][3]
        opens_field = "fldCharType=\"begin\"" in head.split("<w:hyperlink")[0]
        plain = E[L[1]][3]
        assert "fldCharType=\"begin\"" not in plain.split("<w:hyperlink")[0] and plain.rstrip().endswith("</w:hyperlink></w:p>")
        last = E[L[-1]][3]
        assert "fldCharType=\"end\"" not in last.split("</w:hyperlink>")[-1]      # the field ends in a later paragraph
        src = [head if opens_field else plain] + [plain] * (len(items) - 1)
        edits[L[0]] = "".join(set_entry(sp, anchor=a, text=t, page="0") for sp, (a, t) in zip(src, items))
        for i in L[1:]:
            edits[i] = ""
        return len(items)

    nf = rebuild("شکل", "Caption")
    nt = rebuild("جدول", "CaptionforTables")
    return splice(x, E, edits), {"headings": len(heads), "figures": nf, "tables": nt}


# ================================================================================================= build
def build(SRC, OUT):
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC, OUT)
    x = (OUT / "word/document.xml").read_text(encoding="utf-8")
    fx = (OUT / "word/footnotes.xml").read_text(encoding="utf-8")
    E = elems(x)
    P = [p for s, e, t, p in E]
    n = len(P)

    def find(pred, start=0, stop=None):
        return next(i for i in range(start, n if stop is None else stop) if pred(P[i]))

    # ---------------------------------------------------------------- locate
    sects = [i for i in range(n) if has_sect(P[i])]
    i_cover_end = sects[0]
    i_abs = find(lambda p: is_h(p, 2, "چکيده"))
    i_toc = find(lambda p: is_h(p, 2, "فهرست مطالب"), i_abs)
    i_front_end = find(has_sect, i_toc)
    i_ch3 = find(lambda p: is_h(p, 1, "روش پژوهش"), i_front_end)
    i_ch3_start = max(i for i in sects if i < i_ch3) + 1             # chapter title page of chapter 3
    i_ch3_end = find(has_sect, i_ch3)
    i_ch4 = find(lambda p: is_h(p, 1, "یافته‌ها و تفسیر آن‌ها"), i_ch3_end)
    i_ch4_end = find(has_sect, i_ch4)
    i_ref = find(lambda p: is_h(p, 1, "مراجع"), i_ch4_end)
    i_ref_start = max(i for i in sects if i < i_ref) + 1
    i_ref_end = find(has_sect, i_ref)
    i_app = find(lambda p: is_h(p, 1, "پیوست‌ها"), i_ref_end)          # appendices: kept (Appendix A holds the details
    i_app_end = find(has_sect, i_app)                                 # of the supplementary checks)
    assert i_cover_end < i_abs < i_toc < i_front_end < i_ch3_start < i_ch3 < i_ch3_end < i_ch4 < i_ch4_end < i_ref_start

    def h3(text, start, stop):
        return find(lambda p: is_h(p, 3, text), start, stop)

    drop = set()
    drop |= set(range(i_cover_end + 1, i_toc))                     # second cover page, forms, dedication, abstract
    drop |= set(range(i_front_end + 1, i_ch3_start))               # chapters 1 and 2
    drop |= set(range(h3("شبیه‌ساز سیاست (پرسش سوم)", i_ch3, i_ch3_end),
                      h3("مقایسه‌ها و برآورد عدم قطعیت", i_ch3, i_ch3_end)))
    drop.add(find(lambda p: ptext(p).startswith("انتخاب شبیه‌سازی و یادگیری تقویتی"), i_ch3, i_ch3_end))
    drop |= set(range(h3("پرسش سوم: یادگیری تقویتی در طرح ماهانه", i_ch4, i_ch4_end),
                      h3("خلاصۀ یافته‌ها", i_ch4, i_ch4_end)))
    i_sum = h3("خلاصۀ یافته‌ها", i_ch4, i_ch4_end)                   # short answers under the summary table
    i_disc = find(lambda p: is_h(p, 2, "بحث و تفسیر"), i_sum, i_ch4_end)
    gone_answers = {i for i in range(i_sum, i_disc) if ptext(P[i]).startswith(("پرسش سوم:", "پرسش چهارم:"))}
    assert len(gone_answers) in (0, 2)
    drop |= gone_answers
    drop |= set(range(h3("یادگیری تقویتی: چه زمانی ارزش دارد", i_ch4, i_ch4_end),
                      h3("اعتبار و تعمیم‌پذیری یافته‌ها", i_ch4, i_ch4_end)))
    drop |= set(range(i_ch4_end + 1, i_ref_start))                 # chapter 5
    drop |= set(range(i_app_end + 1, n))                            # English abstract and cover
    assert not drop & {i_cover_end, i_front_end, i_ch3_end, i_ch4_end, i_ref_end, i_app_end}
    body = [i for i in list(range(i_ch3_start, i_ch4_end + 1)) + list(range(i_ref_end + 1, i_app_end + 1))
            if i not in drop]
    new = {}

    # ---------------------------------------------------------------- cover
    def first_text_run(p, text):
        nodes = list(re.finditer(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)", p))
        out, pos = [], 0
        for k, nd in enumerate(nodes):
            out += [p[pos:nd.start(2)], esc(text) if k == 0 else ""]
            pos = nd.end(2)
        return "".join(out) + p[pos:]

    k_field = find(lambda p: ptext(p).startswith(("در رشته مهندسي", "در رشتۀ مهندسی")), 0, i_cover_end)
    k_date = find(lambda p: ptext(p).strip().startswith("........ماه"), 0, i_cover_end)
    assert ptext(P[k_field + 1]).strip() == ""
    sub = re.sub(r"<w:t>[^<]*</w:t>", "<w:t>⟦S⟧</w:t>", P[k_field], count=1)
    sub = sub.replace('<w:sz w:val="36"/><w:szCs w:val="36"/>', '<w:b/><w:bCs/><w:sz w:val="32"/><w:szCs w:val="32"/>')
    new[k_field + 1] = sub.replace("⟦S⟧", esc(SUBTITLE))
    new[k_date] = first_text_run(P[k_date], DATE)

    # ---------------------------------------------------------------- tables of questions 3 and 4
    def drop_rows(el, labels):
        rows = list(re.finditer(r"<w:tr[ >].*?</w:tr>", el, flags=re.S))
        out, pos, gone = [], 0, 0
        for r in rows:
            cells = re.findall(r"<w:tc>.*?</w:tc>", r.group(0), flags=re.S)
            if ptext(cells[0]).strip() in labels:
                out.append(el[pos:r.start()])
                pos = r.end()
                gone += 1
        return "".join(out) + el[pos:], gone

    # tables found by their caption (numbers change when a table is added), and the least number of rows dropped
    for cap_end, least in (("- مقایسه‌های اصلی پژوهش", 3), ("- خلاصۀ مقایسه‌های اصلی", 3),
                           ("- تفاوت روش این پژوهش با طرح تحقیق مصوب و دلیل هر کدام", 0)):
        hits = [i for i in range(i_ch3, n) if "CaptionforTables" in P[i] and ptext(P[i]).strip().endswith(cap_end)]
        if not hits and least == 0:                      # the proposal table is added by apply_proposal.py
            continue
        assert len(hits) == 1, cap_end
        k = hits[0]
        assert E[k + 1][2] == "tbl"
        new[k + 1], gone = drop_rows(P[k + 1], {"سوم", "چهارم", "سوم و چهارم"})
        assert gone >= least, (cap_end, gone)

    # ---------------------------------------------------------------- the one reference to a dropped section
    k = find(lambda p: "گرفته شد (بخش ۳-۴-۱۵)." in ptext(p), i_ch3, i_ch3_end)
    new[k] = replace_text(P[k], "گرفته شد (بخش ۳-۴-۱۵).", "گرفته شد.")

    def cur(i):
        return new.get(i, P[i])

    # ---------------------------------------------------------------- figure and table numbers
    fig_old = [int(re.match(r"شکل (\d+)-", ptext(cur(i))).group(1)) for i in body
               if 'w:pStyle w:val="Caption"' in cur(i) and ptext(cur(i)).startswith("شکل ")]
    tab_old = [int(re.match(r"جدول (\d+)-", ptext(cur(i))).group(1)) for i in body
               if 'w:pStyle w:val="CaptionforTables"' in cur(i) and ptext(cur(i)).startswith("جدول ")]
    fmap = {o: k + 1 for k, o in enumerate(fig_old)}
    tmap = {o: k + 1 for k, o in enumerate(tab_old)}

    def ft(m):
        num = int(m.group("n").translate(EN))
        if m.group("n")[0] in FA_DIGITS and num > 60:               # years such as «جدول ۱۴۰۲»
            return None
        mp = fmap if m.group(1) == "شکل" else tmap
        assert num in mp, ("reference to a figure or table that is not in this copy", m.group(0))
        return same_digits(m.group("n"), mp[num])

    # ---------------------------------------------------------------- section references
    smap = {}
    for chap, sec, lo, hi, first_new in ((3, 4, 19, 19, 15), (4, 2, 13, 13, 10), (4, 3, 6, 6, 4)):
        for c in range(lo, hi + 1):
            smap[(chap, sec, c)] = (chap, sec, first_new + c - lo)
    gone_secs = {(3, 4, c) for c in range(15, 19)} | {(4, 2, c) for c in range(10, 13)} | {(4, 3, 4), (4, 3, 5)}

    def sec_fn(m):
        a, b, c = (int(g.translate(EN)) for g in (m.group("a"), m.group("b"), m.group("n")))
        assert (a, b, c) not in gone_secs, ("reference to a dropped section", m.group(0))
        return fa(smap[(a, b, c)][2]) if (a, b, c) in smap else None

    for i in body:
        el = cur(i)
        el = map_paragraphs(el, lambda p: map_text_numbers(p, r"(جدول|شکل)[\s ]*(?P<n>\d+)", ft))
        el = map_paragraphs(el, lambda p: map_text_numbers(p, r"(?P<a>[۰-۹]+)-(?P<b>[۰-۹]+)-(?P<n>[۰-۹]+)", sec_fn))
        if el != P[i]:
            new[i] = el

    # ---------------------------------------------------------------- citations
    order = []
    for i in body:
        for m in re.finditer(r"\[([۰-۹]+)\]", "".join(ptext(pm.group(0)) for pm in paragraphs_of(cur(i)))):
            o = int(m.group(1).translate(EN))
            if o not in order:
                order.append(o)
    cmap = {o: k + 1 for k, o in enumerate(order)}
    for i in body:
        el = map_paragraphs(cur(i), lambda p: map_text_numbers(p, r"\[(?P<n>[۰-۹]+)\]",
                                                              lambda m: fa(cmap[int(m.group("n").translate(EN))])))
        if el != P[i]:
            new[i] = el
    refs = {}
    for i in range(i_ref, i_ref_end + 1):
        m = re.match(r"\[(\d+)\]", ptext(P[i]))
        if m:
            refs[int(m.group(1))] = i
    assert sorted(refs) == list(range(1, len(refs) + 1))
    missing = [o for o in order if o not in refs]
    assert not missing, missing
    first_ref = min(refs.values())
    reflist = []
    for o in order:
        p = P[refs[o]]
        p, k = re.subn(r"<w:t>\[\d+\]</w:t>", f"<w:t>[{cmap[o]}]</w:t>", p, count=1)
        assert k == 1
        reflist.append(p)
    for i in refs.values():
        new[i] = ""
    new[first_ref] = "".join(reflist)

    # ---------------------------------------------------------------- section properties
    sp = lambda p: re.search(r"<w:sectPr.*?</w:sectPr>", p, flags=re.S).group(0)
    ch1_sect = sp(P[find(has_sect, find(lambda p: is_h(p, 1, "مقدمه"), i_front_end))])
    heads = "".join(re.findall(r"<w:headerReference [^>]*/>", ch1_sect))
    assert heads and 'w:start="1"' in ch1_sect
    s3 = sp(cur(i_ch3_end))
    assert "headerReference" not in s3 and "pgNumType" not in s3
    s3_new = re.sub(r"(<w:sectPr[^>]*>)", r"\1" + heads, s3, count=1)
    s3_new = s3_new.replace("<w:cols ", '<w:pgNumType w:start="1"/><w:cols ', 1)
    new[i_ch3_end] = cur(i_ch3_end).replace(s3, s3_new)
    app_sect = sp(cur(i_app_end))
    new[i_app_end] = cur(i_app_end).replace(app_sect, "")
    k_body_sect = n - 1
    assert E[k_body_sect][2] == "sectPr"                            # properties of the last section of the body
    drop.discard(k_body_sect)
    new[k_body_sect] = app_sect                                      # the appendices are now the last section

    # ---------------------------------------------------------------- assemble
    parts, pos = [], 0
    for k in range(n):
        s, e, _, _ = E[k]
        parts.append(x[pos:s])
        parts.append("" if k in drop else new.get(k, P[k]))
        pos = e
    x2 = "".join(parts) + x[pos:]
    assert x2.count("<w:sectPr") == 6

    # unpaired bookmarks (their other half was in a dropped paragraph)
    starts = set(re.findall(r'<w:bookmarkStart w:id="(\d+)"', x2))
    ends = set(re.findall(r'<w:bookmarkEnd w:id="(\d+)"/>', x2))
    x2 = re.sub(r'<w:bookmarkStart w:id="(\d+)"[^>]*/>', lambda m: m.group(0) if m.group(1) in ends else "", x2)
    x2 = re.sub(r'<w:bookmarkEnd w:id="(\d+)"/>', lambda m: m.group(0) if m.group(1) in starts else "", x2)

    # footnotes: renumber in document order, drop the ones of dropped paragraphs
    seq = []
    for fid in re.findall(r'footnoteReference w:id="(\d+)"', x2):
        if fid not in seq:
            seq.append(fid)
    new_id = {o: str(k + 1) for k, o in enumerate(seq)}
    x2 = re.sub(r'footnoteReference w:id="(\d+)"', lambda m: f'footnoteReference w:id="{new_id[m.group(1)]}"', x2)
    notes = {m.group(1): m.group(0) for m in re.finditer(r'<w:footnote [^>]*w:id="(-?\d+)"[^>]*>.*?</w:footnote>', fx, flags=re.S)}
    head_fx = fx[:fx.index("<w:footnote ")]
    fx2 = head_fx + "".join(notes[k] for k in ("-1", "0")) + "".join(
        re.sub(r'w:id="\d+"', f'w:id="{new_id[k]}"', notes[k], count=1) for k in seq) + "</w:footnotes>"

    # chapter numbers stay 3 and 4: the heading list starts at 3
    nx = (OUT / "word/numbering.xml").read_text(encoding="utf-8")
    nx, k = re.subn(r'(<w:num w:numId="44"[^>]*>\s*<w:abstractNumId w:val="40"/>)',
                    r'\1<w:lvlOverride w:ilvl="0"><w:startOverride w:val="3"/></w:lvlOverride>', nx)
    assert k == 1
    (OUT / "word/numbering.xml").write_text(nx, encoding="utf-8")

    x2, toc = toc_structure(x2)
    (OUT / "word/document.xml").write_text(x2, encoding="utf-8")
    (OUT / "word/footnotes.xml").write_text(fx2, encoding="utf-8")
    log = {"figures_old_to_new": fmap, "tables_old_to_new": tmap, "citations_old_to_new": cmap,
           "references": len(order), "footnotes": len(seq), "toc": toc,
           "sections_old_to_new": {"-".join(map(str, a)): "-".join(map(str, b)) for a, b in smap.items()}}
    print(json.dumps(log, ensure_ascii=False))


# ================================================================================================= pages
def pages(D, PDF):
    import subprocess
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(PDF)], capture_output=True, text=True).stdout).group(1))
    BIDI = dict.fromkeys(map(ord, "‪‫‬‭‮‎‏"), None)

    def norm(t):
        t = t.translate(BIDI).replace("ي", "ی").replace("ك", "ک").replace("ۀ", "ه").replace("ة", "ه")
        t = t.replace("لا", "ال").replace("ﻻ", "ال").replace("ؤ", "و").replace("أ", "ا")
        return re.sub(r"[^\w]|_|\d|[۰-۹]", "", t)
    pg, labels, heads, is_list = [], [], [], []
    page_lines = []                  # a heading sits on a line of its own: matched whole, not inside body text
    for k in range(1, n + 1):
        t = subprocess.run(["pdftotext", "-f", str(k), "-l", str(k), str(PDF), "-"], capture_output=True, text=True).stdout
        lines = [l.translate(BIDI).strip() for l in t.splitlines() if l.translate(BIDI).strip()]
        bb = subprocess.run(["pdftotext", "-f", str(k), "-l", str(k), "-bbox", str(PDF), "-"], capture_output=True, text=True).stdout
        foot = [w.translate(BIDI).strip() for y, w in re.findall(r'<word xMin="[^"]+" yMin="([^"]+)"[^>]*>([^<]*)</word>', bb)
                if float(y) > 740]
        labels.append(next((w for w in foot if re.fullmatch(r"\d+|[A-Za-z]|[؀-ۿ]{1,2}", w)), ""))
        pg.append(norm(t))
        page_lines.append({norm(l).replace("ـ", "") for l in lines})
        heads.append(norm(lines[0]) if lines else "")
        is_list.append(t.count("......") >= 5)
    E = elems(x)
    entries = [(i, p) for i, (s, e, t, p) in enumerate(E) if is_entry(p)]
    body0 = next(m.start() for m in re.finditer(r'<w:pStyle w:val="Heading1"/>', x)
                 if ptext(x[m.start():x.index("</w:p>", m.start())]) == "روش پژوهش")
    targets = {}
    for i, p in entries:
        a = re.search(r'w:anchor="([^"]+)"', p).group(1)
        m = re.search(rf'<w:bookmarkStart w:id="\d+" w:name="{a}"/>', x)
        if not m:
            print("no bookmark:", ptext(p)[:60])
            continue
        ps = max(x.rfind("<w:p ", 0, m.start()), x.rfind("<w:p>", 0, m.start()))
        if x.rfind("</w:p>", ps, m.start()) >= 0:
            ps = min(i for i in (x.find("<w:p ", m.start()), x.find("<w:p>", m.start())) if i >= 0)
        pe = x.index("</w:p>", ps)
        full = norm(ptext(x[ps:pe])).replace("ـ", "")
        heading = bool(re.search(r'w:pStyle w:val="TOC\d"', p))
        targets[i] = (m.start(), norm(ptext(x[ps:pe]))[:24], m.start() < body0, full, heading)
    first_body = next(k for k, l in enumerate(labels) if l == "1")
    found, missing, cur = {}, [], first_body
    for i, (pos, key, front, full, heading) in sorted(targets.items(), key=lambda kv: kv[1][0]):
        if front:
            k = next((k for k in range(0, first_body) if key and key[:12] in heads[k]), None)
        else:
            k = None
            if heading:
                k = next((k for k in range(cur, n) if full in page_lines[k] and not is_list[k]), None)
            if k is None:
                k = next((k for k in range(cur, n) if key and key in pg[k] and not is_list[k]), None)
            if k is not None:
                cur = k
        if k is None:
            missing.append(ptext(E[i][3])[:60])
            continue
        found[i] = k
    for m in missing:
        print("not found:", m)
    edits = {i: set_entry(E[i][3], page=labels[k]) for i, k in found.items() if labels[k]}
    DOC.write_text(splice(x, E, edits), encoding="utf-8")
    print("entries numbered:", len(edits), "of", len(entries), "pages:", n)


if __name__ == "__main__":
    if sys.argv[1] == "build":
        build(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        pages(Path(sys.argv[2]), Path(sys.argv[3]))
