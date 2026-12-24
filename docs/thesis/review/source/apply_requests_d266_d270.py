# -*- coding: utf-8 -*-
"""Requests d266 to d270 (logged 4 Dey 1405): section 4-2-8 in one paragraph and the short appendix A.

    python apply_requests_d266_d270.py <unpacked docx dir> main|full|ch35 [changes.json]

  d266 4-2-8, one paragraph, figure (4-6) taken out and the later figures one number back; d267 appendix A, four paragraphs,
  table (A-1) taken out; d268 3-4-11, 3-4-18, 4-2-7 and the pointers to the appendix (1-11 in main only); d269 4-3-2, 4-3-6;
  d270 5-2, 5-3 (main and ch35) and both abstracts (main only).
The texts are read from review/requests.md, so that the file and the log cannot differ. The full version of what goes out is
kept in review/kept_4-2-8/.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply_requests_d161 as L  # noqa: E402
from apply_requests_d179_d190 import EN, FA, Doc, PARA, TBL  # noqa: E402
from apply_requests_d204_d219 import tidy_refs  # noqa: E402
from apply_requests_d228_d237 import logged, one  # noqa: E402
from apply_requests_d238_d251 import FULL, para, renumber_notes, section  # noqa: E402

ALL, CH5 = "هر سه فایل", "نسخه اصلی و فایل فصل ۳ تا ۵"
IS_TOC = re.compile(r'w:pStyle w:val="(TOC\d|TableofFigures)"')


def in_nodes(p: str, pattern: str, repl) -> tuple[str, int]:
    """regex replacement in the shown text of a paragraph; a hit must lie in one text node"""
    nodes = list(L.TEXT.finditer(p))
    text = "".join(n.group(2) for n in nodes)
    spots = [(q.start(1), q.end(1), repl(q.group(1))) for q in re.finditer(pattern, text)]
    spots = [s for s in spots if s[2] is not None]
    out, pos, off, done = [], 0, 0, 0
    for n in nodes:
        s, a = n.group(2), off
        for i, j, new in reversed([q for q in spots if a <= q[0] < a + len(s)]):
            assert j <= a + len(s), "a hit split over runs"
            s = s[:i - a] + new + s[j - a:]
            done += 1
        out += [p[pos:n.start()], n.group(1), s, n.group(3)]
        pos, off = n.end(), off + len(n.group(2))
    assert done == len(spots)
    return "".join(out) + p[pos:], done


def everywhere(d: Doc, pattern: str, repl) -> int:
    count = 0

    def fix(m):
        nonlocal count
        if IS_TOC.search(m.group(0)[:400]):
            return m.group(0)
        q, k = in_nodes(m.group(0), pattern, repl)
        count += k
        return q if k else m.group(0)
    d.x = PARA.sub(fix, d.x)
    return count


def headings(d: Doc) -> list[re.Match]:
    return [m for m in PARA.finditer(d.x) if re.search(r'w:pStyle w:val="Heading[1-3]"', m.group(0)[:400])]


def part(d: Doc, start: str) -> tuple[int, int]:
    """from the end of a heading to the next heading"""
    hs = headings(d)
    k = [i for i, m in enumerate(hs) if L.ptext(m.group(0)).strip().startswith(start)]
    assert len(k) == 1, (start, len(k))
    return hs[k[0]].end(), hs[k[0] + 1].start()


def main(folder: str, which: str, save: str | None = None) -> None:
    assert which in ("main", "full", "ch35")
    F = Path(folder)
    d = Doc(F)
    x0 = d.x
    assert "جدول (الف-۱)" in d.x, "this file already has d266 to d270"
    ch: dict[str, list] = {}

    def note(req, where, o, n, files=ALL):
        ch.setdefault(req, []).append((where, files, o, n))

    def ed(req, where, start, new, files=ALL, **kw):
        note(req, where, *d.edit(start, new, label=req, **kw), files)

    def pair(req, where, start, a, b, files=ALL, **kw):
        assert a in section(req) and b in section(req), (req, a)
        ed(req, where, start, lambda s: one(s, a, b), files, **kw)

    def lg(req, label):
        return logged(req, f"**{label}:**")

    # ---------------------------------------------------------------- d268, d269: the sentences
    for where, start in (("۳-۴-۱۱", "شعاع دید. شعاع دید"), ("۳-۴-۱۸", "شیوه خواندن نتایج"), ("۴-۲-۷", "روی سال ۱۴۰۴، شبکه گراف پنج‌لایه")):
        pair("د۲۶۸", where, start, lg("د۲۶۸", f"{where}، بند «شعاع دید»، متن فعلی" if where == "۳-۴-۱۱" else f"{where}، متن فعلی"),
             lg("د۲۶۸", f"{where}، متن تازه"))
    for where, start in (("۳-۴-۹", "اعتبارسنجی بلوکی مکانی. فاصله"), ("۳-۴-۱۳", "مقایسه‌ها روی ۱۴۰۲ و ۱۴۰۳ بازه"),
                         ("۴-۳-۱", "فرضیه اول تایید نشد (بخش")):
        ed("د۲۶۸", f"{where} (نشانی)", start, lambda s: one(s, "بخش ۴-۲-۸", "پیوست الف"))
    if which == "main":
        ed("د۲۶۸", "۱-۱۱", "این پایان‌نامه از پنج فصل", lambda s: one(s, "پیوست الف جزئیات بررسی‌های", "پیوست الف بررسی‌های"),
           "نسخه اصلی")
    t2, t3 = lg("د۲۶۹", "۴-۳-۲، متن تازه (بند ۲)"), lg("د۲۶۹", "۴-۳-۲، متن تازه (بند ۳)")
    # the log has the numbers of the main file: [14] NOx lifetime, [23] taken out, [40] spatial validation
    here = re.findall(r"\[[۰-۹]+\]", L.ptext(d.find("شعاع دید مناسب به ویژگی‌های").group(0)))
    assert len(here) == 3 and (which != "main" or here == ["[۱۴]", "[۲۳]", "[۴۰]"]), here
    t2, t3 = one(t2, "[۱۴]", here[0]), one(t3, "[۴۰]", here[2])
    o, _ = d.edit("شعاع دید مناسب به ویژگی‌های", t2, label="د۲۶۹")
    d.insert_after(d.find("شعاع دید مناسب به ویژگی‌های").end(), para(t3, {}))
    note("د۲۶۹", "۴-۳-۲، بند ۲ (اکنون دو بند)", o, t2 + "\n" + t3)
    pair("د۲۶۹", "۴-۳-۶، بند ۱", "یافته اصلی، یعنی وابستگی", lg("د۲۶۹", "۴-۳-۶، بند ۱، متن فعلی"), lg("د۲۶۹", "۴-۳-۶، متن تازه"))

    # ---------------------------------------------------------------- d270: chapter 5 and the abstracts
    if which != "full":
        ed("د۲۷۰", "۵-۲، پرسش دوم", "پرسش دوم. شبکه عصبی گراف", lg("د۲۷۰", "۵-۲، پرسش دوم، متن تازه (کامل)"), CH5)
        ed("د۲۷۰", "۵-۳، شعاع دید", "نشان دادن این‌که مهارت", lg("د۲۷۰", "۵-۳، نوآوری شعاع دید، متن تازه"), CH5)
    if which == "main":
        pair("د۲۷۰", "چکیده فارسی", "مهارت پیش‌بینی کانون‌ها را شعاع", lg("د۲۷۰", "چکیده فارسی، متن فعلی"),
             lg("د۲۷۰", "چکیده فارسی، متن تازه"), "نسخه اصلی")
        a, b = lg("د۲۷۰", "چکیده انگلیسی، متن فعلی"), lg("د۲۷۰", "چکیده انگلیسی، متن تازه")
        d.replace_once(a, b)
        note("د۲۷۰", "چکیده انگلیسی", a, b, "نسخه اصلی")

    # ---------------------------------------------------------------- d267: appendix A
    p2 = lg("د۲۶۷", "بند ۲")
    p2 = one(p2, "سنجیده شد: جک‌نایف،", "سنجیده شد: جک‌نایف{FN:Delete-one-block jackknife}،")
    p2 = one(p2, "و آزمون جایگشت علامت.", "و آزمون جایگشت علامت{FN:Exact block sign-flip test}.")
    d.edit("استنباط با بلوک‌های کم.", p2, label="د۲۶۷")
    a, b = part(d, "پیوست الف:")
    old = d.x[a:b]
    keep = d.find("آزمون‌های سخت‌گیرانه‌تر. با تعداد").group(0)
    assert keep in old and "sectPr" not in old
    assert re.findall(r'w:name="([^"]+)"', old.replace(keep, "")) == re.findall(r'w:name="(_Toc\d+)"', old)
    assert len(re.findall("<w:footnoteReference ", old)) == len(re.findall("<w:footnoteReference ", keep)) == 2
    new = [para(lg("د۲۶۷", "بند ۱"), {}), keep, para(lg("د۲۶۷", "بند ۳"), {}), para(lg("د۲۶۷", "بند ۴"), {})]
    d.x = d.x[:a] + "".join(new) + d.x[b:]
    note("د۲۶۷", "پیوست الف", "متن کامل در kept_4-2-8/README.md", "\n".join(L.ptext(q) for q in new))
    h = d.find("پیوست الف:")
    q = one(h.group(0), "جزئیات بررسی‌های", "بررسی‌های")
    d.x = d.x[:h.start()] + q + d.x[h.end():]
    assert L.ptext(q).strip() == lg("د۲۶۷", "عنوان تازه")
    d.replace_once("پیوست الف: جزئیات بررسی‌های تکمیلی", "پیوست الف: بررسی‌های تکمیلی")  # its line in the contents

    # ---------------------------------------------------------------- d266: section 4-2-8
    a, b = part(d, "۴-۲-۸-")
    old = d.x[a:b]
    assert "sectPr" not in old and "footnoteReference" not in old and "_Re" not in old and not TBL.search(old)
    v = "پس بیشتر برتری شبکه گراف از شعاع دید بزرگ‌تر آن آمد، نه از ساختار گراف."
    t = one(logged("د۲۶۶", "**متن تازه (کل بخش):**"), v, f"**{v}**")
    rid = re.findall(r'r:embed="([^"]+)"', old)
    assert len(rid) == 1 and x0.count(f'"{rid[0]}"') == 1
    d.x = d.x[:a] + para(t, {}) + d.x[b:]
    rels = F / "word/_rels/document.xml.rels"
    r = rels.read_text(encoding="utf-8")
    rel = re.search(rf'<Relationship [^>]*Id="{rid[0]}"[^>]*/>', r).group(0)
    img = re.search(r'Target="([^"]+)"', rel).group(1)
    assert r.count(f'"{img}"') == 1
    rels.write_text(r.replace(rel, ""), encoding="utf-8")
    (F / "word" / img).unlink()
    h = d.find("۴-۲-۸-")
    title = "پرسش دوم: " + logged("د۲۶۶", "**عنوان تازه:**")
    q = one(h.group(0), "پرسش‌های اول و دوم: بررسی‌های تکمیلی و شعاع دید", title)
    d.x = d.x[:h.start()] + q + d.x[h.end():]
    note("د۲۶۶", "۴-۲-۸", "متن کامل در kept_4-2-8/README.md", title + "\n" + t)

    # ---------------------------------------------------------------- numbers and pointers
    k = everywhere(d, r"پیوست[ \u00a0]الف(-[۱۲])(?![۰-۹])", lambda s: "")
    note("د۲۶۸", "نشانی‌های «پیوست الف-۱» و «پیوست الف-۲»", f"{k} جا", "«پیوست الف»")

    def back(s):
        n = int(s.translate(EN))
        assert n != 6, "a pointer to the figure that went out"
        return str(n - 1).translate(FA) if n > 6 else None
    k = everywhere(d, r"شکل[ \u00a0]\(?۴-([۰-۹]+)(?![۰-۹-])", back)
    note("د۲۶۶", "شماره شکل‌های پس از (۴-۶)", "(۴-۷) تا (۴-۹)", f"(۴-۶) تا (۴-۸)، {k} جا")
    renumber_notes(d)
    gone, moved = tidy_refs(d)
    assert which != "main" or (not gone and not moved), (gone, moved)
    note("د۲۶۹", "مراجع", f"بدون ارجاع: {gone}", f"{moved} مرجع با شماره تازه")

    # ---------------------------------------------------------------- checks
    def body(x):
        return "\n".join(L.ptext(m.group(0)) for m in PARA.finditer(x) if not IS_TOC.search(m.group(0)[:400]))
    t0, t1 = body(x0), body(d.x)
    for w in ("الف-۱", "الف-۲", "بدتر نیست", "پنج بررسی دیگر", "منحنی‌های مهارت", "لایه ایستگاه‌های بدون نشت", "۰٫۹۲۹", "0.929"):
        assert w not in t1, w
    assert t1.count("مانند") <= t0.count("مانند") and "**" not in t1 and "⟦" not in t1 and "{FN" not in t1
    texts = lambda f: [L.ptext(m).strip() for m in re.findall(r'<w:footnote w:id="[1-9]\d*">.*?</w:footnote>', f, re.S)]  # noqa: E731
    f0 = (F / "word/footnotes.xml").read_text(encoding="utf-8")
    assert sorted(texts(f0)) == sorted(texts(d.fx)), "footnotes"
    ids = re.findall(r'<w:footnoteReference w:id="(\d+)"/>', d.x)
    assert ids == [str(i) for i in range(1, len(ids) + 1)]

    def first(t):
        return list(dict.fromkeys(re.findall(r"\[[۰-۹]+\]", t)))
    assert which != "main" or first(t0) == first(t1), "citations"

    def marks(x):
        return re.findall(r'<w:bookmarkStart w:id="\d+" w:name="(_Re[^"]+)"', x)
    assert marks(d.x) == marks(x0)

    def refs(x):
        return sorted(re.findall(r"(_Re\w+) \\h", x))
    assert refs(d.x) == refs(x0), set(refs(x0)) ^ set(refs(d.x))
    for style, word in (('"CaptionforTables"', "جدول"), ('"Caption"', "شکل")):
        caps = [re.match(rf"{word} \(۴-([۰-۹]+)\)", L.ptext(m.group(0))) for m in PARA.finditer(d.x) if style in m.group(0)]
        caps = [int(c.group(1).translate(EN)) for c in caps if c]
        assert caps == list(range(1, len(caps) + 1)), caps
        used = {int(u.translate(EN)) for u in re.findall(rf"{word}[ \u00a0]\(?۴-([۰-۹]+)(?![۰-۹-])", t1)}
        assert used == set(caps), (word, used ^ set(caps))
    assert len(TBL.findall(d.x)) == len(TBL.findall(x0)) - 1
    d.doc.write_text(d.x, encoding="utf-8")
    d.fnx.write_text(d.fx, encoding="utf-8")
    if save:
        Path(save).write_text(json.dumps(ch, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{which}: {', '.join(sorted(ch))}; words {len(t0.split())} -> {len(t1.split())}; notes {len(ids)}; references out {gone}, moved {moved}")


if __name__ == "__main__":
    main(*sys.argv[1:])
