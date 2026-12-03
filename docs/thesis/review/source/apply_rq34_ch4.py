# -*- coding: utf-8 -*-
"""Chapter 4, research questions 3 and 4: the results of the final RQ3 experiment (rq3_daily_residual_v1).

  python apply_rq34_ch4.py <unpacked thesis_v2_chapters_1-5.docx> <results dir> <H3r_decision.csv> <H4r_decision.csv>

<results dir> is the output of docs/analysis/rq3_results/thesis_rq34.py (CSV tables and the three Persian figures);
every number of the new text is read from these files. Run after apply_rq3_ch3.py; then tocfix_v2.py structure, the
LibreOffice rendering and tocfix_v2.py pages.

  4-1       the final RQ3 experiment ran in Azar 1405 on a CPU
  4-2-10    "Question 3: the reinforcement learning agent" (the monthly and the first daily results sections become one):
            emulator error, base rule, Table 22 (agent vs the best static policy), Figure 10 (returns), budget timing
            (Figure 11, Table 23), the adaptivity check and the reward split
  4-2-11    "Question 4: risk and scorecard": Table 24 (H4r risk), Table 25 (scorecard), Figure 12 (CO2 vs travel time)
  4-2-12    summary table: the rows of questions 3 and 4; short answers of questions 3 and 4
  4-3-4     discussion of reinforcement learning rewritten; policy table, scale and validity paragraphs updated
  Numbers   old Figures 10 (travel-time weight) and 11 (district map) and Table 24 (first daily agent) are dropped
            (their results are in Appendix B); figures 12-14 -> 10-12 and tables 25-29 -> 23-28 by caption order
"""
import re
import struct
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "v2_source"))
sys.path.insert(0, str(HERE))
from docxutil import EN, body_elems, esc, ptext  # noqa: E402
from build_rq12 import map_text_numbers, replace_text  # noqa: E402

PPR_BODY = '<w:pPr><w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>'
RPR = '<w:rPr><w:rFonts w:hint="cs"/>{b}<w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
TR1, TR2 = "1402to1403", "1403to1402"
NEW_H3 = "پرسش سوم: عامل یادگیری تقویتی"
NEW_H4 = "پرسش چهارم: ریسک و کارنامۀ سیاست‌ها"


# ================================================================================================ number formats
def f(x, nd=2):
    """Persian number: decimal sign ٫, minus as LRM + hyphen (as in the thesis tables)"""
    s = f"{abs(x):.{nd}f}".replace(".", "٫").translate(FA)
    return ("‎-" + s) if round(x, nd) < 0 else s


def sg(x, nd=2):
    return f(x, nd) if round(x, nd) < 0 else "‎+" + f(x, nd)


def pc(x):
    return f(100 * x, 0)


def rng(vals, fmt):
    lo, hi = fmt(min(vals)), fmt(max(vals))
    return lo if lo == hi else f"{lo} تا {hi}"


# ================================================================================================ paragraphs
def run(text, bold=False):
    return f'<w:r>{RPR.format(b="<w:b/><w:bCs/>" if bold else "")}<w:t xml:space="preserve">{esc(text)}</w:t></w:r>'


def ref(bm, kind, num):
    """REF field to a caption bookmark; the cached text carries the caption's current number"""
    r = '<w:r><w:rPr><w:rtl/></w:rPr>{}</w:r>'
    return (r.format('<w:fldChar w:fldCharType="begin"/>')
            + r.format(f'<w:instrText xml:space="preserve"> REF {bm} \\h </w:instrText>')
            + r.format('<w:fldChar w:fldCharType="separate"/>')
            + run(kind + " ") + f'<w:r><w:rPr><w:noProof/><w:rtl/></w:rPr><w:t>{num}</w:t></w:r>'
            + r.format('<w:fldChar w:fldCharType="end"/>'))


def para(label, *parts):
    """body paragraph: optional bold label, then text pieces and ("REF", bookmark, kind, number) fields"""
    body = run(label, True) if label else ""
    first = True
    for p in parts:
        if isinstance(p, tuple):
            body += ref(*p[1:])
        else:
            body += run(((" " if label and first else "") + p))
        first = False
    return f"<w:p>{PPR_BODY}{body}</w:p>"


def cells(row):
    return list(re.finditer(r"<w:tc>.*?</w:tc>", row, flags=re.S))


def set_cell(tc, text):
    p = re.search(r"<w:p[ >].*?</w:p>", tc, flags=re.S)
    ppr = re.search(r"<w:pPr>.*?</w:pPr>", p.group(0), flags=re.S)
    rpr = re.search(r"<w:rPr>.*?</w:rPr>", p.group(0)[ppr.end() if ppr else 0:], flags=re.S)
    newp = (f'<w:p>{ppr.group(0) if ppr else ""}<w:r>{rpr.group(0) if rpr else ""}'
            f'<w:t xml:space="preserve">{esc(text)}</w:t></w:r></w:p>')
    return tc[:p.start()] + newp + tc[p.end():]


def fill(tbl, rows):
    """table with its header row and len(rows) - 1 body rows set to rows (body rows past the first ones dropped)"""
    tr = re.findall(r"<w:tr[ >].*?</w:tr>", tbl, flags=re.S)
    assert len(tr) >= len(rows), (len(tr), len(rows))
    out = []
    for r, texts in zip(tr, rows):
        cs = cells(r)
        assert len(cs) == len(texts), (len(cs), texts)
        out.append(r[:cs[0].start()] + "".join(set_cell(c.group(0), t) for c, t in zip(cs, texts)) + r[cs[-1].end():])
    a, b = tbl.index(tr[0]), tbl.rindex(tr[-1]) + len(tr[-1])
    return tbl[:a] + "".join(out) + tbl[b:]


