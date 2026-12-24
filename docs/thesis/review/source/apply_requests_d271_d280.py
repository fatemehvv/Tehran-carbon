# -*- coding: utf-8 -*-
"""Requests d271 to d280 (logged 4 Dey 1405): section 4-2-9, the reinforcement learning results.

    python apply_requests_d271_d280.py <unpacked docx dir> main|full|ch35 [changes.json]

  d271 5-4 (main and ch35); d272 to d279 the paragraphs of 4-2-9, table (4-11) with the rule in its heading, 1.11 in the
  table of the weights; d273 also the spelling without tanwin in the whole text; d280 the reward split moved before the
  robustness tests, with a new table (4-12); the later tables of chapter 4 go one number up.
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
from apply_requests_d179_d190 import EN, Doc, PARA, TBL  # noqa: E402
from apply_requests_d204_d219 import table_with  # noqa: E402
from apply_requests_d228_d237 import number_bookmark, one  # noqa: E402
from apply_requests_d238_d251 import RUN, caption, cell_in, para, section, shift_tables, table  # noqa: E402

ALL, CH5 = "هر سه فایل", "نسخه اصلی و فایل فصل ۳ تا ۵"
IS_TOC = re.compile(r'w:pStyle w:val="(TOC\d|TableofFigures)"')
TANWIN = {"تقریباً": "تقریبا", "کاملاً": "کاملا", "احتمالاً": "احتمالا", "عملاً": "عملا"}


def lg(req: str, label: str) -> str:
    """the text between the first « and the last » of the line of a label"""
    hit = [ln for ln in section(req).split("\n") if ln.startswith(f"- **{label}:**")]
    assert len(hit) == 1, (req, label, len(hit))
    return re.search(r":\*\* «(.*)»$", hit[0]).group(1)


def drop_word(s: str) -> str:
    """without the word of a figure whose field already shows the number only"""
    return re.sub(r"شکل \(۴-۶\)", "۴-۶", s)


def rows_of(req: str, title: str) -> list[list[str]]:
    s = section(req)
    lines = [ln.strip() for ln in s[s.index(title):].split("\n")[1:]]
    first = next(i for i, ln in enumerate(lines) if ln.startswith("|"))
    out = []
    for ln in lines[first:]:
        if not ln.startswith("|"):
            break
        out.append([c.strip() for c in ln.strip("|").split("|")])
    return [out[0]] + out[2:]


def main(folder: str, which: str, save: str | None = None) -> None:
    assert which in ("main", "full", "ch35")
    F = Path(folder)
    d = Doc(F)
    x0, f0 = d.x, d.fx
    assert "(همان)" in d.x, "this file already has d271 to d280"
    ch: dict[str, list] = {}

    def note(req, where, o, n, files=ALL):
        ch.setdefault(req, []).append((where, files, o, n))

    def full(req, where, start, links=()):
        """a whole paragraph; links are (text, text with a field)"""
        t = lg(req, "متن تازه (پاراگراف کامل)")
        for a, b in links:
            t = one(t, a, b)
        old = L.ptext(d.find(start).group(0)).strip()
        assert drop_word(old) == drop_word(lg(req, "متن فعلی (پاراگراف کامل)")), (req, "the current text is not the logged one")
        note(req, where, *d.edit(start, t, label=req))

    # ---------------------------------------------------------------- d271, d272
    if which != "full":
        a, b = lg("د۲۷۱", "متن فعلی (بند «هدف و آمار»)"), lg("د۲۷۱", "متن تازه")
        note("د۲۷۱", "۵-۴، هدف و آمار", *d.edit("هدف و آمار", lambda s: one(s, a, b), label="د۲۷۱"), CH5)
    full("د۲۷۲", "۴-۲-۹، بند ۱", "شبیه‌ساز مواجهه را با", [("جدول (۴-۱۱)", "⟦جدول (۴-۱۱)⟧")])

    # ---------------------------------------------------------------- d273 to d279: the paragraphs and two tables
    number_bookmark(d, "_Reff_ret", "شکل", "۴-۶")
    full("د۲۷۳", "۴-۲-۹، پس از جدول (۴-۱۱)", "بازه‌ها در هر دو انتقال کاملاً", [("شکل ۴-۶", "شکل ⟦۴-۶⟧")])
    tm = table_with(d, "(همان)")
    rows = rows_of("د۲۷۳", "**جدول (۴-۱۱) تازه")
    d.x = d.x[:tm.start()] + table(rows, [900, 900, 1450, 700, 1050]) + d.x[tm.end():]
    note("د۲۷۳", "جدول (۴-۱۱)", L.ptext(tm.group(0)), "\n".join(" | ".join(r) for r in rows))
    tm = table_with(d, "λ = ۰٫۵")
    a, b = "‎+۰٫۴۲ تا ‎+۱٫۱۲", "‎+۰٫۴۲ تا ‎+۱٫۱۱"
    assert a in section("د۲۷۳") and b in section("د۲۷۳")
    d.x = d.x[:tm.start()] + cell_in(tm.group(0), a, b) + d.x[tm.end():]
    note("د۲۷۳", "جدول وزن‌ها، ردیف اصلی", a, b)
    full("د۲۷۴", "۴-۲-۹، سال آموزش و سال دیگر", "عامل روی همان سال آموزش")
    old = d.find("شکل (۴-۷) چگونگی برتری عامل").group(0)
    assert L.ptext(old).strip() == lg("د۲۷۵", "متن فعلی (پاراگراف کامل)")
    number_bookmark(d, "_Reff_timing", "شکل", "۴-۷")            # the field now shows the number only
    t = one(lg("د۲۷۵", "متن تازه (پاراگراف کامل)"), "شکل ۴-۷", "شکل ⟦۴-۷⟧")
    d.edit("۴-۷ چگونگی برتری عامل", t, label="د۲۷۵")
    note("د۲۷۵", "۴-۲-۹، زمان‌بندی", L.ptext(old), t)
    full("د۲۷۶", "۴-۲-۹، تطبیق‌پذیری", "آزمون تطبیق‌پذیری.")
    full("د۲۷۷", "۴-۲-۹، اعلام روز قبل", "آزمون اعلام روز قبل.")
    full("د۲۷۸", "۴-۲-۹، ترافیک عبوری", "آزمون ترافیک عبوری.")
    full("د۲۷۹", "۴-۲-۹، وزن‌ها", "آزمون وزن‌ها.")

    # ---------------------------------------------------------------- d280: the reward split, its place and its table
    m = d.find("تفکیک بازده.")
    assert L.ptext(m.group(0)).strip() == lg("د۲۸۰", "متن فعلی (پاراگراف کامل، اکنون آخر بخش)")
    assert not re.search("footnoteReference|bookmark|sectPr|fldChar", m.group(0))
    before = [q for q in PARA.finditer(d.x[:m.start()])][-1]
    assert L.ptext(before.group(0)) == "" and d.x[:before.start()].endswith("</w:tbl>")
    d.x = d.x[:m.start()] + d.x[m.end():]                       # the empty paragraph after the table of the weights stays
    shifted = shift_tables(d, 12)
    k = max(int(v) for v in re.findall(r'<w:bookmarkStart w:id="(\d+)"', d.x)) + 1
    t = one(lg("د۲۸۰", "متن تازه (پاراگراف کامل)"), "جدول ۴-۱۲", "جدول ⟦۴-۱۲⟧")
    rows = rows_of("د۲۸۰", "**جدول تازه:**")
    tb = table(rows, [2000, 1500, 1500])
    i = tb.rindex("<w:tr>")
    assert "مجموع" in L.ptext(tb[i:])
    tb = tb[:i] + tb[i:].replace(RUN % "", RUN % "<w:b/><w:bCs/>")
    empty = before.group(0)
    new = "".join([para(t, {"۴-۱۲": "_Reft_terms_n"}), caption(d, "_Reft_terms", "۴-۱۲", lg("د۲۸۰", "عنوان جدول تازه (۴-۱۲)"), k),
                   tb, empty])
    d.insert_after(d.find("آزمون تطبیق‌پذیری.").end(), new)
    note("د۲۸۰", "۴-۲-۹، پس از تطبیق‌پذیری", L.ptext(m.group(0)), t + "\n" + "\n".join(" | ".join(r) for r in rows))
    note("د۲۸۰", "شماره جدول‌های پس از آن", "(۴-۱۲) تا (۴-۱۶)", f"(۴-۱۳) تا (۴-۱۷)، {shifted} جا")

    # ---------------------------------------------------------------- d273: spelling
    count = {}
    for a, b in TANWIN.items():
        count[a] = d.x.count(a)
        d.x = d.x.replace(a, b)
    assert "\u064b" not in d.x and "\u064b" not in d.fx
    note("د۲۷۳", "تنوین در کل متن", str(count), "بی تنوین")

    # ---------------------------------------------------------------- checks
    def body(x):
        return "\n".join(L.ptext(q.group(0)) for q in PARA.finditer(x) if not IS_TOC.search(q.group(0)[:400]))
    t0, t1 = body(x0), body(d.x)
    for w in ("(همان)", "عملا برابر", "«نامعلوم»", "۱٫۱۲ (", "چگونگی برتری"):
        assert w not in t1, w
    assert t1.count("مانند") <= t0.count("مانند") and "**" not in t1 and "⟦" not in t1
    ids = lambda x: re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x)  # noqa: E731
    assert d.fx == f0 and ids(d.x) == ids(x0), "footnotes"
    first = lambda x: list(dict.fromkeys(re.findall(r"\[[۰-۹]+\]", x)))  # noqa: E731
    assert first(t0) == first(t1), "citations"
    marks = lambda x: set(re.findall(r'<w:bookmarkStart w:id="\d+" w:name="(_Re[^"]+)"', x))  # noqa: E731
    assert marks(d.x) - marks(x0) == {"_Reff_ret_n", "_Reff_timing_n", "_Reft_terms", "_Reft_terms_n"} and marks(x0) <= marks(d.x)
    refs = set(re.findall(r"(_Re\w+) \\h", d.x))
    assert refs <= marks(d.x), refs - marks(d.x)
    bid = re.findall(r'<w:bookmarkStart w:id="(\d+)"', d.x)
    assert len(bid) == len(set(bid)), "bookmark ids"
    for style, word in (('"CaptionforTables"', "جدول"), ('"Caption"', "شکل")):
        caps = [re.match(rf"{word} \(۴-([۰-۹]+)\)", L.ptext(q.group(0))) for q in PARA.finditer(d.x) if style in q.group(0)]
        caps = [int(c.group(1).translate(EN)) for c in caps if c]
        assert caps == list(range(1, len(caps) + 1)), caps
        used = {int(u.translate(EN)) for u in re.findall(rf"{word}[ \u00a0]\(?۴-([۰-۹]+)(?![۰-۹-])", t1)}
        assert used == set(caps), (word, used ^ set(caps))
    assert len(TBL.findall(d.x)) == len(TBL.findall(x0)) + 1
    d.doc.write_text(d.x, encoding="utf-8")
    d.fnx.write_text(d.fx, encoding="utf-8")
    if save:
        Path(save).write_text(json.dumps(ch, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{which}: {', '.join(sorted(ch))}; words {len(t0.split())} -> {len(t1.split())}; tables moved {shifted}; tanwin {count}")


if __name__ == "__main__":
    main(*sys.argv[1:])
