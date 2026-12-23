# -*- coding: utf-8 -*-
"""Requests d197, d198, d200, d201 and d203 (3 Dey 1405).

    python apply_requests_d197_d203.py <unpacked main thesis> main
    python apply_requests_d197_d203.py <unpacked full ch3-4 copy (RQ1-RQ4)> full

The RQ1-RQ2 review copy is not changed. What changes (requests.md has the reasons):
  d197  3-4-14 «اهرم»: one sentence on the daily use of the budget; 4-2-9: how day 330 comes about;
  d198  3-4-14 «زمان سفر» rewritten; «رفتار»: the evaluation episodes are the same for all policies;
  d200  4-2-9: a new paragraph «آزمون ترافیک عبوری» after «آزمون اعلام روز قبل»;
  d201  3-4-16 «مشاهده»: what the outcomes of the day before are;
  d203  4-2-9: a paragraph «آزمون وزن‌ها» and a new table (4-11) after d200; tables (4-11) to (4-14) become
        (4-12) to (4-15); 3-5 lists the reward weights; main only: 5-4 cites the table.
d198 drops «برای نمونه،» of the logged text (house rule: no example words).
Run tocfix_v2.py structure afterwards (one more table in the list of tables).
The script refuses a file that already has these requests.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apply_requests_d161 as L  # noqa: E402
from apply_requests_d179_d190 import BANNED, Doc, PARA, TBL, body_para, cells, set_cell  # noqa: E402

LRM = "\u200e"
P = LRM + "+"
M = LRM + "−"

BUDGET_OLD = "محدودیت ملایم‌تر یا محدودیت در مناطق کمتر، تنها کسری از یک روز را مصرف می‌کند."
BUDGET_NEW = BUDGET_OLD + " مصرف هر روز، میانگین محدودیت در ۲۲ منطقه تقسیم بر سقف ۳۰ درصد است."
DAY330_OLD = "قاعده پایه هر روز همان محدودیت را اعمال می‌کند و بودجه‌اش پس از ۳۳۰ روز، در اواخر بهمن، تمام می‌شود."
DAY330_NEW = ("قاعده پایه هر روز همان محدودیت را اعمال می‌کند. محدودیت ۲۰ درصدی در ۳ منطقه از ۲۲ منطقه هر روز حدود "
              "۰٫۰۹ روز از بودجه را مصرف می‌کند (۳ × ۰٫۲ ÷ ۲۲ ÷ ۰٫۳)، پس بودجه ۳۰ روزه آن پس از ۳۳۰ روز، در اواخر "
              "بهمن، تمام می‌شود.")

TIME = ("**زمان سفر.** زمان هر کیلومتر سفر خودرو در هر منطقه دو بخش دارد: زمان جریان آزاد، یعنی زمان سفر در خیابان "
        "خلوت، و تاخیر. با کم شدن کیلومتر–وسیله خودرو در یک منطقه، تاخیر آن منطقه به نسبتی بیشتر از کاهش ترافیک کم "
        "می‌شود و اندازه این اثر را کشش تاخیر{FN:Delay Elasticity} (η) تعیین می‌کند. با η برابر ۱٫۷، کاهش ۲۰ درصدی "
        "کیلومتر–وسیله تاخیر را حدود ۳۲ درصد کم می‌کند. نفر–ساعت{FN:Person-hours} کل سفرهای روز مجموع سه بخش است: "
        "سفرهای خودرویی باقی‌مانده با زمان تازه، سفرهای منتقل‌شده با سرعت درب‌به‌درب{FN:Door-to-door Speed} "
        "حمل‌ونقل همگانی، و سفرهای انجام‌نشده. هر سفر انجام‌نشده به اندازه زمان پایه خود زیان شمرده می‌شود و به "
        "نفر–ساعت افزوده می‌شود؛ وگرنه حذف سفر صرفه‌جویی به نظر می‌رسید و منع کامل خودرو کمترین زمان سفر را "
        "می‌داشت.")
ROBUST_OLD = "سیاست‌ها باید در برابر این عدم قطعیت مقاوم باشند."
ROBUST_NEW = ("سیاست‌ها باید در برابر این عدم قطعیت مقاوم باشند و همه روی همان دوره‌ها سنجیده می‌شوند "
              "(بخش ۳-۴-۱۶).")

OBS_OLD = "بودجه باقی‌مانده، پیامدهای روز قبل، و برای هر منطقه"
OBS_NEW = ("بودجه باقی‌مانده، پیامدهای روز قبل (سهم انتقال به حمل‌ونقل همگانی، کاهش CO₂ و تغییر زمان سفر؛ مواجهه "
           "جزو مشاهده نیست)، و برای هر منطقه")

ROUTED = ("**آزمون ترافیک عبوری.** پس از اجرای اصلی، کیلومتر هر سفر به‌جای تقسیم نصف‌به‌نصف میان مبدا و مقصد "
          "(بخش ۳-۴-۱۴)، روی سریع‌ترین مسیر شبکه خیابان‌ها میان مناطق مسیر پخش شد. همان شش عامل، بدون آموزش "
          f"دوباره، روی همان ۳۰ دوره ارزیابی شدند و برتری آن‌ها بر قاعده پایه {P}۱٫۳۵ و {P}۰٫۷۲ بود، یعنی ۹۵ و ۹۳ "
          "درصد برتری اصلی. در آموزش دوباره با این تقسیم، قاعده پایه ۱۴۰۲ در سقف ۳۰ درصد قرار گرفت و عامل جای "
          "افزایش محدودیت نداشت؛ برتری در یک انتقال تقریباً صفر شد و در دیگری ماند.")

WEIGHTS = ("**آزمون وزن‌ها.** وزن زمان سفر λ و وزن مواجهه κ هر کدام جداگانه نصف و دو برابر شدند. همان شش عامل، "
           "بدون آموزش دوباره، روی همان ۳۰ دوره ارزیابی شدند و قاعده پایه برای هر حالت دوباره روی دوره‌های تنظیم "
           "انتخاب شد؛ در همه حالت‌ها قاعده کانون بر اساس کیلومتر سفر برگزیده شد و تنها شدت و شمار مناطق آن تغییر کرد. "
           "نتیجه در جدول (۴-۱۱) آمده است؛ بازه‌ها بازه ۹۵ درصد میانگین سه بذر با توزیع t هستند. عامل در "
           "همه بذرها و هر دو انتقال جلو ماند؛ اندازه برتری با وزن مواجهه بالا و پایین رفت و با نصف شدن هر یک از دو "
           "وزن، در انتقال ۱۴۰۳ به ۱۴۰۲ از صفر جدا نبود.")
CAP = ("جدول (۴-۱۱)", " برتری عامل بر قاعده پایه با وزن‌های دیگر پاداش")
K = ""
T = [("وزن‌ها", "قاعده پایه", "اختلاف، ۱۴۰۲ به ۱۴۰۳", "بازه ۹۵ درصد", "اختلاف، ۱۴۰۳ به ۱۴۰۲", "بازه ۹۵ درصد"),
     ("λ = ۱، κ = ۱ (اصلی)", "۲۰ درصد، ۳ منطقه", P + "۱٫۴۲ (۴٫۹٪)", P + "۰٫۷۹ تا " + P + "۲٫۰۵",
      P + "۰٫۷۷ (۲٫۷٪)", P + "۰٫۴۲ تا " + P + "۱٫۱۲"),
     ("λ = ۰٫۵", "۳۰ درصد، ۲ منطقه", P + "۰٫۹۸ (۳٫۴٪)", P + "۰٫۳۲ تا " + P + "۱٫۶۴",
      P + "۰٫۲۶ (۰٫۹٪)", M + "۰٫۱۳ تا " + P + "۰٫۶۴"),
     ("λ = ۲", "۲۰ درصد، ۳ منطقه", P + "۱٫۵۱ (۴٫۹٪)", P + "۰٫۹۳ تا " + P + "۲٫۰۸",
      P + "۰٫۸۷ (۲٫۹٪)", P + "۰٫۵۱ تا " + P + "۱٫۲۴"),
     ("κ = ۰٫۵", "۲۰ درصد، ۳ منطقه", P + "۰٫۷۵ (۳٫۰٪)", P + "۰٫۴۶ تا " + P + "۱٫۰۴",
      P + "۰٫۳۱ (۱٫۳٪)", M + "۰٫۱۵ تا " + P + "۰٫۷۷"),
     ("κ = ۲", "۳۰ درصد، ۲ منطقه", P + "۲٫۱۸ (۵٫۸٪)", P + "۰٫۸۶ تا " + P + "۳٫۵۰",
      P + "۱٫۰۷ (۲٫۸٪)", P + "۰٫۳۴ تا " + P + "۱٫۸۰")]
GRID = [1300, 1450, 1650, 1550, 1650, 1550]
PCT = ["700", "800", "900", "850", "900", "850"]

SUPP_OLD = "حساسیت نتایج به تعداد لایه‌های گراف، روش تقسیم داده‌ها و ترکیب شاخه آلودگی بررسی شد"
SUPP_NEW = "حساسیت نتایج به تعداد لایه‌های گراف، روش تقسیم داده‌ها، ترکیب شاخه آلودگی و وزن‌های پاداش بررسی شد"
LIM_OLD = "اندازه آن به این تقریب‌ها و به وزن مواجهه در پاداش وابسته است."
LIM_NEW = "اندازه آن به این تقریب‌ها و به وزن مواجهه در پاداش وابسته است (جدول ۴-۱۱)."


def sub1(s: str, a: str, b: str) -> str:
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)


def main(folder: str, which: str) -> None:
    assert which in ("main", "full")
    d = Doc(Path(folder))
    x0 = d.x
    assert "آزمون ترافیک عبوری" not in d.x, "this file already has d197 to d203"
    text0 = "\n".join(L.ptext(m.group(0)) for m in PARA.finditer(d.x))

    def ed(start, f, label, contains=None):
        d.edit(start, f, label=label, contains=contains)

    # d197, d198, d201
    ed("اهرم. اهرم", lambda s: sub1(s, BUDGET_OLD, BUDGET_NEW), "d197 lever")
    ed("شکل (۴-۸) چگونگی برتری", lambda s: sub1(s, DAY330_OLD, DAY330_NEW), "d197 day 330")
    ed("زمان سفر. زمان هر کیلومتر", TIME, "d198 time")
    ed("رفتار. بخشی از سفرهای", lambda s: sub1(s, ROBUST_OLD, ROBUST_NEW), "d198 behaviour")
    ed("مشاهده. عامل در آغاز", lambda s: sub1(s, OBS_OLD, OBS_NEW), "d201")
    ed("صحت‌سنجی در چهار سطح", lambda s: sub1(s, SUPP_OLD, SUPP_NEW), "d203 3-5")
    if which == "main":
        ed("شبیه‌ساز. شبیه‌ساز در سطح منطقه", lambda s: sub1(s, LIM_OLD, LIM_NEW), "d203 5-4")

    # d203: tables (4-11) to (4-14) become (4-12) to (4-15), captions and cached REF results
    for n in ("۱۴", "۱۳", "۱۲", "۱۱"):
        m = str(int(n.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789"))) + 1).translate(
            str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))
        a, b = f"(۴-{n})", f"(۴-{m})"
        assert d.x.count(a) == 3, (a, d.x.count(a))     # caption, one REF result, one list-of-tables entry
        d.x = d.x.replace(a, b)

    # d200 and d203: new paragraphs, caption and table after «آزمون اعلام روز قبل»
    ann = d.find("آزمون اعلام روز قبل.")
    ppr = re.search(r"<w:pPr>.*?</w:pPr>", ann.group(0), re.S).group(0)
    c10 = [m for m in PARA.finditer(d.x) if L.ptext(m.group(0)).startswith("جدول (۴-۱۰)")
           and 'CaptionforTables' in m.group(0)]
    assert len(c10) == 1
    capx = re.sub(r"<w:bookmark(?:Start|End) [^>]*/>", "", c10[0].group(0))
    capx = sub1(capx, ">جدول (۴-۱۰)</w:t>", ">" + CAP[0] + "</w:t>")
    capx = sub1(capx, "> مقایسه عامل یادگیری تقویتی با بهترین سیاست ایستا</w:t>", ">" + CAP[1] + "</w:t>")
    assert L.ptext(capx) == "".join(CAP)
    tm = TBL.search(d.x, c10[0].end())
    assert d.x[c10[0].end():tm.start()].strip() == ""
    tb = tm.group(0)
    empty = PARA.match(d.x, tm.end())
    assert empty and L.ptext(empty.group(0)) == ""
    rows = re.findall(r"<w:tr\b.*?</w:tr>", tb, re.S)
    head, data = rows[0], rows[1]

    def row(r: str, vals) -> str:
        cs = cells(r)
        out = []
        for k, v in enumerate(vals):
            c = re.sub(r'<w:tcW w:w="\d+" w:type="pct"/>', f'<w:tcW w:w="{PCT[k]}" w:type="pct"/>', cs[1], count=1)
            out.append(set_cell(c, v))
        return r[:r.index(cs[0])] + "".join(out) + r[r.index(cs[-1]) + len(cs[-1]):]
    grid = "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{g}"/>' for g in GRID) + "</w:tblGrid>"
    tbl = tb[:tb.index("<w:tblGrid>")] + grid + "".join(
        row(head if i == 0 else data, v) for i, v in enumerate(T)) + "</w:tbl>"
    ann = d.find("آزمون اعلام روز قبل.")
    d.insert_after(ann.end(), body_para(ppr, ROUTED, d) + body_para(ppr, WEIGHTS, d) + capx + tbl + empty.group(0))
    nxt = PARA.match(d.x, d.x.index("</w:tbl>", ann.end()) + 8 + len(empty.group(0)))
    assert L.ptext(nxt.group(0)).startswith("تفکیک بازده."), L.ptext(nxt.group(0))[:40]

    # ---------------------------------------------------------- checks
    for t in [BUDGET_NEW, DAY330_NEW, TIME, ROBUST_NEW, OBS_NEW, ROUTED, WEIGHTS, "".join(CAP), SUPP_NEW, LIM_NEW] + \
            ["".join(r) for r in T]:
        for w in BANNED:
            assert w not in t, (w, t[:40])
    text1 = "\n".join(L.ptext(m.group(0)) for m in PARA.finditer(d.x))
    caps = re.findall(r"جدول \(۴-([۰-۹]+)\) ", "\n".join(
        L.ptext(m.group(0)) for m in PARA.finditer(d.x) if "CaptionforTables" in m.group(0)))
    assert caps == [str(k).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")) for k in range(1, len(caps) + 1)], caps
    assert "جدول (۴-۱۵)" in text1 and text1.count("جدول (۴-۱۱)") == 2
    assert d.x.count("<w:tbl>") == x0.count("<w:tbl>") + 1
    for tag in ("<w:footnoteReference", "fldChar", "instrText", "<w:drawing", "<m:oMath"):
        assert x0.count(tag) == d.x.count(tag), tag
    bs = lambda xx: re.findall(r'<w:bookmarkStart w:id="(\d+)" w:name="([^"]+)"', xx)  # noqa: E731
    assert bs(x0) == bs(d.x)
    cites = lambda s: sorted(set(re.findall(r"\[[۰-۹]+\]", s)))  # noqa: E731
    assert cites(text0) == cites(text1)
    d.doc.write_text(d.x, encoding="utf-8")
    d.fnx.write_text(d.fx, encoding="utf-8")
    print(f"{which}: done; tables in chapter 4: {len(caps)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
