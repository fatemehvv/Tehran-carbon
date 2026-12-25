# -*- coding: utf-8 -*-
"""Requests d299 to d303 (logged 5 Dey 1405): what the other chapters need after the changes of chapters 3 and 4.

    python apply_requests_d299_d303.py <unpacked docx dir> main|full|ch35 [changes.json]

Run after apply_requests_d287_d298.py.  The sentences of d299 to d301 are read from review/requests.md.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply_requests_d161 as L  # noqa: E402
from apply_requests_d179_d190 import PARA  # noqa: E402
from apply_requests_d271_d280 import lg  # noqa: E402

ALL, CH5, MAIN = "هر سه فایل", "نسخه اصلی و فایل فصل ۳ تا ۵", "نسخه اصلی"
OLD, NEW = "متن فعلی", "متن تازه"
WORDS = [("۳-۴-۸ و ۴-۲-۳", "هم‌پوشانی", "همپوشانی", 2), ("۳-۴-۱۰ و جدول (۳-۸)", "جست‌وجو", "جستجو", 2),
         ("جدول (۳-۶)", "هم‌خوان با", "همخوان با", 1), ("۴-۳-۱", "مقدار CO از میان‌یابی", "مقدار CO از درون‌یابی", 1)]


def main(folder: str, which: str, save: str | None = None) -> None:
    assert which in ("main", "full", "ch35")
    f = Path(folder) / "word" / "document.xml"
    x0 = x = f.read_text(encoding="utf-8")
    ch: dict[str, list] = {}

    def swap(req, where, old, new, n=1, files=ALL):
        nonlocal x
        assert x.count(old) == n, (req, old, x.count(old))
        x = x.replace(old, new)
        ch.setdefault(req, []).append((where, files, old, new))

    if which == "main":
        swap("د۲۹۹", "۱-۷", lg("د۲۹۹", OLD), lg("د۲۹۹", NEW), files=MAIN)
        swap("د۳۰۲", "۱-۵، فرضیه دوم", "شبکه عصبی گراف چندمقیاس،", "شبکه عصبی گراف چندمقیاسی،", files=MAIN)
        for s in ("PM10", "SO₂", "UTM"):
            rows = [r for r in re.findall(r"<w:tr[ >](?:(?!</w:tr>).)*</w:tr>", x, flags=re.S)
                    if re.search(rf"<w:t(?: [^>]*)?>{s}</w:t>", r)]
            assert len(rows) == 1 and x.count(rows[0]) == 1 and "sectPr" not in rows[0], s
            x = x.replace(rows[0], "")
            ch.setdefault("د۳۰۳", []).append(("فهرست اختصارها", MAIN, L.ptext(rows[0]), ""))
    if which != "full":
        swap("د۳۰۰", "۵-۴", lg("د۳۰۰", OLD), lg("د۳۰۰", NEW), files=CH5)
        swap("د۳۰۱", "۵-۴", lg("د۳۰۱", OLD), lg("د۳۰۱", NEW), files=CH5)
        swap("د۳۰۲", "۵-۲", "شبکه عصبی گراف چندمقیاس ", "شبکه عصبی گراف چندمقیاسی ", files=CH5)
    for where, a, b, n in WORDS:
        swap("د۳۰۲", where, a, b, n)

    n = lambda t: len(PARA.findall(t))  # noqa: E731
    assert n(x0) - n(x) == (9 if which == "main" else 0), "only the three rows go"
    assert "\u064b" not in "".join(v[3] for w in ch.values() for v in w)
    f.write_text(x, encoding="utf-8")
    if save:
        Path(save).write_text(json.dumps(ch, ensure_ascii=False, indent=1), encoding="utf-8")
    print(which, {k: len(v) for k, v in ch.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
