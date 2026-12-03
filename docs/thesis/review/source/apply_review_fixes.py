# -*- coding: utf-8 -*-
"""Fixes from a full examiner-style review of the thesis after step 14 (rebuild step 15).

  python apply_review_fixes.py <unpacked thesis_v2_chapters_1-5.docx> <H4r_decision.csv>

<H4r_decision.csv> is the recomputed H4r decision (runs/20261203-141259_hypothesis_H4r_6b2e82): a return within 1e-9
of zero no longer counts as a loss, so "no action" (rounding noise of about 1e-15) is not a harmful policy any more.
Run after apply_ch2_residual.py; then tocfix_v2.py structure, the LibreOffice rendering and tocfix_v2.py pages (no
caption or heading changes; one body paragraph is added in 4-2-12, so page numbers can move).

  Chapter 1  aim "applied 1" pointed to 4-2-12 (summary) for the policy scorecard, which is in 4-2-11; the scope
             named the bus lever as a lever of the simulator (only the earlier monthly version had it, Appendix B);
             the period said 1404 is the final evaluation year without saying that this holds for questions 1 and 2
             only (the decision layer is tested by the transfers 1402 <-> 1403).
  Chapter 3  3-2: the same clause on 1404; Table 9: the demand noise is daily, not monthly, and the bus budget row
             belongs to the monthly version; "reading the results": the tests of questions 3 and 4 are the two
             transfers; 3-5: the behaviour parameters come from the literature or are assumptions (Table 9).
  Chapter 4  the intro and a new first paragraph of 4-2-12 cite Table 26 (the summary table was never cited); Table
             16 is cited before it appears; 4-2-11, Table 24 and 4-3-5: no policy did worse than no action in any
             episode (the one "harmful" policy of the first H4r run was "no action" itself, by rounding); 4-3-4: the
             earlier daily agent is cited for what Appendix B reports (its edge came from where, not when), and
             "health benefit" is stated as what was measured (exposure on polluted days); 4-3-6: behaviour parameters
             from the literature or assumptions.
  Chapter 5  the same three wordings (behaviour parameters, exposure rather than health benefit) and a comma between
             two numbers ("on 1404, 80 percent").
"""
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "v2_source"))
sys.path.insert(0, str(HERE))
from docxutil import body_elems, ptext  # noqa: E402
from build_rq12 import replace_text  # noqa: E402
from apply_rq34_ch4 import PPR_BODY, f, para, ref, set_cell, cells  # noqa: E402

MARK = "مقایسه‌های اصلی همۀ پرسش‌ها و نتیجۀ هر کدام در"
R = "⟦R⟧"                                    # where a REF field goes, inside one text node
T16 = ("_Reft_h2", "جدول", "16")
T26 = ("_Reft_verdicts", "جدول", "26")


def h4r(path):
    d = pd.read_csv(path, encoding="utf-8-sig").set_index("test")
    assert set(d.index) == {"transfer_1402to1403", "transfer_1403to1402"}
    assert (d.harmful_policies == 0).all() and (d.loss_share_set == 0).all() and (d.n_policies == 38).all(), d
    assert (d.screened == "rl").all() and (d.ci_low > 0).all()
    return d


def with_ref(p, bm, kind, num):
    """put a REF field where the marker R is (the marker sits inside one text node)"""
    pat = re.compile(r"<w:r(?: [^>]*)?>((?:(?!</w:r>).)*?)<w:t(?: [^>]*)?>([^<]*)" + re.escape(R) + r"([^<]*)</w:t></w:r>",
                     re.S)
    m = pat.search(p)
    assert m and len(pat.findall(p)) == 1, "one marker"
    pre, a, b = m.group(1), m.group(2), m.group(3)
    keep = lambda t: f'<w:r>{pre}<w:t xml:space="preserve">{t}</w:t></w:r>' if t else ""
    return p[:m.start()] + keep(a) + ref(bm, kind, num) + keep(b) + p[m.end():]


