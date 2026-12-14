# -*- coding: utf-8 -*-
"""Request د۱۶۳ of the review (docs/thesis/review/requests.md): two points of chapter 4 made exact.

    python apply_requests_d163.py <unpacked main thesis> main
    python apply_requests_d163.py <unpacked full ch3-4 copy (RQ1-RQ4)> full

The RQ1-RQ2 review copy is not changed (the author's wish).

1. The agent's settings were chosen on the tuning episodes of 1402 alone (docs/design_rq3_residual.md). So the transfer
   1402 -> 1403 is fully independent, and the transfer 1403 -> 1402 is not: its test year is the year the settings were
   chosen on. Sections 4-3-4, 1 and 5 now say so, in place of «the test year was used in no choice».
2. Section 4-2-9: the months in which the agent restricts less, as much as and more than its base rule (from the
   restriction days of each month in runs/20261203-105445_rq3_daily_residual_v1_5782ec/preds).

Each edit replaces a text that occurs once, in one paragraph; the paragraph is rebuilt as in d161 (its footnotes and
fields kept). Numbers, citations, fields and bold labels are checked; an edit may add only the years 1402 and 1403.
Chapters 1 and 5 are only in the main thesis.
"""
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply_requests_d162 as A  # noqa: E402  (also lets d161's helpers read the run formats of chapter 4)

L = A.L
YEARS = {"۱۴۰۲", "۱۴۰۳"}

EDITS = [
    ("4-2-9", "both",
     "عامل به‌طور میانگین در بهار و تابستان کمتر از قاعده پایه محدود کرد و در آذر تا بهمن، که آلودگی بیشتر است، بیشتر.",
     "عامل به‌طور میانگین از فروردین تا مهر کمتر از قاعده پایه محدود کرد، در آبان تقریباً به همان اندازه و در آذر "
     "تا بهمن، که آلودگی بیشتر است، بیشتر."),
    ("4-3-4 a", "both",
     "سازوکار برتری همان بود که بررسی پیش از طرح روی سال آموزش نشان داده بود. آن بررسی نشان داد که روی سال آموزش، "
     "پخش یکنواخت‌تر بودجه سودی ندارد",
     "سازوکار برتری همان بود که بررسی پیش از طرح روی دوره‌های تنظیم سال ۱۴۰۲ نشان داده بود. آن بررسی نشان داد که در "
     "این سال، پخش یکنواخت‌تر بودجه سودی ندارد"),
    ("4-3-4 b", "both",
     "هم‌اندازه بهبودی است که قاعده‌های دستی با پیش‌بینی آلودگی از هوا و فصل روی سال آموزش نشان داده بودند.",
     "هم‌اندازه بهبودی است که قاعده‌های دستی با پیش‌بینی آلودگی از هوا و فصل در همان بررسی نشان داده بودند."),
    ("4-3-4 c", "both",
     "ولی همه تنظیمات آن تنها با سال آموزش انتخاب و پیش از اجرای اصلی ثبت شد و سال آزمون در هیچ انتخابی به کار "
     "نرفت. پس برتری بر سال‌های آزمون معتبر است.",
     "همه تنظیمات آن پیش از اجرای اصلی و تنها با دوره‌های تنظیم سال ۱۴۰۲ انتخاب و ثبت شد (بخش ۳-۴-۱۶). پس در "
     "انتقال ۱۴۰۲ به ۱۴۰۳، سال آزمون در هیچ انتخابی به کار نرفت. ولی در انتقال ۱۴۰۳ به ۱۴۰۲، سال آزمون همان سالی "
     "است که تنظیمات روی آن انتخاب شد. دوره‌های ارزیابی بذرهایی جدا از دوره‌های تنظیم داشتند، ولی هوا و شدت آلودگی "
     "روزانه در هر دو یکی است؛ پس این انتقال کاملاً مستقل نیست. برتری در انتقال مستقل بزرگ‌تر هم بود (بخش ۴-۲-۹)؛ "
     "پس این نکته آن برتری را سست نمی‌کند."),
    ("1", "main",
     "و تنها با سال آموزش انتخاب شد.",
     "و تنها با سال ۱۴۰۲ انتخاب شد."),
    ("5", "main",
     "طرح نهایی عامل پس از دیدن نتایج نسخه‌های پیشین انتخاب شد؛ هرچند تنظیمات آن تنها با سال آموزش انتخاب شدند، "
     "این طرح روی سالی کاملاً تازه آزموده نشده است.",
     "طرح نهایی عامل پس از دیدن نتایج نسخه‌های پیشین انتخاب شد. تنظیمات آن تنها با سال ۱۴۰۲ انتخاب شدند؛ پس تنها "
     "انتقال ۱۴۰۲ به ۱۴۰۳ کاملاً مستقل است و این طرح روی سالی کاملاً تازه آزموده نشده است."),
]


def body_paragraphs(x):
    """(start, end) of every paragraph outside tables and the tables of contents"""
    for m in L.ITEM.finditer(x):
        g = m.group(0)
        if g.startswith("<w:tbl>"):
            continue
        st = re.search(r'w:pStyle w:val="([^"]+)"', g[:800])
        st = st.group(1) if st else ""
        if st.startswith("TOC") or st == "TableofFigures":
            continue
        yield m.start(), m.end()


def main():
    D, which = Path(sys.argv[1]), sys.argv[2]
    assert which in ("main", "full"), which
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    fnt = L.footnotes((D / "word/footnotes.xml").read_text(encoding="utf-8"))
    paras = [(a, b, L.ptext(x[a:b])) for a, b in body_paragraphs(x)]
    todo = [e for e in EDITS if e[1] == "both" or e[1] == which]
    done = [e for e in todo if any(e[3] in t for _, _, t in paras)]
    assert not done, ("d163 is already applied", [e[0] for e in done])
    changed = {}
    for label, _, old, new in todo:
        hits = [(a, b) for a, b, t in paras if old in t]
        assert len(hits) == 1, (label, "paragraphs with the old text", len(hits))
        a, b = hits[0]
        p = x[a:b]
        pcs = L.pieces(p, fnt)
        cur = changed[(a, b)][1] if (a, b) in changed else L.markup(pcs)
        assert cur.count(old) == 1, (label, "the old text is not plain in the paragraph")
        nxt = cur.replace(old, new)
        added = Counter(L.NUM.findall(L.SECREF.sub(" ", new))) - Counter(L.NUM.findall(L.SECREF.sub(" ", old)))
        assert set(added) <= YEARS, (label, "added numbers", dict(added))
        A.check(cur, nxt, label, list(added.elements()))
        changed[(a, b)] = (pcs, nxt)
    for (a, b), (pcs, new) in sorted(changed.items(), reverse=True):
        x = x[:a] + L.rebuild(x[a:b], pcs, new, (a, b)) + x[b:]
    DOC.write_text(x, encoding="utf-8")
    print("d163:", len(todo), "edits in", len(changed), "paragraphs of", which)


if __name__ == "__main__":
    main()
