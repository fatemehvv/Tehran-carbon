# -*- coding: utf-8 -*-
"""Step 17c: appendix ج, the data of the chapter 4 charts as tables (main thesis only).

  python apply_chart_data.py <unpacked thesis_v2_chapters_1-5.docx> <docs dir>

Run after apply_guide_format.py (the captions are in their final form, "جدول (الف-۱) ...") and before
tocfix_v2.py structure, which lists the new tables. Every number is read from the files the charts were drawn from:
docs/tables/t01-t05 (fa_figures.py) and docs/analysis/rq3_results/scorecard.csv, h3.csv and months.csv
(thesis_rq34.py). The only arithmetic is what the charts show: the mean, minimum and maximum of the three seeds per
month in table (ج-۷), and the yearly totals there. The labels are those of the charts.

Figure (۴-۵) is a map, figures (۴-۷) and (۴-۱۰) have their data in tables (۴-۱۰) and (۴-۱۴), and the daily
severity series at the top of figure (۴-۹) is not tabulated; the introduction of the appendix says so.
"""
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "v2_source"))
from docxutil import body_elems, esc, ptext  # noqa: E402

FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
LRM = "‎"
TITLE = "پیوست ج: داده‌های نمودارهای فصل چهارم"
INTRO = ("این پیوست داده‌های نمودارهای فصل چهارم را به‌صورت جدول می‌آورد تا هر مقدار بدون تکیه بر رنگ نیز خوانده "
         "شود. مقادیر از همان جدول‌های ذخیره‌شده‌ای خوانده شده‌اند که نمودارها از آن‌ها رسم شده‌اند. داده‌های شکل (۴-۷) "
         "در جدول (۴-۱۰) و داده‌های شکل (۴-۱۰) در جدول (۴-۱۴) آمده‌اند. شکل (۴-۵) نقشه است و سری روزانه شدت آلودگی در "
         "بخش بالای شکل (۴-۹) نیز در اینجا آورده نشده است.")


