# -*- coding: utf-8 -*-
"""Appendix ث (ت before d339), reinforcement learning and policy simulation (d336; main thesis only), after appendix P.

    python apply_appendix_t.py <unpacked docx dir>

Text: review/appendix_t_text.md; figures: source/fig_appendix_t; the work is done by build() of apply_appendix_p.py.
Run tocfix_v2.py structure, preview_docx.py and tocfix_v2.py pages afterwards.
"""
import sys

from apply_appendix_p import build

T = dict(letter="ث", text="appendix_t_text.md", toc_after="ت-۶-",
         after_1_11="پیوست ت مفاهیم یادگیری عمیق و شبکه عصبی گراف را تعریف می‌کند.",
         add_1_11=" پیوست ث مفاهیم یادگیری تقویتی و شبیه‌سازی سیاست را تعریف می‌کند.",
         shrink={1: .8, 3: .95, 4: .9, 5: .9})

if __name__ == "__main__":
    build(sys.argv[1], T)
