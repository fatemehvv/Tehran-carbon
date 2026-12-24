# -*- coding: utf-8 -*-
"""Requests d220 to d227 (logged 4 Dey 1405): chapter 3 made shorter where a detail has no use later in the thesis.

    python apply_requests_d220_d227.py <unpacked docx dir> main|full|ch35 [changes.json]

  d220 3-4-9 secondary metrics; d221 3-4-5 closure ratio and relation (3-2) out (the relations after it move up by one),
  4-2-2 and table (4-2); d222 3-4-4 traffic model details; d223 3-4-11 and 4-2-5 hotspot contrast index out; d224 3-4-8 and
  4-2-3 regression out; d225 3-1 shorter; d226 the period of 3-4-1 moved to 3-2; d227 80 scenarios -> 62 (dashboard
  without the low-wind rule). Paragraphs are found by their text. With a third argument the old and new texts are saved.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apply_requests_d161 as L  # noqa: E402
from apply_requests_d179_d190 import Doc, PARA, FA, EN  # noqa: E402
from apply_requests_d204_d219 import drop_row, table_with, table_after, renumber_notes  # noqa: E402

P220 = "معیار فرعی، همبستگی رتبه‌ای اسپیرمن میان مقدار پیش‌بینی‌شده و مشاهده‌شده است."
P221 = ("انتشار خودروهای سبک در دو بخش پخش شد. بخش نخست سوخت سفرهای ماتریس سفر است، با مصرف میانگین ۹٫۵ لیتر در ۱۰۰ "
        "کیلومتر برای خودرو و تاکسی و ۳٫۵ لیتر برای موتورسیکلت. این بخش، که ۵۸ درصد انتشار در ۱۴۰۲ و ۵۷ درصد در ۱۴۰۳ "
        "است، به نسبت حجم ترافیک معابر پخش شد. بقیه، که جای آن معلوم نیست، به نسبت ظرفیت معابر پخش شد. در هر دو بخش، "
        "طول معبر و اثر سرعت بر مصرف سوخت{C73} هم در نظر گرفته شد. این کار تنها توزیع مکانی را تعیین می‌کند و جمع "
        "انتشار همان مقدار سطح اول می‌ماند. فرض شد الگوی مکانی ترافیک کل روز همان الگوی ساعت اوج است.")
P223 = ("کل انتشار نیز ۱۰ درصد کاهش یافت، یک بار یکنواخت و بار دیگر متمرکز در چهار منطقه با بیشترین پیش‌بینی، تا اندازه "
        "اثر بر مواجهه جمعیت{FN:Population Exposure (PEX)} سنجیده شود. مواجهه جمعیت، سهم جمعیت دامنه ساکن در سلول‌های "
        "بالاتر از آستانه کانون پیش از مداخله است.")
P223R = ("ولی اندازه آن کوچک بود: با کم کردن ۱۰ درصد کل انتشار، چه یکنواخت و چه متمرکز در چهار منطقه با بیشترین مقدار "
         "پیش‌بینی‌شده، مواجهه جمعیت کمتر از یک واحد درصد تغییر کرد.")
P224 = ("با دو معیار سنجیده شد: (۱) سهم انتشار هر بخش که در کانون‌ها قرار می‌گیرد؛ (۲) همبستگی رتبه‌ای اسپیرمن میان NO₂ و "
        "لایه هر بخش، هموارشده با هسته گاوسی به پهنای ۰ تا ۱۵ کیلومتر.")
P225 = ("بیشتر کارهای برآورد انتشار شهری که در فصل دوم مرور شدند، تنها از یک حوزه داده بهره برده‌اند یا مدل را با تقسیم "
        "تصادفی داده‌ها ارزیابی کرده‌اند، و کمتر پژوهشی پیش‌بینی مکانی انتشار را به سنجش سیاست‌ها پیوند داده است. ")


def cut(s: str, a: str, b: str, new: str) -> str:
    """the text from a to the end of b replaced by new"""
    i = s.index(a)
    j = s.index(b, i) + len(b)
    assert s.count(a) == 1
    return s[:i] + new + s[j:]


def one(s: str, a: str, b: str) -> str:
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)


def delete(d: Doc, m: re.Match) -> None:
    assert "<w:bookmark" not in m.group(0) and "footnoteReference" not in m.group(0), "bookmark or note in a deleted item"
    d.x = d.x[:m.start()] + d.x[m.end():]


def main(folder: str, which: str, save: str | None = None) -> None:
    assert which in ("main", "full", "ch35")
    d = Doc(Path(folder))
    x0 = d.x
    assert "نسبت بستار" in d.x, "this file already has d220 to d227"
    ch: dict[str, list] = {}

    def ed(req, where, start, f, drop=(), files="هر سه فایل"):
        o, n = d.edit(start, f, drop_fns=drop, label=req)
        ch.setdefault(req, []).append((where, files, o, n))

    ed("d220", "۳-۴-۹، بند «معیارها»", "معیارها. معیار اصلی", lambda s: cut(
        s, "معیارهای فرعی، سطح زیر", "مقدار استانداردشده است.", P220), drop=["F1 Score"])

    # d221
    ed("d221", "۳-۴-۵، مورد «جاده»", "جاده: انتشار خودروهای سبک", lambda s: one(
        s, "با رابطه (۳-۲) میان پیوندهای محدوده مرکزی پخش شد", "میان معابر محدوده مرکزی پخش شد (بند پس از فهرست)").replace(
        "انتشار هر پیوند به نسبت", "انتشار هر معبر به نسبت"))
    m = d.find("ضریب مصرف سوخت، CO₂ هر")
    c73 = re.search(r".\[[۰-۹]+\]", L.ptext(m.group(0))).group(0)
    old_fuel = L.ptext(m.group(0))
    delete(d, m)
    m = d.find("α نسبت بستار")
    old_alpha = L.ptext(m.group(0))
    note = re.search(r'<w:footnoteReference w:id="(\d+)"/>', m.group(0)).group(1)
    d.fx, c = re.subn(rf'<w:footnote w:id="{note}">.*?</w:footnote>', "", d.fx, flags=re.S)
    assert c == 1
    d.x = d.x[:m.start()] + d.x[m.end():]
    m = d.find("در این رابطه El انتشار پیوند")
    eq = list(PARA.finditer(d.x[:m.start()]))[-1]
    assert "<m:oMath" in eq.group(0) and "(۲-۳)" in L.ptext(eq.group(0))
    old_eq = L.ptext(m.group(0))
    d.edit("در این رابطه El انتشار پیوند", P221.replace("{C73}", c73), label="d221")
    delete(d, eq)
    ch["d221"].append(("۳-۴-۵، رابطه (۳-۲) و سه بند پس از آن", "هر سه فایل",
                       "[رابطه (۳-۲)] / " + old_eq + " / " + old_fuel + " / " + old_alpha, P221.replace("{C73}", c73)))
    ed("d221", "۴-۲-۲، جمله پایانی", "کالیبراسیون، میانگین سرعت مدل", lambda s: cut(
        s, " نسبت بستار α", "روی شبکه پخش شد.", ""))
    for row in ("نسبت بستار α", "α با مصرف سوخت ۸ تا ۱۲٫۵ لیتر در ۱۰۰ کیلومتر"):
        drop_row(d, table_with(d, "نسبت سرعت مدل به سرعت گزارش‌شده"), row)

    # relations after (3-2) move up by one
    def up(n):
        k = int(n.translate(EN))
        return str(k - 1 if k > 2 else k).translate(FA)
    refs0 = re.findall(r"رابطه \(?۳-([۰-۹]+)", "\n".join(L.ptext(p.group(0)) for p in PARA.finditer(d.x)))

    def ren(p):
        q = p.group(0)
        if "<m:oMath" in q:
            q = re.sub(r"\(([۰-۹]+)-۳\)</w:t>", lambda m: f"({up(m.group(1))}-۳)</w:t>", q)
        return re.sub(r"(رابطه \(?۳-)([۰-۹]+)", lambda m: m.group(1) + up(m.group(2)), q)
    d.x = PARA.sub(ren, d.x)
    refs1 = re.findall(r"رابطه \(?۳-([۰-۹]+)", "\n".join(L.ptext(p.group(0)) for p in PARA.finditer(d.x)))
    assert "۲" not in refs0 and refs1 == [up(r) for r in refs0], (refs0, refs1)

    # d222
    ed("d222", "۳-۴-۴، بند «تولید و جذب سفر»", "تولید و جذب سفر هر منطقه از آمار", lambda s: cut(
        s, "هر منطقه با خوشه‌بندی", "در ۴۰ تکرار به دست آمد.", "هر منطقه به حداکثر چهار زیرناحیه تقسیم شد."),
        drop=["k-means Clustering", "Frank–Wolfe Algorithm"])
    ed("d222", "۳-۴-۴، بند «کالیبراسیون ساعت اوج»", "کالیبراسیون ساعت اوج", lambda s: one(
        s, "برابر شود: ۰٫۰۴۰۷ در ۱۴۰۲ و ۰٫۰۳۸۸ در ۱۴۰۳.", "برابر شود."))

    # d223
    ed("d223", "۳-۴-۱۱، بند «آزمون پاسخ مدل»", "آزمون پاسخ مدل.", lambda s: cut(
        s, "کل انتشار نیز ۱۰ درصد", "کانون پیش از مداخله.", P223), drop=["Hotspot Contrast Index (HCI)"])
    ed("d223", "۴-۲-۵، بند «پاسخ مدل به کاهش انتشار»", "پاسخ مدل به کاهش انتشار.", lambda s: cut(
        s, "ولی اندازه آن کوچک بود", "یک واحد درصد تغییر کرد.", P223R))
    if "Hotspot Contrast Index" in d.x:
        drop_row(d, table_with(d, "Hotspot Contrast Index"), "شاخص تمایز کانون")

    # d224
    ed("d224", "۳-۴-۸، بند نخست", "انتظار می‌رود گاز طبیعی", lambda s: cut(
        s, "با سه معیار سنجیده شد", "نه نسبت فیزیکی NOx به CO₂.", P224))
    ed("d224", "۳-۴-۸، بند دوم", "بازه‌ها با همان بازنمونه‌گیری", lambda s: one(one(
        s, "معیار تفسیر پیش از اجرا نوشته شد: ", "معیار تفسیر این بود: "), "در معیار اول و سوم در هر دو سال",
        "در معیار اول در هر دو سال"))
    ed("d224", "۴-۲-۳، بند پس از جدول", "بیشتر کانون‌ها در دو بلوک", lambda s: cut(
        s, "در رگرسیون نیز", "پیش از اجرا نوشته شد، ", "پس طبق معیار بخش ۳-۴-۸، "))

    # d225, d226
    ed("d225", "۳-۱، بند نخست", "مرور فصل دوم نشان داد", lambda s: cut(
        s, "مرور فصل دوم نشان داد", "پیوند داده‌اند. ", P225))
    ed("d226", "۳-۲، بند «تفکیک داده توسعه»", "تفکیک داده توسعه از", lambda s: one(
        s, "سال‌های ۱۴۰۲ و ۱۴۰۳ برای توسعه", "سال‌های شمسی ۱۴۰۲ و ۱۴۰۳ (۲۱ مارس ۲۰۲۳ تا ۲۰ مارس ۲۰۲۵) برای توسعه"))
    m = d.find("دوره زمانی. سال‌های شمسی")
    ch["d226"].append(("۳-۴-۱، بند «دوره زمانی»", "هر سه فایل", L.ptext(m.group(0)), "(حذف)"))
    delete(d, m)

    # d227
    ed("d227", "۴-۳-۵، بند پایانی", "اندازه اثر را هم باید", lambda s: one(s, "۸۰ سناریو", "۶۲ سناریو"))
    if which == "main":
        ed("d227", "۱-۴-۲، هدف کاربردی دوم", "هدف کاربردی دوم", lambda s: one(s, "۸۰ سناریو", "۶۲ سناریو"),
           files="تنها نسخه اصلی")

    renumber_notes(d)

    # ---------------------------------------------------------------- checks
    txt = lambda x: "\n".join(L.ptext(m.group(0)) for m in PARA.finditer(x))  # noqa: E731
    t0, t1 = txt(x0), txt(d.x)
    for w in ("بستار", "فرانک", "کا–میانگین", "اف‌یک", "شاخص تمایز", "رگرسیون چندگانه", "۸۰ سناریو", "دوره زمانی.",
              "Hotspot Contrast", "میانگین قدر مطلق", "α"):
        assert w not in t1, w
    cites = lambda t: sorted(set(re.findall(r"\[[۰-۹]+\]", t)))  # noqa: E731
    assert cites(t0) == cites(t1)
    first = lambda t: list(dict.fromkeys(re.findall(r"\[[۰-۹]+\]", t)))  # noqa: E731
    assert first(t0) == first(t1), "order of first citation"
    eqn = [int(e.translate(EN)) for e in re.findall(r"\(([۰-۹]+)-۳\)", "".join(
        L.ptext(m.group(0)) for m in PARA.finditer(d.x) if "<m:oMath" in m.group(0)))]
    assert eqn == list(range(1, 10)), eqn
    bs = lambda x: re.findall(r'<w:bookmarkStart w:id="(\d+)" w:name="([^"]+)"', x)  # noqa: E731
    assert bs(x0) == bs(d.x)
    for tag in ("fldChar", "instrText", "<w:drawing"):
        assert x0.count(tag) == d.x.count(tag), tag
    d.doc.write_text(d.x, encoding="utf-8")
    d.fnx.write_text(d.fx, encoding="utf-8")
    if save:
        Path(save).write_text(json.dumps(ch, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{which}: {', '.join(ch)}; notes dropped {d.dropped} and Closure Ratio; relation references {refs0} -> {refs1}; "
          f"words {len(t0.split())} -> {len(t1.split())}")


if __name__ == "__main__":
    main(*sys.argv[1:])