def main(D, H4):
    h4r(H4)
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    assert MARK not in x, "already applied"

    # ---------------------------------------------------------------- table cells (whole document, unique strings)
    for old, new in [("نوفۀ ماهانۀ تقاضا (انحراف معیار)", "نوفۀ روزانۀ تقاضا (انحراف معیار)"),
                     ("بودجۀ سالانۀ خدمات افزودۀ اتوبوس", "بودجۀ سالانۀ خدمات افزودۀ اتوبوس (نسخۀ ماهانه)")]:
        assert x.count(old) == 1, old
        x = x.replace(old, new)

    # Table 24: harmful policies of the recomputed H4r (0 and 0); the caption bookmark is _Reft_h4
    c = x.index('w:name="_Reft_h4"')
    t0 = x.index("<w:tbl>", c)
    t1 = x.index("</w:tbl>", t0) + len("</w:tbl>")
    tbl = x[t0:t1]
    rows = re.findall(r"<w:tr[ >].*?</w:tr>", tbl, flags=re.S)
    assert len(rows) == 3, len(rows)
    assert ptext(rows[0]).strip().endswith("سیاست‌های زیان‌آور از ۳۸"), ptext(rows[0])
    d4 = h4r(H4)
    for r in rows[1:]:
        cs = cells(r)
        first = ptext(cs[0].group(0)).strip()
        tr = {"۱۴۰۲ به ۱۴۰۳": "transfer_1402to1403", "۱۴۰۳ به ۱۴۰۲": "transfer_1403to1402"}[first]
        new_r = r[:cs[-1].start()] + set_cell(cs[-1].group(0), f(d4.loc[tr, "harmful_policies"], 0)) + r[cs[-1].end():]
        tbl = tbl.replace(r, new_r)
    x = x[:t0] + tbl + x[t1:]

    # ---------------------------------------------------------------- paragraphs
    E = body_elems(x)
    P = [x[s:e] for s, e, t in E]
    new, after = {}, {}

    def one(start):
        hits = [i for i in range(len(P)) if ptext(P[i]).startswith(start) and "TOC" not in P[i][:200]]
        assert len(hits) == 1, (start, len(hits))
        return hits[0]

    def edit(start, *pairs, refs=()):
        k = one(start)
        p = new.get(k, P[k])
        for old, rep in pairs:
            p = replace_text(p, old, rep)
        for r in refs:
            p = with_ref(p, *r)
        new[k] = re.sub(r"<w:t>((?:\s[^<]*)|(?:[^<]*\s))</w:t>", r'<w:t xml:space="preserve">\1</w:t>', p)

    # ======================================================= chapter 1
    edit("هدف کاربردی اول", ("(بخش‌های ۴-۲-۱۲ و ۴-۳-۵)", "(بخش‌های ۴-۲-۱۱ و ۴-۳-۵)"))
    edit("محدودۀ مکانی و زمانی.",
         ("سال‌های ۱۴۰۲ و ۱۴۰۳ دورۀ توسعه و سال ۱۴۰۴ دورۀ ارزیابی نهایی است؛ برای پرسش دوم طرحی روزانه نیز اجرا شد.",
          "سال‌های ۱۴۰۲ و ۱۴۰۳ دورۀ توسعه و سال ۱۴۰۴ دورۀ ارزیابی نهایی پرسش‌های اول و دوم است؛ برای پرسش دوم طرحی "
          "روزانه نیز اجرا شد. پرسش‌های سوم و چهارم با آموزش روی یکی از دو سال توسعه و آزمون روی دیگری ارزیابی شدند، "
          "زیرا شبیه‌ساز از سیاهه ساخته می‌شود و برای ۱۴۰۴ سیاهه‌ای ساخته نشد."))
    edit("محدودۀ موضوعی.",
         ("اهرم‌های سیاستی شبیه‌ساز، محدودیت ورود خودروی شخصی به هر منطقه تا ۳۰ درصد و افزایش خدمات اتوبوس‌اند.",
          "اهرم سیاستی شبیه‌ساز، محدودیت ورود خودروی شخصی به هر منطقه تا ۳۰ درصد با بودجۀ سالانه‌ای برابر ۳۰ روز "
          "محدودیت کامل است؛ افزایش خدمات اتوبوس تنها در نسخۀ ماهانۀ پیشین شبیه‌ساز سنجیده شد (پیوست ب)."))

    # ======================================================= chapter 3
    edit("تفکیک دادۀ توسعه از دادۀ ارزیابی نهایی.",
         (" کنار گذاشته شد.",
          " کنار گذاشته شد. لایۀ تصمیم روی ۱۴۰۴ سنجیده نشد، زیرا شبیه‌ساز از سیاهه ساخته می‌شود و برای ۱۴۰۴ سیاهه‌ای "
          "ساخته نشد؛ سیاست‌ها و عامل روی یکی از دو سال توسعه تنظیم و آموزش داده شدند و روی دیگری آزموده شدند "
          "(بخش ۳-۴-۱۷)."))
    edit("شیوۀ خواندن نتایج.",
         ("هر پرسش با کنار هم گذاشتن همۀ آزمون‌های آن، یعنی دو سال، دو انتقال و سال ۱۴۰۴، پاسخ داده می‌شود.",
          "هر پرسش با کنار هم گذاشتن همۀ آزمون‌های آن پاسخ داده می‌شود: در پرسش‌های اول و دوم دو سال، دو انتقال و "
          "سال ۱۴۰۴، و در پرسش‌های سوم و چهارم دو انتقال."))
    edit("صحت‌سنجی سه محدودیت دارد.",
         ("پارامترهای رفتاری نیز از ادبیات آمده‌اند و با نمونه‌گیری در بازه‌ای پهن، این عدم قطعیت وارد ارزیابی شده است.",
          "پارامترهای رفتاری نیز برای تهران برآورد نشده‌اند و از ادبیات یا فرض پژوهش آمده‌اند؛ با نمونه‌گیری در بازه‌ای "
          "پهن، این عدم قطعیت وارد ارزیابی شده است."))

    # ======================================================= chapter 4
    edit("روش فصل سوم در مهر و آبان ۱۴۰۵",
         ("و این بخش با جدول خلاصۀ مقایسه‌ها پایان می‌یابد.", f"و این بخش با خلاصۀ مقایسه‌ها در {R} پایان می‌یابد."),
         refs=[T26])
    edit("امتیاز همۀ مدل‌ها در شکل",
         ("بهترین مدل سنتی، وقفۀ مکانی با تقویت گرادیانی، ۰٫۷۵۷ و ۰٫۷۹۱.",
          f"بهترین مدل سنتی، وقفۀ مکانی با تقویت گرادیانی، ۰٫۷۵۷ و ۰٫۷۹۱؛ مقایسۀ این دو در {R} آمده است."),
         refs=[T16])
    edit("بازه‌ها در هر دو انتقال بالای صفرند؛ یعنی انتخاب سیاست با شبیه‌سازی",
         ("از ۳۸ سیاست، تنها صفر یا یک سیاست در بیش از نیمی از دوره‌ها بدتر از بدون اقدام بود.",
          "هیچ‌یک از ۳۸ سیاست در هیچ دوره‌ای بازدۀ منفی، یعنی پیامدی بدتر از بدون اقدام، نداشت."))
    edit("نکتۀ مهم این است که برتری عامل از کربن نیامد.",
         ("این با یافتۀ نسخۀ روزانۀ پیشین همخوان است که با هدف صرفاً کربنی، زمان‌بندی روزانه ارزش کمی دارد (پیوست ب).",
          "در نسخۀ روزانۀ پیشین نیز برتری اولیۀ عامل از انتخاب مناطق پرسفر می‌آمد، نه از زمان‌بندی (پیوست ب)."),
         ("یادگیری تقویتی منفعت سلامت بیشتری را تقریباً بدون هزینۀ کربنی به دست آورد،",
          "یادگیری تقویتی مواجهۀ جمعیت را در روزهای آلوده بیشتر کم کرد، تقریباً بدون هزینۀ کربنی،"))
    edit("مقایسۀ ریسک نشان داد که انتخاب سیاست با شبیه‌سازی",
         ("در مجموعۀ ۳۸ سیاست تنها صفر یا یک سیاست واقعاً زیان‌آور بود؛ بنابراین کاهش ریسک بیشتر به معنای «پرهیز از "
          "سیاست‌های ضعیف» است تا پرهیز از سیاست‌های مضر.",
          "در مجموعۀ ۳۸ سیاست هیچ سیاستی در هیچ دوره‌ای بدتر از بدون اقدام نبود؛ بنابراین کاهش ریسک به معنای «پرهیز از "
          "سیاست‌های ضعیف» است، نه پرهیز از سیاست‌های مضر."))
    edit("ارزیابی یافته‌های پیش‌بینی در همه‌جا بیرون از نمونه بود",
         ("پارامترهای رفتاری از ادبیات آمده‌اند،", "پارامترهای رفتاری از ادبیات یا فرض پژوهش آمده‌اند،"))
    # 4-2-12: a first paragraph that introduces Table 26 (the heading is followed directly by its caption)
    k = one("خلاصۀ یافته‌ها")
    assert 'w:val="Heading' in P[k] or "pStyle" in P[k], "4-2-12 heading"
    assert "_Reft_verdicts" in P[k + 1], "Table 26 caption follows the heading"
    after[k] = para(None, MARK + " ", ("REF",) + T26, " کنار هم آمده‌اند و پس از آن، پاسخ کوتاه هر پرسش آمده است.")

    # ======================================================= chapter 5
    edit("پرسش دوم. شبکۀ عصبی گراف چندمقیاس", ("و روی ۱۴۰۴ ۸۰ درصد سلول‌های کانون", "و روی ۱۴۰۴، ۸۰ درصد سلول‌های کانون"))
    edit("پرسش سوم. یادگیری تقویتی می‌تواند",
         ("پس ارزش یادگیری تقویتی در این مسئله منفعت سلامت با همان کاهش کربن است،",
          "پس ارزش یادگیری تقویتی در این مسئله کاهش بیشتر مواجهۀ جمعیت با همان کاهش کربن است،"))
    edit("محدودیت‌های بیرونی.",
         ("پارامترهای رفتاری از ادبیات گرفته شدند، زیرا", "پارامترهای رفتاری از ادبیات یا فرض پژوهش آمدند، زیرا"))
    edit("واسنجی شبیه‌ساز با یک آزمایش طبیعی",
         ("جایگزینی پارامترهای رفتاری ادبیات با برآوردهای تهران",
          "جایگزینی پارامترهای رفتاری فرضی و برگرفته از ادبیات با برآوردهای تهران"))

    # ---------------------------------------------------------------- assemble
    parts, pos = [], 0
    for k, (s, e, t) in enumerate(E):
        parts += [x[pos:s], new.get(k, P[k]), after.get(k, "")]
        pos = e
    x = "".join(parts) + x[pos:]
    for gone in ("صفر یا یک سیاست", "منفعت سلامت با همان", "منفعت سلامت بیشتری", "با هدف صرفاً کربنی", R,
                 "نوفۀ ماهانۀ تقاضا", "(بخش‌های ۴-۲-۱۲ و ۴-۳-۵)"):
        assert gone not in x, gone
    assert x.count("REF _Reft_verdicts ") == 2 and x.count("REF _Reft_h2 ") == 2
    DOC.write_text(x, encoding="utf-8")
    print(f"review fixes: {len(new)} paragraphs edited, {len(after)} added, Table 24 and Table 9 cells")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
