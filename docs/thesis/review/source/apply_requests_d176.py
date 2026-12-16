# -*- coding: utf-8 -*-
"""Request d176 (26 Azar 1405): the one-day announcement lag test of the RQ3 agent (docs/analysis/rq3_lag).

    python apply_requests_d176.py <unpacked main thesis> main
    python apply_requests_d176.py <unpacked full ch3-4 copy (RQ1-RQ4)> full

The RQ1-RQ2 review copy is not changed (the author's wish).

What changes:
  1. section 3-4-16, paragraph «مشاهده»: «صبح همان روز» becomes «پیش از آغاز همان روز» (main and full);
  2. section 4-2-9: a new paragraph «آزمون اعلام روز قبل» after «آزمون تطبیق‌پذیری» (main and full), with the numbers
     of docs/analysis/rq3_lag/lag_eval.csv;
  3. section 5-4, paragraph «شبیه‌ساز»: two sentences after the sentence on the exposure term (main only; the full copy
     has no chapter 5).
Checks: every number of the document before the change is still there, in the same order; the only new numbers are
those of the new texts; house style of the new texts. The script refuses a file that already has d176.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

PARA = re.compile(r"<w:p\b(?:(?!<w:p\b).)*?</w:p>", re.S)
TEXT = re.compile(r"<w:t(?: [^>]*)?>([^<]*)</w:t>")
NUM = re.compile(r"[0-9۰-۹]+(?:[٫.][0-9۰-۹]+)?")
L = "\u200e"                                 # LRM before a signed number

OBS_OLD = "همان چیزی را می‌بیند که یک مدیر شهری صبح همان روز می‌داند"
OBS_NEW = "همان چیزی را می‌بیند که یک مدیر شهری پیش از آغاز همان روز می‌داند"

LAG_HEAD = "آزمون اعلام روز قبل."
LAG_BODY = (
    " در اجرا، محدودیت هر روز باید عصر روز قبل اعلام شود، نه صبح همان روز. این آزمون پس از اجرای اصلی و بدون "
    "آموزش دوباره انجام شد. همان شش عامل روی همان ۳۰ دوره، با اطلاعاتی ارزیابی شدند که عصر روز قبل در دسترس است. "
    "در حالت نخست، پیش‌بینی هوای فردا در دسترس است و تنها پیامدهای روز قبل یک روز کهنه‌ترند. در این حالت برتری "
    f"عامل تغییر نکرد ({L}+۱٫۴۲ و {L}+۰٫۷۷). در حالت دوم، پیش‌بینی هوا در دسترس نیست و هوای فردا همان هوای امروز "
    f"فرض می‌شود. در این حالت برتری در انتقال ۱۴۰۲ به ۱۴۰۳ به {L}+۱٫۳۳ ({L}+۱٫۳۱ تا {L}+۱٫۳۴) و در انتقال ۱۴۰۳ "
    f"به ۱۴۰۲ به {L}+۰٫۶۶ ({L}+۰٫۶۴ تا {L}+۰٫۶۸) رسید، یعنی ۹۴ و ۸۶ درصد برتری اصلی. هر سه بذر نیز در هر دو "
    "انتقال بهتر از قاعده پایه ماندند. پس اعلام روز قبل برتری عامل را از میان نمی‌برد و تنها بخش کوچکی از آن به "
    "پیش‌بینی هوا وابسته است.")
NEW_NUMS = ["۳۰", "۱٫۴۲", "۰٫۷۷", "۱۴۰۲", "۱۴۰۳", "۱٫۳۳", "۱٫۳۱", "۱٫۳۴", "۱۴۰۳", "۱۴۰۲", "۰٫۶۶", "۰٫۶۴",
            "۰٫۶۸", "۹۴", "۸۶"]

LIM_AFTER = "اندازه آن به این تقریب‌ها و به وزن مواجهه در پاداش وابسته است."
LIM_ADD = (" عامل به‌جای پیش‌بینی هوا، هوای مشاهده‌شده را می‌بیند. خطای پیش‌بینی واقعی تنها در آزمون اعلام روز قبل و "
           "به‌صورت حدی بدبینانه سنجیده شد (بخش ۴-۲-۹). این آزمون پس از اجرای اصلی انجام شد و عامل‌ها با اطلاعات "
           "روز قبل دوباره آموزش ندیدند.")
LIM_NUMS = ["۴", "۲", "۹"]

BANNED = ["مانند", "برای نمونه", "مثلا", "مثلاً", "از جمله", "می‌گردد", "گردید", "از آنجا که", "تأ"]


def ptext(p: str) -> str:
    return "".join(TEXT.findall(p))


def nums(x: str) -> list[str]:
    return [n for p in PARA.findall(x) for n in NUM.findall(ptext(p))]


def one(x: str, s: str) -> None:
    if x.count(s) != 1:
        sys.exit(f"expected exactly one {s[:40]!r}, found {x.count(s)}")


def main(folder: str, kind: str) -> None:
    doc = Path(folder) / "word" / "document.xml"
    x = doc.read_text(encoding="utf-8")
    if LAG_HEAD in x:
        sys.exit("this file already has d176")
    before = nums(x)

    # 1. section 3-4-16
    one(x, OBS_OLD)
    x = x.replace(OBS_OLD, OBS_NEW)

    # 2. section 4-2-9: a copy of the adaptivity paragraph (bold lead-in run, plain body run) with the new text
    adapt = [p for p in PARA.findall(x) if ptext(p).startswith("آزمون تطبیق‌پذیری.")]
    if len(adapt) != 1:
        sys.exit(f"adaptivity paragraph: {len(adapt)} found")
    a = adapt[0]
    runs = re.findall(r"<w:r>.*?</w:r>", a, re.S)
    if len(runs) != 2 or "<w:b/>" not in runs[0] or "<w:b/>" in runs[1]:
        sys.exit("adaptivity paragraph: unexpected runs")
    new = a.replace(runs[1], re.sub(r"(<w:t xml:space=\"preserve\">)[^<]*(</w:t>)",
                                    lambda m: m.group(1) + escape(LAG_BODY) + m.group(2), runs[1]))
    new = new.replace("<w:t>آزمون تطبیق‌پذیری.</w:t>", f"<w:t>{LAG_HEAD}</w:t>")
    if ptext(new) != LAG_HEAD + LAG_BODY:
        sys.exit("new paragraph: text mismatch")
    one(x, a)
    x = x.replace(a, a + new)
    added = list(NEW_NUMS)

    # 3. section 5-4 (main only)
    if kind == "main":
        one(x, LIM_AFTER)
        x = x.replace(LIM_AFTER, LIM_AFTER + escape(LIM_ADD))
        added += LIM_NUMS
    elif LIM_AFTER in x:
        sys.exit("the full copy should have no chapter 5")

    # checks
    after = nums(x)
    rest = list(after)
    for n in added:                                   # remove the new numbers once each
        if n not in rest:
            sys.exit(f"new number {n} not found")
    it = iter(after)
    if not all(any(n == m for m in it) for n in before):
        sys.exit("an old number is missing or out of order")
    if len(after) != len(before) + len(added):
        sys.exit(f"numbers: {len(before)} before, {len(after)} after, {len(added)} added")
    for t in [OBS_NEW, LAG_HEAD + LAG_BODY] + ([LIM_ADD] if kind == "main" else []):
        bad = [b for b in BANNED if b in t]
        if bad:
            sys.exit(f"house style: {bad}")
        if re.search(r"(?<![\u200e۰-۹])[+−-][۰-۹]", t):
            sys.exit("signed number without LRM")
    doc.write_text(x, encoding="utf-8")
    print(f"d176 applied ({kind}): numbers {len(before)} -> {len(after)}")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[2] not in ("main", "full"):
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
