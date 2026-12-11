# -*- coding: utf-8 -*-
"""Request d141 (review/requests.md): drop the 1404 weather harmonisation sentences in 3-4-2.

  python apply_requests_d141.py <unpacked docx dir>

Works on the main thesis and on the RQ1-RQ2 review copy (the paragraph is one run in both). Then tocfix_v2.py
structure, the LibreOffice preview and tocfix_v2.py pages, as usual.
"""
import sys
from pathlib import Path

KEEP = "برای طرح روزانه، مؤلفه‌های شرقی و شمالی باد در ساعت ۱۰ به وقت جهانی، یعنی نزدیک زمان گذر ماهواره، از میانگین کادر مطالعه گرفته شدند."
DROP = (" داده‌های هواشناسی سال ۱۴۰۴ نیز از ارا۵–لند استخراج شدند، اما محدوده میانگین‌گیری با سال‌های قبل متفاوت بود."
        " برای اینکه مقادیر قابل مقایسه باشند، داده‌های حاصل از دو روش استخراج در روزهای مشترک سال‌های ۱۴۰۲ و ۱۴۰۳ مقایسه شدند."
        " همبستگی بین دو سری داده برای دما ۰٫۹۹۹ و برای باد ۰٫۸۵ بود."
        " سپس برای هر متغیر، یک رابطه خطی بر اساس داده‌های همان روزها به دست آمد و با استفاده از آن، مقادیر سال ۱۴۰۴ به مقیاس سال‌های قبل تبدیل شدند.")

doc = Path(sys.argv[1]) / "word" / "document.xml"
s = doc.read_text(encoding="utf-8")
old = KEEP + DROP + "</w:t>"
if s.count(old) != 1:
    assert KEEP + "</w:t>" in s and DROP not in s, "paragraph not found"
    print("d141: already applied")
    sys.exit(0)
s = s.replace(old, KEEP + "</w:t>")
doc.write_text(s, encoding="utf-8")
print("d141: applied")
