# -*- coding: utf-8 -*-
"""Requests d228 to d237 (logged 4 Dey 1405): sections 4-1 to 4-2-3 made shorter and clearer.

    python apply_requests_d228_d237.py <unpacked docx dir> main|full|ch35 <fig_4-1 png> [changes.json]

  d228 4-1; d229 4-2-1, first paragraph; d230 figure (4-1), axis label and caption (fig_d230/, drawn by
  v2_source/fa_figures.py inventory); d231 4-2-1, Shahbazi et al., with 2-3-2 and table (2-1) in the main file; d232 4-2-1,
  ODIAC and EDGAR; d233 4-2-2, first paragraph and table (4-2); d234 4-2-2, last paragraph; d235 4-2-3, first paragraph;
  d236 table (4-3), headers, and 3-4-8; d237 4-2-3 after the table, 3-4-8 and 4-3-3 without the road-buildings question.
The new texts are read from review/requests.md, so that the file and the log cannot differ. In (4-1) and (4-3) the number of
the caption gets its own bookmark (_n), as in the other linked references inside parentheses.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply_requests_d161 as L  # noqa: E402
from apply_requests_d179_d190 import Doc, PARA  # noqa: E402
from apply_requests_d204_d219 import picture, table_with  # noqa: E402

LOG = (HERE.parent / "requests.md").read_text(encoding="utf-8")


def logged(req: str, label: str) -> str:
    """the text between « and » after a label in a request"""
    i = LOG.index(f"### {req}.")
    sec = LOG[i:LOG.find("\n### ", i + 5)]
    assert sec.count(label) == 1, (req, label, sec.count(label))
    t = sec[sec.index(label) + len(label):].split("\n", 1)[0]
    return re.match(r"\s*«(.*?)»", t).group(1)


def one(s: str, a: str, b: str) -> str:
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)


def number_bookmark(d: Doc, name: str, word: str, num: str) -> None:
    """caption 'word (num)': a bookmark name_n around num; the REF field to name shows the number only"""
    ids = [int(v) for v in re.findall(r'<w:bookmarkStart w:id="(\d+)"', d.x)]
    k = max(ids) + 1
    old = f'<w:r><w:rPr><w:rtl/></w:rPr><w:t xml:space="preserve">{word} ({num})</w:t></w:r>'
    i = d.x.index(f'w:name="{name}"/>')
    j = d.x.index(old, i)
    assert j - i < 200
    r = '<w:r><w:rPr><w:rtl/></w:rPr><w:t{}>{}</w:t></w:r>'
    new = (r.format(' xml:space="preserve"', f"{word} (") + f'<w:bookmarkStart w:id="{k}" w:name="{name}_n"/>'
           + r.format("", num) + f'<w:bookmarkEnd w:id="{k}"/>' + r.format("", ")"))
    d.x = d.x[:j] + new + d.x[j + len(old):]
    hits = [m for m in PARA.finditer(d.x) if f" REF {name} \\h " in m.group(0)]
    assert len(hits) == 1
    p = hits[0].group(0)
    f = re.search(rf" REF {name} \\h .*?fldCharType=\"end\"", p, re.S).group(0)
    g = one(f.replace(f" REF {name} \\h ", f" REF {name}_n \\h "), f"{word} ({num})", num)
    d.x = d.x[:hits[0].start()] + p.replace(f, g) + d.x[hits[0].end():]


def cell_text(d: Doc, inside: str, old: str, new: str) -> None:
    """a whole text run of the one table that contains `inside`"""
    m = table_with(d, inside)
    t = m.group(0)
    hits = [q for q in PARA.finditer(t) if L.ptext(q.group(0)).strip() == old]
    assert len(hits) == 1, (old, len(hits))
    q = hits[0].group(0)
    ts = list(re.finditer(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)", q))
    out, pos = [], 0
    for k, r in enumerate(ts):
        out += [q[pos:r.start()], '<w:t xml:space="preserve">' if k == 0 else r.group(1), new if k == 0 else "", r.group(3)]
        pos = r.end()
    q2 = "".join(out) + q[pos:]
    d.x = d.x[:m.start()] + t[:hits[0].start()] + q2 + t[hits[0].end():] + d.x[m.end():]


def main(folder: str, which: str, png: str, save: str | None = None) -> None:
    assert which in ("main", "full", "ch35")
    F = Path(folder)
    d = Doc(F)
    x0 = d.x
    assert "نتایج اجرای روش فصل سوم" in d.x, "this file already has d228 to d237"
    ch: dict[str, list] = {}

    def ed(req, where, start, new, files="هر سه فایل"):
        o, n = d.edit(start, new, label=req)
        ch.setdefault(req, []).append((where, files, o, n))

    def drop(req, where, start):
        m = d.find(start)
        assert "<w:bookmark" not in m.group(0) and "footnoteReference" not in m.group(0) and "fldChar" not in m.group(0)
        ch.setdefault(req, []).append((where, "هر سه فایل", L.ptext(m.group(0)), "(حذف)"))
        d.x = d.x[:m.start()] + d.x[m.end():]

    number_bookmark(d, "_Reff_inv", "شکل", "۴-۱")
    number_bookmark(d, "_Reft_sectors", "جدول", "۴-۳")
    full = "**متن تازه (پاراگراف کامل):**"

    ed("d228", "۴-۱", "این فصل نتایج اجرای روش", logged("د۲۲۸", "**متن تازه:**"))
    ed("d229", "۴-۲-۱، بند نخست", "سطح اول سیاهه (بخش", one(logged("د۲۲۹", full), "شکل ۴-۱", "شکل ⟦۴-۱⟧"))

    o = "انتشار CO₂ دامنه یک محدوده مرکزی به تفکیک بخش"
    n = "انتشار مستقیم CO₂ محدوده مرکزی به تفکیک بخش"
    d.replace_once(o, n, d.x.count(o))
    assert picture(F, d, "شکل (۴-۱)", Path(png))
    ch["d230"] = [("شکل (۴-۱)، عنوان و نوشته محور", "هر سه فایل", o, n)]

    def shah(s):
        num = re.search(r"\[[۰-۹]+\]", s).group(0)
        t = re.sub(r"\[[۰-۹]+\]", num, logged("د۲۳۱", full))
        return one(t, "جدول ۴-۱", "جدول ⟦۴-۱⟧")
    ed("d231", "۴-۲-۱، شهبازی و همکاران", "برای سنجش، سیاهه", shah)
    if which == "main":
        ed("d231", "۲-۳-۲", "شهبازی و همکاران (۱۳۹۴)", lambda s: one(s, "سیاهه پایین‌به‌بالای تهران", "سیاهه انتشار تهران"),
           files="تنها نسخه اصلی")
        cell_text(d, "سیاهه پایین‌به‌بالای تهران", "سیاهه پایین‌به‌بالای تهران", "سیاهه انتشار تهران")
        ch["d231"].append(("جدول (۲-۱)، ردیف ۵", "تنها نسخه اصلی", "سیاهه پایین‌به‌بالای تهران", "سیاهه انتشار تهران"))
    ed("d232", "۴-۲-۱، ادیاک و ادگار", "سیاهه با ادیاک", logged("د۲۳۲", full))

    ed("d233", "۴-۲-۲، بند نخست", "نتایج مدل ترافیک و تخصیص سطح دوم سیاهه", one(
        logged("د۲۳۳", full), "جدول (۴-۲)", "⟦جدول (۴-۲)⟧"))
    o, n = "نتایج مدل ترافیک و تخصیص سطح دوم", "نتایج مدل ترافیک و انتشار ۲۲ منطقه"
    d.replace_once(o, n, d.x.count(o))
    ch["d233"].append(("جدول (۴-۲)، عنوان", "هر سه فایل", o, n))
    speed = "همبستگی رتبه‌ای سرعت مدل"
    for o, n in (("سفرهای خودروی شخصی و تاکسی (میلیون سفر وسیله در روز)", "تعداد سفر خودروهای شخصی و تاکسی (میلیون در روز)"),
                 ("نسبت سرعت مدل به سرعت گزارش‌شده مناطق (میانگین هندسی؛ هدف کالیبراسیون ۱)",
                  "میانگین هندسی نسبت سرعت مدل به سرعت گزارش‌شده"),
                 ("میانگین خطای نسبی سرعت مناطق", "میانگین خطای سرعت مناطق"),
                 ("انتشار درون ۲۲ منطقه (میلیون تن CO₂)", "انتشار ۲۲ منطقه (میلیون تن CO₂)")):
        cell_text(d, speed, o, n)
        ch["d233"].append(("جدول (۴-۲)، ردیف", "هر سه فایل", o, n))
    ed("d234", "۴-۲-۲، بند پس از جدول", "کالیبراسیون، میانگین سرعت مدل", logged("د۲۳۴", full))

    ed("d235", "۴-۲-۳، بند نخست", "سهم هر بخش از CO₂ سلول‌های دامنه، درصدی", one(
        logged("د۲۳۵", full), "جدول ۴-۳", "جدول ⟦۴-۳⟧"))
    head = "سهم از CO₂ سلول‌های دامنه"
    for o, n in (("درصد انتشار همان بخش در کانون‌ها، ۱۴۰۲ (بازه ۹۵ درصد)", "سهم انتشار بخش در کانون‌ها، ۱۴۰۲ (بازه ۹۵ درصد)"),
                 ("درصد انتشار همان بخش در کانون‌ها، ۱۴۰۳ (بازه ۹۵ درصد)", "سهم انتشار بخش در کانون‌ها، ۱۴۰۳ (بازه ۹۵ درصد)"),
                 ("همبستگی اسپیرمن با NO₂ در بهترین پهنای هموارسازی (۱۴۰۲ / ۱۴۰۳)", "همبستگی اسپیرمن با NO₂ (۱۴۰۲ / ۱۴۰۳)")):
        cell_text(d, head, o, n)
        ch.setdefault("d236", []).append(("جدول (۴-۳)، سرستون", "هر سه فایل", o, n))

    ed("d237", "۴-۲-۳، بند پس از جدول", "بیشتر کانون‌ها در دو بلوک", logged(
        "د۲۳۷", "**۴-۲-۳، دو پاراگراف پس از جدول ← یک پاراگراف:**"))
    drop("d237", "۴-۲-۳، بند پایانی", "کانون‌های NO₂ در ۱۴۰۲ و ۱۴۰۳ به ترتیب")
    ed("d237", "۳-۴-۸ (با د۲۳۶)", "انتظار می‌رود گاز طبیعی", logged("د۲۳۷", "**۳-۴-۸، دو پاراگراف ← یک پاراگراف (همراه د۲۳۶):**"))
    drop("d237", "۳-۴-۸، بند دوم", "بازه‌ها با همان بازنمونه‌گیری بلوکی")

    def disc(s):
        i = s.index("حدود یک‌سوم انتشار هر یک")
        s = one(s[i:], " و همبستگی NO₂ با ساختمان در همه پهناهای هموارسازی اندکی بیشتر از جاده است", "")
        return one(s, "ولی الگوی مکانی این دو بخش", "الگوی مکانی این دو بخش")
    ed("d237", "۴-۳-۳، بند نخست", "پیش از تحلیل انتظار می‌رفت", disc)

    # ---------------------------------------------------------------- checks
    txt = lambda x: "\n".join(L.ptext(m.group(0)) for m in PARA.finditer(x))  # noqa: E731
    t0, t1 = txt(x0), txt(d.x)
    for w in ("تخصیص سطح دوم سیاهه (بخش", "پایین‌به‌بالای تهران", "دامنه یک محدوده مرکزی به", "معیار تفسیر این بود",
              "بهترین پهنای هموارسازی", "شواهدی به دست نیامد که کانون"):
        assert w not in t1, w
    first = lambda t: list(dict.fromkeys(re.findall(r"\[[۰-۹]+\]", t)))  # noqa: E731
    assert first(t0) == first(t1), "citations"
    bs = lambda x: re.findall(r'<w:bookmarkStart w:id="\d+" w:name="([^"]+)"', x)  # noqa: E731
    assert sorted(set(bs(d.x)) - set(bs(x0))) == ["_Reff_inv_n", "_Reft_sectors_n"] and len(bs(d.x)) == len(bs(x0)) + 2
    assert set(re.findall(r"> REF (\w+) ", d.x)) <= set(bs(d.x))
    for tag in ("fldChar", "instrText", "<w:drawing", "footnoteReference", "<w:tbl>", "<m:oMath"):
        assert x0.count(tag) == d.x.count(tag), tag
    d.doc.write_text(d.x, encoding="utf-8")
    d.fnx.write_text(d.fx, encoding="utf-8")
    if save:
        Path(save).write_text(json.dumps(ch, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{which}: {', '.join(sorted(ch))}; words {len(t0.split())} -> {len(t1.split())}")


if __name__ == "__main__":
    main(*sys.argv[1:])
