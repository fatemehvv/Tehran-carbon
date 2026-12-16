# -*- coding: utf-8 -*-
"""Rebuild references_notes_v2.md and references_v2.ris for the 79 references of the main thesis after d175.

    python notes_d175.py            (from the root of the repository)

The two files had not changed since d154 (74 references). Since then d155 dropped two references (GPC, Shepard),
d157 two more (Shafer, Cohen) and d175 added nine Persian ones; each step renumbered the list by first citation.
What the script does:
  1. keeps the files of d154 as they are, in docs/thesis/references_archive/ (written once; later runs read them);
  2. notes: one block a reference, in the present order; «کجا» rebuilt from the present text; the old lines of each
     block kept, plus one line for each step that changed its number; a block with «کجا» and «چرا» for each
     Persian reference; the four dropped references, with their whole old blocks, in a section of their own; the
     section of references dropped in d154 kept;
  3. RIS: the records of d154 in the present order (the dropped ones left out), and one record for each Persian
     reference (LA fa, the Solar Hijri year in PY).
The reference lists are read from the thesis at the commits of d154, d155, d157 and d174 and from the present file.
"""
from __future__ import annotations

import html
import io
import re
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
THESIS = "docs/thesis/thesis_v2_chapters_1-5.docx"
NOTES = ROOT / "docs/thesis/references_notes_v2.md"
RIS = ROOT / "docs/thesis/references_v2.ris"
ARCH = ROOT / "docs/thesis/references_archive"
A_NOTES = ARCH / "references_notes_v2_d154.md"
A_RIS = ARCH / "references_v2_d154.ris"
EN = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
# the commit after each step that changed the list, and the step's name in the notes
STEPS = [("9a4a3aa", None), ("dedeb35", "د۱۵۵"), ("eeb12f6", "د۱۵۷"), ("d56f237", "د۱۷۵")]


def docx_xml(commit=None):
    if commit:
        b = subprocess.run(["git", "-C", str(ROOT), "show", f"{commit}:{THESIS}"], capture_output=True,
                           check=True).stdout
    else:
        b = (ROOT / THESIS).read_bytes()
    return zipfile.ZipFile(io.BytesIO(b)).read("word/document.xml").decode("utf-8")


