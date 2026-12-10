# -*- coding: utf-8 -*-
"""Chapters 3 and 4 with all four research questions: the review copy plus questions 3 and 4 from the main thesis.

  python build_full_ch34.py <unpacked thesis_v2_ch3-4_RQ1-RQ2.docx> <unpacked thesis_v2_chapters_1-5.docx> <out dir>

Then tocfix_v2.py structure <out dir>, the LibreOffice preview and tocfix_v2.py pages, as for the review copy.

* starts from the review copy (cover, table of contents and lists, chapters 3 and 4, references, Appendix A). Chapters
  3 and 4 and Appendix A of the two files are aligned block by block on their text with the digits masked:
  - a block whose text matches is kept as it is in the review copy (its footnotes, fields and formatting); only its
    numbers take the values of the main thesis (citations, tables, figures, sections), so the RQ1-RQ2 text is unchanged
  - a block only in the main thesis is taken from it: the paragraph on simulation and reinforcement learning in 3-3,
    3-4-15 to 3-4-18, 4-2-10, 4-2-11, 4-3-4, 4-3-5, one paragraph of 4-3-6 and the short answers of questions 3 and 4
  - a block whose text differs is taken from the main thesis: the paragraphs that describe all four questions (3-1,
    3-4-19, 3-5, 4-1, 4-2-12, 4-3-2) and the comparisons and summary tables with the rows of questions 3 and 4; each
    is checked against a list, and its footnotes and cross-reference bookmarks must match the review copy's block
* Appendices B and C of the main thesis follow Appendix A
* references: those cited in chapters 3 and 4 and the appendices, renumbered by first citation (IEEE); each entry of
  the review copy keeps its paragraph, the new entries come from the main thesis
* footnotes renumbered in document order; ids of bookmarks and drawings from the main thesis made unique; the media
  of the main thesis blocks copied over (both files share one relationship list)
* cover subtitle: «فصل‌های سوم و چهارم»
"""
import difflib
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "v2_source"))
sys.path.insert(0, str(HERE))
from docxutil import EN, body_elems, fa, ptext  # noqa: E402
from build_rq12 import map_text_numbers, replace_text  # noqa: E402

SUB_OLD = "فصل‌های سوم و چهارم: پرسش‌های اول و دوم"
SUB_NEW = "فصل‌های سوم و چهارم"
# review-copy blocks that the main thesis replaces (their text has the questions 3 and 4 cut out); start of the text
REPLACED = (
    "پاسخ هر پرسش از مقایسه کمی مدل‌ها یا سیاست‌ها",            # 3-1
    "تفکیک داده توسعه از داده ارزیابی نهایی.",                   # 3-1
    "کاربرد خروجی‌ها.",                                          # 3-4-4
    "هر پرسش با یک یا چند مقایسه اصلی پاسخ داده می‌شود",          # 3-4-19
    "پرسشمدل پیشنهادیمدل مقایسه",                                # Table 3-9
    "معیار اصلی در همه این مقایسه‌ها",                           # 3-4-19
    "بازه اطمینان.",                                             # 3-4-19
    "شیوه خواندن نتایج.",                                        # 3-4-19
    "صحت‌سنجی در چهار سطح انجام شد:",                            # 3-5
    "تحلیل حساسیت:",                                             # 3-5
    "صحت‌سنجی دو محدودیت دارد.",                                 # 3-5
    "در این فصل، نتایج اجرای روش فصل سوم",                       # 4-1
    "مقایسه‌های اصلی پرسش‌های اول و دوم",                         # 4-2-12
    "پرسشمقایسهنتیجهاولهمجوشی",                                  # Table 4-15
    "در انتقال زمانی، شبکه گراف در هر دو جهت",                    # 4-3-2
    "فرضیهحکمدلیل",                                               # Table 4-16 (hypotheses; د۱۳۰)
)
NUM = re.compile(r"[۰-۹0-9]+")


def elems(x):
    return [(s, e, t, x[s:e]) for s, e, t in body_elems(x)]


def is_h(p, level, text):
    return f'w:val="Heading{level}"' in p[:600] and ptext(p).strip() == text


def key(tag, el):
    """what the alignment compares: kind, style, text with the digits masked, and pictures/equations"""
    st = re.search(r'<w:pStyle w:val="([^"]+)"', el[:600])
    return "|".join((tag, st.group(1) if st else "", NUM.sub("#", ptext(el)),
                     "img" if "<w:drawing>" in el else "", "eq" if "<m:oMath" in el else ""))