def caption(p, text):
    old = ptext(p).split("- ", 1)[1]
    return replace_text(p, old, text)


def png_size(path):
    b = Path(path).read_bytes()
    assert b[:8] == b"\x89PNG\r\n\x1a\n"
    return struct.unpack(">II", b[16:24])


# ================================================================================================ numbers
def numbers(RES, H3, H4):
    h3, sc, tm = pd.read_csv(RES / "h3.csv"), pd.read_csv(RES / "scorecard.csv"), pd.read_csv(RES / "timing.csv")
    ad, te, hi = pd.read_csv(RES / "adapt.csv"), pd.read_csv(RES / "terms.csv"), pd.read_csv(RES / "hindsight.csv")
    d3, d4 = pd.read_csv(H3).set_index("test"), pd.read_csv(H4).set_index("test")
    n = {}
    for k, tr in ((1, TR1), (2, TR2)):
        m = h3[(h3.transfer == tr) & (h3.who == "agent (mean of seeds)")].iloc[0]
        s = h3[(h3.transfer == tr) & h3.who.str.startswith("rl_s")].sort_values("who")
        dd = d3.loc[f"transfer_{tr}"]
        assert abs(dd.delta - m.delta) < 1e-6 and dd.reference == m.reference == "hotkm r=0.2 b=0 k=3 rank=trip_km"
        assert dd.ci_low > 0
        hh = hi[hi.transfer == tr].iloc[0]
        assert hh.best_in_hindsight == m.reference and hh.n_static == 37        # best of all 37 in hindsight too
        n.update({f"ag{k}": f(m.ret), f"ref{k}": f(m.ref_ret), f"d{k}": sg(m.delta), f"pct{k}": f(m.delta_pct, 1),
                  f"ci{k}": f"{sg(dd.ci_low)} تا {sg(dd.ci_high)}", f"calm{k}": f(m.minus_calm, 1),
                  f"seeds{k}": "، ".join(sg(v) for v in s.delta[:-1]) + " و " + sg(s.delta.iloc[-1])})
        assert (s.delta > 0).all()
        r4 = d4.loc[f"transfer_{tr}"]
        assert r4.screened == "rl" and r4.ci_low > 0
        cv = sc[(sc.transfer == tr) & (sc.family == "rl")].iloc[0].cvar
        n.update({f"h4d{k}": sg(r4.delta), f"h4ci{k}": f"{sg(r4.ci_low)} تا {sg(r4.ci_high)}",
                  f"harm{k}": f(r4.harmful_policies, 0), f"cv{k}": f(cv, 1), f"cvset{k}": cv - r4.delta})
        a = ad[ad.transfer == tr]
        assert (a.minus_fixed > 0).all()
        n.update({f"adapt{k}": rng(a.minus_fixed, sg), f"fixb{k}": a.fixed_minus_base.mean(),
                  f"adm{k}": a.minus_fixed.mean(), f"dnum{k}": m.delta})
        t = te[te.transfer == tr]
        ag_t, b_t = t[t.policy.str.startswith("rl_s")].mean(numeric_only=True), t[~t.policy.str.startswith("rl_s")].iloc[0]
        assert abs((ag_t.ret - b_t.ret) - m.delta) < 1e-6
        n.update({f"co{k}a": f(ag_t.co2), f"co{k}b": f(b_t.co2), f"dco{k}": ag_t.co2 - b_t.co2,
                  f"dtt{k}": ag_t.travel_time - b_t.travel_time, f"dex{k}": ag_t.exposure - b_t.exposure})
        s_rl, s_b = sc[(sc.transfer == tr) & (sc.family == "rl")].iloc[0], sc[(sc.transfer == tr) & (sc.family == "hotkm")].iloc[0]
        n.update({f"pexa{k}": f(-s_rl.pex, 1), f"pexb{k}": f(-s_b.pex, 1), f"co2less{k}": f(100 * (1 - s_rl.co2 / s_b.co2), 1)})
    # the adaptivity paragraph says: transfer 2 fixed rule below the base rule, transfer 1 half from adapting
    assert n["fixb2"] < 0 < n["fixb1"] and 0.35 < n["adm1"] / n["dnum1"] < 0.65
    n.update(fixb1=f(n["fixb1"]), fixb2=f(-n["fixb2"]), adm1=f(n["adm1"]), dnum1=f(n["dnum1"]))
    # reward split: the CO2 term of transfer 1 is equal to two decimals, the exposure term carries the gain
    assert abs(n["dco1"]) < 0.01 and n["dco2"] < 0 and min(n["dex1"], n["dex2"]) > max(n["dtt1"], n["dtt2"]) > 0
    n.update(tt1=f(n["dtt1"]), tt2=f(n["dtt2"]), ex1=f(n["dex1"]), ex2=f(n["dex2"]), dco2=f(-n["dco2"]))
    cs = [n["cvset1"], n["cvset2"]]
    assert max(cs) - min(cs) < 0.1
    n["cvset"] = f(sum(cs) / 2, 1)
    # timing: shares of the budget (agent seeds of both transfers vs the base rule)
    ag_rows, b_rows = tm[tm.policy.str.startswith("rl_s")], tm[~tm.policy.str.startswith("rl_s")]
    assert (b_rows.last_day_with_restriction == 330).all() and (b_rows.left.abs() < 1e-6).all()
    n.update(sh_ab_ag=rng(ag_rows.share_aban_bahman, pc), sh_ab_b=rng(b_rows.share_aban_bahman, pc),
             sh_hi_ag=rng(ag_rows.share_high, pc), sh_hi_b=rng(b_rows.share_high, pc))
    timing_rows = [["سیاست و انتقال", "سهم بودجه در آبان تا بهمن", "سهم بودجه در روزهای آلوده‌تر از میانۀ سال",
                    "بودجۀ مانده در پایان سال (روز)"]]
    for tr, lab in ((TR1, "۱۴۰۲ به ۱۴۰۳"), (TR2, "۱۴۰۳ به ۱۴۰۲")):
        a, b = ag_rows[ag_rows.transfer == tr], b_rows[b_rows.transfer == tr].iloc[0]
        timing_rows.append([f"عامل (سه بذر)، {lab}", rng(a.share_aban_bahman, pc) + "٪", rng(a.share_high, pc) + "٪",
                            rng(a.left.clip(lower=0), lambda v: f(v, 1) if v > 0.05 else "۰")])
        timing_rows.append([f"قاعدۀ پایه، {lab}", pc(b.share_aban_bahman) + "٪", pc(b.share_high) + "٪", "۰"])
    n["timing_rows"] = timing_rows
    # scorecard (mean of the two transfers)
    s = sc.groupby("family")[["ret", "cvar", "co2", "hours", "pex"]].mean()
    labels = [("rl", "عامل یادگیری تقویتی (میانگین سه بذر)"), ("hotkm", "کانون بر اساس کیلومتر سفر (قاعدۀ پایه)"),
              ("hotspot", "کانون بر اساس آلودگی"), ("winter", "فقط فصل سرد"), ("calm", "روزهای کم‌باد"),
              ("uniform", "یکنواخت")]
    score_rows = [["سیاست", "بازده", "ده درصد بدترین", "کاهش CO₂ (هزار تن در سال)", "زمان سفر (میلیون نفر–ساعت)",
                   "تغییر مواجهه"]]
    for fam, lab in labels:
        v = s.loc[fam]
        score_rows.append([lab, f(v.ret, 1), f(v.cvar, 1), f(v.co2, 0), sg(v.hours, 1), sg(v.pex, 1) + "٪"])
    n["score_rows"] = score_rows
    n["co2range"] = f"{f(s.loc['rl'].co2, 0)} تا {f(s.loc['hotkm'].co2, 0)}"
    assert s.loc["rl"].co2 < s.loc["hotkm"].co2
    orders = [list(sc[sc.transfer == tr].sort_values("ret", ascending=False).family) for tr in (TR1, TR2)]
    assert orders[0] == orders[1], orders                                    # same ranking in both transfers
    assert s.ret.idxmax() == "rl" and s.cvar.idxmax() == "rl"
    return n


