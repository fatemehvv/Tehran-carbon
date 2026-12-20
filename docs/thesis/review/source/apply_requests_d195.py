# -*- coding: utf-8 -*-
"""Request d195 (29 Azar 1405): the symbol φ for the shift share, in table (3-6) and in the paragraph «رفتار»
of 3-4-14, as η already has.

    python apply_requests_d195.py <unpacked main thesis or full ch3-4 copy>
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apply_requests_d161 as L  # noqa: E402
from apply_requests_d179_d190 import Doc, PARA, TBL, cells, set_cell  # noqa: E402

NAME = "سهم انتقال به حمل‌ونقل همگانی"
OLD_T = "بخشی از سفرهای حذف‌شده به حمل‌ونقل همگانی منتقل می‌شوند"
NEW_T = "بخشی از سفرهای حذف‌شده، با سهم φ، به حمل‌ونقل همگانی منتقل می‌شوند"


def main(folder: str) -> None:
    d = Doc(Path(folder))
    x0 = d.x
    assert "φ" not in "".join(L.ptext(m.group(0)) for m in PARA.finditer(d.x)), "this file already has d195"
    cap = d.find("جدول (۳-۶) پارامترهای رفتاری")
    tm = TBL.search(d.x, cap.end())
    tb = tm.group(0)
    rows = re.findall(r"<w:tr\b.*?</w:tr>", tb, re.S)
    hit = [r for r in rows if L.ptext(cells(r)[0]).strip() == NAME]
    assert len(hit) == 1
    c0 = cells(hit[0])[0]
    r2 = hit[0].replace(c0, set_cell(c0, NAME + " (φ)"), 1)
    d.x = d.x[:tm.start()] + tb.replace(hit[0], r2, 1) + d.x[tm.end():]

    def f(s):
        assert s.count(OLD_T) == 1
        return s.replace(OLD_T, NEW_T)
    d.edit("رفتار. بخشی از سفرهای", f, label="d195 text")
    for tag in ("<w:footnoteReference", "fldChar", "<w:drawing", "<m:oMath", "<w:tbl>"):
        assert x0.count(tag) == d.x.count(tag), tag
    text = "\n".join(L.ptext(m.group(0)) for m in PARA.finditer(d.x))
    assert text.count("φ") == 2, text.count("φ")
    d.doc.write_text(d.x, encoding="utf-8")
    print(folder, "done")


if __name__ == "__main__":
    main(sys.argv[1])
