# -*- coding: utf-8 -*-
"""Appendix پ, carbon footprint and emission estimate (d337; first of the three new appendices since d339), and scope 3 in 1-10 (d338); main thesis only.

    python apply_appendix_c.py <unpacked docx dir>

Text: review/appendix_c_text.md (its [^n] notes become footnotes, the only place of the sources); figures: source/fig_appendix_c;
the work is done by build() of apply_appendix_p.py.
Run tocfix_v2.py structure, preview_docx.py and tocfix_v2.py pages afterwards.
"""
import sys
from pathlib import Path

from apply_appendix_p import build

C = dict(letter="پ", text="appendix_c_text.md", toc_after="پیوست ب:",
         after_1_11="پیوست ب نسخه پیشین عامل یادگیری تقویتی را می‌آورد.",
         add_1_11=" پیوست پ مفاهیم ردپای کربن و برآورد انتشار را تعریف می‌کند.",
         shrink={1: .85, 2: .8, 3: .95})
SCOPE3 = ("و انتشار نهفته در کالاها و خدمات مصرفی (دامنه سه)",
          "و دیگر انتشارهایی که بیرون از شهر، در نتیجه فعالیت‌های درون آن رخ می‌دهند (دامنه سه)")

if __name__ == "__main__":
    f = Path(sys.argv[1]) / "word/document.xml"
    x = f.read_text(encoding="utf-8")
    assert x.count(SCOPE3[0]) == 1
    f.write_text(x.replace(*SCOPE3), encoding="utf-8")
    build(sys.argv[1], C)