# ================================================================================================ main
def main(D, RES, H3, H4):
    n = numbers(RES, H3, H4)
    DOC = D / "word/document.xml"
    x = DOC.read_text(encoding="utf-8")
    assert NEW_H3 not in x, "already applied"
    E = body_elems(x)
    P = [x[s:e] for s, e, t in E]
    T = [t for s, e, t in E]
    new = {}

    def one(pred, what, lo=0, hi=None):
        hits = [i for i in range(lo, len(P) if hi is None else hi) if pred(P[i])]
        assert len(hits) == 1, (what, len(hits))
        return hits[0]

    def is_h(p, lv, text):
        return f'w:val="Heading{lv}"' in p and ptext(p).strip() == text

    def cap(bm):
        return one(lambda p: f'w:name="{bm}"' in p and re.search(r'w:pStyle w:val="Caption(forTables)?"', p), bm)

    # ---- 4-1: where the final RQ3 experiment ran
    k = one(lambda p: ptext(p).startswith("روش فصل سوم در مهر و آبان ۱۴۰۵"), "4-1 runs")
    new[k] = replace_text(P[k], "روش فصل سوم در مهر و آبان ۱۴۰۵ روی یک سرور پردازش گرافیکی اجرا شد. در مجموع ۱۹۵ اجرا ثبت شد و "
                          "مقایسه‌های اصلی", "روش فصل سوم در مهر و آبان ۱۴۰۵ روی یک سرور پردازش گرافیکی اجرا شد و ۱۹۵ اجرا ثبت "
                          "شد. آزمایش نهایی پرسش سوم، یعنی عامل بخش ۳-۴-۱۷، در آذر ۱۴۰۵ روی پردازندۀ مرکزی اجرا شد. مقایسه‌های اصلی")

    # ---- the old block: from "question 3, monthly" to the summary heading
    h3m = one(lambda p: is_h(p, 3, "پرسش سوم: یادگیری تقویتی در طرح ماهانه"), "4-2 RQ3 monthly")
    h3d = one(lambda p: is_h(p, 3, "پرسش سوم: طرح روزانه با بودجۀ محدودیت"), "4-2 RQ3 daily")
    h4 = one(lambda p: is_h(p, 3, "پرسش چهارم: کارنامۀ سیاست‌ها"), "4-2 RQ4")
    hs = one(lambda p: is_h(p, 3, "خلاصۀ یافته‌ها"), "4-2 summary")
    assert h3m < h3d < h4 < hs
    c22, c23, c24, c25, c26 = (cap(b) for b in ("_Reft_h3", "_Reft_h4", "_Reft_h3d", "_Reft_robust", "_Reft_score"))
    f10, f11, f12, f13, f14 = (cap(b) for b in ("_Reff_lam", "_Reff_dist", "_Reff_timing", "_Reff_ret", "_Reff_score"))
    for c in (c22, c23, c24, c25, c26):
        assert T[c + 1] == "tbl" and T[c + 2] == "p" and not ptext(P[c + 2]).strip()
    for c in (f10, f11, f12, f13, f14):
        assert "<w:drawing" in P[c - 1], c
    used = {h3m, h3d, h4, c22, c22 + 1, c22 + 2, c23, c23 + 1, c23 + 2, c24, c24 + 1, c24 + 2, c25, c25 + 1, c25 + 2,
            c26, c26 + 1, c26 + 2, f10, f10 - 1, f11, f11 - 1, f12, f12 - 1, f13, f13 - 1, f14, f14 - 1}
    text_paras = [i for i in range(h3m, hs) if i not in used]
    starts = ["مقایسۀ عامل با بهترین سیاست ایستا در طرح ماهانه", "عامل به حدود ۹۹ درصد", "نتیجۀ تحلیل حساسیت وزن زمان سفر",
              "مقایسۀ ریسک انتخاب سیاست", "بازه‌ها در هر دو انتقال بالای صفرند؛ یعنی", "خطای تقریب‌گر خطی مواجهه",
              "بازه‌ها در هر دو انتقال بالای صفرند؛ بنابراین", "رفتار عامل در", "بررسی‌های استواری (افزوده پس از نتایج)",
              "وقتی قاعدۀ تازه به گزینه‌های مقایسه افزوده شود", "کارنامۀ سیاست‌ها در طرح روزانه",
              "قاعدۀ کانون بر اساس کیلومتر سفر در همۀ ستون‌های کارنامه"]
    assert [next((s for s in starts if ptext(P[i]).startswith(s)), ptext(P[i])[:30]) for i in text_paras] == starts, \
        [ptext(P[i])[:30] for i in text_paras]

    def fig(c, image, text):
        """drawing paragraph (picture replaced, height from the new aspect ratio) and its caption"""
        d = P[c - 1]
        rid = re.search(r'r:embed="([^"]+)"', d).group(1)
        rels = (D / "word/_rels/document.xml.rels").read_text(encoding="utf-8")
        target = re.search(rf'Id="{rid}"[^>]*Target="([^"]+)"|Target="([^"]+)"[^>]*Id="{rid}"', rels)
        target = target.group(1) or target.group(2)
        assert target.endswith(".png"), target
        (D / "word" / target).write_bytes(Path(image).read_bytes())
        w, h = png_size(image)
        cx = int(re.search(r'<wp:extent cx="(\d+)"', d).group(1))
        cy = round(cx * h / w)
        d, k1 = re.subn(r'<wp:extent cx="\d+" cy="\d+"/>', f'<wp:extent cx="{cx}" cy="{cy}"/>', d)
        d, k2 = re.subn(r'<a:ext cx="\d+" cy="\d+"/>', f'<a:ext cx="{cx}" cy="{cy}"/>', d)
        assert k1 == 1 and k2 == 1
        return d + caption(P[c], text)

    H3 = ("REF", "_Reft_h3", "جدول", "22")
    T_TIM = ("REF", "_Reft_robust", "جدول", "25")
    T_H4 = ("REF", "_Reft_h4", "جدول", "23")
    T_SC = ("REF", "_Reft_score", "جدول", "26")
    F_RET = ("REF", "_Reff_ret", "شکل", "13")
    F_TIM = ("REF", "_Reff_timing", "شکل", "12")
    F_SC = ("REF", "_Reff_score", "شکل", "14")

    block = replace_text(P[h3m], "پرسش سوم: یادگیری تقویتی در طرح ماهانه", NEW_H3)
    block += para(None, "خطای تقریب‌گر خطی مواجهه در برابر مدل کامل، روی ۲۰ سناریوی تصادفی، ۰٫۰۰۴۸ در ۱۴۰۲ و ۰٫۰۰۴۶ در ۱۴۰۳ "
                  "بود، در حالی که میانگین اندازۀ تغییر مواجهه ۰٫۰۲۶ و ۰٫۰۲۹ است؛ یعنی خطای نسبی حدود ۱۸ و ۱۶ درصد. بهترین "
                  "سیاست ایستا روی دوره‌های تنظیم، در هر دو سال آموزش، قاعدۀ کانون بر اساس کیلومتر سفر بود: محدودیت ۲۰ درصد "
                  "هر روز در سه منطقۀ ۲، ۳ و ۶ که بیشترین کیلومتر سفر خودرویی ورودی را دارند. همین قاعده پایۀ عامل شد. مقایسۀ "
                  "عامل با بهترین سیاست ایستای سال آزمون در ", H3, " آمده است.")
    block += caption(P[c22], "مقایسۀ عامل یادگیری تقویتی با بهترین سیاست ایستا")
    block += fill(P[c24 + 1], [["انتقال", "عامل (میانگین سه بذر)", "بهترین سیاست ایستا", "اختلاف", "بازۀ ۹۵ درصد"],
                               ["۱۴۰۲ به ۱۴۰۳", n["ag1"], n["ref1"] + " (کانون بر اساس کیلومتر سفر)", n["d1"], n["ci1"]],
                               ["۱۴۰۳ به ۱۴۰۲", n["ag2"], n["ref2"] + " (همان)", n["d2"], n["ci2"]]])
    block += P[c22 + 2]
    block += para(None, "بازه‌ها در هر دو انتقال کاملاً بالای صفرند؛ بنابراین عامل از همۀ سیاست‌های ایستای تنظیم‌شده بهتر بود. "
                  f"برتری در انتقال ۱۴۰۲ به ۱۴۰۳ برابر {n['pct1']} درصد و در انتقال ۱۴۰۳ به ۱۴۰۲ برابر {n['pct2']} درصد بازدۀ "
                  f"بهترین سیاست ایستاست. هر سه بذر نیز جداگانه بهتر بودند: برتری بذرها در انتقال نخست {n['seeds1']} و در "
                  f"انتقال دوم {n['seeds2']} بود. بهترین سیاست ایستای سال آزمون در هر دو انتقال همان قاعدۀ پایۀ عامل بود. حتی "
                  "اگر از میان هر ۳۷ سیاست ایستا، بهترین با نگاه به خود سال آزمون برگزیده شود، باز همین قاعده است؛ پس عامل از "
                  "بهترین سیاست ایستای این مجموعه بهتر بود، نه تنها از سیاستی که روی سال آموزش برگزیده شد. برتری عامل بر قاعدۀ "
                  f"روزهای کم‌باد، که مقایسۀ فرعی است، {n['calm1']} و {n['calm2']} بود. بازدۀ همۀ سیاست‌ها در ", F_RET,
                  " آمده است.")
    block += fig(f13, RES / "fa_rq3_returns.png", "میانگین بازدۀ سالانۀ سیاست‌های ایستای تنظیم‌شده و عامل یادگیری تقویتی در "
                 "دو انتقال (میانگین ۳۰ دوره؛ نقطه‌ها: سه بذر عامل)")
    block += para(None, "چگونگی برتری عامل در ", F_TIM, " و ", T_TIM, " آمده است. قاعدۀ پایه هر روز همان محدودیت را اعمال "
                  "می‌کند و بودجه‌اش پس از ۳۳۰ روز، در اواخر بهمن، تمام می‌شود؛ پس در اسفند محدودیتی ندارد. عامل به‌طور "
                  "میانگین در بهار و تابستان کمتر از قاعدۀ پایه محدود کرد و در آذر تا بهمن، که آلودگی بیشتر است، بیشتر؛ و "
                  "بخشی از بودجه را برای اسفند نگه داشت. عامل تنها شدت محدودیت را تغییر می‌دهد و مناطق آن همان سه منطقۀ "
                  "قاعدۀ پایه‌اند. عامل همۀ بودجه یا تقریباً همۀ آن را خرج کرد. عامل شدت آلودگی روز را نمی‌بیند و این "
                  "زمان‌بندی را از هوا و فصل آموخته است.")
    block += fig(f12, RES / "fa_rq3_timing.png", "شدت آلودگی روزانه در سال آزمون ۱۴۰۳ (بالا) و روزهای محدودیت خرج‌شده در هر "
                 "ماه (پایین): عامل با میانگین و دامنۀ سه بذر، و قاعدۀ پایه؛ انتقال ۱۴۰۲ به ۱۴۰۳")
    block += caption(P[c25], "زمان‌بندی خرج بودجۀ محدودیت در سال آزمون") + fill(P[c25 + 1], n["timing_rows"]) + P[c25 + 2]
    block += para("آزمون تطبیق‌پذیری.", "آیا برتری عامل از تصمیم روزبه‌روز می‌آید یا تنها از تخصیص ثابت بهتری از بودجه؟ "
                  "برای پاسخ، میانگین محدودیت سالانۀ هر بذر عامل در هر منطقه، به‌صورت قاعده‌ای ثابت، هر روز اعمال شد. عامل در "
                  f"هر شش مورد، یعنی سه بذر در دو انتقال، از نسخۀ ثابت خود بهتر بود: {n['adapt1']} در انتقال ۱۴۰۲ به ۱۴۰۳ و "
                  f"{n['adapt2']} در انتقال ۱۴۰۳ به ۱۴۰۲. در انتقال دوم، نسخۀ ثابت به‌طور میانگین {n['fixb2']} از قاعدۀ پایه "
                  "پایین‌تر بود، پس همۀ برتری عامل از تصمیم روزبه‌روز آمد. در انتقال نخست، حدود نیمی از برتری "
                  f"({n['adm1']} از {n['dnum1']}) از تصمیم روزبه‌روز آمد و نیم دیگر ({n['fixb1']}) از خود تخصیص ثابت عامل، "
                  "که بودجه را با شدتی کمی کمتر در همۀ روزهای سال، تا پایان اسفند، پخش می‌کند؛ همین تخصیص ثابت در سال ۱۴۰۲ "
                  "سودی نداشت.")
    block += para("تفکیک بازده.", "برتری عامل از جملۀ کربن نیامد. در انتقال ۱۴۰۲ به ۱۴۰۳، سهم کاهش CO₂ در بازدۀ عامل و قاعدۀ "
                  f"پایه تقریباً برابر بود ({n['co1a']} و {n['co1b']})، و سهم زمان سفر {n['tt1']} و سهم مواجهۀ وزن‌دار با "
                  f"شدت آلودگی {n['ex1']} بیشتر بود. در انتقال ۱۴۰۳ به ۱۴۰۲، سهم کربن عامل {n['dco2']} کمتر، و سهم زمان سفر "
                  f"{n['tt2']} و سهم مواجهه {n['ex2']} بیشتر بود. میانگین سادۀ کاهش مواجهه در دو سیاست نزدیک است "
                  f"({n['pexa1']} در برابر {n['pexb1']} درصد در ۱۴۰۳)؛ تفاوت در این است که کاهش عامل بیشتر در روزهای "
                  "آلوده‌تر رخ می‌دهد که در پاداش وزن بیشتری دارند.")

    block += replace_text(P[h4], "پرسش چهارم: کارنامۀ سیاست‌ها", NEW_H4)
    block += para(None, "مقایسۀ ریسک انتخاب سیاست با شبیه‌سازی و بدون آن در ", T_H4, " آمده است. سیاستی که با شبیه‌سازی روی سال "
                  "آموزش از میان ۳۸ سیاست برگزیده شد، در هر دو انتقال عامل یادگیری تقویتی بود.")
    block += P[c23] + fill(P[c23 + 1], [["انتقال", "برتری ارزش در معرض خطر شرطی ده درصد", "بازۀ ۹۵ درصد",
                                         "سیاست‌های زیان‌آور از ۳۸"],
                                        ["۱۴۰۲ به ۱۴۰۳", n["h4d1"], n["h4ci1"], n["harm1"]],
                                        ["۱۴۰۳ به ۱۴۰۲", n["h4d2"], n["h4ci2"], n["harm2"]]]) + P[c23 + 2]
    block += para(None, "بازه‌ها در هر دو انتقال بالای صفرند؛ یعنی انتخاب سیاست با شبیه‌سازی، ده درصد بدترین پیامدها را به‌طور "
                  f"قطعی بهتر کرد. ارزش در معرض خطر شرطی ده درصد عامل {n['cv1']} و {n['cv2']} بود، در حالی که میانگین آن در "
                  f"کل مجموعه حدود {n['cvset']} است. از ۳۸ سیاست، تنها صفر یا یک سیاست در بیش از نیمی از دوره‌ها بدتر از "
                  "بدون اقدام بود.")
    block += para(None, "کارنامۀ سیاست‌ها، میانگین دو انتقال، در ", T_SC, " آمده است. ", F_SC, " کاهش CO₂ را در برابر تغییر زمان "
                  "سفر نشان می‌دهد. مقدار منفی زمان سفر یعنی صرفه‌جویی.")
    block += caption(P[c26], "کارنامۀ سیاست‌ها با بودجۀ ۳۰ روز (میانگین دو انتقال)")
    block += fill(P[c26 + 1], n["score_rows"]) + P[c26 + 2]
    block += fig(f14, RES / "fa_rq4_scorecard.png", "کاهش CO₂ در برابر تغییر زمان سفر برای هر سیاست با بودجۀ یکسان ۳۰ روز "
                 "(میانگین دو انتقال)")
    block += para(None, "عامل بیشترین بازده و بهترین ده درصد بدترین پیامد را دارد و پس از آن قاعدۀ پایۀ آن. در کاهش CO₂، زمان "
                  "سفر و میانگین تغییر مواجهه این دو تقریباً یکسان‌اند و هر دو بسیار بهتر از دیگر سیاست‌ها؛ تفاوت آن‌ها در "
                  f"زمان‌بندی است، نه در این شاخص‌های سالانه. کاهش {n['co2range']} هزار تن حدود ۵ درصد انتشار جاده‌ای ۲۲ منطقه "
                  "است. ترتیب سیاست‌ها بر اساس بازده در هر دو انتقال یکسان بود.")
    new[h3m] = block
    for i in range(h3m + 1, hs):
        new[i] = ""

    # ---- summary table (rows of questions 3 and 4) and the short answers
    cs_ = one(lambda p: 'CaptionforTables' in p and "_Reft_verdicts" in p, "summary caption")
    assert T[cs_ + 1] == "tbl"
    tbl = P[cs_ + 1]
    rows = re.findall(r"<w:tr[ >].*?</w:tr>", tbl, flags=re.S)
    q3 = [r for r in rows if ptext(cells(r)[0].group(0)).strip() == "سوم"]
    assert len(q3) == 3 and [ptext(r) for r in rows].index(ptext(q3[0])) == len(rows) - 4
    new_q3 = [["سوم", "عامل در برابر بهترین سیاست ایستا، دو انتقال",
               f"جلوتر با بازۀ بالای صفر در هر دو انتقال ({n['d1']} و {n['d2']})؛ هر سه بذر جلوتر"],
              ["سوم", "عامل در برابر نسخۀ ثابت خودش (آزمون تطبیق‌پذیری)", "جلوتر در هر شش مورد؛ برتری از زمان‌بندی روزانه"]]
    for r, texts in zip(q3[:2], new_q3):
        c = cells(r)
        tbl = tbl.replace(r, r[:c[0].start()] + "".join(set_cell(cc.group(0), t) for cc, t in zip(c, texts)) + r[c[-1].end():], 1)
    tbl = tbl.replace(q3[2], "", 1)
    new[cs_ + 1] = tbl
    k = one(lambda p: ptext(p).startswith("پرسش سوم: عامل یادگیری تقویتی در طرح ماهانه به حدود"), "answer 3")
    new[k] = replace_text(P[k], ptext(P[k])[len("پرسش سوم: "):],
                          "عامل یادگیری تقویتی که از بهترین قاعدۀ ایستا آغاز کرد و تنها شدت روزانۀ آن را تنظیم کرد، در هر دو "
                          "انتقال با بازه‌ای بالای صفر از همۀ سیاست‌های ایستا بهتر بود "
                          f"({n['pct1']} و {n['pct2']} درصد). برتری از زمان‌بندی آمد: عامل بودجه را از بهار و تابستان به روزهای "
                          "آلوده‌تر پاییز و زمستان برد و با تقریباً همان کاهش کربن، مواجهۀ جمعیت را در روزهای آلوده بیشتر کم کرد.")
    k = one(lambda p: ptext(p).startswith("پرسش چهارم: محدودیت ملایم و پیوستۀ ورود خودروی شخصی"), "answer 4")
    new[k] = replace_text(P[k], "بهترین سیاست عملیاتی شبیه‌ساز بود",
                          "با شدتی که در روزهای آلوده‌تر بیشتر می‌شود، بهترین سیاست عملیاتی شبیه‌ساز بود")

    # ---- discussion: reinforcement learning
    hd = one(lambda p: is_h(p, 3, "یادگیری تقویتی: چه زمانی ارزش دارد"), "4-3 RL")
    hp = one(lambda p: is_h(p, 3, "پیامدهای سیاستی"), "4-3 policy")
    old = list(range(hd + 1, hp))
    heads = ["در طرح ماهانه،", "در طرح روزانه،", "بررسی‌های استواری", "توضیح دوم، ضعف", "پیام روش‌شناختی"]
    assert len(old) == len(heads) and all(ptext(P[i]).startswith(h) for i, h in zip(old, heads)), \
        [ptext(P[i])[:20] for i in old]
    new[old[0]] = "".join([
        para(None, "نسخه‌های پیشین عامل (پیوست ب) دو درس داشتند. در طرح ماهانه، عامل همان سیاست ایستای بهینه را یاد گرفت و "
             "چیزی برای تطبیق نبود. در طرح روزانه، عاملی که از صفر می‌آموخت بودجه را در بهار خرج کرد و از یک قاعدۀ سادۀ خوب، "
             "یعنی کانون بر اساس کیلومتر سفر، عقب ماند. طرح نهایی هر دو درس را به کار گرفت: عامل از بهترین قاعدۀ ایستا آغاز "
             "کرد و تنها یک تصمیم روزانه، یعنی شدت محدودیت، را آموخت، و قیمت بودجه در آموزش جلوی خرج زودهنگام را گرفت. این "
             "همان یادگیری باقی‌مانده است [۱۶۵]، [۱۶۶] که برای بهبود کنترل‌گرهای دستی در رباتیک به کار رفته است. با این طرح، "
             "عامل در هر دو انتقال و با هر سه بذر از بهترین سیاست ایستا بهتر بود."),
        para(None, "سازوکار برتری همان بود که بررسی پیش از طرح روی سال آموزش نشان داده بود. آن بررسی نشان داد که پخش "
             "یکنواخت‌تر بودجه سودی ندارد و جای بهبود در زمان‌بندی است: محدودیت بیشتر در روزهایی که هوا و فصل آلودگی بالا را "
             f"پیش‌بینی می‌کنند. عامل همین را آموخت. سهم آبان تا بهمن از بودجۀ آن {n['sh_ab_ag']} درصد بود، در برابر "
             f"{n['sh_ab_b']} درصد قاعدۀ پایه، و سهم روزهای آلوده‌تر از میانه {n['sh_hi_ag']} درصد، در برابر {n['sh_hi_b']} "
             "درصد؛ و آزمون تطبیق‌پذیری نشان داد که برتری از تصمیم روزبه‌روز می‌آید، نه تنها از تخصیص ثابت بهتر. اندازۀ "
             "برتری، حدود ۳ تا ۵ درصد، هم‌اندازۀ بهبودی است که قاعده‌های دستی با پیش‌بینی آلودگی از هوا و فصل روی سال آموزش "
             "نشان داده بودند؛ یعنی عامل جای بهبود موجود را پیدا کرد، ولی این جا بزرگ نیست."),
        para(None, "نکتۀ مهم این است که برتری عامل از کربن نیامد. کاهش CO₂ هر سفر حذف‌شده در هر روزی یکسان است، پس جابه‌جا "
             "کردن بودجه میان روزها کاهش کربن را بیشتر نمی‌کند؛ عامل و قاعدۀ پایه تقریباً همان کاهش CO₂ را دارند (کاهش عامل "
             f"{n['co2less1']} و {n['co2less2']} درصد کمتر است). برتری از جملۀ مواجهه آمد که با شدت آلودگی روز وزن می‌گیرد: "
             "عامل محدودیت را به روزهایی برد که کاهش مواجهه در آن‌ها ارزش بیشتری دارد. این با یافتۀ نسخۀ روزانۀ پیشین "
             "همخوان است که با هدف صرفاً کربنی، زمان‌بندی روزانه ارزش کمی دارد (پیوست ب). به بیان دیگر، با بودجۀ ثابت، "
             "یادگیری تقویتی منفعت سلامت بیشتری را تقریباً بدون هزینۀ کربنی به دست آورد، و ارزش آن به این بستگی دارد که هدف "
             "سیاست، افزون بر کربن، سلامت را هم در بر بگیرد."),
        para(None, "پیام روش‌شناختی دو جزء دارد. نخست، برتری یادگیری تقویتی بر قاعده‌های ساده در این مسئله خودبه‌خود به دست "
             "نیامد: عاملی که از صفر می‌آموخت از یک قاعدۀ سادۀ خوب عقب ماند، و عامل تنها وقتی از آن جلو زد که از همان قاعده "
             "آغاز کرد و تصمیمش کوچک شد. این با گزارش‌هایی همخوان است که نشان می‌دهند سیاست‌های ساده در بسیاری از مسائل با "
             "یادگیری تقویتی رقابت می‌کنند [۱۲۴] و نتایج یادگیری تقویتی بدون گزینه‌های مقایسۀ قوی و چند بذر قابل اتکا نیست "
             "[۱۲۵]. دوم، طرح نهایی پس از دیدن نتایج نسخه‌های پیشین انتخاب شد؛ ولی همۀ تنظیمات آن تنها با سال آموزش انتخاب "
             "و پیش از اجرای اصلی ثبت شد، سال آزمون در هیچ انتخابی به کار نرفت، هر سه بذر گزارش شدند و پاداش و گزینه‌های "
             "مقایسه تغییری نکردند. بنابراین برتری بر سال‌های آزمون معتبر است، هرچند نسخه‌های پیشین نشان می‌دهند که رسیدن به "
             "آن به طرح درست عامل وابسته بود. هم‌زمان، همین شبیه‌ساز بود که هم ضعف عامل‌های پیشین و هم قاعدۀ خوب را آشکار "
             "کرد؛ ارزش اصلی چارچوب در سنجش منصفانۀ گزینه‌ها پیش از اجراست."),
    ])
    for i in old[1:]:
        new[i] = ""

    # ---- policy table (Table 27 after renumbering): two rows follow the new result
    ct = one(lambda p: 'CaptionforTables' in p and "_Reft_policy" in p, "policy caption")
    assert T[ct + 1] == "tbl"
    tbl = P[ct + 1]
    rows = re.findall(r"<w:tr[ >].*?</w:tr>", tbl, flags=re.S)
    edit = {"محدودیت ملایم و پیوسته بهتر از محدودیت شدید و کوتاه است": [
                "محدودیت ملایم و پیوسته بهتر از محدودیت شدید و کوتاه است، و بهتر از آن، محدودیتی است که در روزهای آلوده‌تر "
                "شدیدتر می‌شود",
                "ابزارهای دائمی مانند سهمیۀ ورود و قیمت‌گذاری پیمایش‌مبنا، با سهمیه یا نرخی که بر پایۀ پیش‌بینی هوای روز "
                "تنظیم شود، به‌جای تعطیلی‌های گاه‌به‌گاه",
                "معاونت حمل‌ونقل و ترافیک شهرداری؛ شرکت کنترل کیفیت هوای تهران"],
            "با هدف کربنی، زمان‌بندی روزانه ارزش کمی دارد": [
                "زمان‌بندی روزانه کاهش کربن را بیشتر نمی‌کند، ولی با همان کاهش کربن، مواجهۀ جمعیت را در روزهای آلوده بیشتر "
                "کم می‌کند",
                "هماهنگی طرح اضطراری روزهای آلوده با سهمیۀ سالانۀ ورود: جابه‌جایی بخشی از سهمیه از روزهای پاک به روزهای "
                "پیش‌بینی‌شدۀ آلوده، با هدف سلامت",
                "کارگروه اضطرار آلودگی هوای استان"]}
    done = 0
    for r in rows:
        c = cells(r)
        key = ptext(c[0].group(0)).strip()
        if key in edit:
            tbl = tbl.replace(r, r[:c[0].start()] + "".join(set_cell(cc.group(0), t) for cc, t in zip(c, edit[key]))
                              + r[c[-1].end():], 1)
            done += 1
    assert done == 2
    new[ct + 1] = tbl

    k = one(lambda p: ptext(p).startswith("مقیاس اثر نیز باید درست فهمیده شود."), "scale")
    p = replace_text(P[k], "بهترین قاعده حدود ۵ درصد انتشار جاده‌ای را کم می‌کند. سقف بدون بودجه در طرح ماهانه (۲۸ درصد)",
                     "بهترین سیاست‌ها، یعنی عامل و قاعدۀ پایۀ آن، حدود ۵ درصد انتشار جاده‌ای را کم می‌کنند. سقف بدون بودجه در "
                     "طرح ماهانه (۲۸ درصد، پیوست ب)")
    new[k] = replace_text(p, "نمونۀ اولیۀ داشبورد تصمیم‌یار همین نتایج را برای ۸۰ سناریو",
                          "نمونۀ اولیۀ داشبورد تصمیم‌یار نتایج شبیه‌ساز روزانه را برای ۸۰ سناریو")
    k = one(lambda p: ptext(p).startswith("ارزیابی یافته‌های پیش‌بینی در همه‌جا بیرون از نمونه بود"), "validity")
    new[k] = replace_text(P[k], "و مواجهه با تقریب‌گری با خطای حدود ۱۸ درصد محاسبه شده است.",
                          "و مواجهه با تقریب‌گری با خطای نسبی حدود ۱۶ تا ۱۸ درصد محاسبه شده است. این نکته برای پرسش سوم "
                          "اهمیت دارد، زیرا برتری عامل بیشتر از جملۀ مواجهه می‌آید؛ اندازۀ برتری با مدل مواجهۀ دقیق‌تر ممکن "
                          "است تغییر کند، هرچند جهت آن در هر دو انتقال و هر سه بذر یکسان بود.")

    # ---- lists of figures and tables: the entries of the dropped captions go (tocfix rebuilds the rest)
    gone = [re.search(r'w:name="(_Toc\d+)"', P[c]).group(1) for c in (f10, f11, c24)]
    for a in gone:
        k = one(lambda p: f'w:anchor="{a}"' in p and 'w:val="TableofFigures"' in p, f"list entry {a}")
        new[k] = ""

    # ---- assemble
    parts, pos = [], 0
    for k, (s, e, t) in enumerate(E):
        parts += [x[pos:s], new.get(k, P[k])]
        pos = e
    x = "".join(parts) + x[pos:]
    for bm in ("_Reff_lam", "_Reff_dist", "_Reft_h3d"):
        assert f"REF {bm} " not in x and f'w:name="{bm}"' not in x, bm

    # ---- figure and table numbers follow the order of the captions
    def renumber(x, kind, style):
        caps = [int(re.match(kind + r" (\d+)-", ptext(m.group(0))).group(1))
                for m in re.finditer(r"<w:p[ >].*?</w:p>", x, flags=re.S)
                if f'w:pStyle w:val="{style}"' in m.group(0) and ptext(m.group(0)).startswith(kind + " ")]
        tmap = {o: k + 1 for k, o in enumerate(caps)}
        assert len(tmap) == len(caps)

        def ren(m):
            num = int(m.group("n").translate(EN))
            if m.group("n")[0] in "۰۱۲۳۴۵۶۷۸۹" and num > 60:
                return None
            assert num in tmap, (kind, num)
            return str(tmap[num]) if tmap[num] != num else None

        def fix(m):
            p = m.group(0)
            if re.search(r'w:pStyle w:val="(TOC\d|TableofFigures)"', p):
                return p
            return map_text_numbers(p, rf"({kind})[\s ]*(?P<n>\d+)", ren)
        return re.sub(r"<w:p[ >].*?</w:p>", fix, x, flags=re.S), {o: v for o, v in tmap.items() if o != v}

    x, fm = renumber(x, "شکل", "Caption")
    x, tm = renumber(x, "جدول", "CaptionforTables")
    DOC.write_text(x, encoding="utf-8")
    print("chapter 4 (questions 3 and 4) rewritten; figures renumbered:", fm, "tables renumbered:", tm)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]))
