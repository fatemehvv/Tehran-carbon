# -*- coding: utf-8 -*-
"""Request د۱۷۰ of the review (docs/thesis/review/requests.md): «ولی» and «پس» inside sentences of chapters 1 and 2,
and Gemini's notes on chapter 2 after d169.

- «ولی» inside a sentence becomes «اما»; «پس» after «؛» becomes «از این رو،», «در نتیجه،» or «بنابراین». «پس از»
  is left alone, and so are chapters 3 to 5 (the author's choice in d168).
- 2-3-5: the year comes after «دو و همکاران», so «دو» is not read as a number (reference [۳۲], 2026).
- 2-4: four of the eight «در کارهای مرورشده» become «در این مرور», «در پژوهش‌های مرورشده» or
  «در پژوهش‌های بررسی‌شده». «در مطالعات پیشین», which Gemini also offered, is not used: it would make a claim
  about all earlier work.

    python apply_requests_d170.py <unpacked main thesis> main

Chapters 1 and 2 are only in the main thesis. EDITS work as in d168: each old text occurs once, in one body
paragraph; the only number added is the year in 2-3-5.
"""
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply_requests_d163 as P  # noqa: E402

A, L = P.A, P.L

# (label, old, new, numbers added)
EDITS = [
    # chapter 1
    ("1-2 p1 a", "الگویی یک‌کیلومتری دارد، ولی این الگو", "الگویی یک‌کیلومتری دارد، اما این الگو", ()),
    ("1-2 p1 b", "جای احتراق را نشان می‌دهد؛ ولی الگوی آن", "جای احتراق را نشان می‌دهد؛ اما الگوی آن", ()),
    ("1-2 p2", "(بخش ۲-۳-۴)، ولی روشن نیست", "(بخش ۲-۳-۴)، اما روشن نیست", ()),
    ("1-2 p3", "(بخش ۲-۳-۸)، ولی روشن نیست", "(بخش ۲-۳-۸)، اما روشن نیست", ()),
    ("1-3", "نتایج اصلی افزوده شدند؛ پس این یافته اکتشافی است",
     "نتایج اصلی افزوده شدند؛ در نتیجه، این یافته اکتشافی است", ()),
    ("1-7", "در سیاهه و پیش‌بینی هستند، ولی لایه تصمیم", "در سیاهه و پیش‌بینی هستند، اما لایه تصمیم", ()),
    ("1-8", "افزوده شدند؛ پس یافته شعاع دید اکتشافی است",
     "افزوده شدند؛ از این رو، یافته شعاع دید اکتشافی است", ()),
    # chapter 2
    ("2-2 co-emission a", "در دمای بالا پدید می‌آیند، ولی عمرشان", "در دمای بالا پدید می‌آیند، اما عمرشان", ()),
    ("2-2 co-emission b", "در حد چند ساعت است؛ پس ستون آن", "در حد چند ساعت است؛ از این رو، ستون آن", ()),
    ("2-3-2 a", "درصد بود، ولی در مقیاس یک کیلومتر", "درصد بود، اما در مقیاس یک کیلومتر", ()),
    ("2-3-2 b", "یکسان نبود؛ پس کاهش آلودگی", "یکسان نبود؛ بنابراین کاهش آلودگی", ()),
    ("2-3-3", "ادیاک یا دارت؛ پس مدل در بهترین حالت", "ادیاک یا دارت؛ در نتیجه، مدل در بهترین حالت", ()),
    ("2-3-5", "و همکاران هم دیدند که شبکه‌های گراف بی‌فیزیک",
     "و همکاران (۲۰۲۶) هم دیدند که شبکه‌های گراف بی‌فیزیک", ("۲۰۲۶",)),
    ("2-3-6", "، ولی خوش‌بینی تقسیم تصادفی", "، اما خوش‌بینی تقسیم تصادفی", ()),
    ("2-3-7", "۱۱ درصد بالا رفت، ولی اثر بر کیفیت هوا", "۱۱ درصد بالا رفت، اما اثر بر کیفیت هوا", ()),
    ("2-3-9 a", "کنترل‌گری خوب ولی ناکامل", "کنترل‌گری خوب اما ناکامل", ()),
    ("2-3-9 b", "، ولی در کارهای مرورشده گزینه‌های سیاست ترافیک",
     "، اما در کارهای مرورشده گزینه‌های سیاست ترافیک", ()),
    ("2-4 third", "پیش از دیدن نتایج، در کارهای مرورشده دیده نشد", "پیش از دیدن نتایج، در این مرور دیده نشد", ()),
    ("2-4 fifth a", "؛ ولی عاملی که از بهترین سیاست", "؛ اما عاملی که از بهترین سیاست", ()),
    ("2-4 fifth b", "، در کارهای مرورشده دیده نشد. چنین عاملی", "، در پژوهش‌های مرورشده دیده نشد. چنین عاملی", ()),
    ("2-4 sixth", "انتخاب سیاست هم در کارهای مرورشده اندازه‌گیری نشده است",
     "انتخاب سیاست هم در پژوهش‌های بررسی‌شده اندازه‌گیری نشده است", ()),
    ("2-4 closing", "پیوندی که در کارهای مرورشده شهر هوشمند", "پیوندی که در پژوهش‌های مرورشده شهر هوشمند", ()),
]


def main():
    D, which = Path(sys.argv[1]), sys.argv[2]
    assert which == "main", "chapters 1 and 2 are only in the main thesis"
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    fnt = L.footnotes((D / "word/footnotes.xml").read_text(encoding="utf-8"))
    paras = [(a, b, L.ptext(x[a:b])) for a, b in P.body_paragraphs(x)]
    done = [e[0] for e in EDITS if not any(e[1] in t for _, _, t in paras)]
    assert not done, ("d170 is already applied or the text is not there", done)
    changed = {}
    for label, old, new, added in EDITS:
        hits = [(a, b) for a, b, t in paras if old in t]
        assert len(hits) == 1, (label, len(hits))
        a, b = hits[0]
        pcs = changed[(a, b)][0] if (a, b) in changed else L.pieces(x[a:b], fnt)
        cur = changed[(a, b)][1] if (a, b) in changed else L.markup(pcs)
        assert cur.count(old) == 1, label
        nxt = cur.replace(old, new)
        more = Counter(L.NUM.findall(L.SECREF.sub(" ", new))) - Counter(L.NUM.findall(L.SECREF.sub(" ", old)))
        assert more == Counter(added), (label, dict(more))
        A.check(cur, nxt, label, added)
        changed[(a, b)] = (pcs, nxt)
    for (a, b), (pcs, new) in sorted(changed.items(), reverse=True):
        x = x[:a] + L.rebuild(x[a:b], pcs, new, (a, b)) + x[b:]
    DOC.write_text(x, encoding="utf-8")
    print("d170:", len(EDITS), "edits in", len(changed), "paragraphs")


if __name__ == "__main__":
    main()
