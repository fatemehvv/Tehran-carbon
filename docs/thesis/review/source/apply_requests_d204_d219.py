# -*- coding: utf-8 -*-
"""Requests d204 to d219 (logged 4 Dey 1405): sections 3-4-15 to 3-5, the low-wind rule taken out (d205).

    python apply_requests_d204_d219.py <unpacked docx dir> main|full|ch35 <dir with fa_rq3_returns.png, fa_rq4_scorecard.png>

main is thesis_v2_chapters_1-5.docx, full is review/thesis_v2_ch3-4_RQ1-RQ4.docx and ch35 review/thesis_v2_ch3-5.docx.
Paragraphs are found by their text. The pictures are drawn by fig_d205/draw_d205.py (same size as before).
  d204 3-4-15 paragraph; d205 the low-wind rule out of tables (3-8), (4-10), (4-12), the summary of hypotheses, 3-4-18,
  4-2-10, 5-2 (main and ch35) and figures (4-7), (4-9); d206 d207 table (3-8); d208 d209 the first paragraph of 3-4-16
  with relation (8-3); d210 observation; d211 d212 budget price with relation (9-3); d213 training; d214 evaluation;
  d215 d216 3-4-17, the CVaR relation becomes (10-3); d217 d218 3-4-18; d219 3-5 as a list.
Citations taken out leave a reference without a citation only where it was cited once: such references are taken out of
the list and the list is numbered again in the order of first citation.
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apply_requests_d161 as L  # noqa: E402
from apply_requests_d179_d190 import Doc, PARA, TBL, WT, FA, EN, NB, cells  # noqa: E402

# ------------------------------------------------------------------ texts
P204 = ("سیاست‌های ایستا قاعده‌های ثابتی‌اند که عامل با آن‌ها سنجیده می‌شود. پنج خانواده تعریف شد (جدول ۳-۸). دو "
        "خانواده محدودیت را تنها در چند منطقه می‌گذارند: یکی در مناطقی که پیش‌بینی پایه آلودگی بیشتری دارند و دیگری "
        "در مناطقی که سفرهای خودرویی ورودی به آن‌ها بیشترین کیلومتر را دارند، چون محدودیت تنها همین سفرها را کم "
        "می‌کند. پارامترهای هر خانواده روی سال آموزش و با دوره‌هایی جدا از دوره‌های ارزیابی تنظیم شد.")
P209A = ("قاعده‌های ایستای ساده رقیب‌های قوی‌اند (بخش ۲-۳-۹)؛ از این رو عامل به روش یادگیری سیاست "
         "باقی‌مانده{FN:Residual policy learning} ساخته شد: از بهترین سیاست ایستای سال آموزش، «قاعده پایه»، آغاز "
         "می‌کند و تنها اصلاح آن را می‌آموزد. عمل عامل در روز t یک عدد c_{t} میان ‎-۱ و ۱ است و محدودیت آن روز در "
         "مناطق قاعده پایه از رابطه (۳-۸) به دست می‌آید:")
P209B = ("در این رابطه r_{0} محدودیت قاعده پایه است؛ پس محدودیت روزانه نصف تا یک‌ونیم برابر آن است و از ۳۰ درصد "
         "بیشتر نمی‌شود. به این ترتیب، جای محدودیت را قاعده پایه و زمان و شدت آن را عامل تعیین می‌کند.")
P210 = ("**مشاهده.** عامل در آغاز هر روز آنچه را می‌بیند که یک مدیر شهری پیش از آغاز همان روز می‌داند. این مشاهده "
        "سه دسته دارد: زمان و بودجه، یعنی روز سال و بودجه باقی‌مانده؛ هوای همان روز، یعنی سرعت و جهت باد و دما، که "
        "در شبیه‌ساز به‌جای پیش‌بینی، هوای مشاهده‌شده است؛ و وضع شهر، یعنی پیش‌بینی پایه آلودگی مدل گراف و سهم "
        "انتشار جاده‌ای هر منطقه، به‌همراه سه پیامد روز قبل: سهم انتقال به حمل‌ونقل همگانی، کاهش CO₂ و تغییر زمان "
        "سفر. شدت آلودگی و مواجهه جزو مشاهده نیستند.")
P212A = ("**قیمت بودجه در آموزش.** عامل هزینه مصرف بودجه را تنها ماه‌ها بعد، وقتی بودجه تمام می‌شود، می‌بیند و از "
         "این رو به مصرف زودهنگام آن می‌گراید. برای رفع این مشکل، پاداش آموزش با شکل‌دهی پاداش مبتنی بر "
         "پتانسیل{FN:Potential-based reward shaping} به صورت رابطه (۳-۹) تغییر داده شد:")
P212B = ("در این رابطه r_{t} پاداش رابطه (۳-۷)، B_{t} روزهای باقی‌مانده بودجه و p قیمت یک روز بودجه، یعنی میانگین "
         "بازده قاعده پایه تقسیم بر ۳۰، است و پتانسیل Φ در پایان دوره صفر است. پس هر روز به اندازه بودجه‌ای که مصرف "
         "می‌شود از پاداش کم می‌شود و عامل هزینه مصرف را همان روز می‌بیند. این تغییر سیاست بهینه را عوض نمی‌کند و "
         "همه عددهای گزارش‌شده با پاداش رابطه (۳-۷) به دست آمده‌اند.")
P213_END_OLD = "تنظیمات عامل پیش از اجرای اصلی و تنها با سال ۱۴۰۲ انتخاب و ثبت شدند."
P213_END_NEW = "تنظیمات عامل تنها با سال ۱۴۰۲ انتخاب و ثبت شد."
P214 = ("**ارزیابی.** هر سیاست روی ۳۰ دوره هر سال ارزیابی شد. با اعداد تصادفی مشترک، دوره k برای همه سیاست‌ها "
        "پارامترهای رفتاری و نویز یکسان دارد؛ پس اختلاف دو سیاست در هر دوره تنها از خود سیاست‌ها می‌آید. دو انتقال "
        "زمانی اصلی، آموزش روی ۱۴۰۲ و آزمون روی ۱۴۰۳ و برعکس است. نسخه پیشین عامل در پیوست ب آمده است.")
P216 = ("در این رابطه G_{(j)} بازده‌های سال آزمون است که از کم به زیاد مرتب شده‌اند و K تعداد دوره‌هاست؛ با ۳۰ دوره، "
        "این سنجه میانگین سه بدترین بازده است. برای سنجش ارزش شبیه‌سازی پیش از اجرا، دو راه انتخاب سیاست مقایسه شد. "
        "در انتخاب با شبیه‌سازی، سیاستی برگزیده می‌شود که روی سال آموزش بیشترین بازده را دارد. بدون شبیه‌سازی، "
        "تصمیم‌گیرنده نمی‌داند کدام سیاست بهتر است؛ پس ریسک مورد انتظار انتخاب او میانگین ریسک همه ۲۹ سیاست مجموعه "
        "است. برای هر سیاست، سهم دوره‌هایی که از بدون اقدام بدتر بود نیز گزارش شد. سپس هر یافته به یک ابزار سیاستی "
        "تهران و نهاد مسئول آن پیوند داده شد و نمونه اولیه یک داشبورد تصمیم‌یار ساخته شد که نتایج ازپیش‌محاسبه‌شده "
        "را بدون نیاز به اینترنت نمایش می‌دهد.")
P217 = ("**بازه اطمینان.** بازه‌های اطمینان ۹۵ درصد به روش بوت‌استرپ{FN:Bootstrap} محاسبه شدند. در مدل‌های پیش‌بینی "
        "NO₂، برای لحاظ کردن وابستگی مکانی درون بلوک‌ها، ۱۲ بلوک مکانی با جایگذاری بازنمونه‌گیری شدند و در ارزیابی "
        "سیاست‌ها، همین کار روی دوره‌های شبیه‌سازی انجام شد. تعداد تکرارهای بوت‌استرپ ۲۰۰۰ بود و تنها در مدل‌های "
        "پیش‌بینی روزانه، به دلیل هزینه محاسباتی، به ۵۰۰ کاهش یافت. برای سنجش اختلاف دو گزینه، بازنمونه‌های یکسانی "
        "برای هر دو به کار رفت.")
P218_A = ("در پرسش‌های سوم و چهارم هم بازه هر دو انتقال باید بالای صفر باشد و در ۱۴۰۴ بازه همان ارزیابی ملاک است.",
          "در پرسش‌های سوم و چهارم هم بازه هر دو انتقال باید بالای صفر باشد. در ۱۴۰۴، که تنها یک ارزیابی دارد، بازه "
          "همان ارزیابی باید بالای صفر باشد.")
P218_B = ("از این رو آزمون‌های ویژه بلوک‌های کم" + NB + "[{C43}] نیز انجام شد (پیوست الف-۱).",
          "از این رو اختلاف دو مدل با آزمون‌هایی هم سنجیده شد که برای تعداد کم بلوک مناسب‌اند (پیوست الف-۱).")
P219_INTRO = "صحت‌سنجی در چهار سطح انجام شد:"
P219_ITEMS = [
    "بیرون از نمونه: همه معیارها روی بلوک‌های آزمون، سال دیگر و سال مستقل ۱۴۰۴ محاسبه شدند.",
    "مقایسه با رقیب: هر مدل پیشنهادی با بهترین رقیب خود مقایسه شد؛ در پرسش دوم، نقشه ماندگاری{FN:Persistence Map}، "
    "یعنی نقشه مشاهده‌شده همان ماه در سال دیگر، مرجع پایه بود.",
    "مقایسه با منابع بیرونی: سیاهه با سیاهه پیشین تهران و با ادیاک و ادگار، و سرعت‌های مدل ترافیک با سرعت‌های "
    "گزارش‌شده مقایسه شدند (بخش‌های ۴-۲-۱ و ۴-۲-۲)؛ ولی مدل ترافیک با همین سرعت‌ها کالیبره شده بود و این مقایسه "
    "مستقل نیست.",
    "حساسیت: حساسیت نتایج به تعداد لایه‌های گراف، روش تقسیم داده‌ها، ترکیب شاخه آلودگی و وزن‌های پاداش بررسی شد و "
    "خطای تقریب‌گر خطی مواجهه هم اندازه‌گیری شد."]
P219_LIMIT = ("صحت‌سنجی یک محدودیت مهم دارد: شبیه‌ساز با پیامد واقعی یک سیاست ترافیکی مقایسه نشده است، زیرا داده قبل "
              "و بعد از تغییر سیاست در دسترس نبود. دیگر محدودیت‌ها در بخش ۵-۴ آمده‌اند.")
BULLET_PPR = ('<w:pPr><w:pStyle w:val="ListParagraph"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="23"/></w:numPr>'
              '<w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>')
CH5_CALM = "در برابر قاعده روزهای کم‌باد، که به رویه کنونی نزدیک‌تر است، این برتری ‎+۱۳٫۹ و ‎+۱۲٫۷ بود. "
H4_CALM = ("برتری در برابر قاعده روزهای کم‌باد، که به رویه کنونی محدودیت در روزهای آلوده نزدیک‌تر است، ‎+۱۳٫۹ و ‎+۱۲٫۷ "
           "است؛ برای این دو عدد بازه حساب نشد.")
H4_NEW = {"۱۳٫۱۶": "۱۲٫۱۰", "۱۲٫۸۸": "۱۱٫۸۸", "۱۳٫۵۹": "۱۲٫۴۶", "۱۲٫۰۱": "۱۱٫۰۳", "۱۱٫۷۱": "۱۰٫۷۸", "۱۲٫۴۸": "۱۱٫۴۳"}

# ------------------------------------------------------------------ equations (the style of relations (7-3) and (8-3))
FONT = '<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr>'
CTRL = f"<m:ctrlPr>{FONT}</m:ctrlPr>"


def mr(t, plain=False):
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if plain else ""
    sp = ' xml:space="preserve"' if t != t.strip() else ""
    return f"<m:r>{sty}{FONT}<m:t{sp}>{escape(t)}</m:t></m:r>"


def sub(e, s):
    return f"<m:sSub><m:sSubPr>{CTRL}</m:sSubPr><m:e>{e}</m:e><m:sub>{s}</m:sub></m:sSub>"


def paren(e):
    return f"<m:d><m:dPr>{CTRL}</m:dPr><m:e>{e}</m:e></m:d>"


EQ8 = (sub(mr("r"), mr("t")) + mr("=") +
       f'<m:func><m:funcPr>{CTRL}</m:funcPr><m:fName>{mr("min", True)}</m:fName><m:e>' +
       paren(mr("0.3, ") + sub(mr("r"), mr("0")) + paren(mr("1+0.5") + sub(mr("c"), mr("t")))) + "</m:e></m:func>")
TILDE_R = f'<m:acc><m:accPr><m:chr m:val="̃"/>{CTRL}</m:accPr><m:e>{mr("r")}</m:e></m:acc>'
EQ9 = (sub(TILDE_R, mr("t")) + mr("=") + sub(mr("r"), mr("t")) + mr("+") + sub(mr("Φ"), mr("t+1")) + mr("−") +
       sub(mr("Φ"), mr("t")) + mr(",   ") + sub(mr("Φ"), mr("t")) + mr("=") + mr("p") + mr("·") + sub(mr("B"), mr("t")))


def eq_para(template: str, omml: str, num: str) -> str:
    head = template[:template.index("<m:oMath>")]
    tail = template[template.index("</m:oMath>") + len("</m:oMath>"):]
    tail2, c = re.subn(r"\([۰-۹]+-۳\)</w:t>", f"({num}-۳)</w:t>", tail, count=1)
    assert c == 1
    return head + "<m:oMath>" + omml + "</m:oMath>" + tail2


# ------------------------------------------------------------------ helpers
def ppr(p: str) -> str:
    return re.search(r"<w:pPr>.*?</w:pPr>", p, re.S).group(0)


def para_from(pPr: str, markup: str, d: Doc, fn_runs: dict[str, str] | None = None) -> str:
    out = []
    for k, t in L.parse(markup):
        if k == "FN":
            out.append(fn_runs.pop(t) if fn_runs and t in fn_runs else d.new_note(t))
        elif t:
            out.append(L.run(k, t))
    return "<w:p>" + pPr + "".join(out) + "</w:p>"


def table_after(d: Doc, cap_start: str) -> re.Match:
    cap = d.find(cap_start)
    tm = TBL.search(d.x, cap.end())
    assert d.x[cap.end():tm.start()].strip() == "", cap_start
    return tm


def table_with(d: Doc, text: str) -> re.Match:
    hits = [m for m in TBL.finditer(d.x) if text in L.ptext(m.group(0))]
    assert len(hits) == 1, (text, len(hits))
    return hits[0]


def drop_row(d: Doc, tm: re.Match, first_cell: str) -> None:
    tb = tm.group(0)
    rows = [r for r in re.findall(r"<w:tr\b.*?</w:tr>", tb, re.S) if L.ptext(cells(r)[0]).strip() == first_cell]
    assert len(rows) == 1, first_cell
    d.x = d.x[:tm.start()] + tb.replace(rows[0], "", 1) + d.x[tm.end():]


def sub_in_table(d: Doc, tm: re.Match, pairs: dict[str, str]) -> None:
    tb = tm.group(0)
    for a, b in pairs.items():
        assert tb.count(a) == 1, (a, tb.count(a))
        tb = tb.replace(a, b)
    d.x = d.x[:tm.start()] + tb + d.x[tm.end():]


def set_first_text(cell_xml: str, text: str) -> str:
    ts = WT.findall(cell_xml)
    assert len(ts) >= 1
    out = WT.sub(lambda m: '<w:t xml:space="preserve">' + escape(text) + "</w:t>", cell_xml, count=1)
    return WT.sub(lambda m: m.group(0) if m.group(2) == text else m.group(1) + m.group(3), out)


def refs_section(d: Doc):
    h = [m for m in PARA.finditer(d.x) if 'w:val="Heading1"' in m.group(0) and L.ptext(m.group(0)).strip() == "مراجع"]
    assert len(h) == 1
    A = h[0].end()
    ents = [m for m in PARA.finditer(d.x, A) if re.match(r"\[\d+\]", L.ptext(m.group(0)))]
    return A, ents


def cited_order(d: Doc, A: int) -> list[int]:
    order = []
    for m in PARA.finditer(d.x[:A]):
        if 'w:val="TOC' in m.group(0)[:400]:
            continue
        for c in re.findall(r"\[([۰-۹]+)\]", L.ptext(m.group(0))):
            if int(c.translate(EN)) not in order:
                order.append(int(c.translate(EN)))
    return order


def tidy_refs(d: Doc) -> tuple[list[str], int]:
    """references without a citation taken out; the rest numbered in the order of first citation."""
    A, ents = refs_section(d)
    labs = [int(re.match(r"\[(\d+)\]", L.ptext(m.group(0))).group(1)) for m in ents]
    assert labs == list(range(1, len(labs) + 1))
    order = cited_order(d, A)
    assert set(order) <= set(labs), "a citation with no reference"
    gone = [lab for lab in labs if lab not in order]
    sep = [d.x[a.end():b.start()] for a, b in zip(ents, ents[1:])]
    assert all(s.strip() == "" for s in sep)
    by = {lab: m.group(0) for lab, m in zip(labs, ents)}
    dropped = [L.ptext(by[g])[:60] for g in gone]
    new = {old: k for k, old in enumerate(order, 1)}
    head = re.sub(r"\[([۰-۹]+)\]", lambda mm: "[" + str(new[int(mm.group(1).translate(EN))]).translate(FA) + "]",
                  d.x[:A])
    parts = []
    for k, old in enumerate(order, 1):
        q, c = re.subn(r"<w:t>\[\d+\]</w:t>", f"<w:t>[{k}]</w:t>", by[old], count=1)
        assert c == 1
        parts.append(q)
    B = ents[-1].end()
    tail = d.x[B:]
    assert not re.search(r"\[[۰-۹]+\]", "".join(L.ptext(m.group(0)) for m in PARA.finditer(tail))), "citation after refs"
    d.x = head + d.x[A:ents[0].start()] + "".join(parts) + tail
    return dropped, sum(1 for o in order if new[o] != o)


def renumber_notes(d: Doc) -> None:
    notes = {m.group(1): m.group(0) for m in re.finditer(r'<w:footnote w:id="(\d+)">.*?</w:footnote>', d.fx, re.S)}
    refs = re.findall(r'<w:footnoteReference w:id="(\d+)"/>', d.x)
    assert sorted(refs, key=int) == sorted(notes, key=int) and len(refs) == len(set(refs)), "orphan footnotes"
    new_id = {r: str(k + 1) for k, r in enumerate(refs)}
    i0 = d.fx.index('<w:footnote w:id="')
    rest = re.sub(r'<w:footnote w:id="\d+">.*?</w:footnote>', "", d.fx[i0:], flags=re.S)
    assert rest == "</w:footnotes>", rest[:200]
    d.fx = d.fx[:i0] + "".join(notes[r].replace(f'<w:footnote w:id="{r}">', f'<w:footnote w:id="{new_id[r]}">', 1)
                               for r in refs) + rest
    d.x = re.sub(r'<w:footnoteReference w:id="(\d+)"/>', lambda m: f'<w:footnoteReference w:id="{new_id[m.group(1)]}"/>',
                 d.x)


def picture(folder: Path, d: Doc, caption_start: str, png: Path) -> str:
    cap = d.find(caption_start)
    prev = list(PARA.finditer(d.x[:cap.start()]))[-1].group(0)
    rid = re.findall(r'r:embed="(rId\d+)"', prev)
    assert len(rid) == 1, caption_start
    rel = (folder / "word/_rels/document.xml.rels").read_text(encoding="utf-8")
    target = re.search(rf'Id="{rid[0]}"[^>]*Target="([^"]+)"', rel) or re.search(rf'Target="([^"]+)"[^>]*Id="{rid[0]}"', rel)
    f = folder / "word" / target.group(1)
    from PIL import Image
    assert Image.open(f).size == Image.open(png).size, (f, png)
    shutil.copyfile(png, f)
    return target.group(1)


# ------------------------------------------------------------------ main
def main(folder: str, which: str, figs: str) -> None:
    assert which in ("main", "full", "ch35")
    F = Path(folder)
    d = Doc(F)
    x0, f0 = d.x, d.fx
    assert "پنج خانواده تعریف شد" not in d.x, "this file already has d204 to d219"
    A, ents = refs_section(d)
    labs0 = {L.ptext(m.group(0)).split("\t")[0]: L.ptext(m.group(0)) for m in ents}
    num = {k: v for k, v in ((k, re.search(key, "\n".join(labs0.values()))) for k, key in (
        ("res", r"\[(\d+)\][^\n]*Residual policy"), ("prox", r"\[(\d+)\][^\n]*Proximal policy"),
        ("pot", r"\[(\d+)\][^\n]*Policy invariance"), ("cvar", r"\[(\d+)\][^\n]*onditional value"),
        ("boot", r"\[(\d+)\][^\n]*Introduction to the Bootstrap"), ("few", r"\[(\d+)\][^\n]*Cluster-robust")))}
    C = {k: v.group(1).translate(FA) for k, v in num.items()}
    log = []

    # d204, d205-1
    d.edit("سیاست‌های ایستا قاعده‌های ثابتی‌اند", P204, label="d204")
    log.append("d204")
    # d205-2, d206, d207: table (3-8)
    tm = table_after(d, "جدول (۳-۸) خانواده‌های سیاست ایستا")
    drop_row(d, tm, "روزهای کم‌باد (مقایسه ثانویه)")
    tm = table_after(d, "جدول (۳-۸) خانواده‌های سیاست ایستا")
    tb = tm.group(0)
    row = [r for r in re.findall(r"<w:tr\b.*?</w:tr>", tb, re.S) if L.ptext(cells(r)[0]).strip() == "فصل سرد"][0]
    c1 = cells(row)[1]
    assert L.ptext(c1) == "همان، فقط در آبان تا بهمن"
    row2 = row.replace(c1, set_first_text(c1, "r یکسان در همه مناطق، فقط آبان تا بهمن"), 1)
    d.x = d.x[:tm.start()] + tb.replace(row, row2, 1) + d.x[tm.end():]
    cap = d.find("جدول (۳-۸) خانواده‌های سیاست ایستا")
    q = cap.group(0)
    q2 = re.sub(r"(<w:t(?: [^>]*)?>)([^<]*?) و شبکه جست‌وجو(</w:t>)", r"\1\2\3", q, count=1)
    assert q2 != q and L.ptext(q2) == "جدول (۳-۸) خانواده‌های سیاست ایستا", L.ptext(q2)
    d.x = d.x[:cap.start()] + q2 + d.x[cap.end():]
    log += ["d205 table 3-8", "d206", "d207"]

    # d208, d209: first paragraph of 3-4-16, relation (8-3)
    cvar = [m for m in PARA.finditer(d.x) if "<m:oMath>" in m.group(0) and ">CVaR<" in m.group(0)]
    assert len(cvar) == 1 and "(۸-۳)" in L.ptext(cvar[0].group(0))
    eq_tmpl = cvar[0].group(0)
    m = d.find("قاعده‌های ایستای ساده رقیب‌های قوی‌اند")
    old = m.group(0)
    assert f"[{C['res']}]" in L.ptext(old)
    d.edit("قاعده‌های ایستای ساده رقیب‌های قوی‌اند", P209A, new_fns=["Residual policy learning"], label="d208 d209")
    m = d.find("قاعده‌های ایستای ساده رقیب‌های قوی‌اند")
    d.insert_after(m.end(), eq_para(eq_tmpl, EQ8, "۸") + para_from(ppr(m.group(0)), P209B, d))
    log += ["d208", "d209"]

    # d210
    d.edit("مشاهده. عامل در آغاز", P210, label="d210")
    log.append("d210")
    # d211, d212: relation (9-3)
    m = d.find("قیمت بودجه در آموزش")
    assert f"[{C['pot']}]" in L.ptext(m.group(0))
    d.edit("قیمت بودجه در آموزش", P212A, new_fns=["Potential-based reward shaping"], label="d211 d212")
    m = d.find("قیمت بودجه در آموزش")
    d.insert_after(m.end(), eq_para(eq_tmpl, EQ9, "۹") + para_from(ppr(m.group(0)), P212B, d))
    log += ["d211", "d212"]
    # d213: the paragraph keeps its PPO footnote
    d.edit("آموزش. عامل با الگوریتم", lambda s: s.replace(NB + f"[{C['prox']}]", "").replace(
        f" [{C['prox']}]", "").replace(P213_END_OLD, P213_END_NEW), label="d213")
    assert f"[{C['prox']}]" not in L.ptext(d.find("آموزش. عامل با الگوریتم").group(0))
    log.append("d213")
    # d214
    d.edit("ارزیابی. هر سیاست روی", P214, label="d214")
    log.append("d214")
    # d215
    d.edit("پرسش چهارم با جمع‌بندی نتایج", lambda s: re.sub(rf"[ {NB}]\[{C['cvar']}\]", "", s).replace(
        "(رابطه ۳-۸)", "(رابطه ۳-۱۰)"), label="d215")
    assert "(رابطه ۳-۱۰)" in L.ptext(d.find("پرسش چهارم با جمع‌بندی نتایج").group(0))
    log.append("d215")
    # CVaR relation (8-3) -> (10-3)
    cv = [m for m in PARA.finditer(d.x) if "<m:oMath>" in m.group(0) and ">CVaR<" in m.group(0)][0]
    q = cv.group(0).replace(">(۸-۳)</w:t>", ">(۱۰-۳)</w:t>", 1)
    assert q != cv.group(0)
    d.x = d.x[:cv.start()] + q + d.x[cv.end():]
    # d216 (and d205-3)
    d.edit("در این رابطه G", P216, label="d216")
    log.append("d216")
    # d217
    d.edit("بازه اطمینان. بازه‌های", P217, label="d217")
    log.append("d217")
    # d218 (and d205-4)
    def f218(s):
        a, b = P218_A
        assert a in s
        s = s.replace(a, b)
        a, b = P218_B[0].replace("{C43}", C["few"]), P218_B[1]
        assert a in s, a
        return s.replace(a, b)
    d.edit("شیوه خواندن نتایج", f218, label="d218")
    d.edit("در هر پرسش، مدل یا سیاست", lambda s: s.replace("عامل با بهترین سیاست ایستا به‌جز روزهای کم‌باد،",
                                                         "عامل با بهترین سیاست ایستا،"), label="d205-4")
    log += ["d218", "d205-4"]

    # d219: 3-5 as a list
    m1 = d.find("صحت‌سنجی در چهار سطح انجام شد")
    pcs = L.pieces(m1.group(0), L.footnotes(d.fx))
    fn = {t: xml for k, xml, t in pcs if k == "FN"}
    assert list(fn) == ["Persistence Map"], list(fn)
    pp = ppr(m1.group(0))
    new = para_from(pp, P219_INTRO, d) + "".join(para_from(BULLET_PPR, t, d, fn) for t in P219_ITEMS)
    assert not fn
    d.x = d.x[:m1.start()] + new + d.x[m1.end():]
    d.edit("صحت‌سنجی سه محدودیت دارد", P219_LIMIT, label="d219 limit")
    log.append("d219")

    # d205: chapter 4 and 5
    drop_row(d, table_with(d, "عامل یادگیری تقویتی (میانگین سه بذر)"), "روزهای کم‌باد")
    d.edit("برای سنجش ارزش شبیه‌سازی پیش از اجرا، ریسک", lambda s: s.replace("از میان ۳۸ سیاست برگزیده شد",
                                                                           "از میان ۲۹ سیاست برگزیده شد"), label="d205-6")
    sub_in_table(d, table_with(d, "سیاست‌های زیان‌آور از ۳۸"), {"از ۳۸": "از ۲۹", **H4_NEW})
    d.edit("بازه‌ها در هر دو انتقال بالای صفرند", lambda s: s.replace("حدود ۱۳٫۵ است", "حدود ۱۴٫۵ است").replace(
        " " + H4_CALM, ""), label="d205-8")
    assert "کم‌باد" not in L.ptext(d.find("بازه‌ها در هر دو انتقال بالای صفرند").group(0))
    d.edit("انتخاب سیاست با شبیه‌سازی ده درصد", lambda s: s.replace("در مجموعه ۳۸ سیاست", "در مجموعه ۲۹ سیاست"),
           label="d205-9")
    tm = table_with(d, "دوم، بخش ب")
    tb = tm.group(0)
    old_c = "بازه هر دو انتقال بالای صفر (‎+۱۳٫۱۶ و ‎+۱۲٫۰۱)؛ در برابر قاعده روزهای کم‌باد هم برتری همین اندازه است"
    hit = [c for c in re.findall(r"<w:tc>.*?</w:tc>", tb, re.S) if L.ptext(c) == old_c]
    assert len(hit) == 1
    d.x = d.x[:tm.start()] + tb.replace(hit[0], set_first_text(hit[0], "بازه هر دو انتقال بالای صفر (‎+۱۲٫۱۰ و ‎+۱۱٫۰۳)"),
                                        1) + d.x[tm.end():]
    if which in ("main", "ch35"):
        d.edit("پرسش چهارم. بهترین سیاست", lambda s: s.replace(CH5_CALM, ""), label="d205-11")
    log.append("d205")
    pics = [picture(F, d, "شکل (۴-۷) بازده سیاست‌های ایستا", Path(figs) / "fa_rq3_returns.png"),
            picture(F, d, "شکل (۴-۹) کاهش CO₂ در برابر", Path(figs) / "fa_rq4_scorecard.png")]

    # footnotes in mark order, references
    renumber_notes(d)
    dropped, moved = tidy_refs(d)

    # ------------------------------------------------------------------ checks
    body = "\n".join(L.ptext(m.group(0)) for m in PARA.finditer(d.x) if 'w:val="TOC' not in m.group(0)[:400])
    for w in ("کم‌باد", "۳۸ سیاست", "زیان‌آور از ۳۸", "۱۳٫۱۶", "۱۲٫۰۱", "‎+۱۳٫۹", "شبکه جست‌وجو\t", "مقایسه ثانویه",
              "رابطه ۳-۸)", "(رابطه ۳-۹)"):
        assert w not in body, w
    eqn = re.findall(r"\(([۰-۹]+)-۳\)", "".join(L.ptext(m.group(0)) for m in PARA.finditer(d.x)
                                              if "<m:oMath>" in m.group(0)))
    assert [int(e.translate(EN)) for e in eqn] == list(range(1, 11)), eqn
    for t in ("Residual policy learning", "Potential-based reward shaping"):
        assert t in L.footnotes(d.fx).values()
    bs = lambda xx: re.findall(r'<w:bookmarkStart w:id="(\d+)" w:name="([^"]+)"', xx)  # noqa: E731
    assert bs(x0) == bs(d.x)
    for tag, extra in (("fldChar", 0), ("instrText", 0), ("<w:drawing", 0), ("<m:oMath>", 2)):
        assert d.x.count(tag) == x0.count(tag) + extra, tag
    n_fn = lambda ff: len(re.findall(r'<w:footnote w:id="\d+">', ff))  # noqa: E731
    d.doc.write_text(d.x, encoding="utf-8")
    d.fnx.write_text(d.fx, encoding="utf-8")
    print(f"{which}: {', '.join(log)}; footnotes {n_fn(f0)} -> {n_fn(d.fx)} (added {d.added}); pictures {pics}; "
          f"references dropped {dropped}; renumbered {moved}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
