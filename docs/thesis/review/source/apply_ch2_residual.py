# -*- coding: utf-8 -*-
"""Chapter 2: residual policy learning and potential-based reward shaping in the literature review (rebuild step 14).

  python apply_ch2_residual.py <unpacked thesis_v2_chapters_1-5.docx>

Run after apply_consistency.py; then tocfix_v2.py structure, the LibreOffice rendering and tocfix_v2.py pages (no
caption or heading changes, only page numbers can move).

  2-3-9      new paragraph at the end of "evaluating RL against simple policies": one answer to a strong simple rule
             is to start from it (Silver et al. 2018, Johannink et al. 2019), and a budget spent over a long episode
             can be priced without changing the optimal policy (Ng et al. 1999). These are the two ideas of the final
             RQ3 agent, so chapter 3 no longer introduces them unreviewed.
  2-4        gap five: an agent that starts from the best static policy was not seen in the reviewed applications.
  Refs       the three references were first cited in chapter 3 ([165]-[167]); they are now first cited in chapter 2,
             so every citation and the reference list are renumbered by first citation (IEEE): [165]-[167] ->
             [128]-[130], [128]-[164] -> [131]-[167]. No reference is added or removed.
  Footnotes  Latin names of the three first authors and the two terms, as elsewhere in chapter 2; footnote ids are
             renumbered in document order, and the footnotes no paragraph refers to any more (left by the earlier
             rewrites of chapters 3 and 4, never shown) are dropped.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "v2_source"))
sys.path.insert(0, str(HERE))
from docxutil import body_elems, esc, ptext  # noqa: E402
from build_rq12 import replace_text  # noqa: E402

EN = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
RPR = '<w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
MARK = "یک راه برای رویارویی با رقیب قوی"
FN_TAG = "⟦fn:{}⟧"

# the new paragraph; ⟦fn:...⟧ is a footnote with that Latin text, citations use the numbers before renumbering
PARA = (
    "یک راه برای رویارویی با رقیب قوی، کنار نگذاشتن آن است. سیلور⟦fn:Silver et al.⟧ و همکاران (۲۰۱۸) یادگیری سیاست "
    "باقی‌مانده⟦fn:Residual policy learning⟧ را پیشنهاد کردند: عامل از یک کنترل‌گر موجود، که خوب ولی ناکامل است، آغاز "
    "می‌کند و تنها اصلاحی را می‌آموزد که به عمل آن کنترل‌گر افزوده می‌شود. در شش مسئلۀ جابه‌جایی اشیا با بازوی ربات در "
    "شبیه‌ساز، با مشاهدۀ ناقص، نوفۀ حسگر، مدل نادرست یا تنظیم نادرست کنترل‌گر، این روش کنترل‌گرهای اولیه را پیوسته و "
    "به‌طور چشمگیر بهتر کرد، و مسائل بلندمدتی را حل کرد که پاداش در آن‌ها به‌ندرت داده می‌شود و یادگیری تقویتی به‌تنهایی "
    "در آن‌ها ناکام بود\u00a0[۱۶۵]. یوهانینک⟦fn:Johannink et al.⟧ و همکاران (۲۰۱۹) مسئلۀ کنترل یک ربات واقعی را به دو بخش "
    "تقسیم کردند: بخشی که کنترل بازخوردی متعارف با مدل فیزیکی ساده آن را کارآمد حل می‌کند، و باقی‌مانده‌ای، مانند اثر "
    "تماس و اصطکاک، که با یادگیری تقویتی آموخته می‌شود. فرمان نهایی جمع این دو بود، و ربات یک کار سرهم‌کردن قطعه‌ها را "
    "با موفقیت انجام داد\u00a0[۱۶۶]. دشواری دیگر، بودجه‌ای است که باید در طول یک دورۀ بلند خرج شود: هزینۀ خرج امروز دیر، "
    "یعنی تنها وقتی بودجه تمام می‌شود، به عامل می‌رسد. انگ⟦fn:Ng et al.⟧ و همکاران (۱۹۹۹) نشان دادند که اگر به پاداش، "
    "تفاضل یک تابع پتانسیل میان حالت بعدی و حالت فعلی افزوده شود، که شکل‌دهی پاداش⟦fn:Reward shaping⟧ مبتنی بر پتانسیل "
    "نام دارد، سیاست بهینه تغییر نمی‌کند و یادگیری می‌تواند سریع‌تر شود\u00a0[۱۶۷]."
)
GAP_OLD = "در حالی که سیاست‌های ساده رقیبی جدی‌اند\u00a0[۱۲۴]، [۱۲۵]، [۱۲۷]."
GAP_NEW = (GAP_OLD + " عاملی که از بهترین سیاست ایستا آغاز کند و تنها اصلاح آن را بیاموزد\u00a0[۱۶۵]، [۱۶۶]، و به این ترتیب "
           "برتری بر همین رقیب قوی را هدف بگیرد، نیز در آن کارها دیده نشد.")


def runs(text, pptr, fid):
    """runs of one paragraph text: plain runs and footnote references (ids from fid, a list that is consumed)"""
    out, notes = [], []
    for k, piece in enumerate(re.split(r"⟦fn:([^⟧]*)⟧", text)):
        if k % 2:
            i = fid.pop(0)
            out.append(f'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/><w:rtl/></w:rPr><w:footnoteReference w:id="{i}"/></w:r>')
            notes.append((i, piece))
        elif piece:
            out.append(f'<w:r>{RPR}<w:t xml:space="preserve">{esc(piece)}</w:t></w:r>')
    return f"<w:p>{pptr}{''.join(out)}</w:p>", notes


def footnote(i, text):
    return (f'<w:footnote w:id="{i}"><w:p><w:pPr><w:pStyle w:val="FootnoteText"/><w:bidi w:val="0"/></w:pPr><w:r><w:rPr>'
            f'<w:rStyle w:val="FootnoteReference"/></w:rPr><w:footnoteRef/></w:r><w:r><w:t xml:space="preserve"> {esc(text)}'
            f'</w:t></w:r></w:p></w:footnote>')


def cites(text):
    return [int(m.translate(EN)) for m in re.findall(r"\[([۰-۹]+)\]", text)]


def main(D):
    DOC, FN = D / "word/document.xml", D / "word/footnotes.xml"
    x, fx = DOC.read_text(encoding="utf-8"), FN.read_text(encoding="utf-8")
    E = body_elems(x)
    P = [x[s:e] for s, e, t in E]
    i_ref = next(i for i, p in enumerate(P) if re.match(r"\[1\]", ptext(p)))
    assert not any(MARK in ptext(P[i]) for i in range(i_ref) if "TOC" not in P[i][:300]), "already applied"
    assert not re.search(r"\[[۰-۹]+\]", ptext(fx)), "a footnote cites a reference"

    def one(start):
        hits = [i for i in range(i_ref) if ptext(P[i]).startswith(start) and "TOC" not in P[i][:300]]
        assert len(hits) == 1, (start, len(hits))
        return hits[0]

    def order(paras):
        o = []
        for p in paras:
            for c in cites(ptext(p)):
                if c not in o:
                    o.append(c)
        return o

    body = [i for i in range(i_ref) if "TOC" not in P[i][:300]]
    before = order(P[i] for i in body)
    assert before == list(range(1, len(before) + 1)), "citations were in first-citation order"

    # ---- the new paragraph after the last one of 2-3-9, the sentence in gap five (2-4)
    k = one("پیام این پژوهش‌ها آن است که برتری یک عامل یادگیرنده")
    nxt = ptext(P[k + 1])
    assert "w:val=\"Heading" in P[k + 1] or nxt.startswith("شبیه‌سازی پیش از اجرا"), "2-3-9 ends here"
    pptr = re.match(r"<w:p>(<w:pPr>.*?</w:pPr>)", P[k]).group(1)
    free = max(int(i) for i in re.findall(r'<w:footnote [^>]*w:id="(-?\d+)"', fx)) + 1
    par, notes = runs(PARA, pptr, list(range(free, free + 10)))
    assert ptext(par) == re.sub(r"⟦fn:[^⟧]*⟧", "", PARA)
    g = one("پنجم، یادگیری تقویتی در حمل‌ونقل")
    new = {k: P[k] + par, g: replace_text(P[g], GAP_OLD, GAP_NEW)}

    # ---- citations: renumber by first citation (body and appendices; the reference list is rebuilt below)
    cur = [new.get(i, P[i]) for i in range(len(P))]
    after_refs = [i for i in range(i_ref, len(P)) if not re.match(r"\[\d+\]", ptext(P[i]))]
    refs = {int(re.match(r"\[(\d+)\]", ptext(P[i])).group(1)): i for i in range(i_ref, len(P))
            if re.match(r"\[\d+\]", ptext(P[i]))}
    assert sorted(refs) == list(range(1, len(refs) + 1)) and len(refs) == len(before)
    o = order(cur[i] for i in body)
    assert sorted(o) == sorted(before), "no reference added or dropped"
    cmap = {old: n + 1 for n, old in enumerate(o)}
    assert [old for old in o if cmap[old] != old] and cmap[165] < 165

    def remap(el):
        # every citation's number sits in one text node (checked below by the before/after comparison)
        return re.sub(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)",
                      lambda m: m.group(1) + re.sub(r"\[([۰-۹]+)\]",
                                                    lambda c: f"[{str(cmap[int(c.group(1).translate(EN))]).translate(FA)}]",
                                                    m.group(2)) + m.group(3), el)
    for i in body + after_refs:
        before_c = cites(ptext(cur[i]))
        cur[i] = remap(cur[i])
        assert cites(ptext(cur[i])) == [cmap[c] for c in before_c], ("citation split across text nodes", i)

    # reference list in the new order, each entry with its new number
    first = min(refs.values())
    entries = []
    for old in o:
        p, n = re.subn(r"<w:t>\[\d+\]</w:t>", f"<w:t>[{cmap[old]}]</w:t>", P[refs[old]], count=1)
        assert n == 1
        entries.append(p)
    for i in refs.values():
        cur[i] = ""
    cur[first] = "".join(entries)

    parts, pos = [], 0
    for i, (s, e, t) in enumerate(E):
        parts += [x[pos:s], cur[i]]
        pos = e
    x = "".join(parts) + x[pos:]

    # ---- footnotes: the new ones, then every id in document order
    fx = fx.replace("</w:footnotes>", "".join(footnote(i, t) for i, t in notes) + "</w:footnotes>")
    seq = re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x)
    assert len(seq) == len(set(seq)), "every footnote is referenced once"
    defined = {i for i in re.findall(r'<w:footnote w:id="(\d+)"', fx)}
    assert set(seq) <= defined, "every referenced footnote exists"
    orphans = sorted(defined - set(seq), key=int)                 # left by earlier rewrites, never shown: dropped
    lo = min(int(i) for i in seq)
    fmap = {old: str(lo + n) for n, old in enumerate(seq)}
    x = re.sub(r'<w:footnoteReference w:id="(\d+)"/>', lambda m: f'<w:footnoteReference w:id="{fmap[m.group(1)]}"/>', x)
    blocks = {m.group(1): m.group(0) for m in re.finditer(r'<w:footnote w:id="(\d+)">.*?</w:footnote>', fx, flags=re.S)}
    head = fx[:fx.index(next(iter(blocks.values())))]      # the separator footnotes come first
    assert "separator" in head
    rest = re.sub(r'<w:footnote w:id="\d+">.*?</w:footnote>', "", fx[len(head):], flags=re.S)
    fx = head + "".join(re.sub(r'w:id="\d+"', f'w:id="{fmap[old]}"', blocks[old], count=1) for old in seq) + rest
    dropped = [ptext(blocks[i]).strip() for i in orphans]

    # ---- checks on the result
    E2 = body_elems(x)
    P2 = [x[s:e] for s, e, t in E2]
    i2 = next(i for i, p in enumerate(P2) if re.match(r"\[1\]", ptext(p)))
    after = order(P2[i] for i in range(i2) if "TOC" not in P2[i][:300])
    assert after == list(range(1, len(after) + 1)) and len(after) == len(before)
    nums = [int(re.match(r"\[(\d+)\]", ptext(p)).group(1)) for p in P2[i2:] if re.match(r"\[\d+\]", ptext(p))]
    assert nums == list(range(1, len(nums) + 1))
    for old, key in ((165, "Residual policy learning"), (166, "Residual reinforcement learning for robot control"),
                     (167, "Policy invariance under reward transformations")):
        entry = next(ptext(p) for p in P2[i2:] if ptext(p).startswith(f"[{cmap[old]}]"))
        assert key in entry, (old, entry[:80])
    DOC.write_text(x, encoding="utf-8")
    FN.write_text(fx, encoding="utf-8")
    moved = sorted((old, cmap[old]) for old in cmap if cmap[old] != old)
    print(f"chapter 2: 1 paragraph added, gap five extended; {len(notes)} footnotes; references renumbered: "
          f"{moved[0]}..{moved[-1]} ({len(moved)} moved); footnote ids {lo}..{lo + len(seq) - 1}; unreferenced "
          f"footnotes dropped: {dropped}")
    return cmap


if __name__ == "__main__":
    main(Path(sys.argv[1]))