def walk(x):
    """(style, in a table, text) for every paragraph"""
    tbl = sorted([(m.start(), 1) for m in re.finditer(r"<w:tbl>", x)] +
                 [(m.start(), -1) for m in re.finditer(r"</w:tbl>", x)])
    out = []
    for m in re.finditer(r"<w:p[ >].*?</w:p>", x, re.S):
        p = m.group(0)
        st = re.search(r'w:pStyle w:val="([^"]+)"', p)
        depth = sum(s for pos, s in tbl if pos < m.start())
        t = html.unescape("".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", p)))
        out.append((st.group(1) if st else "", depth > 0, t, p))
    return out


def refs(x):
    """label -> text of each entry of the reference list (Latin or Persian label)"""
    out = {}
    for st, intbl, t, p in walk(x):
        m = re.match(r"^\[([0-9۰-۹]+)\](.*)", t)
        if m and 'w:hanging="680"' in p:
            out[int(m.group(1).translate(EN))] = m.group(2).strip()
    return out


def where(x):
    """label -> sections (or tables) that cite it, in order"""
    loc, sec, cap, body = {}, "?", None, False
    for st, intbl, t, p in walk(x):
        if st == "Heading1":
            body = t.strip() != "مراجع"
            continue
        if st.startswith("TOC") or st == "TableofFigures":
            continue
        if st.startswith("Heading"):
            m = re.match(r"([۰-۹]+(?:-[۰-۹]+)*)", t.strip())
            sec = m.group(1) if m else ("پیوست " + t.split(":")[0].replace("پیوست", "").strip()
                                        if t.startswith("پیوست") else sec)
            continue
        if st == "CaptionforTables":
            m = re.search(r"جدول \(([۰-۹]+-[۰-۹]+)\)", t)
            cap = "جدول (%s)" % m.group(1) if m else None
            continue
        if not body or (re.match(r"^\[[0-9۰-۹]+\]", t) and 'w:hanging="680"' in p):
            continue
        for c in re.findall(r"\[([۰-۹]+)\]", t):
            n = int(c.translate(EN))
            lab = cap if (intbl and cap) else sec
            loc.setdefault(n, [])
            if lab not in loc[n]:
                loc[n].append(lab)
    return loc


# ------------------------------------------------------------------ the Persian references (d175)
FA_REFS = [  # (first words of the entry, why, RIS record)
    ("ه. عبدالعظیمی",
     "NO₂ سنتینل-۵ پیش‌درآمد در یک کلان‌شهر ایران (شیراز، ۲۰۱۹ و ۲۰۲۰): بیشینه در هسته مرکزی و پرتردد شهر، و باد با "
     "بیشترین همبستگی با میانگین ماهانه در میان عوامل اقلیمی؛ پشتوانه جای باد و دما در ویژگی‌های مدل.",
     dict(TY="JOUR", TI="پایش غلظت دی‌اکسید نیتروژن در دوره کووید-۱۹ با استفاده از داده‌های ماهواره سنتینل-۵ (مطالعه "
                        "موردی: کلان‌شهر شیراز)",
          AU=["عبدالعظیمی, هادی", "فرهادی, هادی", "روستا, حسین", "مختاری, نسرین"], PY="1402",
          T2="مخاطرات محیط طبیعی", VL="12", IS="38", SP="113-130", DO="10.22111/jneh.2023.45267.1949")),
    ("ح. شهبازی",
     "سیاهه پایین‌به‌بالای مقدماتی تهران برای سال ۱۳۹۲، با مدل بین‌المللی انتشار خودرو (IVE) و حجم ترافیک مدل تقاضای "
     "سفر؛ پیشینه سیاهه ۲۰۲۲ همین گروه.",
     dict(TY="CONF", TI="سیاهه انتشار آلایندگی مقدماتی شهر تهران برای سال مبنای ۱۳۹۲",
          AU=["شهبازی, حسین", "تقوایی, سینا", "حسینی, وحید", "افشین, حسین"], PY="1394",
          T2="چهارمین همایش ملی مدیریت آلودگی هوا و صدا", CY="تهران")),
    ("م. معین‌الدینی",
     "نقشه انتشار منابع متحرک کرج روی شبکه‌ای با سلول‌های ۵۰ متری با همان مدل انتشار، CO₂ هم در آن.",
     dict(TY="JOUR", TI="مدل‌سازی فضایی انتشار آلاینده‌های هوا از منابع متحرک در کلان‌شهر کرج",
          AU=["معین‌الدینی, مظاهر", "علی طالشی, محمدصالح", "عظیمی یانچشمه, رخساره"], PY="1396",
          T2="محیط زیست طبیعی", VL="70", IS="4", SP="935-947", DO="10.22059/jne.2017.226747.1334")),
    ("ا. هادیان",
     "تنها نقشه یک‌کیلومتری NO₂ تهران در کارهای مرورشده: تلفیق سنتینل-۵ پیش‌درآمد و ۲۱ ایستگاه با حذف اریبی و "
     "کریجینگ؛ هدف غلظت ایستگاه‌هاست و ایستگاه‌های آزمون تصادفی برگزیده شده‌اند.",
     dict(TY="JOUR", TI="مدل‌سازی توزیع غلظت آلاینده‌های NO2 و O3 با توان تفکیک مکانی مناسب با استفاده از تلفیق "
                        "داده‌های زمینی و ماهواره‌ای",
          AU=["هادیان, امیر", "مرادی‌زاده, مینا"], PY="1403", T2="سنجش از دور و GIS ایران", VL="16", IS="2",
          SP="85-104", DO="10.48308/gisj.2023.103726")),
    ("ا. طیرانی",
     "سنجش پس از اجرای گسترش قیمت‌گذاری طرح ترافیک و طرح زوج و فرد در یک محدوده مرکزی تهران با شبیه‌سازی خرد "
     "ترافیک؛ پشتوانه این‌که دو طرح اثر یکسانی بر انتشار ندارند و ارزیابی‌ها بیشتر پس از اجرا هستند.",
     dict(TY="JOUR", TI="ارزیابی و مقایسه فنی تاثیر طرح زوج یا فرد با سیاست نرخ‌گذاری محدوده، در میزان کاهش "
                        "آلاینده‌های تولید شده از تردد وسایل نقلیه (مطالعه موردی: محدوده منتخب در شهر تهران)",
          AU=["طیرانی یوسف‌آبادی, امیر", "ماهپور, علیرضا", "جوانشیر, حسن"], PY="1399",
          T2="پژوهشنامه حمل و نقل", VL="17", IS="63", SP="81-96")),
    ("ا. ممدوحی",
     "سنجش پیش از اجرای چند نرخ ساعتی طرح ترافیک با پرسش از کاربران: تقاضای خودروی شخصی به هزینه حساس است و "
     "بیشتر کسانی که خودرو را کنار می‌گذارند به حمل‌ونقل همگانی می‌روند؛ انتشار برآورد نشد.",
     dict(TY="JOUR", TI="تاثیر تغییر سیاست قیمت‌گذاری محدوده طرح ترافیک در انتخاب وسیله سفر (نمونه موردی: شهر تهران)",
          AU=["ممدوحی, امیررضا", "همرنگ دیرجی قورتلار, اسلام"], PY="1400", T2="مهندسی عمران شریف", VL="2-37",
          IS="1/1", SP="13-21", DO="10.24200/j30.2020.53968.2606")),
    ("ا. گلپایگانی",
     "یادگیری تقویتی عمیق برای فاز گردش به چپ در شبیه‌ساز سومو با داده یک تقاطع تهران؛ رقیب آن تنها روش یادگیری "
     "تقویتی دیگری بود، نه کنترل ثابت یا سیاستی ساده.",
     dict(TY="JOUR", TI="عملکرد یادگیری تقویتی عمیق در کنترل تطبیقی فاز گردش به چپ چراغ راهنمایی",
          AU=["گلپایگانی, الهام", "بابازاده, عباس", "نیری, امید"], PY="1404", T2="مهندسی عمران شریف", VL="41",
          IS="3", SP="25-34", DO="10.24200/j30.2024.64476.3329")),
    ("خ. اشرفی",
     "سنجش سناریویی خط ۱۰ اتوبوس تندرو تهران با مدل تقاضای سفر و مدل بین‌المللی انتشار خودرو؛ داده اندازه‌گیری‌شده "
     "برای صحت‌سنجی انتشار در دست نبود.",
     dict(TY="JOUR", TI="بررسی اثرات گسترش اتوبوس‌های تندرو شهری بر ترافیک و آلودگی هوا با استفاده از مدل EMME/2 و "
                        "IVE (مطالعه موردی: خط شماره ۱۰ مسیر برگشت دانشگاه آزاد به سمت میدان آزادی)",
          AU=["اشرفی, خسرو", "فاتحی, سید مهدی", "پوته‌ریگی, محمد"], PY="1397", T2="پژوهش در بهداشت محیط",
          VL="4", IS="3", SP="165-184", DO="10.22038/jreh.2018.35275.1242")),
    ("م. شیرین",
     "شبیه‌سازی فیزیکی NO₂ و ازن تهران با مدل جفت‌شده هواشناسی و شیمی جو و سیاهه جهانی: جای بیشینه NO₂ کم‌وبیش درست، "
     "ولی NO₂ ایستگاه‌ها بسیار کمتر از واقع.",
     dict(TY="JOUR", TI="مطالعه عددی موردی تغییرات زمانی–مکانی غلظت‌های سطحی دی‌اکسید نیتروژن و ازن در تهران با "
                        "استفاده از مدل WRF-Chem",
          AU=["شیرین, مژگان", "قرایلو, مریم", "علی‌اکبری بیدختی, عباسعلی", "پگاه‌فر, نفیسه"], PY="1402",
          T2="فیزیک زمین و فضا", VL="49", IS="2", SP="471-490", DO="10.22059/jesphys.2022.346020.1007449")),
]


def ris_record(d):
    lines = [f"TY  - {d['TY']}", f"TI  - {d['TI']}"] + [f"AU  - {a}" for a in d["AU"]] + [f"PY  - {d['PY']}"]
    for k in ("T2", "CY", "VL", "IS", "SP", "DO"):
        if k in d:
            lines.append(f"{k}  - {d[k]}")
    lines += ["LA  - fa", "N1  - سال انتشار به تقویم شمسی است.", "ER  - "]
    return "\n".join(lines)


def main():
    # ---------------------------------------------------------------- 1. the files of d154, kept
    ARCH.mkdir(exist_ok=True)
    if not A_NOTES.exists():
        A_NOTES.write_text(NOTES.read_text(encoding="utf-8"), encoding="utf-8")
        A_RIS.write_text(RIS.read_text(encoding="utf-8"), encoding="utf-8")
    old_notes = A_NOTES.read_text(encoding="utf-8")
    old_ris = A_RIS.read_text(encoding="utf-8")

    lists = [refs(docx_xml(c)) for c, _ in STEPS]
    x = docx_xml()
    cur = refs(x)
    assert [len(r) for r in lists] == [74, 72, 70, 70] and len(cur) == 79, [len(r) for r in lists]
    inv = [{t: n for n, t in r.items()} for r in lists]
    loc = where(x)
    assert sorted(loc) == list(range(1, 80)), sorted(set(range(1, 80)) ^ set(loc))

    # ---------------------------------------------------------------- 2. notes
    head, _, rest = old_notes.partition("\n**[1]**")
    body, _, dropped154 = ("**[1]**" + rest).partition("\n## منابع حذف‌شده در گام ۲۰ (د۱۵۴)")
    blocks = {}
    for b in re.split(r"\n(?=\*\*\[\d+\]\*\*)", body.strip()):
        m = re.match(r"\*\*\[(\d+)\]\*\* (.*)", b)
        blocks[int(m.group(1))] = (m.group(2).strip(), [l for l in b.strip().split("\n")[1:] if l.strip()])
    assert len(blocks) == 74 and all(blocks[n][0] == t for n, t in lists[0].items())

    fa = {t: (why, rec) for t in cur.values() for first, why, rec in FA_REFS if t.startswith(first)}
    assert len(fa) == 9
    entries, n_hist = [], 0
    for n, t in cur.items():
        if t in fa:
            entries.append("\n".join([f"**[{n}]** {t}", "- کجا: " + "، ".join(loc[n]), "- چرا: " + fa[t][0],
                                      "- افزوده در د۱۷۵ (آذر ۱۴۰۵): منبع فارسی؛ متن کامل مقاله خوانده شد."]))
            continue
        nums = [iv[t] for iv in inv] + [n]          # number after d154, d155, d157, d174, now
        lines = [f"**[{n}]** {t}", "- کجا: " + "، ".join(loc[n])]
        lines += [l for l in blocks[nums[0]][1] if not l.startswith("- کجا:")]
        # one line for each step that moved it: the number before that step
        hist = []
        for step, before, after in (("د۱۵۵", nums[0], nums[1]), ("د۱۵۷", nums[1], nums[2]),
                                    ("د۱۷۵", nums[3], nums[4])):
            if before != after:
                hist.append(f"- شماره پیش از {step} (آذر ۱۴۰۵): [{before}]")
        assert nums[2] == nums[3]                    # d158 to d174 kept the list
        n_hist += len(hist)
        entries.append("\n".join(lines + hist))

    dropped = []
    for step, a, b in (("د۱۵۵", 0, 1), ("د۱۵۷", 1, 2)):
        for t, n in inv[a].items():
            if t not in inv[b]:
                o = inv[0][t]
                dropped.append((step, n, o))
    assert [(s, o) for s, _, o in dropped] == [("د۱۵۵", 61), ("د۱۵۵", 63), ("د۱۵۷", 71), ("د۱۵۷", 72)], dropped

    note175 = ("> **د۱۵۵، د۱۵۷ و د۱۷۵ (آذر ۱۴۰۵، در `review/requests.md`).** کوتاه کردن فصل ۳ (د۱۵۵) دو منبع را برداشت "
               "(GPC و شپرد) و کوتاه کردن فصل ۴ (د۱۵۷) دو منبع دیگر را (شیفر و کوهن): ۷۴ منبع به ۷۰ رسید. د۱۷۵ نه منبع "
               "فارسی به فصل ۲ افزود: ۷۹ منبع. پس از هر گام، منابع به ترتیب نخستین ارجاع دوباره شماره خوردند؛ شماره "
               "پیش از هر گام زیر هر منبع آمده است. «کجا» از متن کنونی دوباره ساخته شد. جمله‌های «چرا» از گام‌های "
               "پیشین‌اند. چهار منبع برداشته‌شده، با یادداشت کاملشان، در پایان این فایل آمده‌اند. این فایل و "
               "`references_v2.ris` تا د۱۷۵ از د۱۵۴ به‌روز نشده بودند؛ همان دو فایل بی‌هیچ تغییری در "
               "`references_archive/` نگه داشته شده‌اند (`references_notes_v2_d154.md` و `references_v2_d154.ris`).")
    title, _, after = head.partition("\n\n")
    intro, _, notes_rest = after.partition("\n\n")
    out = title + "\n\n" + intro + "\n\n" + note175 + "\n\n" + notes_rest.rstrip() + "\n\n" + "\n\n".join(entries) + "\n"
    out += "\n## منابع حذف‌شده در د۱۵۵ و د۱۵۷\n\nشماره پیش از گام برداشته شدن، و یادداشت کامل منبع با شماره گام ۲۰ (د۱۵۴).\n\n"
    for step, n, o in dropped:
        t, lines = blocks[o]
        out += f"**{step}، [{n}]** {t}\n" + "\n".join(lines) + "\n\n"
    out += "## منابع حذف‌شده در گام ۲۰ (د۱۵۴)" + dropped154.rstrip() + "\n"
    NOTES.write_text(out, encoding="utf-8")

    # ---------------------------------------------------------------- 3. RIS
    recs = [r.strip("\n") for r in re.split(r"(?<=ER  - )\n", old_ris) if r.strip()]
    assert len(recs) == 74

    def norm(s):
        return re.sub(r"[^a-z0-9]", "", s.lower())
    for k, r in enumerate(recs, 1):                 # the records of d154 are in the order of d154
        ti = re.search(r"^TI  - (.*)$", r, re.M) or re.search(r"^N1  - (.*)$", r, re.M)
        key = norm(ti.group(1))[:40]
        assert key and key in norm(lists[0][k]), (k, r.split("\n")[1][:60])
    new_recs = []
    for n, t in cur.items():
        new_recs.append(ris_record(fa[t][1]) if t in fa else recs[inv[0][t] - 1])
    RIS.write_text("\n\n".join(new_recs) + "\n", encoding="utf-8")
    print(f"notes: {len(entries)} entries ({len(fa)} Persian), {n_hist} number lines added, {len(dropped)} dropped "
          f"kept; RIS: {len(new_recs)} records; archive: {A_NOTES.name}, {A_RIS.name}")


if __name__ == "__main__":
    main()
