# -*- coding: utf-8 -*-
"""Request د۱۵۴ of the review (docs/thesis/review/requests.md): references cut from 186 to 74.

    python apply_requests_d154.py <unpacked main thesis> main
    python apply_requests_d154.py <unpacked RQ1-RQ2 review copy> review <unpacked main thesis>

The plan agreed with the author (چت ۲۲ آذر ۱۴۰۵):
  chapter 2   60 sources: only the works closest to the technical work of the thesis stay; every sentence on another
              work goes with its author footnote. Section 2-3-11 (smart city) goes: Kitchin et al. moves to 2-2, Ruiz de
              Gauna et al. (Madrid) to 2-3-7, and the other works go. Section 2-3-10 joins 2-3-9 and 2-3-12 (Tehran)
              becomes 2-3-10. 2-4 written again with only the 60, in the wording «در کارهای مرورشده». The new text is in
              d154_text.py. Table 2-1 keeps the rows of the 60 (22 of 45); figure 2-1 loses the rows of the works that
              went (fig_d154/cut_rows.py). Chapter 1: «یازده حوزه» -> «نه حوزه», and the claim of the largest NO₂
              column among big cities goes with its source.
  chapter 3   34 sources: only those whose number, method or data are used. A source of the review that chapter 3
              only pointed to is replaced by a pointer to the section of chapter 2 («(بخش ۲-۳-۲)»); the standard tools
              (Lloyd, Wardrop, LeBlanc, Dijkstra, AdamW, GAE) and Saito lose their citation; ODIAC, EDGAR (table 3-1),
              MacKinnon (3-4-19) and Shafer (3-4-11) are cited where they are used; the two volumes of the IPCC 2006
              guidelines become one entry.
  chapter 4   14 sources: the main comparisons only; ODIAC and EDGAR cited in 4-2-2.
  appendices  no citation (pointers to chapter 2).
Each edit of chapters 3, 4 and the appendix is a (old, new) pair inside a paragraph, with «[#n]» for the source n of the
main thesis before this request; in the review copy n becomes that source's number there (found by the text of the
entry). Edits of a paragraph only the main thesis has (questions 3 and 4) are marked «main». Then the entries no longer
cited are removed, the entries cited for the first time in the review copy are copied from the main thesis, and the list
is renumbered by first citation. Footnotes of the authors and terms that went are removed from footnotes.xml.
Then tocfix_v2.py structure and pages; the full ch3-4 copy is rebuilt with build_full_ch34.py.
"""
import difflib
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape, unescape

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "v2_source"))
sys.path.insert(0, str(HERE))
from docxutil import body_elems  # noqa: E402
from d154_text import HEADINGS, PARAS, REPLACE  # noqa: E402

D, which = Path(sys.argv[1]), sys.argv[2]
assert which in ("main", "review"), which
REV = which == "review"
MAIN_DIR = Path(sys.argv[3]) if REV else None
DOC, FNX = D / "word/document.xml", D / "word/footnotes.xml"
x = DOC.read_text(encoding="utf-8")
assert "Volume 1: General Guidance and Reporting; Volume 2" not in x, "d154 is already applied"

PARA = re.compile(r"<w:p\b(?:(?!<w:p\b).)*?</w:p>", re.S)
TEXT = re.compile(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)")
RUN = re.compile(r"<w:r\b[^>]*>(?:(?!</w:r>).)*?</w:r>", re.S)
LIST = re.compile(r'w:pStyle w:val="(?:TOC\d|TableofFigures)"')
RPR = '<w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
FNREF = re.compile(r'<w:r\b[^>]*>(?:(?!</w:r>).)*?<w:footnoteReference w:id="(\d+)"/></w:r>', re.S)
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
EN = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
NBSP = re.compile(r"(?<!،) \[(?=[۰-۹]+\])")
CITE = re.compile(r"\[([۰-۹]+)\]")


def ptext(p):
    return unescape("".join(m.group(2) for m in TEXT.finditer(p)))


def body_paras():
    """paragraphs of the text (entries of the table of contents and of the lists left out)"""
    return [m for m in PARA.finditer(x) if not LIST.search(m.group(0)[:400])]


def the_para(key, start=True, whole=False):
    def hit(t):
        return t == key if whole else (t.startswith(key) if start else key in t)
    ms = [m for m in body_paras() if hit(ptext(m.group(0)))]
    assert len(ms) == 1, (key[:40], len(ms))
    return ms[0]


