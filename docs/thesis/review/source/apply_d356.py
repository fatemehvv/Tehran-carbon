"""d356: three numbers of table (2-1) also in the text of chapter 2, and the sentence on Beirle and Wagner in 2-3-1 corrected.

    python3 docs/thesis/review/source/apply_d356.py <unpacked main thesis>
"""
import sys
from pathlib import Path


def z(s):
    return s.replace("~", "\u200c").replace("_", "\u00a0")


TEXT = [
    ("صد شهر را بی~فرض منبع نقطه~ای برآورد کردند_[۱۴].",
     "صد شهر را بی~فرض منبع نقطه~ای برآورد کردند. میانگین طول عمر حدود ۲٫۴ ساعت بود_[۱۴]؛ یعنی NO₂ بیشتر نزدیک منبع خود می~ماند."),
    ("در کارهای مرورشده، انتشار یک منبع یا کل یک شهر برآورد شده است، نه الگوی درون شهر_[۱۴].",
     "بیشتر کارهای مرورشده انتشار یک منبع یا کل یک شهر را برآورد کرده~اند. بیرله و واگنر پخش انتشار را هم برآورد کردند، "
     "ولی در گام~های ده~کیلومتری و در راستای باد_[۱۴]."),
    (" بود. در آزمون انتقال مکانی، جنگل تصادفی", " بود. ضریب تعیین مدل بیش از ۰٫۷۵ بود. در آزمون انتقال مکانی، جنگل تصادفی"),
    (" بود_[۵۴]. عامل آن~ها با یک کنترل~گر بازخوردی",
     " بود_[۵۴]. عامل~های آن~ها زمان سفر کل را تا ۵۰ درصد کم کردند. این عامل~ها با یک کنترل~گر بازخوردی"),
    ("و با الگوی نرخی سنجیده شد که", "و با الگوی نرخی سنجیده شدند که"),
]
p = Path(sys.argv[1]) / "word" / "document.xml"
x = p.read_text(encoding="utf-8")
for old, new in TEXT:
    old, new = z(old), z(new)
    assert x.count(old) == 1, (x.count(old), old)
    x = x.replace(old, new)
p.write_text(x, encoding="utf-8")
print("applied d356")
