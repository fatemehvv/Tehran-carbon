# -*- coding: utf-8 -*-
"""Request d196 (29 Azar 1405): the source cell of «ضریب سرنشین خودرو» in table (3-6).

    python apply_requests_d196.py <unpacked main thesis or full ch3-4 copy>
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apply_requests_d161 as L  # noqa: E402
from apply_requests_d179_d190 import Doc, TBL, cells, set_cell  # noqa: E402

ROW = "ضریب سرنشین خودرو"
NEW = "فرض پژوهش؛ هم‌خوان با ۶۲٪ تک‌سرنشینی (محیط زیست استان تهران، ۱۴۰۵)"


def main(folder: str) -> None:
    d = Doc(Path(folder))
    x0 = d.x
    assert NEW not in d.x, "this file already has d196"
    cap = d.find("جدول (۳-۶) پارامترهای رفتاری")
    tm = TBL.search(d.x, cap.end())
    tb = tm.group(0)
    rows = [r for r in re.findall(r"<w:tr\b.*?</w:tr>", tb, re.S) if L.ptext(cells(r)[0]).strip() == ROW]
    assert len(rows) == 1
    c = cells(rows[0])[2]
    assert L.ptext(c).strip() == "فرض پژوهش", L.ptext(c)
    r2 = rows[0].replace(c, set_cell(c, NEW), 1)
    d.x = d.x[:tm.start()] + tb.replace(rows[0], r2, 1) + d.x[tm.end():]
    for tag in ("<w:footnoteReference", "fldChar", "<w:drawing", "<m:oMath", "<w:tbl>", "<w:tr"):
        assert x0.count(tag) == d.x.count(tag), tag
    d.doc.write_text(d.x, encoding="utf-8")
    print(folder, "done")


if __name__ == "__main__":
    main(sys.argv[1])