def has_para(key, whole=False):
    return any((ptext(m.group(0)) == key) if whole else ptext(m.group(0)).startswith(key) for m in body_paras())


def replace_para(m, new):
    global x
    x = x[:m.start()] + new + x[m.end():]


def run(t):
    return f'<w:r>{RPR}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'


def para_head(p):
    return re.sub(r' w14:(?:paraId|textId)="[^"]*"', "", re.match(r"<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?", p, re.S).group(0))


def para_sub(p, pat, repl):
    """every match of pat in the text of paragraph p replaced (also across runs). (new paragraph, matches)"""
    ts = list(TEXT.finditer(p))
    texts = [unescape(m.group(2)) for m in ts]
    chars = [(ch, k) for k, t in enumerate(texts) for ch in t]
    ms = list(re.finditer(pat, "".join(texts)))
    for m in reversed(ms):
        new = repl(m) if callable(repl) else repl
        k = chars[m.start()][1]
        chars[m.start():m.end()] = [(ch, k) for ch in new]
    if not ms:
        return p, 0
    out = ["".join(ch for ch, j in chars if j == k) for k in range(len(texts))]
    res, last = [], 0
    for t, tm, old in zip(out, ts, texts):
        res.append(p[last:tm.start()])
        tag = tm.group(1)
        if t != old and "xml:space" not in tag:
            tag = '<w:t xml:space="preserve">'
        res.append(tag + escape(t) + tm.group(3))
        last = tm.end()
    res.append(p[last:])
    return "".join(res), len(ms)


# ---------------------------------------------------------------- morph: text changed, runs, marks and fields kept
RUNSTART = re.compile(r"<w:r(?:\s[^>]*)?>")
EVENT = re.compile(r'<w:footnoteReference|w:fldCharType="(begin|end)"')
TOK = re.compile("\x00|[\\w‌]+|\\s+|[^\\w\\s\x00]")
FNTEXT = re.compile(r"<w:footnoteReference[^>]*/>|" + TEXT.pattern)


def plain(p, tm):
    i = max(k.start() for k in RUNSTART.finditer(p, 0, tm.start()))
    return not re.search(r"<w:b/>|<w:vertAlign|<w:i/>", p[i:tm.start()])


def morph_para(p, target, label):
    """paragraph p with its text turned into target («{FN}» where its footnote marks stand, in their order);
    every footnote mark, field, bookmark and equation stays, only the text of its runs changes (citations too)"""
    ts = list(TEXT.finditer(p))
    texts = [unescape(m.group(2)) for m in ts]
    chars, depth, last = [], 0, 0
    for k, tm in enumerate(ts + [None]):
        seg = p[last:tm.start() if tm else len(p)]
        for e in EVENT.finditer(seg):
            if e.group(1) == "begin":
                depth += 1
            elif e.group(1) == "end":
                depth -= 1
            else:
                chars.append(("\x00", -1, False))
        if tm is None:
            break
        chars.extend((ch, k, depth > 0) for ch in texts[k])
        last = tm.end()
    A = "".join(c for c, _, _ in chars)
    T = target.replace("{FN}", "\x00")
    assert A.count("\x00") == T.count("\x00"), (label, "footnote marks")
    ta, tb = TOK.findall(A), TOK.findall(T)
    oa = [0]
    for t in ta:
        oa.append(oa[-1] + len(t))
    out = []
    for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, ta, tb, autojunk=False).get_opcodes():
        c1, c2 = oa[a1], oa[a2]
        if op == "equal":
            out.extend(chars[c1:c2])
            continue
        new = "".join(tb[b1:b2])
        old = chars[c1:c2]
        assert "\x00" not in new and all(k >= 0 for _, k, _ in old), (label, "a footnote mark moves", new[:40])
        assert not any(pr for _, _, pr in old), (label, "a field changes")
        if old:
            cand = [k for _, k, _ in old]
        else:
            nxt = [k for _, k, pr in chars[c1:c1 + 1] if k >= 0 and not pr]
            prv = [k for _, k, pr in chars[c1 - 1:c1] if k >= 0 and not pr] if c1 else []
            cand = prv + nxt
            assert cand, (label, "no run to insert into", new[:40])
        good = [k for k in cand if plain(p, ts[k])]
        k = good[0] if good else cand[0]
        out.extend((ch, k, False) for ch in new)
    res, last = [], 0
    for k, tm in enumerate(ts):
        t = "".join(c for c, j, _ in out if j == k)
        res.append(p[last:tm.start()])
        tag = tm.group(1)
        if t != texts[k] and "xml:space" not in tag:
            tag = '<w:t xml:space="preserve">'
        res.append(tag + escape(t) + tm.group(3))
        last = tm.end()
    res.append(p[last:])
    newp = "".join(res)
    assert ptext(newp) == T.replace("\x00", ""), (label, ptext(newp)[:80])
    return newp


