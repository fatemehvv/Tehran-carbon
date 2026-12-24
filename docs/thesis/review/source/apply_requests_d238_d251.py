# -*- coding: utf-8 -*-
"""Requests d238 to d251 (logged 4 Dey 1405): sections 4-2-3 to 4-2-5, with their parts of 3-4, 3-5 and 4-3-2.

    python apply_requests_d238_d251.py <unpacked docx dir> main|full|ch35 <fig_4-2 png> <fig_4-3 png> [changes.json]

  d238 4-2-3, closing sentence; d239, d240, d242, d244 4-2-4, its four paragraphs; d240 the test with the NO2 of the stations
  leaves the text (data table, 3-4-2, 3-4-10, 3-5); d241 figure (4-2), readable numbers (fig_d241/); d243 names of the first two
  rows of tables (4-4) and (4-6); d245 the persistence map leaves 3-5 and 4-3-2; d247 note under table (4-6);
  d250 (with d246, d248, d249) 4-2-5 written again: figure (4-3) with seven models (fig_d250/), new tables (4-5) and (4-7),
  the old table of the secondary analyses removed, the own-cell models and the physical operator removed from tables (3-5),
  (4-8) and (4-9); every table from the old (4-7) on moves one number up; d251 the response paragraph and 3-4-11.
The texts and the two new tables are read from review/requests.md, so that the file and the log cannot differ. One word is
changed on applying: «پس مانند شبکه گراف» (d250) becomes «پس آن‌ها هم»، because «مانند» is not used in the thesis text.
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
from apply_requests_d179_d190 import EN, FA, Doc, PARA, TBL  # noqa: E402
from apply_requests_d204_d219 import cells, drop_row, picture, table_with  # noqa: E402
from apply_requests_d228_d237 import LOG, logged, number_bookmark, one  # noqa: E402

FULL = "**متن تازه (پاراگراف کامل):**"
PPR = '<w:pPr><w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>'
RUN = '<w:rPr><w:rFonts w:hint="cs"/>%s<w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'


def section(req: str) -> str:
    i = LOG.index(f"### {req}.")
    return LOG[i:min(k for k in (LOG.find("\n### ", i + 5), LOG.find("\n## ", i + 5)) if k > 0)]


def log_table(req: str, title: str) -> list[list[str]]:
    """the markdown table after a bold title in a request"""
    s = section(req)
    s = s[s.index(title):]
    rows = []
    for ln in s.split("\n")[1:]:
        if ln.startswith("|"):
            rows.append([c.strip() for c in ln.strip("|").split("|")])
        elif rows:
            break
    return [rows[0]] + rows[2:]


def field(name: str, text: str) -> str:
    r = '<w:r><w:rPr><w:rtl/></w:rPr>%s</w:r>'
    return (r % '<w:fldChar w:fldCharType="begin"/>' + r % f'<w:instrText xml:space="preserve"> REF {name} \\h </w:instrText>'
            + r % '<w:fldChar w:fldCharType="separate"/>'
            + f'<w:r>{RUN % ""}<w:t xml:space="preserve">{text}</w:t></w:r>' + r % '<w:fldChar w:fldCharType="end"/>')


def para(markup: str, fields: dict[str, str]) -> str:
    """a body paragraph; ⟦text⟧ is a REF field to the bookmark fields[text]"""
    return "<w:p>" + PPR + "".join(field(fields[t], t) if k == "FLD" else L.run(k, t) for k, t in L.parse(markup)) + "</w:p>"


def table(rows: list[list[str]], widths: list[int]) -> str:
    """a table in the style of the other tables of chapter 4; widths in 1/50 percent"""
    assert sum(widths) == 5000 and all(len(r) == len(widths) for r in rows)
    out = ['<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:bidiVisual/><w:tblW w:w="5000" w:type="pct"/><w:jc w:val="center"/>'
           '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/>'
           '</w:tblPr><w:tblGrid>' + "".join(f'<w:gridCol w:w="{round(w * 9060 / 5000)}"/>' for w in widths) + "</w:tblGrid>"]
    for i, r in enumerate(rows):
        out.append("<w:tr><w:trPr><w:cantSplit/>" + ("<w:tblHeader/>" if i == 0 else "") + '<w:jc w:val="center"/></w:trPr>')
        for w, t in zip(widths, r):
            out.append(f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="pct"/>'
                       + ('<w:shd w:val="clear" w:color="auto" w:fill="D3E6EE"/>' if i == 0 else "")
                       + '<w:vAlign w:val="center"/></w:tcPr><w:p><w:pPr><w:pStyle w:val="a1"/><w:spacing w:line="240" '
                       'w:lineRule="auto"/><w:rPr><w:rtl/></w:rPr></w:pPr><w:r>' + RUN % ("<w:b/><w:bCs/>" if i == 0 else "")
                       + f'<w:t xml:space="preserve">{t}</w:t></w:r></w:p></w:tc>')
        out.append("</w:tr>")
    return "".join(out) + "</w:tbl>"


def caption(d: Doc, name: str, num: str, title: str, k: int) -> str:
    r = '<w:r><w:rPr><w:rtl/></w:rPr><w:t{}>{}</w:t></w:r>'
    return ('<w:p><w:pPr><w:pStyle w:val="CaptionforTables"/><w:spacing w:before="600"/><w:rPr><w:rtl/></w:rPr></w:pPr>'
            f'<w:bookmarkStart w:id="{k}" w:name="{name}"/>' + r.format(' xml:space="preserve"', "جدول (")
            + f'<w:bookmarkStart w:id="{k + 1}" w:name="{name}_n"/>' + r.format("", num) + f'<w:bookmarkEnd w:id="{k + 1}"/>'
            + r.format("", ")") + f'<w:bookmarkEnd w:id="{k}"/>'
            + f'<w:r><w:rPr><w:rFonts w:hint="cs"/><w:rtl/></w:rPr><w:t xml:space="preserve"> {title}</w:t></w:r></w:p>')


def shift_tables(d: Doc, first: int) -> int:
    """«جدول (۴-k)» and «جدول ۴-k» become k + 1 for k >= first, in the text, the captions and the shown text of the fields"""
    count = 0

    def fix(m):
        nonlocal count
        p = m.group(0)
        if re.search(r'w:pStyle w:val="(TOC\d|TableofFigures)"', p[:400]):
            return p
        nodes = list(L.TEXT.finditer(p))
        text = "".join(n.group(2) for n in nodes)
        spots = [(q.start(1), q.end(1), str(int(q.group(1).translate(EN)) + 1).translate(FA))
                 for q in re.finditer(r"جدول[ \u00a0]\(?۴-([۰-۹]+)(?![۰-۹-])", text) if int(q.group(1).translate(EN)) >= first]
        if not spots:
            return p
        count += len(spots)
        out, pos, off = [], 0, 0
        for n in nodes:
            s, a = n.group(2), off
            for i, j, new in reversed([s3 for s3 in spots if a <= s3[0] < a + len(s)]):
                assert j <= a + len(s), "a number split over runs"
                s = s[:i - a] + new + s[j - a:]
            out += [p[pos:n.start()], n.group(1), s, n.group(3)]
            pos, off = n.end(), off + len(n.group(2))
        return "".join(out) + p[pos:]
    d.x = PARA.sub(fix, d.x)
    return count


def renumber_notes(d: Doc) -> int:
    """footnote ids 1..N in the order of the marks"""
    ids = re.findall(r'<w:footnoteReference w:id="(\d+)"/>', d.x)
    new = {v: str(k) for k, v in enumerate(ids, 1)}
    assert len(new) == len(ids)
    notes = {m.group(1): m.group(0) for m in re.finditer(r'<w:footnote w:id="(\d+)">.*?</w:footnote>', d.fx, re.S)}
    assert {k for k in notes if k != "0"} == set(ids), set(notes) ^ set(ids)
    a = min(d.fx.index(notes[v]) for v in ids)
    b = max(d.fx.index(notes[v]) + len(notes[v]) for v in ids)
    assert not re.sub(r'<w:footnote w:id="\d+">.*?</w:footnote>', "", d.fx[a:b], flags=re.S).strip()
    d.fx = d.fx[:a] + "".join(notes[v].replace(f'w:id="{v}"', f'w:id="{new[v]}"', 1) for v in ids) + d.fx[b:]
    d.x = re.sub(r'<w:footnoteReference w:id="(\d+)"/>', lambda m: f'<w:footnoteReference w:id="{new[m.group(1)]}"/>', d.x)
    return len(ids)


def cell_in(tb: str, old: str, new: str) -> str:
    hits = [q for q in PARA.finditer(tb) if L.ptext(q.group(0)).strip() == old]
    assert len(hits) == 1, (old, len(hits))
    q = hits[0]
    ts = list(L.TEXT.finditer(q.group(0)))
    assert len(ts) == 1, old
    p = q.group(0)[:ts[0].start()] + f'<w:t xml:space="preserve">{new}</w:t>' + q.group(0)[ts[0].end():]
    return tb[:q.start()] + p + tb[q.end():]


def main(folder: str, which: str, png2: str, png3: str, save: str | None = None) -> None:
    assert which in ("main", "full", "ch35")
    F = Path(folder)
    d = Doc(F)
    x0, f0 = d.x, d.fx
    assert "نقشه ماندگاری" in d.x, "this file already has d238 to d251"
    ch: dict[str, list] = {}

    def note(req, where, o, n):
        ch.setdefault(req, []).append((where, "هر سه فایل", o, n))

    def ed(req, where, start, new, **kw):
        note(req, where, *d.edit(start, new, label=req, **kw))

    def in_table(req, where, inside, pairs):
        m = [t for t in TBL.finditer(d.x) if all(w in L.ptext(t.group(0)) for w in inside)]
        assert len(m) == 1, (inside, len(m))
        tb = m[0].group(0)
        for o, n in pairs:
            tb = cell_in(tb, o, n)
            note(req, where, o, n)
        d.x = d.x[:m[0].start()] + tb + d.x[m[0].end():]

    number_bookmark(d, "_Reff_abl", "شکل", "۴-۲")
    number_bookmark(d, "_Reff_models", "شکل", "۴-۳")
    number_bookmark(d, "_Reft_h1", "جدول", "۴-۴")
    shifted = shift_tables(d, 7)

    # ---------------------------------------------------------------- 4-2-3 and 4-2-4
    end = "پس کانون‌های NO₂ تنها بخشی از کانون‌های CO₂ را نشان می‌دهند."
    add = logged("د۲۳۸", f"افزودن پس از جمله «{end}»:**")
    ed("d238", "۴-۲-۳، بند پس از جدول (۴-۳)", "حدود یک‌سوم انتشار جاده و", lambda s: one(s, end, end + " " + add))
    ed("d239", "۴-۲-۴، بند ۱", "امتیاز سطح زیر منحنی دقت", one(logged("د۲۳۹", FULL), "شکل ۴-۲", "شکل ⟦۴-۲⟧"))
    ed("d240", "۴-۲-۴، بند ۲", "همجوشی دروازه‌ای در ۱۰", logged("د۲۴۰", FULL))
    o = "شاخه آلودگی (CO)؛ NO₂ و NOx در یک تحلیل جداگانه"
    n = "شاخه آلودگی (CO)؛ NO₂ در بررسی هدف (پیوست الف-۲)"
    in_table("d240", "جدول منابع داده، ردیف آلودگی", [o], [(o, n)])
    o = "شاخه آلودگی مدل اصلی فقط با CO ساخته شد و اثر افزودن آن دو جداگانه آزموده شد (بخش ۳-۴-۱۰)."
    ed("d240", "۳-۴-۲، ایستگاه‌های پایش", "ایستگاه‌های پایش", lambda s: one(s, o, "شاخه آلودگی فقط با CO ساخته شد."),
       contains="وزن‌دهی معکوس")
    ed("d240", "۳-۴-۱۰", "برای بررسی سهم حوزه", lambda s: one(
        s, " در یک تحلیل حساسیت، NO₂ و NOx ایستگاه‌ها هم به شاخه آلودگی افزوده شدند.", ""))
    ed("d240", "۳-۵، حساسیت", "حساسیت: حساسیت", lambda s: one(
        s, "روش تقسیم داده‌ها، ترکیب شاخه آلودگی و وزن‌های پاداش", "روش تقسیم داده‌ها و وزن‌های پاداش"))
    assert picture(F, d, "شکل (۴-۲)", Path(png2))
    note("d241", "شکل (۴-۲)", "عددهای تیره‌تر از ۰٫۷۰ سفید؛ نوشته کناری بی «امتیاز»", "عددهای ۰٫۶۸ به بالا سفید؛ نوشته کناری با «امتیاز»")
    ed("d242", "۴-۲-۴، بند ۳", "مقایسه همجوشی سه حوزه با بهترین", one(logged("د۲۴۲", FULL), "جدول ۴-۴", "جدول ⟦۴-۴⟧"))
    names = [("۱۴۰۲", "اعتبارسنجی بلوکی ۱۴۰۲"), ("۱۴۰۳", "اعتبارسنجی بلوکی ۱۴۰۳")]
    in_table("d243", "جدول (۴-۴)", ["آزمون", "بازه ۹۵ درصد", "انتقال ۱۴۰۲ به ۱۴۰۳", "تک‌حوزه انرژی"], names)
    in_table("d243", "جدول (۴-۶)", ["آزمون", "بازه ۹۵ درصد", "انتقال ۱۴۰۲ به ۱۴۰۳", "شبکه گراف"], names)
    v = "برتری همجوشی سه حوزه در دو سال توسعه قطعی نبود"
    ed("d244", "۴-۲-۴، بند آخر", "در اعتبارسنجی بلوکی، همجوشی", one(logged("د۲۴۴", FULL), v, f"**{v}**"))

    # ---------------------------------------------------------------- d245: persistence map
    ed("d245", "۳-۵، مقایسه با رقیب", "مقایسه با رقیب", "مقایسه با رقیب: هر مدل پیشنهادی با بهترین رقیب خود مقایسه شد.",
       drop_fns=["Persistence Map"])
    o = ("در انتقال زمانی، شبکه گراف و وقفه مکانی با تقویت گرادیانی هر دو از نقشه ماندگاری (۰٫۷۸) بهتر بودند (جدول ۴-۵). "
         "این مهم است، زیرا نقشه سال قبل به سناریوی سیاستی پاسخ نمی‌دهد، ولی مدل گراف به کاهش انتشار هر منطقه در جهت درست "
         "پاسخ داد و از این رو در شبیه‌ساز به کار رفت.")
    n = "مدل گراف به کاهش انتشار هر منطقه در جهت درست پاسخ داد؛ پس برای سنجش سناریوهای کاهش انتشار قابل استفاده است."
    assert o in section("د۲۴۵") and n in section("د۲۴۵")
    ed("d245", "۴-۳-۲، «در انتقال زمانی»", "در انتقال زمانی، شبکه", lambda s: one(s, o, n))

    # ---------------------------------------------------------------- d250: 4-2-5
    P = {k: logged("د۲۵۰", f"**پاراگراف {k}:**") for k in "۱۲۳۴۵۶"}
    P["۱"] = one(P["۱"], "پس مانند شبکه گراف از اطلاعات همسایگی استفاده می‌کنند", "پس آن‌ها هم از اطلاعات همسایگی استفاده می‌کنند")
    P["۱"] = one(P["۱"], "(شکل ۴-۳ و جدول ۴-۵)", "(شکل ⟦۴-۳⟧ و جدول ⟦۴-۵⟧)")
    P["۲"] = one(P["۲"], "جدول (۴-۶)", "⟦جدول (۴-۶)⟧")
    v = "برتری شبکه گراف در دو سال توسعه قطعی نبود"
    P["۳"] = one(P["۳"], v, f"**{v}**")
    P["۵"] = one(P["۵"], "(جدول ۴-۷)", "(جدول ⟦۴-۷⟧)")
    flds = {"۴-۳": "_Reff_models_n", "۴-۵": "_Reft_gmodels_n", "جدول (۴-۶)": "_Reft_h2", "۴-۷": "_Reft_split_n"}
    a, b = d.find("امتیاز شبکه گراف و همه مدل").start(), d.find("پاسخ مدل به کاهش انتشار").start()
    reg = d.x[a:b]
    old_text = "\n".join(L.ptext(m.group(0)) for m in PARA.finditer(reg))

    figs = [m for m in PARA.finditer(reg) if "<w:drawing" in m.group(0)]
    assert len(figs) == 1
    w, h = Image.open(png3).size
    fig = figs[0].group(0)
    cx, cy = re.search(r'<wp:extent cx="(\d+)" cy="(\d+)"/>', fig).groups()
    assert fig.count(f'cy="{cy}"') == 2
    fig = fig.replace(f'cy="{cy}"', f'cy="{round(int(cx) * h / w)}"')
    rid = re.search(r'r:embed="(rId\d+)"', fig).group(1)
    rel = re.search(rf'<Relationship [^>]*Id="{rid}"[^>]*/>', (F / "word/_rels/document.xml.rels").read_text(encoding="utf-8")).group(0)
    target = re.search(r'Target="([^"]+)"', rel).group(1)
    assert x0.count(f'r:embed="{rid}"') == 1
    shutil.copyfile(png3, F / "word" / target)
    figcap = next(m.group(0) for m in PARA.finditer(reg) if L.ptext(m.group(0)).startswith("شکل (۴-۳)"))
    figcap = one(figcap, " امتیاز مدل گراف و مدل‌های سنتی در سه سال",
                 " امتیاز شبکه‌های گراف و مدل‌های سنتی در سال‌های ۱۴۰۲ و ۱۴۰۳")
    assert "عنوان: «امتیاز شبکه‌های گراف و مدل‌های سنتی در سال‌های ۱۴۰۲ و ۱۴۰۳»" in section("د۲۵۰")
    h2cap = next(m.group(0) for m in PARA.finditer(reg) if L.ptext(m.group(0)).startswith("جدول (۴-۵)"))
    h2cap = one(h2cap, "<w:t>۴-۵</w:t>", "<w:t>۴-۶</w:t>")
    h2 = [t.group(0) for t in TBL.finditer(reg) if "بازه ۹۵ درصد" in L.ptext(t.group(0))]
    assert len(h2) == 1 and len(TBL.findall(reg)) == 2
    t45, t47 = "امتیاز شبکه‌های گراف و مدل‌های سنتی در اعتبارسنجی بلوکی", "اثر روش تقسیم داده‌ها بر امتیاز مدل‌ها"
    rows45, rows47 = log_table("د۲۵۰", f"**جدول (۴-۵) {t45}**"), log_table("د۲۵۰", f"**جدول (۴-۷) {t47}**")
    assert len(rows45) == 7 and len(rows47) == 4
    round_note = logged("د۲۴۷", "**زیر جدول (۴-۵) افزوده شود:**")
    small = ('<w:p><w:pPr><w:spacing w:before="80" w:line="240" w:lineRule="auto"/><w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>'
             f'<w:r>{(RUN % "").replace("<w:rtl/>", "<w:sz w:val=\"20\"/><w:szCs w:val=\"20\"/><w:rtl/>")}<w:t>{round_note}</w:t></w:r></w:p>')
    empty = "<w:p>" + PPR + "</w:p>"
    k = max(int(v) for v in re.findall(r'<w:bookmarkStart w:id="(\d+)"', d.x)) + 1
    new = "".join([
        para(P["۱"], flds), fig, figcap,
        caption(d, "_Reft_gmodels", "۴-۵", t45, k), table(rows45, [900, 2000, 700, 700, 700]), empty,
        para(P["۲"], flds), h2cap, h2[0], small, empty,
        para(P["۳"], flds), para(P["۴"], flds), para(P["۵"], flds),
        caption(d, "_Reft_split", "۴-۷", t47, k + 2), table(rows47, [1800, 800, 800, 800, 800]), empty, para(P["۶"], flds)])
    d.x = d.x[:a] + new + d.x[b:]
    note("d250", "۴-۲-۵، از آغاز تا «پاسخ مدل به کاهش انتشار»", old_text,
         "\n".join(L.ptext(m.group(0)) for m in PARA.finditer(new)))
    note("d247", "زیر جدول (۴-۶)", "", round_note)
    for where, inside, first in (("جدول (۳-۵)", "فقط ویژگی‌های خود سلول", "حداقل مربعات معمولی و تقویت گرادیانی"),
                                 ("جدول (۳-۵)", "مدل مقایسه‌ای مبتنی بر انتشار", "عملگر فیزیکی پیشرو"),
                                 ("جدول (۴-۸)", "۰٫۳۱۵ / ۰٫۳۲۵", "تقویت گرادیانی / حداقل مربعات (خود سلول)"),
                                 ("جدول (۴-۸)", "شبکه توجه گراف با باد (پیشنهادی)", "عملگر فیزیکی"),
                                 ("جدول (۴-۹)", "۰٫۵۰۸ / ۰٫۵۰۹", "تقویت گرادیانی / حداقل مربعات (خود سلول)"),
                                 ("جدول (۴-۹)", "گراف چهارلایه، فقط آلودگی", "عملگر فیزیکی")):
        tm = table_with(d, inside)
        row = [r for r in re.findall(r"<w:tr\b.*?</w:tr>", tm.group(0), re.S) if L.ptext(cells(r)[0]).strip() == first][0]
        assert "footnoteReference" not in row
        note("d250", where + "، حذف سطر", " | ".join(L.ptext(c) for c in cells(row)), "(حذف)")
        drop_row(d, tm, first)

    def rq2(s):
        s = one(s, "(جدول ۴-۶) و عملگر فیزیکی با هسته گاوسی ثابت از همه پایین‌تر بود", "(بخش ۴-۲-۵)")
        return one(s, "به منابع اطراف هم وابسته است و پخش ساده با یک هسته ثابت کافی نیست.", "به منابع اطراف هم وابسته است.")
    ed("d250", "۴-۳-۲، «مهم‌ترین یافته پرسش دوم»", "مهم‌ترین یافته پرسش دوم", rq2)

    def reach(s):
        s = one(s, "یال‌های سفر میان مناطق امتیاز را بهتر نکردند (جدول ۴-۶)", "یال‌های سفر میان مناطق امتیاز را بهتر نکردند (بخش ۴-۲-۵)")
        s = one(s, "ترتیبشان را عوض کرد (جدول ۴-۶)", "ترتیبشان را عوض کرد (جدول ۴-۷)")
        return one(s, "امتیاز همه مدل‌ها را بالا برد", "امتیاز هر سه مدل آزموده‌شده را بالا برد")          # d249
    ed("d250", "۴-۳-۲، «شعاع دید مناسب» (با د۲۴۹)", "شعاع دید مناسب", reach)

    # ---------------------------------------------------------------- d251
    lead = "پاسخ مدل به کاهش انتشار."
    ed("d251", "۴-۲-۵، پاسخ مدل", "پاسخ مدل به کاهش انتشار", one(logged("د۲۵۱", FULL), lead, f"**{lead}**"))
    ed("d251", "۳-۴-۱۱، آزمون پاسخ مدل", "آزمون پاسخ مدل", lambda s: one(s, "مدل نهایی، آموزش‌دیده", "مدل ماهانه نهایی، آموزش‌دیده"))
    notes = renumber_notes(d)

    # ---------------------------------------------------------------- checks
    body = lambda x: "\n".join(L.ptext(m.group(0)) for m in PARA.finditer(x)                 # noqa: E731
                               if not re.search(r'w:pStyle w:val="(TOC\d|TableofFigures)"', m.group(0)[:400]))
    t0, t1 = body(x0), body(d.x)
    for w in ("ماندگاری", "Persistence", "خود سلول", "مثلث‌های زرشکی", "یک تحلیل جداگانه", "ترکیب شاخه آلودگی", "در سه سال\n"):
        assert w not in t1 and w not in d.fx, w
    assert t1.count("مانند") == t0.count("مانند")
    first = lambda t: list(dict.fromkeys(re.findall(r"\[[۰-۹]+\]", t)))  # noqa: E731
    assert first(t0) == first(t1), "citations"
    bs = lambda x: re.findall(r'<w:bookmarkStart w:id="\d+" w:name="([^"]+)"', x)  # noqa: E731
    assert len(set(bs(d.x))) == len(bs(d.x))
    ids = re.findall(r'<w:bookmarkStart w:id="(\d+)"', d.x)
    assert len(ids) == len(set(ids)) and sorted(ids) == sorted(re.findall(r'<w:bookmarkEnd w:id="(\d+)"', d.x))
    print(which, "bookmarks +", sorted(set(bs(d.x)) - set(bs(x0))), "-", sorted(set(bs(x0)) - set(bs(d.x))))
    refs = set(re.findall(r"REF (_\w+) ", d.x)) | set(re.findall(r">(_Re\w+) \\h", d.x))
    assert refs <= set(bs(d.x)), refs - set(bs(d.x))
    caps = [re.match(r"جدول \((۴-[۰-۹]+)\)", L.ptext(m.group(0))) for m in PARA.finditer(d.x) if '"CaptionforTables"' in m.group(0)]
    caps = [c.group(1) for c in caps if c]
    assert caps == ["۴-" + str(i).translate(FA) for i in range(1, len(caps) + 1)], caps
    used = set(re.findall(r"جدول[ \u00a0]\(?(۴-[۰-۹]+)(?![۰-۹-])", t1))
    assert used == set(caps), used ^ set(caps)
    # every REF field shows the text of its bookmark
    for m in re.finditer(r"REF </w:instrText>.*?>(_\w+) \\h|REF (_\w+) \\h", d.x):
        name = m.group(1) or m.group(2)
        tail = d.x[m.end():]
        shown = L.ptext(tail[tail.index('"separate"'):tail.index('fldCharType="end"')])
        bk = re.search(rf'<w:bookmarkStart w:id="(\d+)" w:name="{name}"/>(.*?)<w:bookmarkEnd w:id="\1"/>', d.x, re.S)
        assert shown == L.ptext(bk.group(2)), (name, shown, L.ptext(bk.group(2)))
    d.doc.write_text(d.x, encoding="utf-8")
    d.fnx.write_text(d.fx, encoding="utf-8")
    if save:
        Path(save).write_text(json.dumps(ch, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{which}: {', '.join(sorted(ch))}; tables {len(caps)}, numbers shifted {shifted}, notes {notes}; "
          f"words {len(t0.split())} -> {len(t1.split())}")


if __name__ == "__main__":
    main(*sys.argv[1:])