def num(v, nd, sign=False):
    """Persian digits, Persian decimal sign; a negative (and with sign=True a positive) number starts with LRM and its
    sign, as in the tables of chapter 4"""
    if v is None:
        return "—"
    s = f"{abs(v):.{nd}f}"
    if v != 0 and float(s) == 0:                       # a small difference keeps one more digit (‎-۰٫۰۰۰۳)
        s = f"{abs(v):.{nd + 1}f}"
    s = s.replace(".", "٫").translate(FA)
    if float(s.replace("٫", ".").translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789"))) == 0:
        return s
    return (LRM + "-" + s) if v < 0 else (LRM + "+" + s) if sign else s


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def fnum(s):
    return float(s) if s not in ("", None) else None


# ------------------------------------------------------------------ the tables (caption, header rows, body rows)
def tables(docs):
    T = docs / "tables"
    R = docs / "analysis/rq3_results"
    out = []

    # (۴-۱) inventory
    t = rows(T / "t01_inventory.csv")
    sec = {"Buildings": "ساختمان", "Road transport": "حمل‌ونقل جاده‌ای", "Industry": "صنعت", "Power plants": "نیروگاه",
           "Scope 1 total": "جمع دامنه یک"}
    get = {(r["year"], r["sector"]): r for r in t}
    body = []
    for s, name in sec.items():
        row = [name]
        for y in ("1402", "1403"):
            r = get[(y, s)]
            row += [num(float(r["MtCO2"]), 2), f"{num(float(r['p05']), 2)} تا {num(float(r['p95']), 2)}"]
        body.append(row)
    out.append(("داده‌های شکل (۴-۱): انتشار CO₂ دامنه یک به تفکیک بخش، میلیون تن در سال (مقدار مرکزی و بازه ۵ تا ۹۵ "
                "درصد شبیه‌سازی مونت‌کارلو)",
                [[("بخش", 1, 2), ("۱۴۰۲", 2, 1), ("۱۴۰۳", 2, 1)],
                 [None, ("مقدار مرکزی", 1, 1), ("بازه ۵ تا ۹۵ درصد", 1, 1), ("مقدار مرکزی", 1, 1), ("بازه ۵ تا ۹۵ درصد", 1, 1)]],
                body, [30, 15, 20, 15, 20]))

    # (۴-۲) fusion ablation
    t = rows(T / "t02_rq1_ablation.csv")
    combos = ["traffic", "energy", "pollution", "traffic+energy", "traffic+pollution", "energy+pollution",
              "traffic+energy+pollution"]
    fus = ["early", "late", "gated"]
    name = {"traffic": "ترافیک", "energy": "انرژی", "pollution": "آلودگی"}
    get = {(r["domains"], r["fusion"]): r for r in t}
    assert len(get) == 21
    body = [[" + ".join(name[p] for p in c.split("+"))] + [num(float(get[(c, f)][f"pr_auc_{y}"]), 3)
                                                            for y in ("1402", "1403") for f in fus] for c in combos]
    sub = [("زودهنگام", 1, 1), ("دیرهنگام", 1, 1), ("دروازه‌ای", 1, 1)]
    out.append(("داده‌های شکل (۴-۲): سطح زیر منحنی دقت–بازیابی به تفکیک حوزه‌های ورودی و شیوه همجوشی "
                "(اعتبارسنجی بلوکی؛ حدس تصادفی ۰٫۱۰)",
                [[("حوزه‌های ورودی", 1, 2), ("۱۴۰۲", 3, 1), ("۱۴۰۳", 3, 1)], [None] + sub + sub],
                body, [28, 12, 12, 12, 12, 12, 12]))

    # (۴-۳) models
    t = rows(T / "t03_rq2_models.csv")
    lab = ["شبکه گراف (سه لایه؛ ۱۴۰۴: پنج لایه)", "جنگل تصادفی با وقفه مکانی", "تقویت گرادیانی با وقفه مکانی",
           "حداقل مربعات با وقفه مکانی", "پرسپترون چندلایه (بدون گراف)", "تقویت گرادیانی (خود سلول)",
           "حداقل مربعات (خود سلول)", "عملگر فیزیکی پیشرو"]
    assert len(t) == len(lab) and t[0]["model"].startswith("GNN") and t[-1]["model"] == "Physical operator"
    body = [[l] + [num(fnum(r[y]), 3) for y in ("1402", "1403", "1404")] for l, r in zip(lab, t)]
    out.append(("داده‌های شکل (۴-۳): سطح زیر منحنی دقت–بازیابی مدل گراف و مدل‌های سنتی (اعتبارسنجی بلوکی؛ حدس "
                "تصادفی ۰٫۱۰؛ برای پرسپترون چندلایه روی ۱۴۰۴ مقداری در داده‌های شکل نیست)",
                [[("مدل", 1, 1), ("۱۴۰۲ (توسعه)", 1, 1), ("۱۴۰۳ (توسعه)", 1, 1), ("۱۴۰۴ (سال کنارگذاشته)", 1, 1)]],
                body, [43, 19, 19, 19]))

    # (۴-۴) receptive field, with the SLX-GBM reference lines (t03)
    t = rows(T / "t04_receptive_field.csv")
    slx = next(r for r in rows(T / "t03_rq2_models.csv") if r["model"] == "SLX-GBM")
    body = [[f"شبکه گراف، {num(int(r['layers']), 0)} لایه"] + [num(float(r[y]), 3) for y in ("1402", "1403")] for r in t]
    body.append(["تقویت گرادیانی با وقفه مکانی (خط نقطه‌چین)"] + [num(float(slx[y]), 3) for y in ("1402", "1403")])
    out.append(("داده‌های شکل (۴-۴): سطح زیر منحنی دقت–بازیابی بر حسب تعداد لایه‌های شبکه گراف (میدان دید)",
                [[("مدل", 1, 1), ("۱۴۰۲", 1, 1), ("۱۴۰۳", 1, 1)]], body, [50, 25, 25]))

    # (۴-۶) comparisons of questions 1 and 2
    t = [r for r in rows(T / "t05_hypotheses.csv") if r["ci_low"] and r["hypothesis"] in
         ("H1", "H1c", "H2", "H2c", "H2c_robust", "H2b")]
    lab = {("H1", "cv_1402"): "همجوشی سه حوزه در برابر بهترین تک‌حوزه، ۱۴۰۲",
           ("H1", "cv_1403"): "همجوشی سه حوزه در برابر بهترین تک‌حوزه، ۱۴۰۳",
           ("H1c", "cv_1404"): "همجوشی سه حوزه در برابر فقط انرژی، ۱۴۰۴",
           ("H2", "cv_1402"): "شبکه گراف در برابر بهترین مدل سنتی، ۱۴۰۲",
           ("H2", "cv_1403"): "شبکه گراف در برابر بهترین مدل سنتی، ۱۴۰۳",
           ("H2c", "cv_1404"): "شبکه گراف در برابر جنگل تصادفی با وقفه مکانی، ۱۴۰۴",
           ("H2c_robust", "cv_1404"): "شبکه گراف در برابر بهترین مدل سنتی ۱۴۰۴ (افزوده پس از نتایج)",
           ("H2b", "cv_1402"): "شبکه گراف روزانه با باد در برابر بهترین مدل سنتی، ۱۴۰۲",
           ("H2b", "cv_1403"): "شبکه گراف روزانه با باد در برابر بهترین مدل سنتی، ۱۴۰۳"}
    assert [(r["hypothesis"], r["test"]) for r in t] == list(lab)
    body = [[lab[(r["hypothesis"], r["test"])], num(float(r["delta"]), 3, True),
             f"{num(float(r['ci_low']), 3, True)} تا {num(float(r['ci_high']), 3, True)}"] for r in t]
    out.append(("داده‌های شکل (۴-۶): اختلاف سطح زیر منحنی دقت–بازیابی مدل پیشنهادی و گزینه مقایسه، با بازه "
                "اطمینان ۹۵ درصد",
                [[("مقایسه", 1, 1), ("اختلاف", 1, 1), ("بازه ۹۵ درصد", 1, 1)]], body, [58, 16, 26]))

    # (۴-۸) returns of the tuned static policies and the agent
    sc = {(r["transfer"], r["family"]): float(r["ret"]) for r in rows(R / "scorecard.csv")}
    h3 = {(r["transfer"], r["who"]): float(r["ret"]) for r in rows(R / "h3.csv")}
    trs = ("1402to1403", "1403to1402")
    fam = [("rl", "عامل یادگیری تقویتی (میانگین سه بذر)"), ("hotkm", "کانون بر اساس کیلومتر سفر"),
           ("hotspot", "کانون بر اساس آلودگی"), ("winter", "فقط فصل سرد"), ("uniform", "یکنواخت"),
           ("calm", "روزهای کم‌باد"), ("none", "بدون اقدام")]
    for tr in trs:
        assert abs(sc[(tr, "rl")] - h3[(tr, "agent (mean of seeds)")]) < 1e-9
    body = []
    for f, name in fam:
        body.append([name] + [num(round(sc[(tr, f)], 2), 2) for tr in trs])
        if f == "rl":
            for k, nm in enumerate(("اول", "دوم", "سوم")):
                body.append([f"عامل، بذر {nm}"] + [num(h3[(tr, f"rl_s{k}")], 2) for tr in trs])
    out.append(("داده‌های شکل (۴-۸): میانگین بازده سالانه سیاست‌های ایستای تنظیم‌شده و عامل یادگیری تقویتی (میانگین "
                "۳۰ دوره)",
                [[("سیاست", 1, 1), ("انتقال ۱۴۰۲ به ۱۴۰۳", 1, 1), ("انتقال ۱۴۰۳ به ۱۴۰۲", 1, 1)]],
                body, [50, 25, 25]))

    # (۴-۹) restriction days per month, test year 1403
    m = [r for r in rows(R / "months.csv") if r["transfer"] == "1402to1403"]
    base = next(r for r in m if r["policy"].startswith("hotkm"))
    seeds = [next(r for r in m if r["policy"] == f"rl_s{k}") for k in range(3)]
    months = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور", "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]
    body = []
    for k, name in enumerate(months, 1):
        c = f"m{k:02d}"
        a = [float(s[c]) for s in seeds]
        vals = [float(base[c]), sum(a) / 3, min(a), max(a)]
        body.append([name] + [num(v, 1) for v in vals])
    tb = sum(float(base[f"m{k:02d}"]) for k in range(1, 13))
    ta = [sum(float(s[f"m{k:02d}"]) for k in range(1, 13)) for s in seeds]
    body.append(["جمع سال", num(tb, 1), num(sum(ta) / 3, 1), num(min(ta), 1), num(max(ta), 1)])
    out.append(("داده‌های شکل (۴-۹): روزهای محدودیت خرج‌شده در هر ماه سال آزمون ۱۴۰۳ (انتقال ۱۴۰۲ به ۱۴۰۳)",
                [[("ماه", 1, 2), ("قاعده پایه (کانون بر اساس کیلومتر سفر)", 1, 2), ("عامل (سه بذر)", 3, 1)],
                 [None, None, ("میانگین", 1, 1), ("کمینه", 1, 1), ("بیشینه", 1, 1)]],
                body, [20, 26, 18, 18, 18]))
    return out