def cur(key, whole=False):
    p = the_para(key, whole=whole).group(0)
    return "".join("{FN}" if m.group(0).startswith("<w:footnoteReference") else unescape(m.group(2))
                   for m in FNTEXT.finditer(p))


def morph(key, target, whole=False):
    m = the_para(key, whole=whole)
    replace_para(m, morph_para(m.group(0), target, key[:30]))


# ---------------------------------------------------------------- the reference list
def chapters():
    """[(chapter tag, paragraph match)] for the body paragraphs; tags 1-5, R (references), A (appendices), '' (front)"""
    tag, out = "", []
    names = {"مقدمه": "1", "مروری بر منابع": "2", "روش پژوهش": "3", "یافته‌ها و تفسیر آن‌ها": "4",
             "جمع‌بندی و پیشنهادها": "5", "مراجع": "R", "پیوست‌ها": "A"}
    for m in body_paras():
        p = m.group(0)
        if 'w:val="Heading1"' in p[:600]:
            tag = names.get(ptext(p).strip(), tag)
        out.append((tag, m))
    return out


def entries():
    """{label: paragraph match} of the reference list"""
    return {int(re.match(r"\[(\d+)\]", ptext(m.group(0))).group(1)): m
            for t, m in chapters() if t == "R" and re.match(r"\[\d+\]", ptext(m.group(0)))}


def cited():
    """{chapter tag: set of cited numbers} outside the reference list"""
    out = {}
    for t, m in chapters():
        if t != "R":
            out.setdefault(t, set()).update(int(c.translate(EN)) for c in CITE.findall(ptext(m.group(0))))
    return out


# the sources the edits of chapters 3, 4 and the appendix name, by a piece of their entry (main numbers before d154)
KEY = {
    7: "Towards monitoring localized CO2 emissions", 12: "Understanding the effective receptive field",
    13: "Effective geographic sample size", 14: "Reinforcement Learning: An Introduction",
    21: "Pinpointing nitrogen oxide emissions from space", 23: "Exploiting OMI NO2 satellite observations",
    26: "Quantifying daily NOx and CO2 emissions from Wuh", 29: "A new method for estimating megacity NOx",
    32: "Monitoring fossil fuel CO2 emissions from co-emitted", 34: "The Open-source Data Inventory for Anthropogenic",
    35: "Comparison of global downscaled versus bottom-up", 36: "High resolution temporal profiles in the Emissions",
    49: "Gated multimodal units for information fusion", 50: "The SLX model", 55: "PM2.5-GNN",
    59: "AirPhyNet", 67: "Why do tree-based models still outperform", 68: "A review of land-use regression models",
    70: "Deep trip generation with graph neural networks", 80: "Uncovering spatial process heterogeneity",
    82: "Bike-sharing ridership prediction", 83: "From leaves to breezes",
    87: "Bootstrap-based improvements for inference with", 89: "Cross-validation strategies for data with",
    90: "Equivalence tests: A practical primer", 91: "A simple sequentially rejective multiple test",
    95: "Spatial validation reveals poor predictive", 101: "Accounting for variance in machine learning bench",
    102: "Leakage and the reproducibility crisis", 103: "Cluster-robust inference: A guide",
    133: "Simple random search of static linear policies", 134: "Deep reinforcement learning that matters",
    137: "Residual policy learning", 138: "Residual reinforcement learning for robot control",
    163: "Evaluating the suitability of Sentinel-5P", 165: "The precision-recall plot is more informative",
    167: "Volume 2: Energy", 169: "Chapter 3: Uncertainties", 170: "Modelling Transport",
    171: "Least squares quantization in PCM", 172: "Some theoretical aspects of road traffic research",
    173: "An efficient approach to solving the road network", 174: "A note on two problems in connexion with graphs",
    178: "Decoupled weight decay regularization", 184: "High-dimensional continuous control using generalized",
    186: "A Mathematical Theory of Evidence",
}


def number_of(n):
    """the number, in this file, of the source n of the main thesis (before d154)"""
    if not REV:
        return n
    hits = [k for k, m in entries().items() if KEY[n] in ptext(m.group(0))]
    assert len(hits) <= 1, (n, hits)
    if not hits:
        add_entry(n)
        return number_of(n)
    return hits[0]


