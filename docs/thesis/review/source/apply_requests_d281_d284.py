# -*- coding: utf-8 -*-
"""Requests d281 to d284 (logged 4 Dey 1405): section 4-2-10, risk and scorecard of the policies.

    python apply_requests_d281_d284.py <unpacked docx dir> main|full|ch35 [changes.json]

  d281 first paragraph and table (4-14) with both sides of the comparison; d282 the paragraph after it; d283 the scorecard
  paragraph and the headings of table (4-15), figure (4-8) stays; d284 the last paragraph, now two paragraphs.
The texts and the tables are read from review/requests.md, so that the file and the log cannot differ.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply_requests_d161 as L  # noqa: E402
from apply_requests_d179_d190 import Doc, PARA, TBL  # noqa: E402
from apply_requests_d204_d219 import table_with  # noqa: E402
from apply_requests_d228_d237 import one  # noqa: E402
from apply_requests_d238_d251 import para, section, table  # noqa: E402
from apply_requests_d271_d280 import IS_TOC, lg, rows_of  # noqa: E402

OLD, NEW = "متن فعلی (پاراگراف کامل)", "متن تازه (پاراگراف کامل)"


def main(folder: str, which: str, save: str | None = None) -> None:
    assert which in ("main", "full", "ch35")
    d = Doc(Path(folder))
    x0, f0 = d.x, d.fx
    assert "سیاست‌های زیان‌آور از ۲۹" in d.x, "this file already has d281 to d284"
    ch: dict[str, list] = {}

    def note(req, where, o, n):
        ch.setdefault(req, []).append((where, "هر سه فایل", o, n))

    def full(req, where, start, new, links=()):
        old = L.ptext(d.find(start).group(0)).strip()
        assert old == lg(req, OLD), (req, "the current text is not the logged one")
        for a in links:
            new = one(new, a, f"⟦{a}⟧")
        note(req, where, *d.edit(start, new, label=req))

    def new_table(req, where, inside, title, widths):
        tm = table_with(d, inside)
        rows = rows_of(req, title)
        d.x = d.x[:tm.start()] + table(rows, widths) + d.x[tm.end():]
        note(req, where, L.ptext(tm.group(0)), "\n".join(" | ".join(r) for r in rows))

    full("د۲۸۱", "۴-۲-۱۰، بند ۱", "برای سنجش ارزش شبیه‌سازی پیش از اجرا، ریسک", lg("د۲۸۱", NEW), ["جدول (۴-۱۴)"])
    new_table("د۲۸۱", "جدول (۴-۱۴)", "سیاست‌های زیان‌آور از ۲۹", "**جدول (۴-۱۴) تازه", [900, 900, 1250, 750, 1200])
    full("د۲۸۲", "۴-۲-۱۰، پس از جدول (۴-۱۴)", "بازه‌ها در هر دو انتقال بالای صفرند؛ پس انتخاب", lg("د۲۸۲", NEW))
    full("د۲۸۳", "۴-۲-۱۰، بند کارنامه", "کارنامه سیاست‌ها، با میانگین دو انتقال", lg("د۲۸۳", NEW), ["جدول (۴-۱۵)", "شکل (۴-۸)"])
    new_table("د۲۸۳", "جدول (۴-۱۵)", "ده درصد بدترین", "**جدول (۴-۱۵) تازه", [1400, 550, 850, 700, 850, 650])
    start = "عامل بیشترین بازده و بهترین ده درصد"
    full("د۲۸۴", "۴-۲-۱۰، بند آخر", start, lg("د۲۸۴", "متن تازه (بند ۱، به جای پاراگراف فعلی)"))
    b = lg("د۲۸۴", "متن تازه (بند ۲، پس از آن)")
    d.insert_after(d.find("عامل بیشترین بازده را داشت").end(), para(b, {}))
    note("د۲۸۴", "۴-۲-۱۰، بند تازه پایانی", "", b)

    # ---------------------------------------------------------------- checks
    def body(x):
        return "\n".join(L.ptext(q.group(0)) for q in PARA.finditer(x) if not IS_TOC.search(q.group(0)[:400]))
    t0, t1 = body(x0), body(d.x)
    assert "**" not in t1 and "⟦" not in t1 and "\u064b" not in t1 and t1.count("مانند") <= t0.count("مانند")
    ids = lambda x: re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x)  # noqa: E731
    cites = lambda x: re.findall(r"\[[۰-۹]+\]", x)  # noqa: E731
    marks = lambda x: re.findall(r'<w:bookmarkStart w:id="\d+" w:name="([^"]+)"', x)  # noqa: E731
    refs = lambda x: sorted(re.findall(r"(_Re\w+) \\h", x))  # noqa: E731
    assert d.fx == f0 and ids(d.x) == ids(x0) and cites(t0) == cites(t1) and marks(d.x) == marks(x0)
    assert refs(d.x) == refs(x0), "fields"
    assert len(TBL.findall(d.x)) == len(TBL.findall(x0)) and d.x.count("<w:drawing") == x0.count("<w:drawing")
    d.doc.write_text(d.x, encoding="utf-8")
    if save:
        Path(save).write_text(json.dumps(ch, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{which}: {', '.join(sorted(ch))}; words {len(t0.split())} -> {len(t1.split())}")


if __name__ == "__main__":
    main(*sys.argv[1:])
