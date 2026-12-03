# -*- coding: utf-8 -*-
"""Chapter 5, the abstracts and chapter 1: the answers of research questions 3 and 4 follow the final RQ3 experiment
(rq3_daily_residual_v1, chapter 4).

  python apply_ch5_abstracts.py <unpacked thesis_v2_chapters_1-5.docx> <results dir> <H3r_decision.csv> <H4r_decision.csv>

<results dir> is the output of docs/analysis/rq3_results/thesis_rq34.py; every number of the new text is read from it and
from the two decision files. Run after apply_rq34_ch4.py; then tocfix_v2.py structure, the LibreOffice rendering and
tocfix_v2.py pages (no caption or heading changes, only page numbers can move).

  Abstracts   Persian and English: the simulator and the agent (residual, starts from the best static rule), and the
              result (the agent beat every static policy in both transfers, by timing; the policy lesson)
  Chapter 1   aim 3, the method of question 3 and the method overview: the daily design, the residual agent, Appendix B
  Chapter 5   answers to questions 3 and 4, the contribution on reinforcement learning, limitations (final design chosen
              after the earlier versions; the gain rests on the exposure term), future work (absolute exposure, agent)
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
from apply_rq34_ch4 import TR1, TR2, f  # noqa: E402

MARK = "نشان دادن این‌که عامل یادگیری تقویتی باقی‌مانده"


def numbers(RES, H3, H4):
    """the facts the new text states, each checked against the result files"""
    h3, sc = pd.read_csv(RES / "h3.csv"), pd.read_csv(RES / "scorecard.csv")
    ad, tm = pd.read_csv(RES / "adapt.csv"), pd.read_csv(RES / "timing.csv")
    hd, d3, d4 = pd.read_csv(RES / "hindsight.csv"), pd.read_csv(H3), pd.read_csv(H4)
    n = {}
    for tr in (TR1, TR2):
        mean = h3[(h3.transfer == tr) & (h3.who == "agent (mean of seeds)")].iloc[0]
        seeds = h3[(h3.transfer == tr) & h3.who.str.startswith("rl_s")]
        dec = d3[d3.test == f"transfer_{tr}"].iloc[0]
        assert len(seeds) == 3 and (seeds.delta > 0).all(), "every seed beats the best static policy"
        assert dec.ci_low > 0, "H3r interval above zero"
        assert hd[hd.transfer == tr].iloc[0].best_in_hindsight == mean.reference, "base rule = best static in hindsight"
        n[tr, "pct"] = mean.delta_pct
        s = sc[sc.transfer == tr].set_index("family")
        assert s.ret.idxmax() == "rl" and s.cvar.idxmax() == "rl", "agent: highest return and CVaR"
        assert s.pex.idxmin() == "rl", "agent: largest mean exposure cut"
        assert s.drop(["rl", "hotkm"]).co2.max() < 0.75 * min(s.co2["rl"], s.co2["hotkm"]), "CO2: far ahead of the rest"
        n[tr, "co2"] = 100 * (1 - s.co2["rl"] / s.co2["hotkm"])
        assert 0 < n[tr, "co2"] < 2, "about the same CO2 as the base rule"
        assert (ad[ad.transfer == tr].minus_fixed > 0).all(), "every seed beats its fixed version"
        t = tm[tm.transfer == tr].set_index("policy")
        assert (t.share_high.drop(mean.reference) > t.share_high[mean.reference]).all(), "more budget on polluted days"
        e = d4[d4.test == f"transfer_{tr}"].iloc[0]
        assert e.screened == "rl" and e.ci_low > 0, "H4r: the screened policy is the agent, interval above zero"
    return n


def main(D, RES, H3, H4):
    n = numbers(RES, H3, H4)
    p1, p2 = f(n[TR1, "pct"], 1), f(n[TR2, "pct"], 1)
    e1, e2 = f"{n[TR1, 'pct']:.1f}%", f"{n[TR2, 'pct']:.1f}%"
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    assert MARK not in x, "already applied"
    E = body_elems(x)
    P = [x[s:e] for s, e, t in E]
    new = {}

    def one(start):
        hits = [i for i in range(len(P)) if ptext(P[i]).startswith(start) and "TOC" not in P[i][:200]]
        assert len(hits) == 1, (start, len(hits))
        return hits[0]

    def edit(start, *pairs):
        k = one(start)
        p = new.get(k, P[k])
        for old, rep in pairs:
            p = replace_text(p, old, rep)
        # a text node that now starts or ends with a space keeps it
        new[k] = re.sub(r"<w:t>((?:\s[^<]*)|(?:[^<]*\s))</w:t>", r'<w:t xml:space="preserve">\1</w:t>', p)

    # ================================================================ Persian abstract
    edit("برای کاهش انتشار کربن یک شهر باید دانست",
         ("مدل گراف به‌عنوان مدل مواجهه در شبیه‌ساز ۲۲ منطقه قرار گرفت و یک عامل یادگیری تقویتی در کنار سیاست‌های ایستای "
          "تنظیم‌شده سنجیده شد.",
          "مدل گراف به‌عنوان مدل مواجهه در شبیه‌ساز روزانۀ ۲۲ منطقه قرار گرفت و یک عامل یادگیری تقویتی، که از بهترین سیاست "
          "ایستا آغاز می‌کند و شدت روزانۀ آن را تنظیم می‌کند، با سیاست‌های ایستای تنظیم‌شده مقایسه شد."))
    edit("همجوشی سه حوزه برتری قطعی بر بهترین حوزۀ تنها نداشت.",
         ("در طرح روزانه با بودجۀ ۳۰ روز محدودیت، عامل از سیاست‌های ایستای از پیش تعیین‌شده بهتر بود، ولی قاعدۀ ساده‌ای که "
          "مناطق را بر اساس کیلومتر سفر ورودی انتخاب می‌کند حدود ۵۰ درصد بازدۀ بیشتری داشت.",
          f"با بودجۀ ۳۰ روز محدودیت، عامل در هر دو انتقال زمانی و با هر سه بذر از همۀ سیاست‌های ایستا بهتر بود ({p1} و {p2} "
          "درصد بازدۀ بیشتر از بهترین آن‌ها، با بازه‌ای بالای صفر). برتری از زمان‌بندی آمد: عامل بودجه را به روزهای آلوده‌تر "
          "پاییز و زمستان برد و با تقریباً همان کاهش CO₂، مواجهۀ جمعیت را در این روزها بیشتر کم کرد."),
         ("شعاع دید مدل مهم‌تر از معماری گراف است، و برای سیاست ترافیکی، محدودیت ملایم و پیوسته در مناطق پرترافیک ۲، ۳ و ۶ از "
          "محدودیت‌های شدید و کوتاه بهتر است؛ هر دو یافته تنها با رقیب‌های ساده و شبیه‌سازی پیش از اجرا آشکار شدند.",
          "شعاع دید مدل مهم‌تر از معماری گراف است؛ و در سیاست ترافیکی، بهترین گزینه محدودیت ملایم و پیوسته در مناطق پرترافیک "
          "۲، ۳ و ۶ است که در روزهای آلوده‌تر شدیدتر شود، و یادگیری تقویتی تنها وقتی از قاعده‌های ساده بهتر شد که از بهترین "
          "آن‌ها آغاز کرد."))

    # ================================================================ English abstract
    edit("Cutting a city's carbon emissions requires knowing",
         ("The graph model served as the exposure model of a 22-district simulator, in which a reinforcement learning agent "
          "was evaluated against tuned static policies.",
          "The graph model served as the exposure model of a daily 22-district simulator, in which a reinforcement learning "
          "agent that starts from the best static policy and adjusts its daily intensity was compared with tuned static "
          "policies."))
    edit("Fusing the three data domains gave no conclusive gain",
         ("With a budget of 30 restriction days, the daily agent beat the pre-specified static policies, but a simple rule "
          "that restricts the districts with the most incoming car-kilometres returned about 50% more.",
          f"With a budget of 30 restriction days, the agent beat every static policy in both temporal transfers and with all "
          f"three seeds ({e1} and {e2} above the best one, with intervals above zero). The gain came from timing: the agent "
          "moved the budget to the more polluted days of autumn and winter and, at about the same CO2 reduction, cut "
          "population exposure more on those days."),
         ("For mapping combustion hotspots, a model's reach matters more than the graph architecture; for traffic policy, a "
          "mild, continuous restriction in the high-traffic districts 2, 3 and 6 outperforms short, severe restrictions. "
          "Both findings emerged only against simple baselines and through simulation before implementation.",
          "For mapping combustion hotspots, a model's reach matters more than the graph architecture. In traffic policy, the "
          "best option is a mild, continuous restriction in the high-traffic districts 2, 3 and 6 that tightens on more "
          "polluted days, and reinforcement learning beat simple rules only when it started from the best of them."))

    # ================================================================ chapter 1
    edit("هدف علمی سوم:",
         (" عامل بهینه‌سازی سیاست مجاور در شبیه‌ساز ماهانه و روزانه آموزش دید و با سیاست‌های ایستای تنظیم‌شده مقایسه شد "
          "(بخش‌های ۳-۴-۱۶ و ۳-۴-۱۷).",
          " عامل بهینه‌سازی سیاست مجاور در شبیه‌ساز روزانه آموزش دید؛ این عامل از بهترین سیاست ایستا آغاز می‌کند و شدت روزانۀ "
          "آن را تنظیم می‌کند، و با سیاست‌های ایستای تنظیم‌شده مقایسه شد (بخش‌های ۳-۴-۱۶ و ۳-۴-۱۷). نسخه‌های پیشین عامل در "
          "پیوست ب آمده‌اند."))
    edit("پرسش سوم: چگونه می‌توان با استفاده از یادگیری تقویتی، مداخلات تطبیقی برای کاهش ردپای کربن طراحی کرد؟ (فرضیۀ سوم)",
         ("مداخله‌ها، یعنی محدودیت ورود و افزایش خدمات اتوبوس در ۲۲ منطقه، در یک شبیه‌ساز کلان طراحی و با سیاست‌های ایستای "
          "تنظیم‌شده مقایسه شدند؛ این اهرم‌ها انتشار حمل‌ونقل جاده‌ای را تغییر می‌دهند.",
          "مداخله، یعنی محدودیت روزانۀ ورود خودروی شخصی به ۲۲ منطقه با بودجۀ سالانۀ روزهای محدودیت، در یک شبیه‌ساز کلان "
          "با یادگیری تقویتی طراحی و با سیاست‌های ایستای تنظیم‌شده مقایسه شد؛ این اهرم انتشار حمل‌ونقل جاده‌ای را تغییر "
          "می‌دهد."))
    edit("این پژوهش کمّی و محاسباتی است و تنها بر داده‌های ثانویه تکیه دارد",
         ("و یک عامل یادگیری تقویتی در کنار سیاست‌های ایستای تنظیم‌شده، در طرحی ماهانه و طرحی روزانه با بودجۀ محدودیت، "
          "سنجیده شد.",
          "و یک عامل یادگیری تقویتی، که از بهترین سیاست ایستا آغاز می‌کند و شدت روزانۀ آن را تنظیم می‌کند، در طرحی روزانه "
          "با بودجۀ محدودیت با سیاست‌های ایستای تنظیم‌شده مقایسه شد."),
         ("قاعدۀ مقایسه‌های اصلی پیش از دیدن نتایج نوشته شد، و پس از نتایج، بررسی‌های تکمیلی برای فهم سازوکار برتری مدل گراف "
          "انجام شد.",
          "قاعدۀ مقایسه‌های اصلی پیش از دیدن نتایج نوشته شد، و پس از نتایج، بررسی‌های تکمیلی برای فهم سازوکار برتری مدل گراف "
          "انجام شد. طرح نهایی عامل پس از دو نسخۀ پیشین (پیوست ب) و تنها با سال آموزش انتخاب شد."))

    # ================================================================ chapter 5: answers
    co2 = f"{f(n[TR1, 'co2'], 1)} و {f(n[TR2, 'co2'], 1)}"
    edit("پرسش سوم. یادگیری تقویتی می‌تواند مداخلات تطبیقی بیاموزد",
         (ptext(P[one("پرسش سوم. یادگیری تقویتی می‌تواند مداخلات تطبیقی بیاموزد")])[len("پرسش سوم."):],
          " یادگیری تقویتی می‌تواند مداخلاتی بهتر از قاعده‌های ثابت طراحی کند، به شرط آن‌که از بهترین قاعده آغاز کند. عامل "
          "باقی‌مانده‌ای که از بهترین سیاست ایستا، یعنی محدودیت ۲۰ درصد هر روز در مناطق ۲، ۳ و ۶، آغاز کرد و تنها شدت روزانۀ "
          f"آن را تنظیم کرد، در هر دو انتقال زمانی و با هر سه بذر از همۀ سیاست‌های ایستای تنظیم‌شده بهتر بود؛ برتری {p1} و "
          f"{p2} درصد بازده بود و بازه‌ها کاملاً بالای صفر بودند. برتری از زمان‌بندی آمد: عامل بودجه را از بهار و تابستان به "
          "روزهای آلوده‌تر پاییز و زمستان برد، و در هر شش مورد از نسخۀ ثابت خود نیز بهتر بود؛ پس برتری تنها از تخصیص ثابت "
          "بهتر بودجه نیامد. عامل تقریباً همان کاهش CO₂ قاعدۀ پایه را داشت "
          f"({co2} درصد کمتر) و مواجهۀ جمعیت را در روزهای آلوده بیشتر کم کرد؛ پس ارزش یادگیری تقویتی در این مسئله منفعت "
          "سلامت با همان کاهش کربن است، و اندازۀ آن کوچک است. نسخه‌های پیشین (پیوست ب) نشان دادند که این برتری خودبه‌خود به "
          "دست نمی‌آید: عاملی که از صفر می‌آموخت از یک قاعدۀ سادۀ خوب عقب ماند. بنابراین یادگیری تقویتی باید همواره در کنار "
          "قاعده‌های قوی سنجیده شود، و بهتر است از آن‌ها آغاز کند."))
    edit("پرسش چهارم. شبیه‌سازی پیش از اجرا ریسک سیاست‌گذاری را کاهش می‌دهد",
         ("بهترین سیاست عملیاتی در این شبیه‌ساز، محدودیت ملایم و پیوستۀ ورود خودروی شخصی به مناطق پرترافیک ۲، ۳ و ۶ است. این "
          "سیاست با بودجه‌ای برابر ۳۰ روز محدودیت کامل، هم‌زمان بیشترین کاهش CO₂، کاهش زمان سفر و کاهش مواجهۀ جمعیت را می‌دهد "
          "و در هر دو سال و در برابر عدم قطعیت رفتاری پایدار است. ابزارهای موجود تهران، مانند سهمیۀ ورود و قیمت‌گذاری "
          "پیمایش‌مبنا که در حال مطالعه است، بستر اجرای آن را دارند.",
          "سیاستی که شبیه‌سازی برگزید، در هر دو انتقال عامل یادگیری تقویتی بود. بهترین سیاست عملیاتی در این شبیه‌ساز، محدودیت "
          "ملایم و پیوستۀ ورود خودروی شخصی به مناطق پرترافیک ۲، ۳ و ۶ است که شدت آن در روزهایی که پیش‌بینی هوا آلودگی بالا "
          "را نشان می‌دهد بیشتر و در بقیۀ روزها کمتر شود. این سیاست، یعنی عامل، با بودجه‌ای برابر ۳۰ روز محدودیت کامل، "
          "بیشترین بازده و بهترین ده درصد بدترین پیامد را دارد، حدود ۵ درصد انتشار جاده‌ای ۲۲ منطقه را کم می‌کند، زمان سفر "
          "را کاهش می‌دهد و بیشترین کاهش مواجهۀ جمعیت را دارد، و رتبۀ آن در هر دو انتقال و در برابر عدم قطعیت رفتاری پایدار "
          "است. قاعدۀ ثابت همین مناطق، بی‌تغییر شدت، تقریباً همان کاهش کربن را می‌دهد و ساده‌ترین جایگزین است. ابزارهای "
          "موجود تهران، مانند سهمیۀ ورود و قیمت‌گذاری پیمایش‌مبنا که در حال مطالعه است، بستر اجرای آن را دارند؛ شدت روزانه "
          "را می‌توان با سهمیه یا نرخی وابسته به پیش‌بینی هوا اعمال کرد."))

    # ================================================================ chapter 5: contribution, limitations, future work
    edit("نشان دادن این‌که در هدف کربنی، هدف‌گیری مکانی مهم‌تر از زمان‌بندی روزانه است",
         ("نشان دادن این‌که در هدف کربنی، هدف‌گیری مکانی مهم‌تر از زمان‌بندی روزانه است و یک قاعدۀ ساده می‌تواند از "
          "یادگیری تقویتی بهتر باشد.",
          MARK + "، که از بهترین قاعدۀ ایستا آغاز می‌کند و تنها شدت روزانۀ آن را تنظیم می‌کند، با زمان‌بندی بودجۀ "
          "محدودیت از همۀ سیاست‌های ایستای تنظیم‌شده بهتر است، در حالی که عاملی که از صفر می‌آموزد از یک قاعدۀ ساده عقب "
          "می‌ماند؛ و این‌که ارزش این زمان‌بندی در کاهش مواجهه در روزهای آلوده است، نه در کاهش بیشتر کربن."))
    edit("محدودیت‌های بیرونی.",
         ("هزینۀ محاسباتی نیز تعداد بذرها و گام‌های آموزش طرح روزانه را محدود کرد.",
          "هزینۀ محاسباتی نیز تعداد بذرها و گام‌های آموزش طرح روزانه را محدود کرد. طرح نهایی عامل پس از دیدن نتایج نسخه‌های "
          "پیشین انتخاب شد؛ هرچند تنظیمات آن تنها با سال آموزش انتخاب شدند، این طرح روی سالی کاملاً تازه آزموده نشده است."))
    edit("محدودیت‌های ذاتی.",
         ("و در طرح روزانه با تقریبی خطی با خطای حدود ۱۸ درصد محاسبه شد.",
          "و در طرح روزانه با تقریبی خطی با خطای نسبی حدود ۱۶ تا ۱۸ درصد محاسبه شد؛ چون برتری عامل از جملۀ مواجهه آمد، "
          "اندازۀ آن به این تقریب و به وزن مواجهه در پاداش وابسته است."))
    edit("ساخت مدل مواجهۀ مطلق",
         ("تا ارزش زمان‌بندی محدودیت در روزهای آلوده برای هدف سلامت سنجیده شود.",
          "تا منفعت سلامت زمان‌بندی محدودیت در روزهای آلوده، که برتری عامل از آن آمد، با غلظت و نه شاخصی نسبی سنجیده شود."))
    edit("طراحی عامل یادگیری تقویتی با فضای عمل ساخت‌یافته",
         (ptext(P[one("طراحی عامل یادگیری تقویتی با فضای عمل ساخت‌یافته")]),
          "گسترش عامل باقی‌مانده به انتخاب مناطق افزون بر شدت، دادن پیش‌بینی آلودگی روز به عامل، آزمون آن روی سالی تازه، و "
          "افزودن اهرم‌های انرژی ساختمان به شبیه‌ساز."))

    # ================================================================ assemble
    parts, pos = [], 0
    for k, (s, e, t) in enumerate(E):
        parts += [x[pos:s], new.get(k, P[k])]
        pos = e
    x = "".join(parts) + x[pos:]
    for old in ("حدود ۵۰ درصد بازدۀ بیشتری", "returned about 50% more", "شبیه‌ساز ماهانه و روزانه", "طرحی ماهانه و طرحی روزانه",
                "یک قاعدۀ ساده می‌تواند از یادگیری تقویتی بهتر باشد", "یک قاعدۀ ساده و هوشمند از همۀ عامل‌ها بهتر بود"):
        assert old not in x, old
    DOC.write_text(x, encoding="utf-8")
    print(f"chapter 5, the abstracts and chapter 1 updated: {len(new)} paragraphs")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]))