def add_entry(n):
    """review copy: the entry of source n copied from the main thesis to the end of the list, labelled N+1"""
    global x
    mx = (MAIN_DIR / "word/document.xml").read_text(encoding="utf-8")
    src = [m.group(0) for m in PARA.finditer(mx) if re.match(r"\[\d+\]", ptext(m.group(0))) and KEY[n] in ptext(m.group(0))]
    assert len(src) == 1, (n, len(src))
    es = entries()
    last = es[max(es)]
    p, k = re.subn(r"<w:t>\[\d+\]</w:t>", f"<w:t>[{max(es) + 1}]</w:t>", src[0], count=1)
    assert k == 1, n
    x = x[:last.end()] + re.sub(r' w14:(?:paraId|textId)="[^"]*"', "", p) + x[last.end():]
    ADDED.append(n)


ADDED = []


def conv(s, nb):
    """«[#n]» -> the citation of source n in this file; a space before a citation made a no-break space if nb"""
    s = re.sub(r"\[#(\d+)\]", lambda m: "[" + str(number_of(int(m.group(1)))).translate(FA) + "]", s)
    return NBSP.sub(" [", s) if nb else s


def edit(key, pairs, scope="both", whole=False):
    if REV and scope == "main":
        assert not has_para(key, whole), ("a «main» edit whose paragraph is in the review copy", key)
        return
    t = cur(key, whole)
    for old, new in pairs:
        for nb in (True, False):
            o = conv(old, nb)
            if t.count(o) == 1:
                break
        assert t.count(o) == 1, (key[:30], old[:50], t.count(o))
        t = t.replace(o, conv(new, nb))
    morph(key, t, whole)


