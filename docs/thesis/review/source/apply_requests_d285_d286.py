# -*- coding: utf-8 -*-
"""Requests d285 and d286 (logged 4 Dey 1405): section 4-2-11, the verdicts of the hypotheses.

    python apply_requests_d285_d286.py <unpacked docx dir> main|full|ch35 [changes.json]

  d285 first paragraph and table (4-16) with the expected advantage of each hypothesis; d286 the last paragraph, with a
  reference to table (4-12).
The texts and the table are read from review/requests.md, so that the file and the log cannot differ.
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
from apply_requests_d238_d251 import para, table  # noqa: E402
from apply_requests_d271_d280 import IS_TOC, lg, rows_of  # noqa: E402

OLD, NEW = "متن فعلی (پاراگراف کامل)", "متن تازه (پاراگراف کامل)"


def main(folder: str, which: str, save: str | None = None) -> None:
    assert which in ("main", "full", "ch35")
    d = Doc(Path(folder))
    x0, f0 = d.x, d.fx
    assert "برتری مورد انتظار" not in d.x, "this file already has d285 and d286"
    ch: dict[str, list] = {}

    def note(req, where, o, n):
        ch.setdefault(req, []).append((where, "هر سه فایل", o, n))

    def full(req, where, start, shown, name):
        """a whole paragraph with one new REF field; the old one has no field, footnote or bookmark"""
        m = d.find(start)
        old, new = L.ptext(m.group(0)).strip(), lg(req, NEW)
        assert old == lg(req, OLD), (req, "the current text is not the logged one")
        assert not re.search("footnoteReference|bookmark|sectPr|fldChar", m.group(0)), req
        d.x = d.x[:m.start()] + para(one(new, shown, f"⟦{shown}⟧"), {shown: name}) + d.x[m.end():]
        note(req, where, old, new)

    def new_table(req, where, inside, title, widths):
        tm = table_with(d, inside)
        rows = rows_of(req, title)
        d.x = d.x[:tm.start()] + table(rows, widths) + d.x[tm.end():]
        note(req, where, L.ptext(tm.group(0)), "\n".join(" | ".join(r) for r in rows))

    full("د۲۸۵", "۴-۲-۱۱، بند ۱", "حکم هر فرضیه، بر پایه صورت", "جدول (۴-۱۶)", "_Reft_hypotheses")
    new_table("د۲۸۵", "جدول (۴-۱۶)", "بخشی تایید شد", "**جدول (۴-۱۶) تازه", [750, 1300, 750, 2200])
    # a line break in the long cell, so that the number stays in the middle of a line and is never cut in two
    d.x = one(d.x, "در دو سال توسعه قطعی نبود؛ روی ۱۴۰۴", 'در دو سال توسعه قطعی نبود؛</w:t><w:br/><w:t xml:space="preserve">روی ۱۴۰۴')
    full("د۲۸۶", "۴-۲-۱۱، بند پایانی", "فرضیه سوم در طرح تحقیق", "۴-۱۲", "_Reft_terms_n")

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
    assert refs(d.x) == sorted(refs(x0) + ["_Reft_hypotheses", "_Reft_terms_n"]), "fields"
    assert len(TBL.findall(d.x)) == len(TBL.findall(x0)) and d.x.count("<w:drawing") == x0.count("<w:drawing")
    d.doc.write_text(d.x, encoding="utf-8")
    if save:
        Path(save).write_text(json.dumps(ch, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{which}: {', '.join(sorted(ch))}; words {len(t0.split())} -> {len(t1.split())}")


if __name__ == "__main__":
    main(*sys.argv[1:])
