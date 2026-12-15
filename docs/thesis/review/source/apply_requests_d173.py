# -*- coding: utf-8 -*-
"""Request d173 (24 Azar 1405): Gemini's wording notes, a footnote for «بذر», shorter captions; the main thesis and
the full RQ1-RQ4 copy.

    python apply_requests_d173.py <unpacked docx> <main|full> <new picture of figure (4-8)>

What changes (only where the text is in the file; the full copy has no abstract and no chapters 1, 2 and 5):
  1. words: «مثلث‌های سبز» -> «مثلث‌های زرشکی» (the 1404 triangles of figure 4-3 are crimson); «کشش سواری اتوبوس»
     -> «کشش تقاضای اتوبوس» (table 3-6); «خرج» of the budget -> «مصرف»; «سال ندیده» -> «سال کنارگذاشته».
     «مدل فریزشده» stays (the author's choice);
  2. a footnote «Random Seed» at the first «بذر» of the body: chapter 2 in the main thesis, section 3-4-10 in the full
     copy (the abstract and chapter 1 have no footnotes);
  3. every long caption is cut to a short title, so that each entry of the lists of figures and tables is one line.
     What the picture already shows (legend, panel titles, axis labels) goes. What it does not show moves:
       table 4-1: the unit to the first header cell, the note on the total to the «جمع» cell;
       table 4-3: «بازه ۹۵ درصد» to the two header cells of the hotspot shares;
       table A-1: the block validation, the five-seed mean and the notes on the interval and the test to two
                  sentences after the one that cites the table (its header cells are too narrow for them);
       figure 3-2: the source of the boundaries to a sentence of section 3-4-1;
       figure 4-7: the 30 evaluation episodes and the three seed dots to the sentence that cites the figure;
  4. footnote ids are renumbered 1..N in the order of the marks, and footnotes.xml follows that order (no note
     changes): Word finds a note by its id, LibreOffice gives the n-th mark the note with the n-th smallest id, so
     the previews showed wrong notes under many marks;
  5. figure (4-8): the picture is replaced by the one fig_d153/draw_saved.py draws now (its axis label says
     «روزهای محدودیت مصرف‌شده»; nothing else in the picture changes).
The captions' number runs and bookmarks stay; the lists and the table of contents are rebuilt afterwards by
tocfix_v2.py structure. No number of the results changes; the checks at the end say so.
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apply_requests_d161 as L  # noqa: E402

LRM = "‎"

# ------------------------------------------------------------------ 1. words: (old, new, count in main, in full)
WORDS = [
    ("مثلث‌های سبز", "مثلث‌های زرشکی", 1, 1),
    ("کشش سواری اتوبوس", "کشش تقاضای اتوبوس", 1, 1),
    ("بلند خرج می‌شود؛ هزینه خرج امروز", "بلند مصرف می‌شود؛ هزینه مصرف امروز", 1, 0),
    ("هزینه خرج بودجه امروز", "هزینه مصرف بودجه امروز", 1, 1),
    ("عامل به خرج زودهنگام", "عامل به مصرف زودهنگام", 1, 1),
    ("زمان‌بندی خرج بودجه", "زمان‌بندی مصرف بودجه", 1, 1),
    ("آبان تا بهمن خرج کرد", "آبان تا بهمن مصرف کرد", 1, 1),
    ("بودجه را زود خرج می‌کند و از یک", "بودجه را زود مصرف می‌کند و از یک", 1, 1),
    ("چهار ماه نخست سال خرج کرد", "چهار ماه نخست سال مصرف کرد", 1, 1),
    ("هزینه خرج زودهنگام بودجه را نمی‌بیند", "هزینه مصرف زودهنگام بودجه را نمی‌بیند", 1, 1),
    ("تنزیل یک، بودجه را زود خرج می‌کند", "تنزیل یک، بودجه را زود مصرف می‌کند", 1, 1),
    ("روی سال ندیده ۱۴۰۴ شبکه گراف", "روی سال کنارگذاشته ۱۴۰۴ شبکه گراف", 1, 0),
    ("بلوک مکانی و سال ندیده", "بلوک مکانی و سال کنارگذاشته", 1, 0),
    ("روی سال ندیده ۱۴۰۴، از", "روی سال کنارگذاشته ۱۴۰۴، از", 1, 0),
    ("روی این سال ندیده", "روی این سال کنارگذاشته", 1, 1),
]

# ------------------------------------------------------------------ 2. the footnote
SEED_AT = {"main": "نوسان بذر تصادفی", "full": "سه بذر تصادفی"}
SEED_FN = "Random Seed"

# ------------------------------------------------------------------ 3. captions: label -> new text after the label
CAPTIONS = {
    "شکل (۲-۱)": "جایگاه این پژوهش در میان پژوهش‌های پیشین",
    "شکل (۳-۱)": "چارچوب پژوهش",
    "شکل (۳-۲)": "کادر مطالعه و شبکه تحلیل",
    "شکل (۳-۳)": "مدل ترافیک چهارمرحله‌ای",
    "جدول (۳-۷)": "خانواده‌های سیاست ایستا و شبکه جست‌وجو",
    "شکل (۴-۱)": "انتشار CO₂ دامنه یک محدوده مرکزی به تفکیک بخش",
    "جدول (۴-۱)": "مقایسه سطح اول سیاهه با سیاهه شهبازی و همکاران",
    "جدول (۴-۳)": "سهم بخش‌ها از CO₂ و پیوند آن‌ها با کانون‌های NO₂",
    "شکل (۴-۲)": "امتیاز مدل‌ها به تفکیک حوزه ورودی و شیوه همجوشی",
    "شکل (۴-۳)": "امتیاز مدل گراف و مدل‌های سنتی در سه سال",
    "جدول (۴-۶)": "امتیاز مدل‌ها در تحلیل‌های ثانویه پرسش دوم",
    "جدول (۴-۷)": "امتیاز مدل‌ها در طرح روزانه",
    "جدول (۴-۸)": "امتیاز مدل‌ها روی سال ۱۴۰۴",
    "شکل (۴-۴)": "میانگین NO₂ مشاهده‌شده و پیش‌بینی‌شده در سال ۱۴۰۴",
    "شکل (۴-۵)": "اختلاف امتیاز در مقایسه‌های پرسش‌های اول و دوم",
    "شکل (۴-۶)": "مهارت مدل‌ها بر حسب شعاع دید",
    "شکل (۴-۷)": "بازده سیاست‌های ایستا و عامل یادگیری تقویتی",
    "شکل (۴-۸)": "زمان‌بندی محدودیت‌ها در سال آزمون ۱۴۰۳",
    "جدول (۴-۱۱)": "ریسک انتخاب سیاست با شبیه‌سازی و بدون آن",
    "جدول (۴-۱۲)": "کارنامه سیاست‌ها با بودجه ۳۰ روز",
    "شکل (۴-۹)": "کاهش CO₂ در برابر تغییر زمان سفر",
    "جدول (الف-۱)": "اختلاف شبکه گراف با گزینه‌های مقایسه",
}

# cells of a table, by its caption: (whole text of the cell's run, new text)
CELLS = {
    "جدول (۴-۱)": [("بخش", "بخش (میلیون تن CO₂)"),
                   ("جمع", "جمع (این پژوهش: میانه مجموع بخش‌ها در شبیه‌سازی)")],
    "جدول (۴-۳)": [("درصد انتشار همان بخش در کانون‌ها، ۱۴۰۲", "درصد انتشار همان بخش در کانون‌ها، ۱۴۰۲ (بازه ۹۵ درصد)"),
                   ("درصد انتشار همان بخش در کانون‌ها، ۱۴۰۳", "درصد انتشار همان بخش در کانون‌ها، ۱۴۰۳ (بازه ۹۵ درصد)")],
}

# sentences of the body: (paragraph anchor, old, new); old is unique in the paragraph
BODY = [
    ("همه ۲۲ منطقه را در بر می‌گیرد.", "همه ۲۲ منطقه را در بر می‌گیرد.",
     "همه ۲۲ منطقه را در بر می‌گیرد. مرز شهرستان‌ها و مناطق از نقشه باز خیابان گرفته شده است."),
    ("بازده همه سیاست‌ها در ", "بازده همه سیاست‌ها در ", "بازده همه سیاست‌ها، میانگین ۳۰ دوره ارزیابی، در "),
    ("بازده همه سیاست‌ها، میانگین ۳۰ دوره ارزیابی، در ", "> آمده است.</w:t>",
     "> آمده است. نقطه‌های سیاه روی میله عامل، سه بذر آن را نشان می‌دهند.</w:t>"),
    ("برتری ندارد (جدول الف-۱).", "برتری ندارد (جدول الف-۱).",
     "برتری ندارد (جدول الف-۱). این جدول نتیجه اعتبارسنجی بلوکی است و پیش‌بینی شبکه گراف در آن "
     "میانگین پیش‌بینی‌های پنج بذر است. بازه‌های آن با جک‌نایف حذف یک بلوک و احتمال‌های آن با آزمون دقیق "
     "جایگشت علامت به دست آمده‌اند؛ احتمال‌ها یک‌طرفه و پیش از تعدیل هولم‌اند."),
]

PARA = re.compile(r"<w:p\b(?:(?!<w:p\b).)*?</w:p>", re.S)
ITEM = re.compile(r"<w:tbl>.*?</w:tbl>|<w:p\b(?:(?!<w:p\b).)*?</w:p>", re.S)
RUN = re.compile(r"<w:r\b(?:(?!<w:r\b).)*?</w:r>", re.S)
WT = re.compile(r"<w:t(?: [^>]*)?>([^<]*)</w:t>")


def style(p):
    m = re.search(r'<w:pStyle w:val="([^"]+)"', p[:1500])
    return m.group(1) if m else ""


def items(x):
    """[(start, end, kind, style, text)] of the body: kind 'P' or 'T'; heading 1 text in the last field."""
    out, h1 = [], ""
    for m in ITEM.finditer(x):
        g = m.group(0)
        st = "" if g.startswith("<w:tbl>") else style(g)
        if st in ("Heading1", "Heading 1", "1"):
            h1 = L.ptext(g)
        out.append((m.start(), m.end(), "T" if g.startswith("<w:tbl>") else "P", st, L.ptext(g), h1))
    return out


def body_text(x):
    """text of the body without the table of contents and the lists, chapter by chapter."""
    ch = Counter()
    by = {}
    for s, e, k, st, t, h1 in items(x):
        if st.startswith("TOC") or st == "TableofFigures":
            continue
        by.setdefault(h1, []).append(t)
    return {h: "\n".join(v) for h, v in by.items()}


def nums(t):
    return Counter(re.findall(r"[۰-۹]+(?:٫[۰-۹]+)?", t))


def shorten(p, label, new):
    """replace the text of caption paragraph p after its label; the label's runs and every bookmark stay."""
    runs = list(RUN.finditer(p))
    acc, tail = "", []
    for r in runs:
        t = "".join(WT.findall(r.group(0)))
        if acc == label:
            tail.append((r, t))
        elif len(acc) < len(label):
            acc += t
            continue
        else:
            tail.append((r, t))
    assert acc == label, (label, acc)
    assert tail and tail[0][1].startswith(" "), (label, tail[:1])
    for r, _ in tail:
        g = r.group(0)
        assert not re.search(r"fldChar|instrText|footnoteReference|<w:drawing|<m:", g), (label, g[:200])
    first = tail[0][0]
    new_run = WT.sub(lambda m: '<w:t xml:space="preserve"> ' + new + "</w:t>", first.group(0), count=1)
    assert len(WT.findall(first.group(0))) == 1, label
    out, pos = p[:first.start()] + new_run, first.end()
    for r, _ in tail[1:]:
        out += p[pos:r.start()]              # what lies between runs (bookmarks) stays
        pos = r.end()
    return out + p[pos:], "".join(t for _, t in tail).strip()