# ================================================================ chapter 2 and chapter 1 (main thesis only)
if not REV:
    ch = chapters()
    ch2 = [m for t, m in ch if t == "2"]
    a2, b2 = ch2[0].start(), ch2[-1].end()
    POOL = {}
    for m in ch2:
        for f in FNREF.finditer(m.group(0)):
            POOL[f.group(1)] = f.group(0)
    USED = set()

    def rebuild(p, new, label):
        assert not re.search(r"<w:(?:bookmark|fldChar|instrText|drawing|hyperlink)", p), label
        head = para_head(p)
        rest = p[len(re.match(r"<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?", p, re.S).group(0)):]
        lead = ""
        r0 = RUN.match(rest)
        if r0 and "<w:b/>" in r0.group(0):
            lead = r0.group(0)
            assert new.startswith(ptext(lead)), (label, ptext(lead))
            new = new[len(ptext(lead)):]
        for r in RUN.findall(rest)[1 if lead else 0:]:
            assert not re.search(r"<w:b/>|<w:i/>|<w:vertAlign", r) or "footnoteReference" in r, (label, "formatting")
        new = NBSP.sub(" [", new)
        body = []
        for piece in re.split(r"(\{\d+\})", new):
            if re.fullmatch(r"\{\d+\}", piece):
                i = piece[1:-1]
                assert i in POOL and i not in USED, (label, i)
                USED.add(i)
                body.append(POOL[i])
            elif piece:
                body.append(run(piece))
        return head + lead + "".join(body) + "</w:p>"

    words_old = len(re.sub(r"\[[۰-۹]+\]", "", " ".join(ptext(m.group(0)) for m in ch2)).split())
    for key, new in PARAS:
        m = the_para(key)
        assert [t for t, mm in chapters() if mm.start() == m.start()] == ["2"], key
        replace_para(m, "" if new is None else rebuild(m.group(0), new, key[:30]))
    for old, new in HEADINGS:
        m = the_para(old, whole=True)
        p = m.group(0)
        assert 'w:val="Heading3"' in p[:600], old
        if new is None:
            ids = re.findall(r'<w:bookmarkStart w:id="(\d+)" w:name="([^"]+)"', p)
            assert sorted(i for i, _ in ids) == sorted(re.findall(r'<w:bookmarkEnd w:id="(\d+)"', p)), old
            replace_para(m, "")
            for _, name in ids:
                assert f"REF {name}" not in x, name
        else:
            morph(old, new, whole=True)
    for key, old, new in REPLACE:
        t = cur(key)
        assert t.count(old) == 1, (key, old)
        morph(key, t.replace(old, new))
    # every footnote mark of the old chapter 2 that is no longer in the text (authors and terms that went); a mark
    # of a paragraph that was not rewritten is still there once
    left_fn = {i for i in POOL if x.count(f'<w:footnoteReference w:id="{i}"/>') == 1}
    assert all(x.count(f'<w:footnoteReference w:id="{i}"/>') <= 1 for i in POOL)
    assert USED <= left_fn
    DROP_FN = sorted(set(POOL) - left_fn, key=int)

    # table 2-1: the rows of the 60 sources stay, numbered again
    KEEP2 = {1, 6, 9, 11, 12, 13, 14, 15, 18, 19, 27, 29, 32, 34, 35, 36, 38, 40, 42, 43, 48, 49, 50, 55, 59, 64, 67, 68,
             78, 83, 84, 89, 90, 91, 95, 101, 102, 103, 106, 108, 114, 115, 116, 123, 124, 128, 130, 133, 137, 139,
             140, 146, 150, 154, 156, 157, 158, 159, 162, 163}
    cap = the_para("جدول (۲-۱) مقالات مرتبط با موضوع پژوهش")
    t0 = x.index("<w:tbl>", cap.end())
    t1 = x.index("</w:tbl>", t0) + len("</w:tbl>")
    tbl = x[t0:t1]
    rows = re.findall(r"<w:tr\b(?:(?!<w:tr\b).)*?</w:tr>", tbl, re.S)
    assert ptext(rows[0]).startswith("ردیف"), "header"
    kept, k = [rows[0]], 0
    for r in rows[1:]:
        cells = re.findall(r"<w:tc>.*?</w:tc>", r, re.S)
        n = int(CITE.search(ptext(cells[1])).group(1).translate(EN))
        if n in KEEP2:
            k += 1
            c2, j = para_sub(cells[0], r"^.*$", str(k).translate(FA))
            assert j == 1
            kept.append(r.replace(cells[0], c2, 1))
    # rows are back to back after the table properties: the table rebuilt from its head and the kept rows
    head_end = tbl.index(rows[0])
    tail_start = tbl.rindex(rows[-1]) + len(rows[-1])
    assert tbl[head_end:tail_start] == "".join(rows), "something between the rows of table 2-1"
    x = x[:t0] + tbl[:head_end] + "".join(kept) + tbl[tail_start:] + x[t1:]
    assert k == 22, k

    # figure 2-1: the image without the rows of the works that went; the height of the frame follows the image
    E = body_elems(x)
    capi = [j for j, (s, e, t) in enumerate(E) if t == "p" and 'w:val="Caption"' in x[s:s + 400]
            and "جایگاه این پژوهش در برابر نزدیک‌ترین پژوهش‌های پیشین" in ptext(x[s:e])]
    assert len(capi) == 1
    s, e, _ = E[capi[0] - 1]
    pic = x[s:e]
    rid = re.search(r'r:embed="(rId\w+)"', pic).group(1)
    rels = (D / "word/_rels/document.xml.rels").read_text(encoding="utf-8")
    target = re.search(rf'<Relationship [^>]*Id="{rid}"[^>]*Target="([^"]+)"', rels) or \
        re.search(rf'<Relationship [^>]*Target="([^"]+)"[^>]*Id="{rid}"', rels)
    media = D / "word" / target.group(1)
    assert media.suffix.lower() in (".jpg", ".jpeg"), media
    newimg = HERE / "fig_d154" / "fig_2-1_gap_matrix.jpg"
    w, h = Image.open(newimg).size
    media.write_bytes(newimg.read_bytes())
    cx = int(re.search(r'<wp:extent cx="(\d+)"', pic).group(1))
    cy = round(cx * h / w)
    pic2 = re.sub(r'(<wp:extent cx="\d+" cy=")\d+(")', rf"\g<1>{cy}\g<2>", pic)
    pic2 = re.sub(r'(<a:ext cx="\d+" cy=")\d+(")', rf"\g<1>{cy}\g<2>", pic2)
    assert pic2.count(f'cy="{cy}"') == 2
    x = x[:s] + pic2 + x[e:]
    words_new = len(re.sub(r"\[[۰-۹]+\]", "", " ".join(ptext(m.group(0)) for t, m in chapters() if t == "2")).split())

