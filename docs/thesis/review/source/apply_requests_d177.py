# -*- coding: utf-8 -*-
"""Request d177 (applied 5 Dey 1405): the dashboard shows the 29 policies of the test year 1403, not 62 scenarios.

    python apply_requests_d177.py <unpacked docx dir>

1-4-2 (main thesis only) and the last paragraph of 4-3-5 (main thesis, full ch3-4 copy, ch3-5 copy).
29 = 28 static policies (no action included) + the agent; the number of 3-4-17 and 4-2-10.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "v2_source"))
from docxutil import ptext  # noqa: E402

PAIRS = [("داشبوردی که نتایج ۶۲ سناریو را به‌صورت تعاملی نشان می‌دهد",
          "داشبوردی که نتایج ۲۹ سیاست را برای سال ۱۴۰۳ به‌صورت تعاملی نشان می‌دهد"),
         ("نتایج شبیه‌ساز را برای ۶۲ سناریو به‌صورت تعاملی نشان می‌دهد",
          "نتایج شبیه‌ساز را برای ۲۹ سیاست در سال ۱۴۰۳ به‌صورت تعاملی نشان می‌دهد")]
doc = Path(sys.argv[1]) / "word/document.xml"
x = doc.read_text(encoding="utf-8")
done = 0
for old, new in PAIRS:
    n = x.count(old)
    assert n <= 1, (old, n)
    x, done = x.replace(old, new), done + n
assert "۶۲ سناریو" not in ptext(x), "the old number is split over runs"
doc.write_text(x, encoding="utf-8")
print(sys.argv[1], "sentences changed:", done)
