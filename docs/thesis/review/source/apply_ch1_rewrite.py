# -*- coding: utf-8 -*-
"""Rewrite of chapter 1, section by section (d323 onwards; main thesis only).

    python apply_ch1_rewrite.py <unpacked docx dir> <section, e.g. ۱-۱>

SECTIONS[section] = [(start of the current paragraph, new paragraph), ...]; the texts are the approved ones in
review/requests.md.  Run preview_docx.py and tocfix_v2.py pages afterwards.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apply_requests_d161 as L  # noqa: E402
from apply_requests_d179_d190 import Doc, body_para  # noqa: E402
import re  # noqa: E402

NB = "\u00a0"
PPR = '<w:pPr><w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>'
SECTIONS = {
    "۱-۱": [  # d323
        ("بیشتر انتشار گازهای گلخانه‌ای جهان به شهرها نسبت داده می‌شود (بخش",
         "بیشتر انتشار گازهای گلخانه‌ای جهان به شهرها نسبت داده می‌شود [۱]؛ از این رو، سیاست‌های شهری در کاهش ردپای کربن "
         "نقش مهمی دارند. این سیاست‌ها، از محدودیت تردد تا کاهش مصرف انرژی ساختمان‌ها، در سطح منطقه و محله اجرا می‌شوند. "
         "بنابراین، مدیریت شهری پیش از اجرای هر سیاست باید به دو پرسش پاسخ دهد: انتشار در کجای شهر متمرکز است و آن سیاست "
         "چقدر اثر خواهد داشت. تهران به دلیل جمعیت زیاد، ترافیک سنگین، مصرف زیاد گاز طبیعی در ساختمان‌ها و سابقه طولانی "
         "طرح‌های محدودیت تردد، به پاسخ هر دو پرسش نیاز دارد."),
        ("این پژوهش در حوزه شهر هوشمند و مدل‌سازی داده‌محور",
         "این پژوهش برای پاسخ به این دو پرسش، چارچوبی در حوزه شهر هوشمند برای تهران ارائه می‌دهد که از سه لایه داده، "
         "پیش‌بینی و تصمیم تشکیل شده است. لایه داده، داده‌های ناهمگن ترافیک، انرژی و آلودگی را روی یک شبکه مکانی یکپارچه "
         "می‌کند و با آن‌ها سیاهه انتشار و مدل ترافیک شهر را می‌سازد. احتراق سوخت منبع اصلی انتشار CO₂ شهر است و لایه "
         "پیش‌بینی، با همجوشی این داده‌ها و شبکه‌های عصبی گراف، محل تمرکز آن را شناسایی می‌کند. لایه تصمیم، سیاست‌های "
         "محدودیت تردد را پیش از اجرا در یک شبیه‌ساز می‌سنجد و با یادگیری تقویتی، شدت محدودیت هر روز را تعیین می‌کند."),
    ],
}


def main(folder, section):
    d = Doc(Path(folder))
    for start, new in SECTIONS[section]:
        m = d.find(start)
        assert not re.search("footnoteReference|bookmark|sectPr|fldChar|<w:drawing", m.group(0)), start
        d.x = d.x[:m.start()] + body_para(PPR, new.replace(" [", NB + "["), d) + d.x[m.end():]
        print("replaced:", L.ptext(m.group(0))[:50])
    (Path(folder) / "word/document.xml").write_text(d.x, encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