# ================================================================ chapters 3, 4 and the appendix (both files)
# chapter 3
edit("NO₂ چنین آلاینده‌ای است.", [
    ("از همین رو، NO₂ ماهواره‌ای برای یافتن منابع انتشار [#21] و برای ردیابی و برآورد انتشار CO₂ شهرها [#7]، [#23]، "
     "[#32] بارها به کار رفته است. در مطالعه‌ای در ووهان، پژوهشگران با ترکیب NO₂ تروپومی و CO₂ ابزار OCO-2، انتشار "
     "روزانه NOx و CO₂ این شهر را برآورد کردند [#26]. ",
     "از همین رو، NO₂ ماهواره‌ای برای یافتن منابع انتشار و برای ردیابی و برآورد انتشار CO₂ شهرها بارها به کار رفته "
     "است (بخش ۲-۳-۱). ")])
edit("کنار گذاشته شد: اندازه‌گیری نیست؛ روشنایی شبانه", [(" [#35]", " (بخش ۲-۳-۲)")])
edit("ادیاک", [("ادیاک", "ادیاک [#34]")], whole=True)
edit("ادگار", [("ادگار", "ادگار [#36]")], whole=True)
edit("انتخاب مدل گراف.", [("هنوز رقیبی جدی‌اند [#67]؛", "هنوز رقیبی جدی‌اند (بخش ۲-۳-۴)؛")])
edit("انتخاب روش ارزیابی.", [("گویاتر است [#165]، زیرا", "گویاتر است، زیرا")])
edit("انتخاب شبیه‌سازی و یادگیری تقویتی.", [
    ("برای آن طراحی شده است [#14].", "برای آن طراحی شده است (بخش ۲-۲)."),
    ("رقابت می‌کنند [#133]، [#134]،", "رقابت می‌کنند (بخش ۲-۳-۹)،")], "main")
edit("عدم قطعیت. بازه انتشار با روش مونت‌کارلو", [("ارائه می‌کند [#169].", "ارائه می‌کند [#167].")])
edit("ناحیه‌بندی. ۲۲ منطقه", [("وزن‌دار [#171] روی", "وزن‌دار روی")])
edit("تخصیص. در این گام سفرهای ساعت اوج", [
    ("تعادل کاربر{FN} [#172] انجام شد", "تعادل کاربر{FN} [#170] انجام شد"),
    ("فرانک–وولف{FN} [#173] در", "فرانک–وولف{FN} در"),
    ("الگوریتم دایکسترا [#174] پیدا", "الگوریتم دایکسترا پیدا")])
edit("اعتبارسنجی بلوکی مکانی. فاصله خودهمبستگی", [("حذف می‌شوند [#89]، [#95].", "حذف می‌شوند [#89].")])
edit("آموزش. همه مدل‌های عصبی با بهینه‌ساز آدام", [("جداشده{FN} [#178]،", "جداشده{FN}،")])
edit("تحلیل‌های ثانویه.", [("نظریه شواهد دمپستر–شفر است", "نظریه شواهد دمپستر–شفر [#186] است")])
edit("شعاع دید. شعاع دید هر مدل", [
    ("کاهش می‌یابد [#12].", "کاهش می‌یابد (بخش ۲-۲)."),
    ("استفاده می‌شود [#50]، [#68].", "استفاده می‌شود [#50] (بخش ۲-۳-۵).")])
edit("عامل یادگیری تقویتی. پرسش سوم", [
    ("رقیب‌های قوی‌اند [#133]، [#134] و", "رقیب‌های قوی‌اند (بخش ۲-۳-۹) و"),
    ("باقی‌مانده [#137]، [#138] ساخته شد", "باقی‌مانده [#137] ساخته شد")], "main")
edit("آموزش. عامل با الگوریتم بهینه‌سازی سیاست مجاور", [("۰٫۹۹ [#184]،", "۰٫۹۹،")], "main")
edit("شیوه خواندن نتایج.", [("بازه جک‌نایف ویژه بلوک‌های کم نیز", "بازه جک‌نایف ویژه بلوک‌های کم [#103] نیز")])
# chapter 4
edit("در ۱۴۰۳، محصول ادیاک", [("محصول ادیاک برای", "محصول ادیاک [#34] برای"),
                             ("با ادگار همبستگی", "با ادگار [#36] همبستگی")])
edit("مقایسه در سطح منطقه.", [("دمپستر–شفر [#186] ۰٫۴۴", "دمپستر–شفر ۰٫۴۴")])
edit("دلیل سوم، ناپایداری بهترین تک‌حوزه است.", [("تعیین می‌کنند [#49].", "تعیین می‌کنند (بخش ۲-۳-۴).")])
edit("بررسی‌های تکمیلی نشان دادند که بیشتر تفاوت", [
    ("دقتی قابل مقایسه داشتند [#83]، و شبکه‌های گراف را می‌توان گونه‌ای رگرسیون مکانی تعمیم‌یافته دانست [#70]، [#80].",
     "دقتی قابل مقایسه داشتند [#83].")])
