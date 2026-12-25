"""d332: the Persian and English abstracts rewritten in three paragraphs each (main thesis only).

python apply_abstract_rewrite.py <unpacked dir>

Each current paragraph has one run; its text is replaced and the third paragraph is a copy of the second one's layout.
"""
import re
import sys
from pathlib import Path

FA = [
    "برای کاهش انتشار کربن در شهر، باید دانست احتراق در کجای شهر متمرکز است و هر سیاست پیش از اجرا چه اثری خواهد داشت. این "
    "پژوهش برای پاسخ به این دو نیاز، چارچوبی در حوزه شهر هوشمند برای تهران می‌سازد که از سه لایه داده، پیش‌بینی و تصمیم "
    "تشکیل شده است. در لایه داده، داده‌های ترافیک، انرژی و آلودگی روی یک شبکه یک‌کیلومتری یکپارچه شدند و از آن‌ها سیاهه "
    "انتشار و مدل ترافیک ساخته شد. در لایه پیش‌بینی، مدل‌های همجوشی و شبکه‌های عصبی گراف کانون‌های احتراق را پیش‌بینی کردند و "
    "با مدل‌های سنتی مقایسه شدند. متغیر هدف این مدل‌ها ستون NO₂ ماهواره‌ای است که محل احتراق را نشان می‌دهد؛ مقدار CO₂ از "
    "سیاهه انتشار می‌آید. آزمون مدل‌ها روی مکان‌ها و سالی انجام شد که در آموزش دیده نشده بودند. در لایه تصمیم، مدل گراف وارد "
    "حلقه یادگیری تقویتی شد: عامل پیش‌بینی آن را می‌بیند و مواجهه جمعیت با کمک آن برآورد می‌شود. این عامل از بهترین سیاست "
    "ایستا آغاز می‌کند و محدودیت ورود خودرو را با بودجه سالانه در ۲۲ منطقه زمان‌بندی می‌کند.",
    "در لایه پیش‌بینی، شبکه گراف ۸۰ درصد از آلوده‌ترین سلول‌های سال ۱۴۰۴ را درست پیدا کرد، در حالی که داده آن سال را در "
    "آموزش ندیده بود. با این حال، مدلی ساده‌تر با شعاع دید برابر نیز به همان دقت رسید. پس برای یافتن کانون‌ها، شعاع دید "
    "مهم‌تر از ساختار گراف است. ترکیب سه حوزه داده نیز برتری قطعی بر بهترین حوزه تنها نداشت.",
    "در لایه تصمیم، مکان محدودیت مهم‌تر از زمان آن بود. با بودجه یکسان، محدودیت در سه منطقه پرترافیک ۲، ۳ و ۶ انتشار CO₂ را "
    "بیش از دو برابر محدودیت یکنواخت در همه مناطق کم کرد. این کاهش حدود ۵ درصد انتشار جاده‌ای ۲۲ منطقه بود. یادگیری تقویتی "
    "زمان‌بندی همین محدودیت را بهتر کرد: در روزهای آلوده‌تر، مواجهه مردم با آلودگی را بیشتر کم کرد، ولی CO₂ را بیشتر کم "
    "نکرد. بازده کلی آن ۲٫۷ تا ۴٫۹ درصد از بهترین سیاست ایستا بیشتر بود. انتخاب سیاست با شبیه‌سازی، ریسک انتخاب یک سیاست "
    "ضعیف را نیز کاهش داد. این نتایج به فرض‌های شبیه‌ساز درباره رفتار مردم وابسته‌اند. نتایج در نمونه اولیه یک داشبورد "
    "تصمیم‌یار برای مدیریت شهری ارائه شد.",
]
EN = [
    "Cutting carbon emissions in a city requires knowing where combustion is concentrated and what effect each policy will "
    "have before implementation. To meet these two needs, this thesis builds a smart-city framework for Tehran with three "
    "layers: data, prediction and decision. In the data layer, traffic, energy and pollution data were integrated on a "
    "one-kilometre grid, and an emission inventory and a traffic model were built from them. In the prediction layer, fusion "
    "models and graph neural networks predicted combustion hotspots and were compared with traditional models. Their target "
    "is the satellite NO2 column, which shows where combustion occurs; the amount of CO2 comes from the emission inventory. "
    "The models were tested on places and on a year not seen in training. In the decision layer, the graph model was brought "
    "into the reinforcement learning loop: the agent observes its predictions, and population exposure is estimated with its "
    "help. The agent starts from the best static policy and schedules car-entry restrictions across 22 districts under an "
    "annual budget.",
    "In the prediction layer, the graph network correctly located 80% of the most polluted cells of the year 1404 (2025/26), "
    "although it had not seen data from that year in training. However, a simpler model with the same reach was equally "
    "accurate, so reach matters more than graph structure for locating hotspots. Fusing the three data domains also gave no "
    "conclusive gain over the best single domain.",
    "In the decision layer, where the restriction applies mattered more than when. Under the same budget, restricting the "
    "three high-traffic districts 2, 3 and 6 cut CO2 emissions more than twice as much as a uniform restriction in all "
    "districts. This cut was about 5% of the road emissions of the 22 districts. Reinforcement learning improved the timing "
    "of the same restriction: it reduced population exposure more on the more polluted days, but did not reduce CO2 further. "
    "Its overall return was 2.7% to 4.9% higher than that of the best static policy. Choosing a policy by simulation also "
    "reduced the risk of selecting a weak one. These results depend on the simulator's assumptions about travel behaviour. "
    "The results are presented in a prototype decision-support dashboard for city management.",
]
OLD = [("برای کاهش انتشار کربن در یک شهر هوشمند باید", "همجوشی سه حوزه برتری قطعی بر", FA),
       ("Cutting carbon emissions in a smart city", "Fusing the three data domains gave", EN)]
P = re.compile(r"<w:p>(?:(?!</w:p>).)*</w:p>", re.S)
T = re.compile(r"<w:t(?: [^>]*)?>([^<]*)</w:t>")


def main(folder):
    f = Path(folder) / "word/document.xml"
    x = f.read_text(encoding="utf-8")
    for first, second, new in OLD:
        for start, texts in ((first, new[:1]), (second, new[1:])):
            hit = [m for m in P.finditer(x) if "".join(T.findall(m.group(0))).startswith(start)]
            assert len(hit) == 1 and len(T.findall(hit[0].group(0))) == 1, start
            m = hit[0]
            x = x[:m.start()] + "".join(T.sub(lambda _, t=t: f"<w:t>{t}</w:t>", m.group(0)) for t in texts) + x[m.end():]
    f.write_text(x, encoding="utf-8")
    print("abstracts rewritten")


if __name__ == "__main__":
    main(sys.argv[1])