# ------------------------------------------------------------------ xml
CELL_P = ('<w:p><w:pPr><w:pStyle w:val="a1"/><w:spacing w:line="240" w:lineRule="auto"/><w:rPr><w:rtl/></w:rPr></w:pPr>'
          '<w:r><w:rPr><w:rFonts w:hint="cs"/>{b}<w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr><w:t xml:space="preserve">{t}</w:t>'
          '</w:r></w:p>')


def cell(text, pct, span=1, vmerge=None, head=False):
    tcpr = f'<w:tcW w:w="{pct * 50}" w:type="pct"/>'
    if span > 1:
        tcpr += f'<w:gridSpan w:val="{span}"/>'
    if vmerge:
        tcpr += '<w:vMerge w:val="restart"/>' if vmerge == "restart" else "<w:vMerge/>"
    if head:
        tcpr += '<w:shd w:val="clear" w:color="auto" w:fill="FFD6C1"/>'
    tcpr += '<w:vAlign w:val="center"/>'
    p = CELL_P.format(b="<w:b/><w:bCs/>" if head else "", t=esc(text or ""))
    if not text:
        p = re.sub(r"<w:r>.*</w:r>", "", p)
    return f"<w:tc><w:tcPr>{tcpr}</w:tcPr>{p}</w:tc>"