edit("شعاع دید مناسب به ویژگی‌های مکانی هدف", [
    ("گراف می‌تواند جایی ارزش افزوده داشته باشد", "گراف شاید جایی ارزش افزوده داشته باشد"),
    ("روی شبکه حمل‌ونقل [#82]؛", "روی شبکه حمل‌ونقل؛")])
edit("پس برتری‌های گزارش‌شده شبکه گراف،", [
    ("سازگار است [#89]، [#95].", "سازگار است [#95]."),
    ("بدتر نیست [#87]، [#103].", "بدتر نیست."),
    ("مدل‌های قطعی ندارند [#101].", "مدل‌های قطعی ندارند.")])
edit("در طرح روزانه، باد روی یال‌ها", [("سازگار است [#55]، [#59].", "سازگار است (بخش ۲-۳-۴).")])
edit("نسخه‌های پیشین عامل (پیوست ب)", [
    ("این همان یادگیری باقی‌مانده است [#137]، [#138] که برای بهبود کنترل‌گرهای دستی در رباتیک به کار رفته است.",
     "این همان یادگیری باقی‌مانده است (بخش ۲-۳-۹).")], "main")
edit("پیام روش‌شناختی دو جزء دارد.", [
    ("رقابت می‌کنند [#133] و نتایج یادگیری تقویتی بدون گزینه‌های مقایسه قوی و چند بذر قابل اتکا نیست [#134].",
     "رقابت می‌کنند [#133]؛ پس نتایج یادگیری تقویتی بدون گزینه‌های مقایسه قوی و چند بذر قابل اتکا نیست.")], "main")
# appendix A
edit("کنترل نشت.", [("به ورودی‌ها برساند [#102].", "به ورودی‌ها برساند (بخش ۲-۳-۶).")])
edit("بذرها. هر مدل عصبی با پنج بذر", [("آشکار شود [#101].", "آشکار شود (بخش ۲-۳-۶).")])
edit("استنباط با بلوک‌های کم.", [
    ("یک‌طرفه [#90]، با آستانه", "یک‌طرفه، با آستانه"),
    ("مقایسه‌های چندگانه [#91].", "مقایسه‌های چندگانه."),
    ("قابل اتکا نیست [#87]، [#103].", "قابل اتکا نیست (بخش ۲-۳-۶).")])
edit("ویژگی‌های هدف. برای فهم", [("اندازه نمونه مؤثر آن [#13]؛", "اندازه نمونه مؤثر آن (بخش ۲-۲)؛")])
edit("ویژگی‌های هدف. الگوی ماهانه هدف بسیار هموار است: کورلوگرام", [("در مقیاس خیابان [#163].", "در مقیاس خیابان.")])
edit("نوسان میان بذرها.", [("مقایسه ندارند [#101].", "مقایسه ندارند.")])
edit("اثر روش آماری.", [("«شاهدی بر تفاوت نیست» است [#87]، [#103].", "«شاهدی بر تفاوت نیست» است (بخش ۲-۳-۶).")])

# ================================================================ checks of the plan (main thesis, numbers before d154)
C = cited()
if not REV:
    PLAN = {"2": KEEP2,
            "3": {11, 15, 18, 19, 27, 29, 34, 36, 38, 42, 49, 50, 55, 59, 89, 103, 106, 108, 137, 139, 166, 167, 168, 170,
                  175, 176, 177, 179, 180, 181, 182, 183, 185, 186},
            "4": {13, 27, 29, 34, 36, 38, 42, 67, 83, 95, 133, 157, 158, 159}}
    for t in ("1", "5", "A", ""):
        assert not C.get(t), (t, C.get(t))
    for t, want in PLAN.items():
        assert C[t] == want, (t, sorted(C[t] - want), sorted(want - C[t]))
    KEEP = set().union(*PLAN.values())
    assert len(KEEP) == 74, len(KEEP)
else:
    for t in ("A", ""):
        assert not C.get(t), (t, C.get(t))

# ================================================================ the reference list
# one entry for the two volumes of the IPCC 2006 guidelines (volume 1 was cited once, in 3-4-3)
m = [m for k, m in entries().items() if KEY[167] in ptext(m.group(0))]
assert len(m) == 1
p, k = para_sub(m[0].group(0), re.escape("Volume 2: Energy."),
                "Volume 1: General Guidance and Reporting; Volume 2: Energy.")
