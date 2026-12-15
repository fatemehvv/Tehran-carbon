# -*- coding: utf-8 -*-
"""Request d174: the number of bootstrap resamples of the daily design in 3-4-18.

    python apply_requests_d174.py <unpacked docx>

3-4-18 said that every 95 % interval used 2000 bootstrap resamples. The daily design (RQ2b, table 4-7, H2b) used 500:
its experiments inherit `eval: {bootstrap: {n: 500}}` from rq2d_mlp_v1 in configs/config.yaml, the hypothesis test
takes the candidate's setting (evaluation/hypotheses.py), and docs/preregistration_rq2b_daily.md says 500. A short
parenthesis is added after "2000 resamples". The same sentence is in the main thesis and in the full RQ1-RQ4 file; the
RQ1-RQ2 review file is not touched (the author's wish).
"""
import re
import sys
from pathlib import Path

D = Path(sys.argv[1])
doc = D / "word" / "document.xml"
x = doc.read_text(encoding="utf-8")

OLD = "۲۰۰۰ تکرار محاسبه شدند"
ADD = " (در طرح روزانه، به دلیل هزینه محاسبه، ۵۰۰ تکرار)"
NEW = "۲۰۰۰ تکرار" + ADD + " محاسبه شدند"

assert NEW not in x, "d174 is already in this file"
assert x.count(OLD) == 1, x.count(OLD)


def paragraphs(xml):
    return [re.sub(r"<[^>]+>", "", p) for p in re.findall(r"<w:p[ >].*?</w:p>", xml, flags=re.S)]


before = paragraphs(x)
y = x.replace(OLD, NEW)
after = paragraphs(y)

# only one paragraph changes, and only by the parenthesis
assert len(before) == len(after)
diff = [(a, b) for a, b in zip(before, after) if a != b]
assert len(diff) == 1, len(diff)
a, b = diff[0]
assert b == a.replace(OLD, NEW) and "بوت‌استرپ" in a, "unexpected change"
# the only new number is 500
num = lambda s: re.findall(r"[۰-۹][۰-۹٫]*", s)
assert sorted(num(b)) == sorted(num(a) + ["۵۰۰"]), (num(a), num(b))
# markup untouched: same tags in the same order
tags = lambda s: re.findall(r"<[^>]+>", s)
assert tags(x) == tags(y)

doc.write_text(y, encoding="utf-8")
print("d174 applied:", b[b.find("بازه‌های اطمینان"):b.find("محاسبه شدند") + 12])