def lcs_ops(A, B):
    """opcodes like difflib's, from a longest common subsequence (difflib can leave equal blocks unpaired)"""
    n, m = len(A), len(B)
    L = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            L[i][j] = L[i + 1][j + 1] + 1 if A[i] == B[j] else max(L[i + 1][j], L[i][j + 1])
    ops, i, j, i0, j0 = [], 0, 0, 0, 0

    def flush(i, j):
        if i > i0 or j > j0:
            ops.append(("replace" if i > i0 and j > j0 else "delete" if i > i0 else "insert", i0, i, j0, j))
    while i < n or j < m:
        if i < n and j < m and A[i] == B[j] and L[i][j] == L[i + 1][j + 1] + 1:
            flush(i, j)
            ops.append(("equal", i, i + 1, j, j + 1))
            i, j = i + 1, j + 1
            i0, j0 = i, j
        elif j >= m or (i < n and L[i + 1][j] >= L[i][j + 1]):
            i += 1
        else:
            j += 1
    flush(i, j)
    return ops


def paras(el):
    return [m.group(0) for m in re.finditer(r"<w:p[ >].*?</w:p>", el, flags=re.S)]


def feats(el):
    return (len(re.findall(r"<w:footnoteReference ", el)),
            sorted(re.findall(r'w:name="(_Ref[^"]*)"', el)), len(re.findall(r"<w:drawing>", el)))


class Doc:
    def __init__(self, D):
        self.D = D
        self.x = (D / "word/document.xml").read_text(encoding="utf-8")
        self.E = elems(self.x)
        self.P = [p for s, e, t, p in self.E]
        n = len(self.P)
        find = lambda pred, a=0: next(i for i in range(a, n) if pred(self.P[i]))     # noqa: E731
        sect = lambda p: "<w:sectPr" in p                                             # noqa: E731
        self.ch3 = find(lambda p: is_h(p, 1, "روش پژوهش"))
        self.ch3_start = max(i for i in range(self.ch3) if sect(self.P[i])) + 1      # chapter title page
        self.ch3_end = find(sect, self.ch3)
        self.ch4 = find(lambda p: is_h(p, 1, "یافته‌ها و تفسیر آن‌ها"), self.ch3_end)
        self.ch4_end = find(sect, self.ch4)
        self.ref = find(lambda p: is_h(p, 1, "مراجع"), self.ch4_end)
        self.ref_end = find(sect, self.ref)
        self.app = find(lambda p: is_h(p, 1, "پیوست‌ها"), self.ref_end)
        self.app_a = find(lambda p: is_h(p, 2, "پیوست الف: جزئیات بررسی‌های تکمیلی پرسش‌های اول و دوم"), self.app)
        self.app_end = next(i for i in range(self.app, n) if sect(self.P[i]))          # last section of the body
        assert self.ch3_start <= self.ch3 < self.ch3_end < self.ch4 < self.ch4_end < self.ref < self.ref_end < self.app
        self.refs = {}
        for i in range(self.ref, self.ref_end):
            m = re.match(r"\[(\d+)\]", ptext(self.P[i]))
            if m:
                self.refs[int(m.group(1))] = i
        assert sorted(self.refs) == list(range(1, len(self.refs) + 1))

    def ref_text(self, k):
        return re.sub(r"^\[\d+\]\s*", "", ptext(self.P[self.refs[k]])).strip()


def take_numbers(rev_el, main_el):
    """the review block with every number of its text replaced by the number at the same place in the main block"""
    assert "txbxContent" not in rev_el + main_el
    rp, mp = paras(rev_el), paras(main_el)
    assert len(rp) == len(mp), ("paragraph count", ptext(rev_el)[:60])
    out, pos = [], 0
    for a, b in zip(rp, mp):
        want = NUM.findall(ptext(b))
        got = NUM.findall(ptext(a))
        assert len(want) == len(got), ptext(a)[:60]
        if want != got:
            it = iter(want)
            new = map_text_numbers(a, r"(?P<n>[۰-۹0-9]+)", lambda m: next(it))
            assert ptext(new) == ptext(b), (ptext(new)[:80], ptext(b)[:80])
        else:
            new = a
        k = rev_el.index(a, pos)
        out += [rev_el[pos:k], new]
        pos = k + len(a)
    return "".join(out) + rev_el[pos:]