assert k == 1
replace_para(m[0], p)
allc = set().union(*C.values())
gone = []
for n, m in sorted(entries().items(), reverse=True):
    if n not in allc:
        gone.append(n)
        replace_para(m, "")
left = sorted(entries())
if not REV:
    assert set(left) == KEEP and len(left) == 74, (len(left), sorted(KEEP - set(left)))


def renumber_by_first_cite():
    """citations renumbered in order of first citation (text before the reference list, then the appendices);
    the reference list reordered and relabelled 1..N to match"""
    global x
    order = []
    for t, m in chapters():
        if t != "R":
            for c in CITE.findall(ptext(m.group(0))):
                n = int(c.translate(EN))
                if n not in order:
                    order.append(n)
    es = entries()
    assert sorted(order) == sorted(es), ("cited set differs from the list", set(order) ^ set(es))
    new = {old: k for k, old in enumerate(order, 1)}
    ms = sorted(es.values(), key=lambda m: m.start())
    A, B = ms[0].start(), ms[-1].end()
    assert all(x[a.end():b.start()].strip() == "" for a, b in zip(ms, ms[1:])), "something between reference entries"
    parts = []
    for k, old in enumerate(order, 1):
        p2, c = re.subn(r"<w:t>\[\d+\]</w:t>", f"<w:t>[{k}]</w:t>", es[old].group(0), count=1)
        assert c == 1, old
        parts.append(p2)
    x = x[:A] + "".join(parts) + x[B:]
    A, B = A, A + len("".join(parts))
    out, last, n_cit = [], 0, 0
    for m in PARA.finditer(x):
        if A <= m.start() < B:
            continue
        q, k = para_sub(m.group(0), r"\[([۰-۹]+)\]",
                        lambda mm: "[" + str(new[int(mm.group(1).translate(EN))]).translate(FA) + "]")
        if k:
            n_cit += k
            out.append(x[last:m.start()] + q)
            last = m.end()
    out.append(x[last:])
    x = "".join(out)
    return new, n_cit


new, n_cit = renumber_by_first_cite()
C2 = cited()
summary = {t: len(v) for t, v in sorted(C2.items()) if v}
if not REV:
    assert summary == {"2": 60, "3": 34, "4": 14}, summary
    assert len(entries()) == 74

# ================================================================ footnotes of the authors and terms that went
if not REV:
    fx = FNX.read_text(encoding="utf-8")
    for i in DROP_FN:
        assert f'<w:footnoteReference w:id="{i}"/>' not in x, i
        fx, k = re.subn(rf'<w:footnote w:id="{i}">.*?</w:footnote>', "", fx, flags=re.S)
        assert k == 1, i
    FNX.write_text(fx, encoding="utf-8")
assert len(set(re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x))) == len(re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x))

# ================================================================ list of abbreviations: the rows whose term went with its source
ABBR_DROP = ["CMAQ", "GRU", "OMI", "RDM", "ULEZ"]
abbr_gone = []
tbs = [m for m in re.finditer(r"<w:tbl>.*?</w:tbl>", x, re.S) if "اختصار" in ptext(m.group(0))[:300]]
if tbs:
    T = tbs[0]
    rest = ptext(x[:T.start()] + x[T.end():]) + " " + ptext(FNX.read_text(encoding="utf-8"))
    tbl = T.group(0)
    for r in re.findall(r"<w:tr\b(?:(?!<w:tr\b).)*?</w:tr>", tbl, re.S):
        cells = [ptext(c) for c in re.findall(r"<w:tc>.*?</w:tc>", r, re.S)]
        if cells[-1] in ABBR_DROP and not re.search(rf"(?<![A-Za-z]){re.escape(cells[-1])}(?![A-Za-z])", rest) \
                and cells[0] not in rest:
            tbl = tbl.replace(r, "", 1)
            abbr_gone.append(cells[-1])
    x = x[:T.start()] + tbl + x[T.end():]
if not REV:
    assert abbr_gone == ABBR_DROP, abbr_gone
DOC.write_text(x, encoding="utf-8")
print(f"request د۱۵۴ applied on the {which} file: {len(gone)} entries removed, {len(ADDED)} added from the main thesis "
      f"({ADDED}), {len(entries())} left; distinct sources cited by chapter {summary}; {n_cit} citations renumbered; "
      f"abbreviations removed: {abbr_gone}")
if not REV:
    print(f"chapter 2: {words_old} -> {words_new} words; {len(DROP_FN)} footnotes removed: {DROP_FN}")