def main(d, which, fig48):
    d = Path(d)
    doc, fnx = d / "word/document.xml", d / "word/footnotes.xml"
    rels = (d / "word/_rels/document.xml.rels").read_text(encoding="utf-8")
    x0 = x = doc.read_text(encoding="utf-8")
    f0 = fx = fnx.read_text(encoding="utf-8")
    col = 2 if which == "main" else 3

    # ---------------------------------------------------------------- 1. words
    for row in WORDS:
        old, new, n = row[0], row[1], row[col]
        assert x.count(old) == n, (old, x.count(old), n)
        x = x.replace(old, new)

    # ---------------------------------------------------------------- 3. captions, cells, body sentences
    old_caps, done = {}, set()
    out, pos = [], 0
    for m in PARA.finditer(x):
        p = m.group(0)
        if style(p) not in ("Caption", "CaptionforTables"):
            continue
        t = L.ptext(p)
        lab = next((k for k in CAPTIONS if t.startswith(k + " ")), None)
        if lab is None:
            continue
        q, was = shorten(p, lab, CAPTIONS[lab])
        old_caps[lab] = was
        done.add(lab)
        out.append(x[pos:m.start()] + q)
        pos = m.end()
    x = "".join(out) + x[pos:]
    want = set(CAPTIONS) - ({"شکل (۲-۱)"} if which == "full" else set())
    assert done == want, (want - done, done - want)

    for lab, cells in CELLS.items():
        i = next(m for m in PARA.finditer(x) if style(m.group(0)).startswith("Caption")
                 and L.ptext(m.group(0)).startswith(lab + " "))
        j = x.index("<w:tbl>", i.end())
        k = x.index("</w:tbl>", j) + len("</w:tbl>")
        assert x[i.end():j].strip() == "" or "<w:p" not in x[i.end():j], lab
        tb = x[j:k]
        for old, new in cells:
            pat = re.compile(r"(<w:t(?: [^>]*)?>)" + re.escape(old) + r"(</w:t>)")
            assert len(pat.findall(tb)) == 1, (lab, old, len(pat.findall(tb)))
            tb = pat.sub(lambda m: m.group(1) + new + m.group(2), tb)
        x = x[:j] + tb + x[k:]

    for anchor, old, new in BODY:
        ps = [m for m in PARA.finditer(x) if anchor in m.group(0)]
        assert len(ps) == 1, (anchor, len(ps))
        p = ps[0].group(0)
        assert p.count(old) == 1, (anchor, old, p.count(old))
        x = x[:ps[0].start()] + p.replace(old, new) + x[ps[0].end():]

    # ---------------------------------------------------------------- 2. the footnote
    assert SEED_FN not in fx
    ids = [int(v) for v in re.findall(r'<w:footnote w:id="(-?\d+)"', fx)]
    nid = max(ids) + 1
    at = SEED_AT[which]
    runs = [m for m in RUN.finditer(x) if at in m.group(0)]
    assert len(runs) == 1, (at, len(runs))
    r = runs[0].group(0)
    rpr = re.search(r"<w:rPr>.*?</w:rPr>", r, re.S).group(0)
    t = WT.findall(r)
    assert len(t) == 1 and t[0].count(at) == 1, at
    a, b = t[0].split(at)
    mark = ('<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/><w:rtl/></w:rPr>'
            f'<w:footnoteReference w:id="{nid}"/></w:r>')
    new_r = (f'<w:r>{rpr}<w:t xml:space="preserve">{a}{at}</w:t></w:r>' + mark
             + f'<w:r>{rpr}<w:t xml:space="preserve">{b}</w:t></w:r>')
    x = x[:runs[0].start()] + new_r + x[runs[0].end():]
    note = (f'<w:footnote w:id="{nid}"><w:p><w:pPr><w:pStyle w:val="FootnoteText"/><w:bidi w:val="0"/></w:pPr>'
            '<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/></w:rPr><w:footnoteRef/></w:r>'
            f'<w:r><w:t xml:space="preserve"> {SEED_FN}</w:t></w:r></w:p></w:footnote>')
    fx = fx.replace("</w:footnotes>", note + "</w:footnotes>")
    # footnote ids 1..N in the order of the marks, and footnotes.xml in that order: Word finds a note by its id,
    # LibreOffice gives the n-th mark the note with the n-th smallest id, so the previews showed wrong notes under
    # many marks (as build_rq12.py and build_full_ch34.py once did, the ids are renumbered; no note changes)
    notes = {m.group(1): m.group(0) for m in re.finditer(r'<w:footnote w:id="(\d+)">.*?</w:footnote>', fx, re.S)}
    refs = re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x)
    assert sorted(refs, key=int) == sorted(notes, key=int) and len(refs) == len(set(refs))
    new_id = {r: str(k + 1) for k, r in enumerate(refs)}
    i0 = fx.index('<w:footnote w:id="')
    rest = re.sub(r'<w:footnote w:id="\d+">.*?</w:footnote>', "", fx[i0:], flags=re.S)
    assert rest == "</w:footnotes>", rest[:200]
    fx = fx[:i0] + "".join(notes[r].replace(f'<w:footnote w:id="{r}">', f'<w:footnote w:id="{new_id[r]}">', 1)
                           for r in refs) + rest
    x = re.sub(r'<w:footnoteReference w:id="(\d+)"/>', lambda m: f'<w:footnoteReference w:id="{new_id[m.group(1)]}"/>', x)
    nid = int(new_id[str(nid)])
    # it is the first «بذر» of the body after the chapters' start (the abstract has no footnotes)
    first = None
    for s, e, k, st, tt, h1 in items(x):
        if st.startswith("TOC") or st == "TableofFigures" or h1 in ("", "چکيده", "چکیده"):
            continue
        if "بذر" in tt:
            first = x[s:e]
            break
    assert first is not None and f'<w:footnoteReference w:id="{nid}"/>' in first, "footnote not at first «بذر»"

    # ---------------------------------------------------------------- 4. the picture of figure (4-8)
    cap = next(m for m in PARA.finditer(x) if style(m.group(0)) == "Caption"
               and L.ptext(m.group(0)).startswith("شکل (۴-۸) "))
    prev = [m for m in PARA.finditer(x[:cap.start()])][-1].group(0)
    rid = re.findall(r'r:embed="([^"]+)"', prev)
    assert len(rid) == 1, rid
    tgt = re.search(rf'Id="{rid[0]}"[^>]*Target="([^"]+)"', rels).group(1)
    from PIL import Image
    old_im, new_im = Image.open(d / "word" / tgt), Image.open(fig48)
    assert old_im.size == new_im.size, (old_im.size, new_im.size)
    (d / "word" / tgt).write_bytes(Path(fig48).read_bytes())

    # ---------------------------------------------------------------- checks
    b0, b1 = body_text(x0), body_text(x)
    all0, all1 = "\n".join(b0.values()), "\n".join(b1.values())
    for w in ("خرج", "سال ندیده", "کشش سواری", "مثلث‌های سبز"):
        assert w not in all1, w
    assert all1.count("فریزشده") == all0.count("فریزشده") == 1
    # numbers: none new; each number a chapter loses is reported (they must be numbers of the cut caption notes
    # that the body also gives, or none)
    lost = {}
    for h in b0:
        n0, n1 = nums(b0[h]), nums(b1.get(h, ""))
        assert not (set(n1) - set(n0)), (h, set(n1) - set(n0))
        gone = [n for n in n0 if n not in n1]
        if gone:
            lost[h] = gone
    for h, g in lost.items():
        print("  numbers no longer in", h[:30], ":", " ".join(sorted(g)))
    # bookmarks balanced and unchanged
    bs0 = re.findall(r'<w:bookmarkStart w:id="(\d+)" w:name="([^"]+)"', x0)
    bs1 = re.findall(r'<w:bookmarkStart w:id="(\d+)" w:name="([^"]+)"', x)
    assert bs0 == bs1
    assert sorted(re.findall(r'<w:bookmarkEnd w:id="(\d+)"', x0)) == sorted(re.findall(r'<w:bookmarkEnd w:id="(\d+)"', x))
    # fields and footnote marks: one more footnote mark, nothing else
    for tag in ("fldChar", "instrText", "fldSimple", "<w:drawing", "<m:oMath"):
        assert x0.count(tag) == x.count(tag), tag
    assert x.count("<w:footnoteReference ") == x0.count("<w:footnoteReference ") + 1

    def fn_seq(xx, ff):
        """the notes under the marks, in the order of the marks, found by id as Word does."""
        body = {m.group(1): L.ptext(m.group(2)).strip()
                for m in re.finditer(r'<w:footnote w:id="(\d+)">(.*?)</w:footnote>', ff, re.S)}
        return [body[r] for r in re.findall(r'<w:footnoteReference w:id="(\d+)"/>', xx)]
    s0, s1 = fn_seq(x0, f0), fn_seq(x, fx)
    assert s1.count(SEED_FN) == 1 and s1[:s1.index(SEED_FN)] + s1[s1.index(SEED_FN) + 1:] == s0
    assert re.findall(r'<w:footnote w:id="(\d+)"', fx) == [str(k + 1) for k in range(len(s1))]
    # citations the same, in the same order
    cite = lambda s: re.findall(r"\[[۰-۹]+\]", s)  # noqa: E731
    assert cite(all0) == cite(all1)

    doc.write_text(x, encoding="utf-8")
    fnx.write_text(fx, encoding="utf-8")
    print(f"{which}: words {sum(1 for r in WORDS if r[col])} kinds; captions {len(done)}; cells "
          f"{sum(len(v) for v in CELLS.values())}; body sentences {len(BODY)}; footnote id {nid} at «{at}»; "
          f"figure (4-8) -> {tgt}")
    return old_caps


if __name__ == "__main__":
    caps = main(sys.argv[1], sys.argv[2], sys.argv[3])
    if len(sys.argv) > 4:                  # write the captions before and after, for the archive
        with open(sys.argv[4], "a", encoding="utf-8") as f:
            for lab, was in caps.items():
                f.write(f"| {lab} | {was} | {CAPTIONS[lab]} |\n")