def build(REV, MAIN, OUT):
    R, M = Doc(REV), Doc(MAIN)
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(REV, OUT)
    log = {"kept_from_review": 0, "numbers_from_main": 0, "replaced": [], "replaced_full": [], "added_from_main": 0}

    # references of the two files: review number -> main number, by the text of the entry
    by_text = {M.ref_text(k): k for k in M.refs}
    rev2main = {k: by_text[R.ref_text(k)] for k in R.refs}
    main2rev = {v: k for k, v in rev2main.items()}
    assert len(main2rev) == len(rev2main)

    # ---------------------------------------------------------------- merge chapters 3 and 4 and the appendices
    def merge(mr, rr, label):
        A = [key(M.E[i][2], M.P[i]) for i in mr]
        B = [key(R.E[j][2], R.P[j]) for j in rr]
        out = []                          # (origin, xml)
        for op, i1, i2, j1, j2 in lcs_ops(A, B):
            if op == "equal":
                for d in range(i2 - i1):
                    r, m = R.P[rr[j1 + d]], M.P[mr[i1 + d]]
                    new = take_numbers(r, m)
                    log["kept_from_review"] += 1
                    log["numbers_from_main"] += new != r
                    out.append(("rev", new))
                continue
            mains = [M.P[i] for i in mr[i1:i2]]
            for j in rr[j1:j2]:           # a review block the main thesis replaces
                r = R.P[j]
                t = ptext(r)
                assert t.startswith(REPLACED), (label, "review block not in REPLACED", t[:80])
                best = max(mains, key=lambda m: difflib.SequenceMatcher(None, t, ptext(m), autojunk=False).ratio())
                assert difflib.SequenceMatcher(None, t, ptext(best), autojunk=False).ratio() > 0.5, t[:80]
                assert feats(r) == feats(best), (t[:60], feats(r), feats(best))
                log["replaced"].append(t[:40])
                log["replaced_full"].append(t)
            for m in mains:
                out.append(("main", m))
                log["added_from_main"] += 1
        return out

    rng = lambda a, b: list(range(a, b))                                              # noqa: E731
    body = merge(rng(M.ch3_start, M.ch4_end + 1), rng(R.ch3_start, R.ch4_end + 1), "chapters 3-4")
    m_app_b = next(i for i in range(M.app_a, M.app_end) if ptext(M.P[i]).startswith("پیوست ب:"))
    tail = R.app_end - 1                  # the empty paragraph that closes the appendices: stays last
    assert R.E[tail][2] == "p" and not ptext(R.P[tail]) and not re.search(r"<w:r[ >]", R.P[tail])
    apps = merge(rng(M.app, m_app_b), rng(R.app, tail), "appendix A")
    apps += [("main", M.P[i]) for i in range(m_app_b, M.app_end)]
    log["added_from_main"] += M.app_end - m_app_b
    hit = [sum(t.startswith(r) for t in log["replaced_full"]) for r in REPLACED]
    assert hit == [1] * len(REPLACED), [r for r, h in zip(REPLACED, hit) if h != 1]
    del log["replaced_full"]

    # ---------------------------------------------------------------- ids of blocks from the main thesis
    rx_ids = [int(i) for i in re.findall(r'<w:bookmark(?:Start|End) w:id="(\d+)"', R.x)]
    off = (max(rx_ids) // 1000 + 1) * 1000 + 10000
    doc_ids = [int(i) for i in re.findall(r'<wp:docPr id="(\d+)"', R.x)]
    pic = [max(doc_ids) + 1000]

    def from_main(el):
        el = re.sub(r'(<w:bookmark(?:Start|End) w:id=")(\d+)"', lambda m: f'{m.group(1)}{int(m.group(2)) + off}"', el)
        el = re.sub(r'footnoteReference w:id="(\d+)"', r'footnoteReference w:id="m\1"', el)

        def docpr(m):
            pic[0] += 1
            return f'<wp:docPr id="{pic[0]}"'
        return re.sub(r'<wp:docPr id="\d+"', docpr, el)

    body = [(o, from_main(x) if o == "main" else x) for o, x in body]
    apps = [(o, from_main(x) if o == "main" else x) for o, x in apps]

    # media of the blocks from the main thesis (one relationship list in both files)
    rels_r = (REV / "word/_rels/document.xml.rels").read_text(encoding="utf-8")
    rels_m = (MAIN / "word/_rels/document.xml.rels").read_text(encoding="utf-8")
    assert rels_r == rels_m, "the two files no longer share one relationship list"
    target = dict(re.findall(r'Id="([^"]+)"[^>]*Target="([^"]+)"', rels_m))
    used_rev = {r for o, x in body + apps if o == "rev" for r in re.findall(r'r:embed="([^"]+)"', x)}
    copied = []
    for o, x in body + apps:
        if o != "main":
            continue
        for rid in re.findall(r'r:(?:embed|id)="([^"]+)"', x):
            t = target[rid]
            src, dst = MAIN / "word" / t, OUT / "word" / t
            if src.read_bytes() != dst.read_bytes():
                assert rid not in used_rev, ("one picture, two contents", rid)
                shutil.copyfile(src, dst)
                copied.append(t)
    log["media_copied"] = sorted(set(copied))

    # ---------------------------------------------------------------- citations: main numbers -> first citation
    order = []
    for o, x in body + apps:
        for p in paras(x):
            for m in re.finditer(r"\[([۰-۹]+)\]", ptext(p)):
                k = int(m.group(1).translate(EN))
                if k not in order:
                    order.append(k)
    assert all(k in M.refs for k in order)
    cmap = {k: n + 1 for n, k in enumerate(order)}

    def renum(x):
        return re.sub(r"<w:p[ >].*?</w:p>", lambda pm: map_text_numbers(
            pm.group(0), r"\[(?P<n>[۰-۹]+)\]", lambda m: fa(cmap[int(m.group("n").translate(EN))])), x, flags=re.S)
    body = [(o, renum(x)) for o, x in body]
    apps = [(o, renum(x)) for o, x in apps]
    reflist = []
    for k in order:
        p = R.P[R.refs[main2rev[k]]] if k in main2rev else M.P[M.refs[k]]
        p, n = re.subn(r"<w:t>\[\d+\]</w:t>", f"<w:t>[{cmap[k]}]</w:t>", p, count=1)
        assert n == 1, ptext(p)[:60]
        reflist.append(p)
    log["references"] = {"count": len(order), "new": [cmap[k] for k in order if k not in main2rev],
                         "review_to_new": {str(r): cmap[m] for r, m in sorted(rev2main.items()) if m in cmap},
                         "review_dropped": [r for r, m in sorted(rev2main.items()) if m not in cmap]}

    # ---------------------------------------------------------------- cover subtitle
    front = R.P[:R.ch3_start]
    hits = [i for i, p in enumerate(front) if SUB_OLD in ptext(p)]
    assert len(hits) == 1
    front[hits[0]] = replace_text(front[hits[0]], SUB_OLD, SUB_NEW)

    # ---------------------------------------------------------------- assemble
    first_ref = min(R.refs.values())
    refs_part = [p for i, p in enumerate(R.P[R.ch4_end + 1:R.app], R.ch4_end + 1) if i not in R.refs.values()]
    refs_part.insert(first_ref - (R.ch4_end + 1), "".join(reflist))
    blocks = front + [x for o, x in body] + refs_part + [x for o, x in apps] + R.P[tail:]
    b0 = R.x.index("<w:body>") + len("<w:body>")
    x2 = R.x[:b0] + "".join(blocks) + R.x[R.x.rindex("</w:body>"):]
    assert x2.count("<w:sectPr") == R.x.count("<w:sectPr")

    # bookmarks: pairs, unique names
    starts = re.findall(r'<w:bookmarkStart w:id="(\d+)" w:name="([^"]+)"', x2)
    ends = re.findall(r'<w:bookmarkEnd w:id="(\d+)"', x2)
    assert sorted(i for i, n in starts) == sorted(ends), "unpaired bookmark"
    names = [n for i, n in starts]
    dup = sorted({n for n in names if names.count(n) > 1})
    assert not dup, dup
    for fld in set(re.findall(r"REF (_Ref\w+)", x2)):
        assert fld in names, ("cross-reference without its bookmark", fld)
    assert len(set(re.findall(r'<wp:docPr id="(\d+)"', x2))) == len(re.findall(r'<wp:docPr id="(\d+)"', x2))

    # footnotes in document order
    seq = []
    for fid in re.findall(r'footnoteReference w:id="(m?\d+)"', x2):
        assert fid not in seq
        seq.append(fid)
    new_id = {o: str(k + 1) for k, o in enumerate(seq)}
    x2 = re.sub(r'footnoteReference w:id="(m?\d+)"', lambda m: f'footnoteReference w:id="{new_id[m.group(1)]}"', x2)
    pat = r'<w:footnote [^>]*w:id="(-?\d+)"[^>]*>.*?</w:footnote>'
    fr = (REV / "word/footnotes.xml").read_text(encoding="utf-8")
    fm = (MAIN / "word/footnotes.xml").read_text(encoding="utf-8")
    notes = {m.group(1): m.group(0) for m in re.finditer(pat, fr, flags=re.S)}
    notes.update({"m" + m.group(1): m.group(0) for m in re.finditer(pat, fm, flags=re.S)})
    fx2 = fr[:fr.index("<w:footnote ")] + notes["-1"] + notes["0"] + "".join(
        re.sub(r'w:id="-?\d+"', f'w:id="{new_id[k]}"', notes[k], count=1) for k in seq) + "</w:footnotes>"
    log["footnotes"] = len(seq)

    (OUT / "word/document.xml").write_text(x2, encoding="utf-8")
    (OUT / "word/footnotes.xml").write_text(fx2, encoding="utf-8")
    print(json.dumps(log, ensure_ascii=False))


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
