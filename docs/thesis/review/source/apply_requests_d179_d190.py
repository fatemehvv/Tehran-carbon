# -*- coding: utf-8 -*-
"""Requests d179 to d190 (27 Azar 1405): section 3-4-14, the policy simulator, paragraph by paragraph.

    python apply_requests_d179_d190.py <unpacked main thesis> main
    python apply_requests_d179_d190.py <unpacked full ch3-4 copy (RQ1-RQ4)> full

The RQ1-RQ2 review copy is not changed (the author's wish).

What changes (requests.md has the reasons):
  d179  3-4-14 paragraph 1: why the step is one day («روزهای آرام و سرد»);
  d180  4-2-9: a new paragraph after «بازه‌ها در هر دو انتقال کاملاً بالای صفرند…», the same-year test;
  d181  main only: [60] Aslani et al. 2018 becomes Sheng et al. 2024 (2-3-9, gap 5 of 2-4, the reference list);
  d182  3-4-14 paragraph «کالیبراسیون»: the effective emission factor, with footnote «Effective Emission Factor»;
  d183  «واسنجی» becomes «کالیبراسیون» / «کالیبره» everywhere; the footnote «Calibration» moves to the first use
        (3-4-4 «کالیبراسیون ساعت اوج»); figure (3-3) is an image and is not changed here;
  d184  3-4-14 paragraph «اهرم‌ها»; main only: «۳۰ روز محدودیت کامل» in 1-7 and 5-2;
  d185  footnote «Policy Lever» at the first «اهرم» (main: 1-2 gap B; full: 3-4-14);
  d186  3-4-14 paragraph «رفتار», footnote «Triangular Distribution»;
  d187  3-4-14 paragraph «زمان سفر», footnotes «Person-hours», «Door-to-door Speed», and «Free-flow» at the first
        «جریان آزاد» (3-4-4); every «تأخیر» becomes «تاخیر»;
  d188  table (3-6): rows renamed, split and reordered, a row for the restriction budget;
  d189  3-4-14 paragraph «مواجهه», footnotes «Frozen Model» and «Additivity»;
  d190  3-4-14 paragraph «پاداش»: text before and after relation (3-7), a new table (3-7) of the reward terms, a
        paragraph after it, footnote «Return» at the first «بازده» of the body; the old table (3-7) becomes (3-8).
After the edits the footnote ids are numbered 1..N in the order of the marks (as in d173), and in the full copy the
references are renumbered in order of first citation (the rows of table (3-6) moved [۲۱]، [۲۲] before [۲۰]).
The script refuses a file that already has d179 to d190.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apply_requests_d161 as L  # noqa: E402

PARA = re.compile(r"<w:p\b(?:(?!<w:p\b).)*?</w:p>", re.S)
TBL = re.compile(r"<w:tbl>.*?</w:tbl>", re.S)
WT = re.compile(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)")
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
EN = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
NB = "\u00a0"
BANNED = ["مانند", "برای نمونه", "مثلا", "مثلاً", "از جمله", "می‌گردد", "گردید", "تأ", "أ", "إ", "واسنجی"]

# ------------------------------------------------------------------ texts
P1 = ("شبیه‌ساز در مقیاس ۲۲ منطقه شهرداری و برای ۱۴۰۲ و ۱۴۰۳ جداگانه ساخته شد. هر دوره یک سال و هر گام یک روز "
      "است، زیرا ابزارهای شهر روزانه به کار می‌روند و آلودگی تهران در روزهای آرام و سرد پاییز و زمستان اوج "
      "می‌گیرد. در این روزها جو پایدار است، باد کم است و وارونگی دما آلاینده‌ها را نزدیک زمین نگه می‌دارد.")

P2 = ("**کالیبراسیون.** ضریب انتشار مؤثر{FN:Effective Emission Factor} CO₂ به ازای هر کیلومتر–وسیله خودرو از "
      "سیاهه انتشار (بخش‌های ۳-۴-۳ و ۳-۴-۵) به دست آمد تا حالت پایه شبیه‌ساز با سیاهه همخوان باشد. ابتدا CO₂ "
      "خودروهای سبک، یعنی وسایل نقلیه‌ای که بنزین یا گاز طبیعی فشرده می‌سوزانند، در ۲۲ منطقه محاسبه شد. سپس کل "
      "پیمایش سالانه خودروهای شخصی و تاکسی‌ها در این مناطق، بر حسب کیلومتر–وسیله، از ماتریس سفر (بخش ۳-۴-۴) به "
      "دست آمد. این ضریب حاصل تقسیم انتشار بر کل پیمایش است: ۳۲۳ گرم بر کیلومتر در ۱۴۰۲ و ۳۲۸ گرم در ۱۴۰۳.")

P3 = ("**اهرم‌ها.** اهرم{LEVER} اصلی، مشابه طرح ترافیک تهران، محدودیت ورود خودرو به هر منطقه است. این اهرم با r "
      "نشان داده می‌شود، یعنی سهمی از سفرهای خودرویی ورودی به منطقه که حذف می‌شود، و سقف آن ۳۰ درصد فرض شد. بودجه "
      "سالانه محدودیت ۳۰ روز است. یک روز محدودیت ۳۰ درصدی در همه ۲۲ منطقه، یک روز از این بودجه را مصرف می‌کند. "
      "محدودیت ملایم‌تر یا محدودیت در مناطق کمتر، تنها کسری از یک روز را مصرف می‌کند. با پایان بودجه، تا آخر سال "
      "محدودیتی اعمال نمی‌شود. اهرم دوم، افزایش خدمات اتوبوس، تنها در نسخه ماهانه شبیه‌ساز به کار رفت، زیرا خدمات "
      "اتوبوس روزبه‌روز تغییر نمی‌کند (پیوست ب).")

P4 = ("**رفتار.** بخشی از سفرهای حذف‌شده به حمل‌ونقل همگانی منتقل می‌شوند و بقیه انجام نمی‌شوند. تقاضای خودرو "
      "هر روز به‌تصادف کمی بیشتر یا کمتر از روز معمول است و این نوسان با نویز لگ‌نرمال{FN:Log-normal Noise} "
      "ساخته می‌شود. پارامترهای رفتاری برای تهران برآورد نشده‌اند. از این رو در آغاز هر دوره، مقدار هر پارامتر "
      "به‌تصادف از یک توزیع مثلثی{FN:Triangular Distribution} برداشته می‌شود. عامل این مقدارها را مستقیم نمی‌بیند، "
      "ولی هر صبح می‌بیند که روز قبل چه سهمی از سفرهای حذف‌شده به حمل‌ونقل همگانی رفت (بخش ۳-۴-۱۶). سیاست‌ها "
      "باید در برابر این عدم قطعیت مقاوم باشند. مقادیر در ⟦جدول (۳-۶)⟧ آمده است.")

P5 = ("**زمان سفر.** زمان هر کیلومتر سفر خودرو در هر منطقه دو بخش دارد: زمان جریان آزاد، یعنی زمان سفر در خیابان "
      "خلوت، و تاخیر. با کم شدن کیلومتر–وسیله خودرو در یک منطقه، تاخیر آن منطقه بیش از آن کم می‌شود. اندازه این "
      "اثر را کشش تاخیر{FN:Delay Elasticity} (η) تعیین می‌کند. سپس نفر–ساعت{FN:Person-hours} کل سفرهای روز "
      "محاسبه می‌شود. سفرهای خودرویی باقی‌مانده با زمان تازه خود حساب می‌شوند. سفرهای منتقل‌شده با سرعت "
      "درب‌به‌درب{FN:Door-to-door Speed} حمل‌ونقل همگانی حساب می‌شوند. زمان سفرهای انجام‌نشده صرفه‌جویی شمرده "
      "نمی‌شود و به‌عنوان زیان به نفر–ساعت افزوده می‌شود، زیرا این سفرها برای مردم ارزش داشتند.")

P6 = ("**مواجهه.** ویژگی‌های جاده‌ای هر منطقه، یعنی انتشار جاده‌ای، کیلومتر–وسیله و نسبت حجم به ظرفیت، به اندازه "
      "تغییر شبیه‌سازی‌شده آن منطقه کاهش می‌یابند. سپس مدل گراف آموزش‌دیده طرح روزانه (بخش ۳-۴-۱۲)، با وزن‌های "
      "ثابت{FN:Frozen Model}، الگوی مکانی NO₂ همان روز را پیش‌بینی می‌کند. مواجهه جمعیت، یعنی سهم جمعیت ساکن در "
      "کانون‌های آلودگی، از این الگو با تعریف بخش ۳-۴-۱۱ به دست می‌آید. اجرای مدل کامل برای هر روز از هر دوره "
      "زمان‌بر است. از این رو تقریب‌گری خطی از آن به کار رفت. پیش از آموزش عامل، پاسخ مدل به کاهش ۳۰ درصدی "
      "ویژگی‌های جاده‌ای هر منطقه، برای هر روز سال جداگانه، یک بار محاسبه شد. الگوی هر سناریو از جمع پاسخ مناطق، "
      "به نسبت کاهش هر منطقه، ساخته می‌شود. این ساده‌سازی پذیرفتنی است، زیرا آزمون پاسخ مدل نشان داد اثر هر منطقه "
      "بیشتر محلی است و اثر مناطق جمع‌پذیر{FN:Additivity} است. خطای تقریب‌گر در برابر مدل کامل روی ۲۰ سناریوی "
      "تصادفی سنجیده شد (بخش ۴-۲-۹).")

P7A = ("**پاداش.** پاداش{FN:Reward} هر روز از چهار جزء ساخته می‌شود. هر جزء تغییر نسبی یکی از پیامدهای حمل‌ونقل "
       "جاده‌ای نسبت به حالت پایه همان روز است:")
P7B = "در این رابطه اندیس t روز را نشان می‌دهد و نمادها در جدول (۳-۷) آمده‌اند."
P7C = ("ضریب s شدت آلودگی همان روز است، یعنی میانگین NO₂ مشاهده‌شده آن روز تقسیم بر میانگین سال. وزن‌های λ، μ و "
       "κ برابر یک‌اند و پیش از اجرا ثبت شدند. یعنی یک درصد افزایش زمان سفر به اندازه یک درصد افزایش انتشار CO₂ "
       "نامطلوب است. تنها جزء مواجهه در شدت آلودگی ضرب می‌شود. از این رو کاهش مواجهه در روزهای آلوده ارزش بیشتری "
       "دارد. جزء CO₂ چنین وزنی ندارد، زیرا اثر CO₂ به روز انتشار بستگی ندارد. هیچ سیاستی شدت آلودگی را نمی‌بیند و "
       "عامل تنها می‌تواند آن را از آب‌وهوا و فصل استنباط کند. بازده{RETURN} هر دوره جمع پاداش روزهای آن سال است.")
T37_CAP = ("جدول (۳-۷)", " اجزای پاداش")
T37 = [("جزء", "تغییر", "مقدار پایه", "وزن"),
       ("کربن", "ΔC، کاهش خالص CO₂", "R، انتشار جاده‌ای در حالت پایه", "۱"),
       ("زمان سفر", "ΔT، تغییر نفر–ساعت سفر", "T₀، نفر–ساعت در حالت پایه", "λ"),
       ("انرژی (نسخه ماهانه)", "ΔE، انرژی خدمات افزوده اتوبوس", "E، انرژی سوخت جاده‌ای در حالت پایه", "μ"),
       ("مواجهه", "ΔPEX، تغییر مواجهه جمعیت", "PEX₀، مواجهه در حالت پایه", "κ × s")]

P_SAME_YEAR = ("عامل روی همان سال آموزش، با دوره‌های ارزیابی جدا از دوره‌های آموزش، نیز سنجیده شد. برتری آن بر "
               "قاعده پایه ۴٫۲ درصد در ۱۴۰۲ و ۳٫۹ درصد در ۱۴۰۳ بود. این آزمون حکم فرضیه را تعیین نمی‌کند، زیرا هوا "
               "و ترتیب روزهای آلوده در آموزش و ارزیابی یک سال یکی است و تنها نویز تقاضا و پارامترهای رفتاری تغییر "
               "می‌کند. عاملی که روی ۱۴۰۲ آموزش دید، روی ۱۴۰۳ نیز برتری خود را از دست نداد (۴٫۹ درصد). از این رو "
               "برتری آن از به خاطر سپردن هوای سال آموزش نیامده است. برتری عامل ۱۴۰۳ در سال دیگر کمتر شد (۲٫۷ "
               "درصد) و همچنان بالای صفر ماند.")

ASLANI_OLD = ("اسلانی{FN:M. Aslani et al.} و همکاران (۲۰۱۸) کنترل‌گر چراغ راهنمایی را با یادگیری تقویتی باقی‌مانده "
              "ساختند. زمان سفر حدود ۱۵ درصد کمتر از کنترل زمان‌ثابت بهینه‌شده شد" + NB + "[۶۰].")
SHENG_NEW = ("شنگ{FN:Z. Sheng et al.} و همکاران (۲۰۲۴) عامل کنترل مسیر خودروی خودران را بر یک مدل سنتی رانندگی "
             "بنا کردند تا عامل از صفر نیاموزد. هدف، میرا کردن موج‌های توقف و حرکت در ترافیک مختلط بود. این عامل با "
             "نمونه کمتر از عامل‌های پایه یاد گرفت و جریان ترافیک روان‌تری ساخت" + NB + "[۶۰].")
REF60_OLD = ('M. Aslani, S. Seipel, and M. Wiering, "Continuous residual reinforcement learning for traffic signal '
             'control optimization," Canadian Journal of Civil Engineering, vol. 45, no. 8, pp. 690–702, 2018, '
             'doi: 10.1139/cjce-2017-0408.')
REF60_NEW = ('Z. Sheng, Z. Huang, and S. Chen, "Traffic expertise meets residual RL: Knowledge-informed model-based '
             'residual reinforcement learning for CAV trajectory control," Communications in Transportation '
             'Research, vol. 4, 100142, 2024, doi: 10.1016/j.commtr.2024.100142.')

# table (3-6): (name, key of the old row whose value and source cells are kept, or (value, source))
OLD_ETA = "کشش تأخیر نسبت به حجم خودرو (η)"
T36 = [("سهم انتقال به حمل‌ونقل همگانی", "سهم سفرهای حذف‌شده که به حمل‌ونقل همگانی منتقل می‌شوند"),
       ("کشش تاخیر نسبت به حجم خودرو (η)", OLD_ETA),
       ("نویز روزانه تقاضا (انحراف معیار)", "نویز روزانه تقاضا (انحراف معیار)"),
       ("ضریب سرنشین خودرو", "ضریب سرنشین خودرو"),
       ("سرعت درب‌به‌درب حمل‌ونقل همگانی", "سرعت درب‌به‌درب حمل‌ونقل همگانی"),
       ("سقف محدودیت ورود", ("۳۰ درصد", "فرض پژوهش")),
       ("بودجه سالانه محدودیت ورود", ("۳۰ روز محدودیت ۳۰ درصدی در همه مناطق", "فرض پژوهش")),
       ("افزایش سهم انتقال به حمل‌ونقل همگانی با دو برابر شدن خدمات اتوبوس (نسخه ماهانه)",
        "افزایش این سهم در بیشینه خدمات اتوبوس"),
       ("کشش تقاضای اتوبوس نسبت به خدمات (نسخه ماهانه)", "کشش تقاضای اتوبوس نسبت به خدمات"),
       ("سهم مسافران تازه اتوبوس که پیش‌تر با خودرو سفر می‌کردند (نسخه ماهانه)",
        "سهم مسافران تازه اتوبوس که پیش‌تر با خودرو سفر می‌کردند"),
       ("سقف افزایش خدمات اتوبوس (نسخه ماهانه)", ("دو برابر", "فرض پژوهش")),
       ("بودجه سالانه خدمات افزوده اتوبوس (نسخه ماهانه)", "بودجه سالانه خدمات افزوده اتوبوس (نسخه ماهانه)")]
OLD_CAPS = "بیشینه محدودیت ورود؛ بیشینه افزایش خدمات اتوبوس"


class Doc:
    def __init__(self, folder: Path):
        self.doc, self.fnx = folder / "word/document.xml", folder / "word/footnotes.xml"
        self.x = self.doc.read_text(encoding="utf-8")
        self.fx = self.fnx.read_text(encoding="utf-8")
        self.next_id = max(int(v) for v in re.findall(r'<w:footnote w:id="(\d+)"', self.fx)) + 1
        self.added: list[str] = []
        self.dropped: list[str] = []

    # ---------------------------------------------------------- paragraphs
    def find(self, start: str, contains: str | None = None) -> re.Match:
        hits = [m for m in PARA.finditer(self.x)
                if L.ptext(m.group(0)).strip().startswith(start) and (contains is None or contains in L.ptext(m.group(0)))
                and "w:val=\"TOC" not in m.group(0)[:400] and "TableofFigures" not in m.group(0)[:400]]
        assert len(hits) == 1, (start, len(hits))
        return hits[0]

    def new_note(self, text: str) -> str:
        nid = self.next_id
        self.next_id += 1
        self.fx = self.fx.replace(
            "</w:footnotes>",
            f'<w:footnote w:id="{nid}"><w:p><w:pPr><w:pStyle w:val="FootnoteText"/><w:bidi w:val="0"/></w:pPr>'
            '<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/></w:rPr><w:footnoteRef/></w:r>'
            f'<w:r><w:t xml:space="preserve"> {escape(text)}</w:t></w:r></w:p></w:footnote></w:footnotes>')
        self.added.append(text)
        return ('<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/><w:rtl/></w:rPr>'
                f'<w:footnoteReference w:id="{nid}"/></w:r>')

    def drop_note(self, pcs, text: str):
        hit = [k for k, (kind, _, t) in enumerate(pcs) if kind == "FN" and t == text]
        assert len(hit) == 1, text
        r = pcs.pop(hit[0])[1]
        nid = re.search(r'w:id="(\d+)"', r).group(1)
        self.fx, c = re.subn(rf'<w:footnote w:id="{nid}">.*?</w:footnote>', "", self.fx, flags=re.S)
        assert c == 1
        self.dropped.append(text)

    def edit(self, start: str, new, new_fns=(), drop_fns=(), contains=None, label=""):
        """rebuild a paragraph; new is markup or a function of the old markup; new_fns are notes made here."""
        m = self.find(start, contains)
        p = m.group(0)
        pcs = L.pieces(p, L.footnotes(self.fx))
        old = L.markup(pcs)
        for t in drop_fns:
            self.drop_note(pcs, t)
        target = new(old) if callable(new) else new
        assert target != old, label
        for t in new_fns:
            assert "{FN:%s}" % t in target, (label, t)
            pcs.append(("FN", self.new_note(t), t))
        q = L.rebuild(p, pcs, target, label)
        self.x = self.x[:m.start()] + q + self.x[m.end():]
        return old, target

    def insert_after(self, m_end: int, xml: str):
        self.x = self.x[:m_end] + xml + self.x[m_end:]

    def replace_once(self, old: str, new: str, n: int = 1):
        assert self.x.count(old) == n, (old, self.x.count(old))
        self.x = self.x.replace(old, new)


def body_para(pPr: str, markup: str, d: Doc) -> str:
    """a new body paragraph with the given pPr; footnotes in markup as {FN:text} are made here."""
    out = []
    for k, t in L.parse(markup):
        if k == "FN":
            out.append(d.new_note(t))
        else:
            out.append(L.run(k, t))
    return "<w:p>" + pPr + "".join(out) + "</w:p>"


def set_cell(tc: str, text: str) -> str:
    ts = WT.findall(tc)
    assert len(ts) == 1, tc[:200]
    return WT.sub(lambda mm: '<w:t xml:space="preserve">' + escape(text) + "</w:t>", tc, count=1)


def cells(tr: str) -> list[str]:
    return re.findall(r"<w:tc>.*?</w:tc>", tr, re.S)


def renumber_refs(d: Doc) -> int:
    """citations renumbered in order of first citation in the body, the reference list relabelled and reordered."""
    x = d.x
    h = [m for m in PARA.finditer(x) if 'w:val="Heading1"' in m.group(0) and L.ptext(m.group(0)).strip() == "مراجع"]
    assert len(h) == 1
    A = h[0].end()
    ents = [m for m in PARA.finditer(x, A) if re.match(r"\[\d+\]", L.ptext(m.group(0)))]
    B = ents[-1].end()
    order = []
    for m in PARA.finditer(x[:A]):
        if 'w:val="TOC' in m.group(0)[:400]:
            continue
        for c in re.findall(r"\[([۰-۹]+)\]", L.ptext(m.group(0))):
            if int(c.translate(EN)) not in order:
                order.append(int(c.translate(EN)))
    labs = [int(re.match(r"\[(\d+)\]", L.ptext(m.group(0))).group(1)) for m in ents]
    assert labs == list(range(1, len(labs) + 1)) and sorted(order) == labs, "references"
    new = {old: k for k, old in enumerate(order, 1)}
    moved = sorted(k for k in new if new[k] != k)
    if not moved:
        return 0
    head = re.sub(r"\[([۰-۹]+)\]", lambda mm: "[" + str(new[int(mm.group(1).translate(EN))]).translate(FA) + "]",
                  x[:A])
    assert all(x[a.end():b.start()].strip() == "" for a, b in zip(ents, ents[1:]))
    by = {lab: m.group(0) for lab, m in zip(labs, ents)}
    parts = []
    for k, old in enumerate(order, 1):
        q, c = re.subn(r"<w:t>\[\d+\]</w:t>", f"<w:t>[{k}]</w:t>", by[old], count=1)
        assert c == 1
        parts.append(q)
    sep = [x[a.end():b.start()] for a, b in zip(ents, ents[1:])]
    seg = parts[0] + "".join(s + q for s, q in zip(sep, parts[1:]))
    tail = x[B:]
    assert not re.search(r"\[[۰-۹]+\]", "".join(L.ptext(m.group(0)) for m in PARA.finditer(tail))), "citation after refs"
    d.x = head + x[A:ents[0].start()] + seg + tail
    return len(moved)


def main(folder: str, which: str) -> None:
    assert which in ("main", "full")
    d = Doc(Path(folder))
    x0, f0 = d.x, d.fx
    assert "اجزای پاداش" not in d.x, "this file already has d179 to d190"
    text0 = "\n".join(L.ptext(m.group(0)) for m in PARA.finditer(d.x))
    changed: list[tuple[str, str, str]] = []

    # d181 (main only)
    if which == "main":
        d.fx = d.fx.replace("> M. Aslani et al.</w:t>", "> Z. Sheng et al.</w:t>", 1)
        assert "Z. Sheng et al." in d.fx
        o, n = d.edit("یک راه رویارویی با رقیب قوی", lambda s: s.replace(ASLANI_OLD.replace("M. Aslani", "Z. Sheng"),
                                                                          SHENG_NEW), label="d181 2-3-9")
        changed.append(("d181", o, n))
        assert SHENG_NEW in n
        o, n = d.edit("پنجم، یادگیری تقویتی در حمل‌ونقل", lambda s: s.replace(
            "یادگیری باقی‌مانده در کنترل چراغ راهنمایی به کار رفته است",
            "یادگیری باقی‌مانده در کنترل خودروی خودران به کار رفته است"), label="d181 gap 5")
        changed.append(("d181", o, n))
        d.replace_once(escape(REF60_OLD).replace('"', '"'), escape(REF60_NEW))

    # d179
    changed.append(("d179", *d.edit("شبیه‌ساز در مقیاس ۲۲ منطقه", P1, label="d179")))
    # d182, d183
    changed.append(("d182", *d.edit("واسنجی. ضریب انتشار", P2, new_fns=["Effective Emission Factor"],
                                    drop_fns=["Calibration"], label="d182")))
    changed.append(("d183", *d.edit("واسنجی ساعت اوج.", lambda s: s.replace(
        "**واسنجی ساعت اوج.**", "**کالیبراسیون{FN:Calibration} ساعت اوج.**").replace(
        "سرعت جریان آزاد)", "سرعت جریان آزاد{FN:Free-flow})"), new_fns=["Calibration", "Free-flow"], label="d183")))
    if which == "main":
        for a, b in (("با همین سرعت‌ها واسنجی شده بود", "با همین سرعت‌ها کالیبره شده بود"),
                     ("هدف واسنجی ۱", "هدف کالیبراسیون ۱"),
                     (">واسنجی، میانگین سرعت مدل", ">کالیبراسیون، میانگین سرعت مدل"),
                     ("واسنجی لایه تصمیم", "کالیبراسیون لایه تصمیم"),
                     ("ماتریس سفر مشاهده‌شده واسنجی شود", "ماتریس سفر مشاهده‌شده کالیبره شود")):
            d.replace_once(a, b)
    else:
        for a, b in (("با همین سرعت‌ها واسنجی شده بود", "با همین سرعت‌ها کالیبره شده بود"),
                     ("هدف واسنجی ۱", "هدف کالیبراسیون ۱"),
                     (">واسنجی، میانگین سرعت مدل", ">کالیبراسیون، میانگین سرعت مدل")):
            d.replace_once(a, b)
    assert "واسنجی" not in d.x and "واسنجی" not in d.fx

    # d184, d185
    lever = "{FN:Policy Lever}" if which == "full" else ""
    changed.append(("d184", *d.edit("اهرم‌ها. اهرم اصلی", P3.replace("{LEVER}", lever),
                                    new_fns=["Policy Lever"] if which == "full" else [], label="d184")))
    if which == "main":
        changed.append(("d185", *d.edit("شکاف ب، لایه تصمیم", lambda s: s.replace(
            "برای اهرم‌های عملیاتی", "برای اهرم‌های{FN:Policy Lever} عملیاتی", 1),
            new_fns=["Policy Lever"], label="d185")))
        for st in ("محدوده موضوعی.", "پرسش چهارم."):
            changed.append(("d184", *d.edit(st, lambda s: s.replace(
                "۳۰ روز محدودیت کامل", "۳۰ روز محدودیت ۳۰ درصدی در همه مناطق"), label="d184 " + st)))
    assert "محدودیت کامل" not in d.x

    # d186, d187, d189
    changed.append(("d186", *d.edit("رفتار. بخشی از سفرهای", P4, new_fns=["Triangular Distribution"], label="d186")))
    changed.append(("d187", *d.edit("زمان سفر. در هر منطقه", P5, new_fns=["Person-hours", "Door-to-door Speed"],
                                    label="d187")))
    changed.append(("d189", *d.edit("مواجهه. ویژگی‌های", P6, new_fns=["Frozen Model", "Additivity"], label="d189")))
    if which == "main":
        d.replace_once(">تابع تأخیر اداره راه‌های عمومی<", ">تابع تاخیر اداره راه‌های عمومی<")

    # d188: table (3-6)
    cap = d.find("جدول (۳-۶) پارامترهای رفتاری")
    tm = TBL.search(d.x, cap.end())
    assert d.x[cap.end():tm.start()].strip() == ""
    tb = tm.group(0)
    rows = re.findall(r"<w:tr\b.*?</w:tr>", tb, re.S)
    by = {L.ptext(cells(r)[0]).strip(): r for r in rows[1:]}
    assert len(by) == 10 and OLD_CAPS in by
    tmpl = by["نویز روزانه تقاضا (انحراف معیار)"]
    norm = lambda r: WT.sub(r"\1\3", r).replace(' xml:space="preserve"', "")  # noqa: E731
    assert all(norm(r) == norm(tmpl) for r in rows[1:]), "data rows differ in form"
    new_rows = []
    for name, src in T36:
        if isinstance(src, tuple):
            r = tmpl
            vals = (name, *src)
        else:
            r = by.pop(src)
            vals = (name, L.ptext(cells(r)[1]), L.ptext(cells(r)[2]))
        cs = cells(r)
        r2 = r
        for c, v in zip(cs, vals):
            r2 = r2.replace(c, set_cell(c, v), 1)
        new_rows.append(r2)
    assert set(by) == {OLD_CAPS}, by.keys()
    tb2 = tb[:tb.index(rows[1])] + "".join(new_rows) + tb[tb.index(rows[-1]) + len(rows[-1]):]
    d.x = d.x[:tm.start()] + tb2 + d.x[tm.end():]
    assert "تأخیر" not in d.x and "بیشینه محدودیت" not in d.x

    # d190: the old table (3-7) becomes (3-8)
    c37 = d.find("جدول (۳-۷) خانواده‌های سیاست ایستا")
    q = c37.group(0).replace(">جدول (۳-۷)</w:t>", ">جدول (۳-۸)</w:t>", 1)
    assert q != c37.group(0)
    d.x = d.x[:c37.start()] + q + d.x[c37.end():]
    d.replace_once("شش خانواده سیاست ایستا تعریف شد (جدول ۳-۷)", "شش خانواده سیاست ایستا تعریف شد (جدول ۳-۸)")
    # text before and after relation (3-7)
    changed.append(("d190", *d.edit("پاداش. پاداش", P7A, label="d190 a")))
    changed.append(("d190", *d.edit("در این رابطه ΔC", P7B, label="d190 b")))
    # the new table after «در این رابطه اندیس t …»
    capx = cap.group(0)
    capx = re.sub(r"<w:bookmark(?:Start|End) [^>]*/>", "", capx)
    capx = capx.replace(">جدول (۳-۶)</w:t>", ">" + T37_CAP[0] + "</w:t>").replace(
        "> پارامترهای رفتاری و فرض‌های شبیه‌ساز</w:t>", ">" + T37_CAP[1] + "</w:t>")
    assert L.ptext(capx) == "".join(T37_CAP)
    head_row, data_row = rows[0], tmpl
    grid = '<w:tblGrid><w:gridCol w:w="1700"/><w:gridCol w:w="2880"/><w:gridCol w:w="2880"/><w:gridCol w:w="1600"/></w:tblGrid>'
    pct = ["950", "1600", "1600", "850"]

    def row4(r: str, vals) -> str:
        cs = cells(r)
        c_first, c_other = cs[0], cs[1]
        out = []
        for k, v in enumerate(vals):
            c = (c_first if k == 0 else c_other)
            c = re.sub(r'<w:tcW w:w="\d+" w:type="pct"/>', f'<w:tcW w:w="{pct[k]}" w:type="pct"/>', c, count=1)
            out.append(set_cell(c, v))
        return r[:r.index(cs[0])] + "".join(out) + r[r.index(cs[-1]) + len(cs[-1]):]
    tb37 = tb[:tb.index("<w:tblGrid>")] + grid + "".join(
        row4(head_row if i == 0 else data_row, v) for i, v in enumerate(T37)) + "</w:tbl>"
    empty = PARA.match(d.x, TBL.search(d.x, d.find("جدول (۳-۶) پارامترهای رفتاری").end()).end())
    assert empty and L.ptext(empty.group(0)) == "", "no empty paragraph after table (3-6)"
    body_ppr = re.search(r"<w:pPr>.*?</w:pPr>", d.find("سیاست‌های ایستا قاعده‌های ثابتی‌اند").group(0), re.S).group(0)
    after = d.find("در این رابطه اندیس t روز")
    ret = "{FN:Return}" if which == "full" else ""
    d.insert_after(after.end(), capx + tb37 + empty.group(0) + body_para(body_ppr, P7C.replace("{RETURN}", ret), d))
    if which == "main":
        # the first «بازده» of the body: the testable form of hypothesis 3 (chapter 1)
        changed.append(("d190", *d.edit("فرضیه سوم:", lambda s: s.replace("بازده بیشتری", "بازده{FN:Return} بیشتری", 1),
                                        new_fns=["Return"], label="d190 return")))

    # d180: after «بازه‌ها در هر دو انتقال کاملاً بالای صفرند…»
    b = d.find("بازه‌ها در هر دو انتقال کاملاً بالای صفرند")
    ppr = re.search(r"<w:pPr>.*?</w:pPr>", b.group(0), re.S).group(0)
    d.insert_after(b.end(), body_para(ppr, P_SAME_YEAR, d))

    # ---------------------------------------------------------- footnote ids 1..N in the order of the marks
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

    # ---------------------------------------------------------- references in order of first citation
    moved = renumber_refs(d)
    assert renumber_refs(d) == 0

    # ---------------------------------------------------------- checks
    def fn_seq(xx, ff):
        body = {m.group(1): L.ptext(m.group(2)).strip()
                for m in re.finditer(r'<w:footnote w:id="(\d+)">(.*?)</w:footnote>', ff, re.S)}
        return [body[r] for r in re.findall(r'<w:footnoteReference w:id="(\d+)"/>', xx)]
    s0, s1 = fn_seq(x0, f0), fn_seq(d.x, d.fx)
    exp = sorted(s0 + d.added)
    for t in d.dropped:
        exp.remove(t)
    if which == "main":
        exp.remove("M. Aslani et al.")
        exp.append("Z. Sheng et al.")
    assert sorted(s1) == sorted(exp), (set(s1) ^ set(exp))
    for t in ("Calibration", "Policy Lever", "Return", "Free-flow", "Person-hours", "Door-to-door Speed",
              "Triangular Distribution", "Frozen Model", "Additivity", "Effective Emission Factor"):
        assert s1.count(t) == 1, t
    assert re.findall(r'<w:footnote w:id="(\d+)"', d.fx) == [str(k + 1) for k in range(len(s1))]
    # bookmarks and fields unchanged
    bs = lambda xx: re.findall(r'<w:bookmarkStart w:id="(\d+)" w:name="([^"]+)"', xx)  # noqa: E731
    assert bs(x0) == bs(d.x)
    for tag in ("fldChar", "instrText", "fldSimple", "<w:drawing", "<m:oMath"):
        assert x0.count(tag) == d.x.count(tag), tag
    assert d.x.count("<w:tbl>") == x0.count("<w:tbl>") + 1
    # house style of the new texts, and numbers: old numbers of changed paragraphs are still there unless planned
    new_texts = [P1, P2, P3, P4, P5, P6, P7A, P7B, P7C, P_SAME_YEAR, SHENG_NEW, "".join(T37_CAP)] + \
        ["".join(r) for r in T37] + [n for n, _ in T36]
    for t in new_texts:
        for w in BANNED:
            assert w not in t, (w, t[:40])
        assert " [" not in t, t[:40]
    text1 = "\n".join(L.ptext(m.group(0)) for m in PARA.finditer(d.x))
    for w in ("واسنجی", "تأخیر", "محدودیت کامل", "اسلانی", "Aslani"):
        assert w not in text1, w
    num = lambda s: L.NUM.findall(L.SECREF.sub(" ", s))  # noqa: E731
    for lab, o, n in changed:
        lost = set(num(L.plain_text(o))) - set(num(L.plain_text(n)))
        assert lost <= {"۱۵", "۲۰۱۸"}, (lab, lost)
    cites = lambda s: sorted(set(re.findall(r"\[[۰-۹]+\]", s)))  # noqa: E731
    assert cites(text0) == cites(text1)

    d.doc.write_text(d.x, encoding="utf-8")
    d.fnx.write_text(d.fx, encoding="utf-8")
    print(f"{which}: paragraphs {len(changed)}; footnotes added {d.added}; dropped {d.dropped}; "
          f"notes {len(s0)} -> {len(s1)}; references moved {moved}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