def table(head, body, widths):
    assert sum(widths) == 100 and all(len(r) == len(widths) for r in body)
    grid = "".join(f'<w:gridCol w:w="{int(8220 * w / 100)}"/>' for w in widths)
    out = []
    for hr in head:
        cells, col = [], 0
        for c in hr:
            if c is None:                                 # continues the merged cell above
                cells.append(cell("", widths[col], vmerge="continue", head=True))
                col += 1
                continue
            text, span, rows_ = c
            w = sum(widths[col:col + span])
            cells.append(cell(text, w, span, "restart" if rows_ > 1 else None, head=True))
            col += span
        assert col == len(widths), hr
        out.append('<w:tr><w:trPr><w:cantSplit/><w:tblHeader/><w:jc w:val="center"/></w:trPr>' + "".join(cells) + "</w:tr>")
    for r in body:
        out.append('<w:tr><w:trPr><w:cantSplit/><w:jc w:val="center"/></w:trPr>'
                   + "".join(cell(v, w) for v, w in zip(r, widths)) + "</w:tr>")
    # each table stays on one page with its caption: every row but the last keeps with the next
    out = [r.replace('<w:pStyle w:val="a1"/>', '<w:pStyle w:val="a1"/><w:keepNext/>') for r in out[:-1]] + out[-1:]
    return ('<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:bidiVisual/><w:tblW w:w="5000" w:type="pct"/>'
            '<w:jc w:val="center"/><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" '
            f'w:noHBand="0" w:noVBand="1"/></w:tblPr><w:tblGrid>{grid}</w:tblGrid>{"".join(out)}</w:tbl>')


