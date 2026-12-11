# -*- coding: utf-8 -*-
"""Request d150 (review/requests.md): the last «هم‌سطح» (4-2-12) and «هم‌ارز» (5-4) become «عملاً برابر».

  python apply_requests_d150.py <unpacked docx dir>

Main thesis: both; RQ1-RQ2 review copy: 4-2-12 only (it has no chapter 5). The full ch3-4 file is rebuilt with
build_full_ch34.py. Then tocfix_v2.py structure, the preview and tocfix_v2.py pages, as usual.
"""
import sys
from pathlib import Path

PAIRS = [("عملکرد آن هم‌سطح بهترین تک‌حوزه بود", "عملکرد آن عملاً برابر با بهترین تک‌حوزه بود"),
         ("به جای «هم‌ارز»", "به جای «عملاً برابر»")]
doc = Path(sys.argv[1]) / "word" / "document.xml"
s = doc.read_text(encoding="utf-8")
done = 0
for old, new in PAIRS:
    n = s.count(old)
    assert n <= 1, (old, n)
    if n:
        s = s.replace(old, new)
        done += 1
assert "هم‌سطح" not in s and "هم‌ارز" not in s
doc.write_text(s, encoding="utf-8")
print("d150:", done, "replacement(s)")
