# -*- coding: utf-8 -*-
"""Requests d287 to d298 (logged 4 and 5 Dey 1405): section 4-3, the discussion, and the parts of chapter 5 that follow it.

    python apply_requests_d287_d298.py <unpacked docx dir> main|full|ch35 [changes.json]

  d287 4-3-1 (title and text) and 5-2; d288 to d292 the paragraphs of 4-3-2; d293 4-3-3 in one paragraph; d294 to d296
  4-3-4; d297 4-3-5 with table (4-17); d298 section 4-3-6 removed and the references to it changed.
The texts and the table are read from review/requests.md, so that the file and the log cannot differ.  In the review files
the citations have other numbers, and the reference that d289 leaves without a citation is taken out of their list.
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
from apply_requests_d204_d219 import table_with, tidy_refs  # noqa: E402
from apply_requests_d228_d237 import one  # noqa: E402
from apply_requests_d238_d251 import para, section, table  # noqa: E402
from apply_requests_d271_d280 import IS_TOC, lg, rows_of  # noqa: E402

ALL, CH5 = "هر سه فایل", "نسخه اصلی و فایل فصل ۳ تا ۵"
OLD, NEW = "متن فعلی (پاراگراف کامل)", "متن تازه (پاراگراف کامل)"
CITE = {"۳۵": "۲۲", "۳۲": "۲۳", "۱۴": "۲۴", "۴۰": "۲۵", "۵۷": "۲۶", "۶۴": "۲۷", "۶۶": "۲۸", "۶۷": "۲۹"}


def main(folder: str, which: str, save: str | None = None) -> None:
    assert which in ("main", "full", "ch35")
    d = Doc(Path(folder))
    x0, f0 = d.x, d.fx
    assert "اعتبار و تعمیم‌پذیری یافته‌ها" in d.x, "this file already has d287 to d298"
    ch: dict[str, list] = {}

    def note(req, where, o, n, files=ALL):
        ch.setdefault(req, []).append((where, files, o, n))

    def loc(s):
        """the citation numbers of this file"""
        return s if which == "main" else re.sub(r"\[([۰-۹]+)\]", lambda m: f"[{CITE[m.group(1)]}]", s)

    def full(req, where, old, new, links=None):
        """a whole paragraph; links are the shown texts that are REF fields"""
        old, new = loc(old), loc(new)
        m = d.find(old[:40])
        p = m.group(0)
        assert L.ptext(p).strip() == old, (req, "the current text is not the logged one")
        assert not re.search("footnoteReference|bookmark|sectPr", p) and p.count("<w:instrText") == len(links or {}), req
        for t in links or {}:
            new = one(new, t, f"⟦{t}⟧")
        d.x = d.x[:m.start()] + para(new, links or {}) + d.x[m.end():]
        note(req, where, old, new)

    def drop(req, where, old):
        old = loc(old)
        m = d.find(old[:40])
        assert L.ptext(m.group(0)).strip() == old and not re.search("footnoteReference|sectPr|fldChar", m.group(0)), req
        d.x = d.x[:m.start()] + d.x[m.end():]
        note(req, where, old, "")

    # ---------------------------------------------------------------- d287
    a, b = lg("د۲۸۷", "عنوان فعلی"), lg("د۲۸۷", "عنوان تازه")
    m = d.find("۴-۳-۱- ")
    p = m.group(0)
    assert L.ptext(p) == "۴-۳-۱- " + a and "Heading3" in p
    p = one(p, "همجوشی داده‌ها: چرا برتر</w:t>", b + "</w:t>")
    p = re.sub(r"<w:r>(?:(?!</w:r>).)*>ی دیده نشد</w:t></w:r>", "", p)
    assert L.ptext(p) == "۴-۳-۱- " + b
    d.x = d.x[:m.start()] + p + d.x[m.end():]
    note("د۲۸۷", "عنوان ۴-۳-۱", a, b)
    news = [lg("د۲۸۷", f"متن تازه (بند {k})") for k in "۱۲۳۴"]
    drop("د۲۸۷", "۴-۳-۱، پاراگراف ۲ قبلی", lg("د۲۸۷", "متن فعلی (پاراگراف ۲)"))
    old = lg("د۲۸۷", "متن فعلی (پاراگراف ۱)")
    full("د۲۸۷", "۴-۳-۱", old, news[0])
    d.insert_after(d.find(news[0][:120]).end(), "".join(para(t, {}) for t in news[1:]))
    ch["د۲۸۷"].append(("۴-۳-۱، بندهای ۲ تا ۴", ALL, "", "\n".join(news[1:])))
    if which != "full":
        o, n = (lg("د۲۸۷", f"۵-۲، متن {k} (پاراگراف کامل، پس از «پرسش اول.»)") for k in ("فعلی", "تازه"))
        note("د۲۸۷", "۵-۲، پرسش اول", *d.edit("پرسش اول. بهترین شیوه", lambda s: one(s, o, n), label="د۲۸۷"), CH5)

    # ---------------------------------------------------------------- d288 to d296
    for req, where in (("د۲۸۸", "۴-۳-۲، بند ۱"), ("د۲۸۹", "۴-۳-۲، بند ۲"), ("د۲۹۰", "۴-۳-۲، بند ۳"),
                       ("د۲۹۱", "۴-۳-۲، بند ۴"), ("د۲۹۲", "۴-۳-۲، بند ۵"), ("د۲۹۴", "۴-۳-۴، بند ۱"),
                       ("د۲۹۵", "۴-۳-۴، بند ۲"), ("د۲۹۶", "۴-۳-۴، بند ۳")):
        full(req, where, lg(req, OLD), lg(req, NEW))
    drop("د۲۹۳", "۴-۳-۳، پاراگراف ۲ قبلی", lg("د۲۹۳", "متن فعلی (پاراگراف ۲)"))
    full("د۲۹۳", "۴-۳-۳", lg("د۲۹۳", "متن فعلی (پاراگراف ۱)"), lg("د۲۹۳", "متن تازه (یک پاراگراف به جای هر دو)"))
    if which != "full":
        lab = "۵-۳، متن فعلی (بند ارزیابی سخت‌گیرانه)"
        note("د۲۹۰", "۵-۳", *d.edit("ارزیابی سخت‌گیرانه با اعتبارسنجی",
                                   lambda s: one(s, lg("د۲۹۰", lab), lg("د۲۹۰", "۵-۳، متن تازه")), label="د۲۹۰"), CH5)

    # ---------------------------------------------------------------- d297
    full("د۲۹۷", "۴-۳-۵، بند ۱", lg("د۲۹۷", "متن فعلی (پاراگراف ۱)"), lg("د۲۹۷", "متن تازه (پاراگراف ۱)"),
         {"جدول (۴-۱۷)": "_Reft_policy"})
    tm = table_with(d, "به‌جای تعطیلی‌های گاه‌به‌گاه")
    rows = rows_of("د۲۹۷", "**جدول (۴-۱۷) تازه")
    d.x = d.x[:tm.start()] + table(rows, [1850, 1850, 1300]) + d.x[tm.end():]
    note("د۲۹۷", "جدول (۴-۱۷)", L.ptext(tm.group(0)), "\n".join(" | ".join(r) for r in rows))
    full("د۲۹۷", "۴-۳-۵، بند پایانی", lg("د۲۹۷", "متن فعلی (پاراگراف پایانی)"), lg("د۲۹۷", "متن تازه (پاراگراف پایانی)"))

    # ---------------------------------------------------------------- d298
    s = section("د۲۹۸")
    gone = re.findall(r"(?m)^  - «(.*)»$", s)
    assert len(gone) == 3
    m = d.find("۴-۳-۶- ")
    assert "Heading3" in m.group(0) and "sectPr" not in m.group(0)
    note("د۲۹۸", "عنوان ۴-۳-۶", L.ptext(m.group(0)), "")
    d.x = d.x[:m.start()] + d.x[m.end():]
    for t in gone:
        drop("د۲۹۸", "۴-۳-۶", t)
    for w, start in (("۴-۲-۱۰", "عامل بیشترین بازده را داشت"), ("۵-۲، پرسش چهارم", "پرسش چهارم. بهترین سیاست"),
                     ("۵-۴، طرح و انتخاب‌ها", "طرح و انتخاب‌ها."), ("۵-۴، هدف و آمار", "هدف و آمار.")):
        if which == "full" and w[0] == "۵":
            continue
        o, n = lg("د۲۹۸", w + "، متن فعلی"), lg("د۲۹۸", w + "، متن تازه")
        note("د۲۹۸", w, *d.edit(start, lambda v: one(v, o, n), label="د۲۹۸"), ALL if w[0] == "۴" else CH5)

    # ---------------------------------------------------------------- the references of the review files
    dropped = tidy_refs(d)
    assert (which == "main" and dropped == ([], 0)) or (which != "main" and len(dropped[0]) == 1 and "Beirle" in dropped[0][0]), dropped

    # ---------------------------------------------------------------- checks
    def body(x):
        return "\n".join(L.ptext(q.group(0)) for q in PARA.finditer(x) if not IS_TOC.search(q.group(0)[:400]))
    t0, t1 = body(x0), body(d.x)
    assert "**" not in t1 and "⟦" not in t1 and "\u064b" not in t1 and "۴-۳-۶" not in t1
    assert t1.count("مانند") <= t0.count("مانند") and "همه‌ی" not in t1
    ids = lambda x: re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x)  # noqa: E731
    marks = lambda x: re.findall(r'<w:bookmarkStart w:id="\d+" w:name="([^"]+)"', x)  # noqa: E731
    refs = lambda x: sorted(re.findall(r"(_Re\w+) \\h", x))  # noqa: E731
    assert d.fx == f0 and ids(d.x) == ids(x0) and refs(d.x) == refs(x0) and set(refs(d.x)) <= set(marks(d.x))
    assert len(marks(x0)) - len(marks(d.x)) == 1, "only the bookmark of the removed heading goes"
    assert len(TBL.findall(d.x)) == len(TBL.findall(x0)) and d.x.count("<w:drawing") == x0.count("<w:drawing")
    d.doc.write_text(d.x, encoding="utf-8")
    if save:
        Path(save).write_text(json.dumps(ch, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{which}: {', '.join(sorted(ch))}; words {len(t0.split())} -> {len(t1.split())}; references dropped {dropped}")


if __name__ == "__main__":
    main(*sys.argv[1:])
