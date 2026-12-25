# -*- coding: utf-8 -*-
"""Request d321: remove section cross-references («بخش ۳-۴-۱۴») from chapters 2 to 5 and the appendices.

    python apply_requests_d321.py <unpacked docx dir> [report.txt]

Kept: tables, figures, equations, appendices, all [n] citations, and the few section numbers in KEEP.
A claim whose only support was a pointer to chapter 2 gets the citation itself.
Chapter 1 is left for its own rewrite.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "v2_source"))
from docxutil import body_elems, ptext  # noqa: E402

NB = "\u00a0"
NUM = "[۰-۹]+(?:-[۰-۹]+)+"
PAREN = re.compile(rf"[ {NB}]?\(بخش(?:‌های)?[ {NB}]{NUM}(?:(?:،| و| تا)[ {NB}]{NUM})*\)")
KEEP = ["مدل‌ها ساخته شدند (بخش ۳-۴-۱۸)", "آزمون‌پذیر فرضیه‌ها (بخش ۱-۵)"]
RULE, RULE_AGAIN = "طبق قاعده بخش ۳-۴-۱۸", "طبق همان قاعده"  # the first mention keeps the number
# (old, new, how many times in the main thesis)
PAIRS = [
    # chapter 2
    ("؛ پژوهش‌های این حوزه در بخش ۲-۳-۶ مرور می‌شوند.", ".", 1),
    ("در کاربرد چراغ راهنمایی در بخش ۲-۳-۸، عامل", "در کاربرد چراغ راهنمایی، عامل", 1),
    (" در بخش ۲-۳-۲ و نقشه تلفیقی", " و نقشه تلفیقی", 1),
    (" در بخش ۲-۳-۴ مرور شدند.", " پیش‌تر مرور شدند.", 1),
    (" در بخش ۲-۳-۷ آمد.", " هم پیش‌تر آمد.", 1),
    (" هم در بخش‌های ۲-۳-۸ و ۲-۳-۹ آمد.", " نیز مرور شد.", 1),
    # chapter 3
    ("محل منابع احتراق است (بخش ۲-۳-۱)", f"محل منابع احتراق است{NB}[۱۳]، [۴]", 1),
    ("خطای محلی دارد (بخش ۲-۳-۲)", f"خطای محلی دارد{NB}[۱۷]", 1),
    ("هنوز رقیبی جدی‌اند (بخش ۲-۳-۴)", f"هنوز رقیبی جدی‌اند{NB}[۳۲]", 1),
    ("طراحی شده است (بخش ۲-۲)", f"طراحی شده است{NB}[۹]", 1),
    ("رقابت می‌کنند (بخش ۲-۳-۹)", f"رقابت می‌کنند{NB}[۵۸]", 1),
    ("یکی نیست (بخش ۴-۲-۲)", "یکی نیست (جدول ۴-۲)", 1),
    (" ارزیابی روی ۱۴۰۴ در بخش ۳-۴-۱۳ آمده است.", "", 1),
    (" افزوده شد و نتیجه آن در بخش ۴-۲-۸ آمده است.", " افزوده شد.", 1),
    ("سهم جمعیت ساکن در کانون‌های آلودگی، از این الگو با تعریف بخش ۳-۴-۱۱ به دست می‌آید",
     "سهم جمعیت ساکن در سلول‌های بالاتر از آستانه کانون پیش از مداخله، از این الگو به دست می‌آید", 1),
    ("؛ مقایسه ۱۴۰۴ در بخش ۳-۴-۱۳ آمده است.", ".", 1),
    ("دیگر محدودیت‌ها در بخش ۵-۴ آمده‌اند", "دیگر محدودیت‌ها در فصل پنجم آمده‌اند", 1),
    # chapter 4
    ("ادیاک و ادگار (بخش ۲-۳-۲)", f"ادیاک و ادگار{NB}[۱۶]، [۱۸]", 1),
    ("در بخش ۴-۲-۸ بررسی می‌شود", "در بخش بعد بررسی می‌شود", 1),
    ("همجوشی دروازه‌ای سازگار است (بخش ۲-۳-۴)", f"همجوشی دروازه‌ای سازگار است{NB}[۲۶]", 1),
    ("وابسته به باد سازگار است (بخش ۲-۳-۴)", f"وابسته به باد سازگار است{NB}[۲۹]، [۳۰]", 1),
    # chapter 5
    ("سه دلیل این نتیجه در بخش ۴-۳-۱ آمده است.", "این نتیجه سه دلیل دارد.", 1),
    ("(پیوست ب و بخش ۴-۲-۸)", "(پیوست ب)", 1),
    ("آزمون هر دو روی سالی کاملا تازه در بخش ۵-۵ پیشنهاد شده است",
     "آزمون هر دو روی سالی کاملا تازه یکی از پیشنهادهای این پژوهش است", 1),
]


def main(folder, report=None):
    doc = Path(folder) / "word/document.xml"
    x = doc.read_text(encoding="utf-8")
    seen, out, log, last, ch, rules = [0] * len(PAIRS), [], [], 0, "0", 0
    for a, b, tag in body_elems(x):
        raw = x[a:b]
        text = ptext(raw).strip()
        toc = re.search(r'w:val="(?:TOC|toc)|TableofFigures', raw[:600])
        if tag == "p" and not toc:
            m = re.match(r"([۱-۵])-[۰-۹]+(?:-[۰-۹]+)*- ", text)
            if m and len(text) < 120:
                ch = m.group(1)
            elif text.startswith("پیوست الف:"):
                ch = "A"
            elif text == "مراجع":
                ch = "R"
        if toc or ch in "0۱R":
            continue
        new = raw
        for i, (old, rep, _) in enumerate(PAIRS):
            n = new.count(old)
            seen[i] += n
            new = new.replace(old, rep)
        if RULE in new:
            rules += 1
            new = new if rules == 1 else new.replace(RULE, RULE_AGAIN)
        for i, k in enumerate(KEEP):
            new = new.replace(k, k.replace("(", f"@{i}@"))
        new = PAREN.sub("", new)
        for i in range(len(KEEP)):
            new = new.replace(f"@{i}@", "(")
        if new != raw:
            log.append((ch, text, ptext(new).strip()))
            out += [x[last:a], new]
            last = b
    out.append(x[last:])
    y = "".join(out)
    doc.write_text(y, encoding="utf-8")
    missing = [p[0] for p, n in zip(PAIRS, seen) if n != p[2]]
    print(folder, "elements changed:", len(log), "| pairs not at their expected count:", missing)
    if report:
        Path(report).write_text("\n".join(f"{c}\n- {o}\n+ {n}\n" for c, o, n in log), encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
