# -*- coding: utf-8 -*-
"""Request د۱۶۶ of the review (docs/thesis/review/requests.md): the last examples («مانند», «از جمله») taken out of
chapters 1 and 2 and of table (4-16), by the decision «بدون مثال» of 14 Azar 1405.

    python apply_requests_d166.py <unpacked main thesis> main
    python apply_requests_d166.py <unpacked full ch3-4 copy (RQ1-RQ4)> full

The RQ1-RQ2 review copy is not changed (the author's wish). Chapters 1 and 2 are only in the main thesis; table
(4-16) is in both files.

EDITS work as in d163: each replaces a text that occurs once, in one body paragraph, and the paragraph is rebuilt
with the tools of d161 (footnotes and fields kept); numbers, citations, footnotes and bold labels are checked, and no
number may be added. TABLE_EDITS replace a text that lies inside one text run of a table cell. Then tocfix_v2.py
structure (and pages).
"""
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply_requests_d163 as P  # noqa: E402

A, L = P.A, P.L

EDITS = [
    ("1-2 a", "main",
     "یا انتشار را با لایه‌های جانشینی مانند روشنایی شبانه پخش می‌کنند،",
     "یا انتشار را با لایه‌ای جانشین پخش می‌کنند (بخش ۲-۳-۲)،"),
    ("1-2 b", "main",
     "در سوی تصمیم، تهران ابزارهایی مانند محدوده طرح ترافیک و محدودیت ورود خودروها را دارد،",
     "در سوی تصمیم، تهران محدوده طرح ترافیک و محدودیت ورود خودروها را در اختیار دارد،"),
    ("1-6", "main",
     "مدل‌های گراف با بهترین مدل‌های سنتی مکانی، از جمله مدل‌هایی با همان شعاع دید، مقایسه شدند.",
     "مدل‌های گراف با بهترین مدل‌های سنتی مکانی مقایسه شدند؛ در یک بررسی تکمیلی، شعاع دید دو گروه هم برابر شد."),
    ("1-10", "main",
     "برآوردی که انتشار را از ضرب مقدار فعالیت، مانند مصرف هر سوخت، در ضریب انتشار آن فعالیت می‌سازد، در برابر "
     "برآوردی که از اندازه‌گیری جوی به دست می‌آید.",
     "برآوردی که انتشار را از ضرب مقدار فعالیت در ضریب انتشار آن فعالیت می‌سازد، در برابر برآوردی که از "
     "اندازه‌گیری جوی به دست می‌آید. در این پژوهش، فعالیت همان مصرف هر سوخت است (بخش ۳-۴-۳)."),
    ("2-1", "main",
     "شهرها برای کاهش ترافیک و آلودگی ابزارهایی مانند محدودیت تردد بر اساس شماره پلاک،",
     "شهرها برای کاهش ترافیک و آلودگی محدودیت تردد بر اساس شماره پلاک،"),
    ("2-2 a", "main",
     "برخی روش‌ها، مانند نمونه‌گیری و تجمیع همسایگان",
     "روش نمونه‌گیری و تجمیع همسایگان"),
    ("2-2 b", "main",
     "، به‌جای یادگرفتن نمایشی جداگانه برای هر گره، تابعی را می‌آموزند که نمایش را از ویژگی‌های گره و همسایگانش "
     "می‌سازد؛ از این رو برای گره‌هایی که در آموزش نبوده‌اند هم پیش‌بینی می‌کنند",
     " به‌جای یادگرفتن نمایشی جداگانه برای هر گره، تابعی را می‌آموزد که نمایش را از ویژگی‌های گره و همسایگانش "
     "می‌سازد؛ از این رو برای گره‌هایی که در آموزش نبوده‌اند هم پیش‌بینی می‌کند"),
    ("2-2 c", "main",
     "اگر منبعی محدود، مانند بودجه سالانه روزهای محدودیت، باید میان گام‌ها تقسیم شود،",
     "اگر منبعی محدود باید میان گام‌ها تقسیم شود،"),
    ("2-2 d", "main",
     "یک هدف بیشینه یا کمینه می‌شود و هدف‌های دیگر به‌صورت قید در نظر گرفته می‌شوند.",
     "یک هدف بیشینه یا کمینه می‌شود و هدف‌های دیگر به‌صورت قید در نظر گرفته می‌شوند. در این پژوهش، بودجه "
     "سالانه روزهای محدودیت چنین منبعی است."),
]

TABLE_EDITS = [
    ("4-16", "both",
     "ابزارهای دائمی مانند سهمیه ورود و قیمت‌گذاری پیمایش‌مبنا،",
     "ابزارهای دائمی، یعنی سهمیه ورود و قیمت‌گذاری پیمایش‌مبنا،"),
]


def main():
    D, which = Path(sys.argv[1]), sys.argv[2]
    assert which in ("main", "full"), which
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    fnt = L.footnotes((D / "word/footnotes.xml").read_text(encoding="utf-8"))
    paras = [(a, b, L.ptext(x[a:b])) for a, b in P.body_paragraphs(x)]
    todo = [e for e in EDITS if e[1] in ("both", which)]
    tdo = [e for e in TABLE_EDITS if e[1] in ("both", which)]
    done = [e[0] for e in tdo if e[3] in x] + [e[0] for e in todo if e[2] not in x and e[3] in x]
    assert not done, ("d166 is already applied", done)
    changed = {}
    for label, _, old, new in todo:
        hits = [(a, b) for a, b, t in paras if old.lstrip("، ") in t]
        assert len(hits) == 1, (label, "paragraphs with the old text", len(hits))
        a, b = hits[0]
        p = x[a:b]
        pcs = L.pieces(p, fnt)
        cur = changed[(a, b)][1] if (a, b) in changed else L.markup(pcs)
        assert cur.count(old) == 1, (label, "the old text is not plain in the paragraph")
        nxt = cur.replace(old, new)
        added = Counter(L.NUM.findall(L.SECREF.sub(" ", new))) - Counter(L.NUM.findall(L.SECREF.sub(" ", old)))
        assert not added, (label, "added numbers", dict(added))
        A.check(cur, nxt, label)
        changed[(a, b)] = (pcs, nxt)
    for (a, b), (pcs, new) in sorted(changed.items(), reverse=True):
        x = x[:a] + L.rebuild(x[a:b], pcs, new, (a, b)) + x[b:]
    for label, _, old, new in tdo:
        assert x.count(old) == 1, (label, x.count(old))
        k = x.index(old)
        before, after = x[x.rfind("<", 0, k):], x[x.find("<", k):]
        assert before.startswith(("<w:t>", "<w:t ")) and after.startswith("</w:t>"), (label, "not in one run")
        x = x.replace(old, new)
    DOC.write_text(x, encoding="utf-8")
    print("d166:", len(todo), "edits in", len(changed), "paragraphs and", len(tdo), "in tables of", which)


if __name__ == "__main__":
    main()