def main(D, docs):
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    assert TITLE not in ptext(x), "already applied"
    assert not re.search(r"<w:instrText[^>]*>[^<]*SEQ", x), "run apply_guide_format.py first"
    E = body_elems(x)
    P = [x[a:b] for a, b, t in E]
    hb = next(i for i, p in enumerate(P) if 'w:val="Heading2"' in p[:400] and ptext(p).startswith("پیوست ب:"))
    end = next(i for i in range(hb, len(P)) if "<w:sectPr" in P[i])          # the appendices' section ends here
    assert not any('w:val="Heading' in P[i][:400] for i in range(hb + 1, end))
    cap = next(i for i, p in enumerate(P) if 'w:val="CaptionforTables"' in p[:400] and ptext(p).startswith("جدول (الف-۱)"))
    body_p = next(i for i in range(hb + 1, end) if ptext(P[i]).strip())     # a plain paragraph of appendix B
    bid = max(int(i) for i in re.findall(r'<w:bookmarkStart w:id="(\d+)"', x)) + 1

    def bookmark(p):
        nonlocal bid
        name = f"_Toc9{bid:08d}"
        p = re.sub(r'<w:bookmarkStart w:id="\d+" w:name="[^"]+"/>', "", p)
        p = re.sub(r'<w:bookmarkEnd w:id="\d+"/>', "", p)
        a = p.index("</w:pPr>") + len("</w:pPr>")
        p = p[:a] + f'<w:bookmarkStart w:id="{bid}" w:name="{name}"/>' + p[a:].replace("</w:p>", f'<w:bookmarkEnd w:id="{bid}"/></w:p>', 1)
        bid += 1
        return p, name

    head = re.sub(r' w14:(?:paraId|textId)="[^"]*"', "", P[hb])
    head = re.sub(r"(<w:t(?: [^>]*)?>)[^<]*(</w:t>)", lambda m: m.group(1) + esc(TITLE) + m.group(2), head, count=1)
    assert ptext(head) == TITLE and "<w:pageBreakBefore/>" in head
    head, hname = bookmark(head)
    ppr_body = re.match(r"<w:p(?: [^>]*)?>(<w:pPr>.*?</w:pPr>)", P[body_p], flags=re.S).group(1)
    rpr_body = '<w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
    parts = [head, f'<w:p>{ppr_body}<w:r>{rpr_body}<w:t xml:space="preserve">{esc(INTRO)}</w:t></w:r></w:p>']
    cap_ppr = re.match(r"<w:p(?: [^>]*)?>(<w:pPr>.*?</w:pPr>)", P[cap], flags=re.S).group(1)
    tabs = tables(docs)
    for k, (title, hd, body, widths) in enumerate(tabs, 1):
        c = (f'<w:p>{cap_ppr}<w:r><w:rPr><w:rtl/></w:rPr><w:t xml:space="preserve">جدول (ج-{str(k).translate(FA)})</w:t></w:r>'
             f'<w:r><w:rPr><w:rtl/></w:rPr><w:t xml:space="preserve"> {esc(title)}</w:t></w:r></w:p>')
        c, _ = bookmark(c)
        parts += [c, table(hd, body, widths), '<w:p><w:pPr><w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr></w:p>']
    x = x[:E[end][0]] + "".join(parts) + x[E[end][0]:]

    # table of contents: an entry after the one of appendix B
    E = body_elems(x)
    P = [x[a:b] for a, b, t in E]
    tb = next(i for i, p in enumerate(P) if re.search(r'w:pStyle w:val="TOC2"', p[:400]) and ptext(p).startswith("پیوست ب:"))
    te = P[tb]
    old = re.search(r'w:anchor="([^"]+)"', te).group(1)
    te = te.replace(f'w:anchor="{old}"', f'w:anchor="{hname}"')
    te, n = re.subn(r"(<w:instrText[^>]*>)(\d{6,})( </w:instrText>)", r"\g<1>" + hname.replace("_Toc", "") + r"\3", te)
    assert n == 1
    te = re.sub(r"(<w:t(?: [^>]*)?>)پیوست ب:[^<]*(</w:t>)", lambda m: m.group(1) + esc(TITLE) + m.group(2), te, count=1)
    assert ptext(te).startswith(TITLE)
    x = x[:E[tb][1]] + te + x[E[tb][1]:]
    assert "ۀ" not in INTRO + TITLE + "".join(t for t, *_ in tabs) and "ه‌ی " not in INTRO
    DOC.write_text(x, encoding="utf-8")
    print(f"step 17c: appendix ج with {len(tabs)} tables ({sum(len(b) for t, h, b, w in tabs)} rows)")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
