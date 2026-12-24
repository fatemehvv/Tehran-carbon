# -*- coding: utf-8 -*-
"""Requests d252 to d265 (logged 4 Dey 1405): sections 4-2-6 and 4-2-7, and the year 1404 for question 2 only.

    python apply_requests_d252_d265.py <unpacked docx dir> main|full|ch35 <fig_4-5 png> [changes.json]

  d252, d254, d255 4-2-6, its paragraphs; d253 table (4-8) with four rows, 3-4-12; d256, d260 4-2-7, its paragraphs;
  d257 3-4-13 and d258 1-7 (main only) and 3-4-18, the 1404 comparison is reported for question 2 only; d259 tables (4-9)
  and (4-10), and one name for the lagged random forest («وقفه مکانی با جنگل تصادفی»); d261 figure (4-5) without the 1404
  fusion row (fig_d261/); d262 table (4-15), first row; d263 4-3-1, 4-3-3, appendix A-2 and 3-5; d264 3-4-12, first
  sentence; d265 5-3 (main and ch35).
The texts and the tables are read from review/requests.md, so that the file and the log cannot differ.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply_requests_d161 as L  # noqa: E402
from apply_requests_d179_d190 import FA, Doc, PARA, TBL  # noqa: E402
from apply_requests_d204_d219 import table_with  # noqa: E402
from apply_requests_d228_d237 import logged, one  # noqa: E402
from apply_requests_d238_d251 import FULL, cell_in, log_table, para, section, table  # noqa: E402

ALL, CH5 = "هر سه فایل", "نسخه اصلی و فایل فصل ۳ تا ۵"


def main(folder: str, which: str, png: str, save: str | None = None) -> None:
    assert which in ("main", "full", "ch35")
    F = Path(folder)
    d = Doc(F)
    x0, f0 = d.x, d.fx
    assert "دو تحلیل ثانویه از پیش تعیین‌شده" in d.x, "this file already has d252 to d265"
    ch: dict[str, list] = {}

    def note(req, where, o, n, files=ALL):
        ch.setdefault(req, []).append((where, files, o, n))

    def ed(req, where, start, new, files=ALL, **kw):
        note(req, where, *d.edit(start, new, label=req, **kw), files)

    def pair(req, where, start, a, b, **kw):
        """replace the logged sentence a with b (b empty: remove it) in one paragraph"""
        assert a in section(req) and b in section(req), (req, a)

        def f(s):
            return one(s, a, b) if b else one(s, " " + a, "") if s.count(" " + a) else one(s, a + " ", "")
        ed(req, where, start, f, **kw)

    def new_table(req, where, inside, title, widths):
        tm = table_with(d, inside)
        rows = log_table(req, title)
        old = "\n".join(" | ".join(L.ptext(c) for c in re.findall(r"<w:tc>.*?</w:tc>", r, re.S))
                        for r in re.findall(r"<w:tr\b.*?</w:tr>", tm.group(0), re.S))
        d.x = d.x[:tm.start()] + table(rows, widths) + d.x[tm.end():]
        note(req, where, old, "\n".join(" | ".join(r) for r in rows))

    # ---------------------------------------------------------------- chapter 1 and chapter 3
    if which == "main":
        pair("د۲۵۸", "۱-۷", "محدوده مکانی و زمانی", logged("د۲۵۸", "**۱-۷، متن فعلی:**"), logged("د۲۵۸", "**۱-۷، متن تازه:**"),
             files="نسخه اصلی")
    pair("د۲۵۸", "۳-۴-۱۸", "در هر پرسش، مدل یا سیاست", logged("د۲۵۸", "**۳-۴-۱۸، متن فعلی:**"),
         logged("د۲۵۸", "**۳-۴-۱۸، متن تازه:**"))
    pair("د۲۶۴", "۳-۴-۱۲، بند ۱", "شبیه‌ساز گام روزانه دارد", logged("د۲۶۴", "**متن فعلی:**"), logged("د۲۶۴", "**متن تازه:**"),
         contains="واحد تحلیل آن")
    a, b = re.search(r"- \*\*۳-۴-۱۲:\*\* «(.*?)» ← «(.*?)»", section("د۲۵۳")).groups()
    pair("د۲۵۳", "۳-۴-۱۲، بند پس از رابطه", "در این رابطه ω مؤلفه باد", a, b)
    ed("د۲۵۷", "۳-۴-۱۳، بند ۱", "مقایسه‌ها روی ۱۴۰۲ و ۱۴۰۳ بازه", one(
        logged("د۲۵۷", "**متن تازه (پاراگراف ۱، کامل):**"), "به‌صورت آزمایشی اجرا", "به‌صورت آزمایشی{FN:Rehearsal} اجرا"))
    add = re.search(r"افزوده می‌شود: «(.*?)»", section("د۲۵۷")).group(1)
    ed("د۲۵۷", "۳-۴-۱۳، بند ۲", "در ارزیابی نهایی، برای هر بلوک", lambda s: s.rstrip() + " " + add)
    pair("د۲۶۳", "۳-۵، بیرون از نمونه", "بیرون از نمونه", logged("د۲۶۳", "**۳-۵، متن فعلی:**"),
         "همه معیارها روی بلوک‌های آزمون یا سال دیگر محاسبه شدند و مقایسه ماهانه پرسش دوم روی سال مستقل ۱۴۰۴ هم انجام شد.")

    # ---------------------------------------------------------------- 4-2-6
    ed("د۲۵۲", "۴-۲-۶، بند ۱", "شبیه‌ساز گام روزانه دارد", one(logged("د۲۵۲", FULL), "جدول (۴-۸)", "⟦جدول (۴-۸)⟧"))
    new_table("د۲۵۳", "جدول (۴-۸)", "شبکه توجه گراف با باد (پیشنهادی)", "**جدول تازه (عنوان همان می‌ماند):**",
              [1640, 760, 760, 920, 920])
    v = "برتری شبکه گراف با باد بر بهترین مدل سنتی دیده نشد"
    ed("د۲۵۴", "۴-۲-۶، بند ۲", "بهترین مدل سنتی طرح روزانه", one(logged("د۲۵۴", FULL), v, f"**{v}**"))
    m = d.find("دو تحلیل ثانویه از پیش تعیین‌شده")
    assert L.ptext(m.group(0)).strip() == logged("د۲۵۵", "**حذف پاراگراف کامل:**")
    assert "footnoteReference" not in m.group(0) and "bookmark" not in m.group(0) and "sectPr" not in m.group(0)
    note("د۲۵۵", "۴-۲-۶، بند آخر", L.ptext(m.group(0)), "(حذف)")
    d.x = d.x[:m.start()] + d.x[m.end():]

    # ---------------------------------------------------------------- 4-2-7
    t = one(logged("د۲۵۶", FULL), "جدول (۴-۹)", "⟦جدول (۴-۹)⟧")
    ed("د۲۵۶", "۴-۲-۷، بند ۱", "مدل‌ها و مقایسه‌های سال کنارگذاشته", one(t, "جدول (۴-۱۰)", "⟦جدول (۴-۱۰)⟧"))
    new_table("د۲۵۹", "جدول (۴-۹)", "گراف چهارلایه، فقط آلودگی", "**جدول (۴-۹) تازه (عنوان همان):**", [3500, 1500])
    new_table("د۲۵۹", "جدول (۴-۱۰)", "سه حوزه در برابر فقط انرژی", "**جدول (۴-۱۰) تازه (عنوان همان):**", [2200, 700, 1100, 1000])
    p1, p2 = logged("د۲۶۰", "**متن تازه (پاراگراف ۱):**"), logged("د۲۶۰", "**متن تازه (پاراگراف ۲):**")
    assert p1.count("**") == 2
    p2 = one(one(p2, "شکل (۴-۴)", "⟦شکل (۴-۴)⟧"), "شکل (۴-۵)", "⟦شکل (۴-۵)⟧")
    o, _ = d.edit("پس روی سالی که هیچ مدلی", p2, label="د۲۶۰")
    d.insert_after(d.find("نقشه میانگین سالانه مشاهده‌شده و پیش‌بینی‌شده").start(), para(p1, {}))
    note("د۲۶۰", "۴-۲-۷، بند پس از جدول (۴-۱۰)", o, p1 + "\n" + p2)
    # figure (4-5): its own height
    cap = d.find("شکل (۴-۵)")
    fm = list(PARA.finditer(d.x[:cap.start()]))[-1]
    fig = fm.group(0)
    rid = re.search(r'r:embed="(rId\d+)"', fig).group(1)
    assert x0.count(f'r:embed="{rid}"') == 1
    cx, cy = re.search(r'<wp:extent cx="(\d+)" cy="(\d+)"/>', fig).groups()
    assert fig.count(f'cy="{cy}"') == 2
    w, h = Image.open(png).size
    d.x = d.x[:fm.start()] + fig.replace(f'cy="{cy}"', f'cy="{round(int(cx) * h / w)}"') + d.x[fm.end():]
    rel = re.search(rf'<Relationship [^>]*Id="{rid}"[^>]*/>', (F / "word/_rels/document.xml.rels").read_text(encoding="utf-8")).group(0)
    shutil.copyfile(png, F / "word" / re.search(r'Target="([^"]+)"', rel).group(1))
    note("د۲۶۱", "شکل (۴-۵)", "نه ردیف", "هشت ردیف، بدون همجوشی ۱۴۰۴")

    # ---------------------------------------------------------------- 4-2-11, 4-3, appendix A, 5-3
    tm = table_with(d, "برتری نه در دو سال توسعه قطعی بود")
    a, b = logged("د۲۶۲", "**دلیل فعلی:**"), logged("د۲۶۲", "**دلیل تازه:**")
    d.x = d.x[:tm.start()] + cell_in(tm.group(0), a, b) + d.x[tm.end():]
    note("د۲۶۲", "جدول (۴-۱۵)، ردیف اول", a, b)
    pair("د۲۶۳", "۴-۳-۱، بند ۱", "فرضیه اول تایید نشد", logged("د۲۶۳", "**۴-۳-۱، پایان پاراگراف ۱، حذف:**"), "")
    olds = re.findall(r"\*\*۴-۳-۱، پاراگراف ۲، متن فعلی:\*\* «(.*?)»\n- \*\*متن تازه:\*\* «(.*?)»", section("د۲۶۳"))
    assert len(olds) == 2
    for a, b in olds:
        pair("د۲۶۳", "۴-۳-۱، بند ۲", "سوم، بهترین تک‌حوزه", a, b)
    pair("د۲۶۳", "۴-۳-۳", "حدود یک‌سوم انتشار هر یک", logged("د۲۶۳", "**۴-۳-۳، حذف:**"), "")
    pair("د۲۶۳", "پیوست الف-۲", "همجوشی و شاخه زمینه", logged("د۲۶۳", "**پیوست الف-۲، حذف:**"), "")
    ed("د۲۵۹", "پیوست الف-۲، سال ۱۴۰۴ (نام مدل)", "سال ۱۴۰۴. گزینه مقایسه", lambda s: one(
        s, "جنگل تصادفی با وقفه مکانی و شعاع", "وقفه مکانی با جنگل تصادفی و شعاع"))
    if which != "full":
        pair("د۲۶۵", "۵-۳", "ارزیابی سخت‌گیرانه با اعتبارسنجی بلوکی", logged("د۲۶۵", "**متن فعلی:**"),
             logged("د۲۶۵", "**متن تازه:**"), files=CH5)

    # ---------------------------------------------------------------- checks
    body = lambda x: "\n".join(L.ptext(m.group(0)) for m in PARA.finditer(x)                 # noqa: E731
                               if not re.search(r'w:pStyle w:val="(TOC\d|TableofFigures)"', m.group(0)[:400]))
    t0, t1 = body(x0), body(d.x)
    for w in ("جنگل تصادفی با وقفه مکانی", "گراف چهارلایه", "فقط ترافیک", "ترافیک در ۱۴۰۴", "دو مقایسه ۱۴۰۴", "همه مقایسه‌های پرسش",
              "بهترین مدل عصبی", "دو تحلیل ثانویه", "داده توسعه انتخاب", "امتیاز همه مدل‌ها"):
        assert w not in t1, w
    assert t1.count("مانند") == t0.count("مانند") and "**" not in t1 and "⟦" not in t1
    note_ids = lambda x: re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x)  # noqa: E731
    assert d.fx == f0 and note_ids(d.x) == note_ids(x0), "footnotes"
    first = lambda t: list(dict.fromkeys(re.findall(r"\[[۰-۹]+\]", t)))  # noqa: E731
    assert first(t0) == first(t1), "citations"
    bs = lambda x: re.findall(r'<w:bookmarkStart w:id="\d+" w:name="([^"]+)"', x)  # noqa: E731
    assert bs(d.x) == bs(x0)
    refs = lambda x: sorted(re.findall(r"(_Re\w+) \\h", x))  # noqa: E731
    assert refs(d.x) == refs(x0), set(refs(x0)) ^ set(refs(d.x))
    caps = [re.match(r"جدول \((۴-[۰-۹]+)\)", L.ptext(m.group(0))) for m in PARA.finditer(d.x) if '"CaptionforTables"' in m.group(0)]
    caps = [c.group(1) for c in caps if c]
    assert caps == ["۴-" + str(i).translate(FA) for i in range(1, len(caps) + 1)], caps
    used = set(re.findall(r"جدول[ \u00a0]\(?(۴-[۰-۹]+)(?![۰-۹-])", t1))
    assert used == set(caps), used ^ set(caps)
    assert len(TBL.findall(d.x)) == len(TBL.findall(x0))
    d.doc.write_text(d.x, encoding="utf-8")
    d.fnx.write_text(d.fx, encoding="utf-8")
    if save:
        Path(save).write_text(json.dumps(ch, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{which}: {', '.join(sorted(ch))}; words {len(t0.split())} -> {len(t1.split())}")


if __name__ == "__main__":
    main(*sys.argv[1:])
