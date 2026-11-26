# -*- coding: utf-8 -*-
"""Build thesis version 3 (docs/thesis/thesis_v3_chapters_1-5.docx) from version 2.

  python build_v3.py <unpacked thesis_v2_chapters_1-5.docx> <out dir>

Version 3 is version 2 with chapters 3 and 4 made lighter. No result is removed: details move to the appendix and the
main text keeps a short summary with a pointer to it. In order:
  1. chapter 3: the list of research questions refers to section 1-6; the three paragraphs on OCO-2/OCO-3 become one;
     the traffic model (3-4-4) keeps one summary paragraph and moves its steps, two equations and the road-class table
     to appendix A, with the inventory-parameter table; the sector check (3-4-8) and four of the six supplementary
     checks (3-4-14) keep one paragraph each, their full text goes to appendices B and C
  2. chapter 4: the data checks (4-2-1) become one paragraph; the sector results (4-2-4), the district comparison,
     target properties, seed spread and physics/leakage results (4-2-9) are shortened, their full text and tables go
     to appendices B and C; the monthly RL section (4-2-10) keeps one paragraph per table; the 14-row summary table
     is replaced by a table of the verdict of every hypothesis of chapter 1
  3. tables are renumbered in document order (appendix tables continue the numbering), the two moved equations become
     (الف-۱) and (الف-۲) and the later ones move up, citations are renumbered by first appearance if the order changed,
     footnotes are renumbered and footnotes that lost their reference are dropped
Table of contents and lists of figures and tables: tocfix_v3.py afterwards.
"""
import html
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "v2_source"))
import content_v3 as V  # noqa: E402
from docxutil import EN, body_elems, esc, fa, ptext  # noqa: E402

SRC, OUT = map(Path, sys.argv[1:3])
if OUT.exists():
    shutil.rmtree(OUT)
shutil.copytree(SRC, OUT)
x = (OUT / "word/document.xml").read_text(encoding="utf-8")
fx = (OUT / "word/footnotes.xml").read_text(encoding="utf-8")
E = body_elems(x)
P = [x[s:e] for s, e, t in E]
TAG = [t for s, e, t in E]


def find(pred, start=0, stop=None):
    return next(i for i in range(start, len(P) if stop is None else stop) if pred(P[i]))


def is_h(p, level, text=None):
    return f'w:val="Heading{level}"' in p and (text is None or ptext(p).strip() == text)


def at(prefix, lo, hi):
    """the one element in [lo, hi) whose text starts with prefix"""
    k = [i for i in range(lo, hi) if ptext(P[i]).startswith(prefix)]
    assert len(k) == 1, (prefix, k)
    return k[0]


# ------------------------------------------------------------------------------------------------ locate
i_ch1 = find(lambda p: is_h(p, 1, "مقدمه"))
i_ch3 = find(lambda p: is_h(p, 1, "روش پژوهش"), i_ch1)
i_ch4 = find(lambda p: is_h(p, 1, "یافته‌ها و تفسیر آن‌ها"), i_ch3)
i_ch5 = find(lambda p: is_h(p, 1, "جمع‌بندی"), i_ch4)
i_ref = find(lambda p: is_h(p, 1, "مراجع"), i_ch5)
i_app = find(lambda p: is_h(p, 1, "پیوست‌ها"), i_ref)
i_appA = find(lambda p: is_h(p, 2), i_app)
i_eabs = find(lambda p: is_h(p, 2, "Abstract"), i_appA)
i_app_end = max(i for i in range(i_appA, i_eabs) if "<w:sectPr" in P[i])      # section break before the abstract
assert ptext(P[i_appA]).strip() == "پيوست الف" and not any(ptext(P[i]).strip() for i in range(i_appA + 1, i_app_end))

# templates
k_t15 = find(lambda p: ptext(p).startswith("جدول 15-") and "CaptionforTables" in p, i_ch4)
TCAP, TTBL = P[k_t15], P[k_t15 + 1]
APP_PPR = re.search(r"<w:pPr>.*?</w:pPr>", P[i_appA], flags=re.S).group(0)

# ------------------------------------------------------------------------------------------------ runs and paragraphs
fid0 = max(int(i) for i in re.findall(r'<w:footnote [^>]*w:id="(\d+)"', fx)) + 1
new_fn = []


def footnote(text: str) -> int:
    fid = fid0 + len(new_fn)
    new_fn.append(f'<w:footnote w:id="{fid}"><w:p><w:pPr><w:pStyle w:val="FootnoteText"/><w:bidi w:val="0"/></w:pPr>'
                  f'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/></w:rPr><w:footnoteRef/></w:r>'
                  f'<w:r><w:t xml:space="preserve"> {esc(text)}</w:t></w:r></w:p></w:footnote>')
    return fid


def run(text: str, bold: bool = False) -> str:
    b = "<w:b/><w:bCs/>" if bold else ""
    return (f'<w:r><w:rPr><w:rFonts w:hint="cs"/>{b}<w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'
            f'<w:t xml:space="preserve">{esc(text)}</w:t></w:r>')


def runs_of(text: str) -> str:
    out = []
    m = re.match(r"\*\*(.+?)\*\*\s*", text)
    if m:
        out.append(run(m.group(1), bold=True))
        text = text[m.end():]
        if text:
            out.append(run(" "))
    for t in re.split(r"(\{\{[^}]+\}\})", text):
        if t.startswith("{{"):
            out.append(f'<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/><w:rtl/></w:rPr>'
                       f'<w:footnoteReference w:id="{footnote(t[2:-2])}"/></w:r>')
        elif t:
            out.append(run(t))
    return "".join(out)


def body(text: str) -> str:
    return f'<w:p><w:pPr><w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>{runs_of(text)}</w:p>'


def heading(level: int, text: str) -> str:
    return (f'<w:p><w:pPr><w:pStyle w:val="Heading{level}"/><w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>'
            f'{runs_of(text)}</w:p>')


def app_heading(text: str) -> str:
    """unnumbered heading 2 of the appendix, as the template's «پيوست الف»"""
    return f"<w:p>{APP_PPR}{run(text)}</w:p>"


def caption(template: str, number: int, text: str) -> str:
    """a copy of a caption paragraph with another SEQ result and text (bookmarks dropped: tocfix adds its own)"""
    c = re.sub(r"<w:bookmark(Start|End) [^>]*/>", "", template)
    c = re.sub(r'(<w:fldChar w:fldCharType="separate"/></w:r><w:r(?: [^>]*)?>(?:<w:rPr>.*?</w:rPr>)?<w:t>)\d+(</w:t>)',
               rf"\g<1>{number}\2", c, count=1, flags=re.S)
    end = c.index('<w:fldChar w:fldCharType="end"/>')
    end = c.index("</w:r>", end) + len("</w:r>")
    return c[:end] + f'<w:r><w:rPr><w:rtl/></w:rPr><w:t xml:space="preserve">- {esc(text)}</w:t></w:r></w:p>'


def table_xml(header, rows, pcts) -> str:
    """a table in the style of the chapter-4 tables (header shading, repeated header row)"""
    pre = TTBL[:TTBL.index("<w:tr")]
    width = 9060
    grid = "".join(f'<w:gridCol w:w="{round(int(p) / 5000 * width)}"/>' for p in pcts)
    pre = re.sub(r"<w:tblGrid>.*?</w:tblGrid>", f"<w:tblGrid>{grid}</w:tblGrid>", pre, flags=re.S)

    def cell(text, pct, head):
        shd = '<w:shd w:val="clear" w:color="auto" w:fill="FFD6C1"/>' if head else ""
        return (f'<w:tc><w:tcPr><w:tcW w:w="{pct}" w:type="pct"/>{shd}<w:vAlign w:val="center"/></w:tcPr>'
                f'<w:p><w:pPr><w:pStyle w:val="a1"/><w:rPr><w:rtl/></w:rPr></w:pPr>{run(text, bold=head)}</w:p></w:tc>')
    trh = '<w:tr><w:trPr><w:cantSplit/><w:tblHeader/><w:jc w:val="center"/></w:trPr>'
    trb = '<w:tr><w:trPr><w:cantSplit/><w:jc w:val="center"/></w:trPr>'
    out = pre + trh + "".join(cell(h, p, True) for h, p in zip(header, pcts)) + "</w:tr>"
    for r in rows:
        out += trb + "".join(cell(v, p, False) for v, p in zip(r, pcts)) + "</w:tr>"
    return out + "</w:tbl>"


def replace_text(seg: str, old: str, new: str) -> str:
    """replace text that may run across several w:t nodes of one paragraph (as in build_v2.py)"""
    nodes = list(re.finditer(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)", seg))
    full = "".join(html.unescape(n.group(2)) for n in nodes)
    i = full.find(old)
    assert i >= 0 and full.find(old, i + 1) < 0, (old[:60], full[:120])
    j, acc, out = i + len(old), 0, []
    for n in nodes:
        t = html.unescape(n.group(2))
        a, b = acc, acc + len(t)
        acc = b
        if b <= i or a >= j:
            continue
        lo, hi = max(i, a) - a, min(j, b) - a
        out.append((n.start(2), n.end(2), t[:lo] + (new if a <= i < b else "") + t[hi:]))
    for s0, e0, t in reversed(out):
        seg = seg[:s0] + esc(t) + seg[e0:]
    return re.sub(r"<w:t>([^<]*)</w:t>", lambda m: f'<w:t xml:space="preserve">{m.group(1)}</w:t>'
                  if m.group(1)[:1] == " " or m.group(1)[-1:] == " " else m.group(0), seg)


# ------------------------------------------------------------------------------------------------ edits
new = {}                       # element index -> replacement xml ("" removes it)
app = []                       # appendix, in order: xml strings


def move(*ks):
    """elements that leave the main text for the appendix, unchanged"""
    for k in ks:
        assert k not in new or new[k] == "", k
        new[k] = ""
        app.append(P[k])


def rng(a, b):
    return list(range(a, b + 1))


# chapter 3 ---------------------------------------------------------------------------------------------
k = at("پژوهش به چهار پرسش پاسخ می‌دهد:", i_ch3, i_ch4)
assert all("ListParagraph" in P[j] for j in rng(k + 1, k + 4)) and "ListParagraph" not in P[k + 5]
new[k] = body(V.CH3_QUESTIONS)
for j in rng(k + 1, k + 4):
    new[j] = ""

k_co2 = at("گزینه‌های مستقیم‌تر دادۀ CO₂", i_ch3, i_ch4)
assert ptext(P[k_co2 + 1]).startswith("ابزار OCO-3") and ptext(P[k_co2 + 2]).startswith("افزون بر این، CO₂ عمر")
new[k_co2] = body(V.CH3_CO2)
new[k_co2 + 1] = new[k_co2 + 2] = ""

k_t4 = at("جدول 4-", i_ch3, i_ch4)
k_tr = at("مدل ترافیک دو خروجی دارد", i_ch3, i_ch4)
k_tr_use = at("کاربرد خروجی‌ها.", i_ch3, i_ch4)
assert ptext(P[k_tr + 1]).startswith("تولید و جذب سفر.") and ptext(P[k_tr_use - 1]).startswith("واسنجی ساعت اوج.")
new[k_tr] = body(V.CH3_TRAFFIC)

k_sec = at("نسبت NOx به CO₂ میان سوخت‌ها", i_ch3, i_ch4)
assert ptext(P[k_sec + 4]).startswith("بازه‌ها با همان بازنمونه‌گیری") and is_h(P[k_sec + 5], 3)

k_leak = at("کنترل نشت.", i_ch3, i_ch4)
k_inf = at("استنباط با بلوک‌های کم.", i_ch3, i_ch4)
k_tgt3 = at("ویژگی‌های هدف. برای فهم", i_ch3, i_ch4)
assert k_inf == k_leak + 3 and k_tgt3 == k_leak + 4
assert ptext(P[k_leak + 1]).startswith("بذرها.") and ptext(P[k_leak + 2]).startswith("عملگر فیزیکی بخشی.")

# chapter 4 ---------------------------------------------------------------------------------------------
k_dc = at("دامنۀ برچسب، متغیر هدف و بلوک‌های مکانی", i_ch4, i_ch5)
assert all("ListParagraph" in P[j] for j in rng(k_dc, k_dc + 4)) and is_h(P[k_dc + 5], 3)
new[k_dc] = body(V.CH4_CHECKS)
for j in rng(k_dc + 1, k_dc + 4):
    new[j] = ""

k_s4 = at("سهم هر بخش از انتشار دامنه و سهمی از آن", i_ch4, i_ch5)
assert ptext(P[k_s4 + 1]).startswith("جدول 13-") and ptext(P[k_s4 + 4]).startswith("دو بلوک از ۱۲ بلوک")
k_dist = at("مقایسه در سطح منطقه.", i_ch4, i_ch5)
k_tgt4 = at("ویژگی‌های هدف. الگوی ماهانۀ هدف", i_ch4, i_ch5)
k_t20 = at("جدول 20-", i_ch4, i_ch5)
assert TAG[k_t20 + 1] == "tbl" and not ptext(P[k_t20 + 2]).strip()
k_seed = at("نوسان میان بذرها.", i_ch4, i_ch5)
k_phys = at("فیزیک و نشت.", i_ch4, i_ch5)

k_rl = at("مقایسۀ عامل با بهترین سیاست ایستا در طرح ماهانه", i_ch4, i_ch5)
k_rl2 = at("عامل به حدود ۹۹ درصد بازدۀ", i_ch4, i_ch5)
k_lam = at("نتیجۀ تحلیل حساسیت وزن زمان سفر", i_ch4, i_ch5)
k_risk = at("مقایسۀ ریسک انتخاب سیاست با شبیه‌سازی و بدون آن", i_ch4, i_ch5)
k_risk2 = at("بازه‌ها در هر دو انتقال بالای صفرند؛ یعنی انتخاب سیاست با شبیه‌سازی", i_ch4, i_ch5)
new[k_rl] = body(V.CH4_RL_MONTHLY)
new[k_rl2] = new[k_lam] = ""
new[k_risk] = body(V.CH4_RISK)
new[k_risk2] = ""

k_sum = find(lambda p: is_h(p, 3, "خلاصۀ یافته‌ها"), i_ch4, i_ch5)
assert ptext(P[k_sum + 1]).startswith("جدول 27-") and TAG[k_sum + 2] == "tbl" and is_h(P[k_sum + 4], 2)
new[k_sum] = heading(3, V.SUMMARY_HEADING)
new[k_sum + 1] = (body(V.VERDICT_INTRO) + caption(TCAP, 27, V.VERDICT_CAPTION)
                  + table_xml(V.VERDICT_HEAD, V.VERDICT_ROWS, V.VERDICT_PCTS) + body("") + body(V.VERDICT_AFTER))
new[k_sum + 2] = new[k_sum + 3] = ""

# appendix (moved elements keep their footnotes and bookmarks) ------------------------------------------
app.append(app_heading(V.APP_A))
app.append(body(V.APP_A_INTRO))
move(k_t4, k_t4 + 1, k_t4 + 2)
app.append(body(V.APP_A_TRAFFIC))
move(*rng(k_tr + 1, k_tr_use - 1))

app.append(app_heading(V.APP_B))
app.append(body(V.APP_B_INTRO))
app.append(P[k_sec])
new[k_sec] = body(V.CH3_SECTORS)
move(*rng(k_sec + 1, k_sec + 4))
app.append(body(V.APP_B_RESULTS))
app.append(P[k_s4])
new[k_s4] = body(V.CH4_SECTORS)
move(*rng(k_s4 + 1, k_s4 + 4))

app.append(app_heading(V.APP_C))
app.append(body(V.APP_C_INTRO))
move(k_leak, k_leak + 1, k_leak + 2)
app.append(P[k_tgt3])
new[k_tgt3] = body(V.CH3_OTHER_CHECKS)
app.append(body(V.APP_C_RESULTS))
app.append(P[k_tgt4])
new[k_tgt4] = body(V.CH4_TARGET)
app.append(body(V.APP_C_TABLE))
move(k_t20, k_t20 + 1, k_t20 + 2)
app.append(P[k_seed])
new[k_seed] = body(V.CH4_SEEDS)
app.append(P[k_phys])
new[k_phys] = body(V.CH4_PHYSICS)
app.append(body(V.APP_C_DISTRICTS))
new[k_dist] = body(V.CH4_DISTRICTS)

# the template's empty «پيوست الف» is replaced by the appendix
new[i_appA] = "".join(app)
for j in range(i_appA + 1, i_app_end):
    new[j] = ""

# small edits inside kept paragraphs
done = set()
for k in range(i_ch3, i_ch5):
    t = ptext(P[k])
    for start, old, rep in V.EDITS:
        if t.startswith(start):
            assert k not in new, (k, start)
            P[k] = replace_text(P[k], old, rep)
            done.add(start)
assert done == {s for s, _, _ in V.EDITS}, done

# a paragraph that goes to the appendix and is also rewritten in the main text must carry no footnote
for k in [k_sec, k_s4, k_tgt3, k_tgt4, k_seed, k_phys]:
    assert "footnoteReference" not in P[k], k

# ------------------------------------------------------------------------------------------------ assemble
parts, pos = [], 0
for k in range(len(E)):
    s, e, _ = E[k]
    parts.append(x[pos:s])
    parts.append(new.get(k, P[k]))
    pos = e
parts.append(x[pos:])
x_new = "".join(parts)


def body_span(xx):
    """from the chapter-1 heading to the abstract heading (front-matter lists excluded: tocfix rebuilds them)"""
    a = next(m.start() for m in re.finditer(r'<w:pStyle w:val="Heading1"/>', xx)
             if ptext(xx[m.start():xx.index("</w:p>", m.start())]) == "مقدمه")
    a = max(xx.rfind("<w:p ", 0, a), xx.rfind("<w:p>", 0, a))
    b = xx.index(">Abstract<", a)
    return a, b


# ------------------------------------------------------------------------------------------------ tables
a, b = body_span(x_new)
seg = x_new[a:b]
caps = [int(m.group(1)) for p in re.findall(r"<w:p[ >].*?</w:p>", seg, flags=re.S)
        if 'w:val="CaptionforTables"' in p for m in [re.match(r"جدول (\d+)-", ptext(p))] if m]
assert sorted(caps) == list(range(1, len(caps) + 1)), caps
TMAP = {old: i + 1 for i, old in enumerate(caps)}
figs = [int(m.group(1)) for p in re.findall(r"<w:p[ >].*?</w:p>", seg, flags=re.S)
        if 'w:val="Caption"' in p for m in [re.match(r"شکل (\d+)-", ptext(p))] if m]
assert figs == list(range(1, len(figs) + 1)), figs


def remap_tables(par: str) -> str:
    """table numbers in one paragraph, also when «جدول » and the number sit in different runs"""
    nodes = list(re.finditer(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)", par))
    full = "".join(n.group(2) for n in nodes)
    owner = [(i, j) for i, n in enumerate(nodes) for j in range(len(n.group(2)))]
    edits = {}
    for m in re.finditer(r"جدول([\s ]*)([0-9]+)", full):
        n = int(m.group(2))
        if TMAP.get(n, n) == n:
            continue
        assert n in TMAP, (n, full[:80])
        s0, e0 = m.start(2), m.end(2)
        first = owner[s0][0]
        assert all(owner[q][0] == first for q in range(s0, e0)), "number split across runs"
        edits.setdefault(first, []).append((owner[s0][1], owner[e0 - 1][1] + 1, str(TMAP[n])))
    if not edits:
        return par
    out, p0 = [], 0
    for i, nd in enumerate(nodes):
        if i not in edits:
            continue
        t = nd.group(2)
        for lo, hi, val in sorted(edits[i], reverse=True):
            t = t[:lo] + val + t[hi:]
        out += [par[p0:nd.start(2)], t]
        p0 = nd.end(2)
    return "".join(out) + par[p0:]


seg = re.sub(r"<w:p[ >].*?</w:p>", lambda m: remap_tables(m.group(0)), seg, flags=re.S)

# ------------------------------------------------------------------------------------------------ equations
# (۳-۴) and (۳-۵) went to appendix A; the later equations of chapter 3 move up by two
EMAP = {n: (f"الف-{fa(n - 3)}" if n in (4, 5) else f"۳-{fa(n - 2 if n > 5 else n)}") for n in range(1, 17)}
eq_log = []


def eq_sub(m):
    n = int(m.group(2).translate(EN))
    eq_log.append((m.group(0), m.group(1) + EMAP[n]))
    return m.group(1) + EMAP[n]


def eq_par(p: str) -> str:
    """an equation paragraph: its label, whose characters may sit in separate runs; any other paragraph: the
    references «رابطۀ ۳-N» and «(۳-N)» in its text"""
    if "<m:oMath" in p:
        m = re.search(r"\((۳-[۰-۹]+)\)", ptext(p))
        if not m:
            return p
        old = m.group(0)
        return replace_text(p, old, re.sub(r"(\()۳-([۰-۹]+)", eq_sub, old))
    return re.sub(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)", lambda m: m.group(1) + re.sub(
        r"(\(|رابط\S{1,2} )۳-([۰-۹]+)(?![-۰-۹])", eq_sub, m.group(2)) + m.group(3), p)


seg = re.sub(r"<w:p[ >].*?</w:p>", lambda m: eq_par(m.group(0)), seg, flags=re.S)
labels = [ptext(p) for p in re.findall(r"<w:p[ >].*?</w:p>", seg, flags=re.S) if "<m:oMath" in p]
labels = [re.search(r"\((۳-[۰-۹]+|الف-[۰-۹]+)\)", t).group(1) for t in labels]
assert labels == [f"۳-{fa(n)}" for n in range(1, 15)] + [f"الف-{fa(n)}" for n in (1, 2)], labels
x_new = x_new[:a] + seg + x_new[b:]

# ------------------------------------------------------------------------------------------------ citations
r0 = next(m.start() for m in re.finditer(r'<w:pStyle w:val="Heading1"/>', x_new)
          if ptext(x_new[m.start():x_new.index("</w:p>", m.start())]) == "مراجع")     # the heading, not the TOC entry
r0 = x_new.index("</w:p>", r0) + len("</w:p>")
r1 = x_new.index("<w:sectPr", r0)
r1 = max(x_new.rfind("<w:p ", r0, r1), x_new.rfind("<w:p>", r0, r1))
reflist = x_new[r0:r1]
ref_pars = re.findall(r"<w:p[ >].*?</w:p>", reflist, flags=re.S)
ref_of = {}
for p in ref_pars:
    m = re.match(r"\[(\d+)\]", ptext(p))
    if m:
        ref_of[int(m.group(1))] = p
assert sorted(ref_of) == list(range(1, len(ref_of) + 1))
a, b = body_span(x_new)
text_parts = [x_new[a:r0], x_new[r1:b]]
order = []
for part in text_parts:
    for t in re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", part):
        for c in re.findall(r"\[([۰-۹]+)\]", t):
            n = int(c.translate(EN))
            if n not in order:
                order.append(n)
assert sorted(order) == list(range(1, len(ref_of) + 1)), (len(ref_of), sorted(set(range(1, len(ref_of) + 1)) ^ set(order)))
CMAP = {old: i + 1 for i, old in enumerate(order)}
n_moved = sum(1 for o, n in CMAP.items() if o != n)
if n_moved:
    def cite_sub(m):
        return f"[{fa(CMAP[int(m.group(1).translate(EN))])}]"
    fix = lambda part: re.sub(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)", lambda m: m.group(1) + re.sub(
        r"\[([۰-۹]+)\]", cite_sub, m.group(2)) + m.group(3), part)
    slots = iter(o for o in order)          # the k-th reference paragraph now holds the k-th cited reference
    new_list = re.sub(r"<w:p[ >].*?</w:p>", lambda m: (lambda o: re.sub(
        r"(<w:t(?: [^>]*)?>)\[\d+\](</w:t>)", rf"\g<1>[{CMAP[o]}]\2", ref_of[o], count=1))(next(slots))
        if re.match(r"\[\d+\]", ptext(m.group(0))) else m.group(0), reflist, flags=re.S)
    x_new = x_new[:a] + fix(x_new[a:r0]) + new_list + fix(x_new[r1:b]) + x_new[b:]

# ------------------------------------------------------------------------------------------------ footnotes
fx = fx.replace("</w:footnotes>", "".join(new_fn) + "</w:footnotes>")
seq = []
for fid in re.findall(r'footnoteReference w:id="(\d+)"', x_new):
    assert fid not in seq, f"footnote {fid} referenced twice"
    seq.append(fid)
new_id = {o: str(i + 1) for i, o in enumerate(seq)}
x_new = re.sub(r'footnoteReference w:id="(\d+)"', lambda m: f'footnoteReference w:id="{new_id[m.group(1)]}"', x_new)
notes = {m.group(1): m.group(0) for m in re.finditer(r'<w:footnote [^>]*w:id="(-?\d+)"[^>]*>.*?</w:footnote>', fx, flags=re.S)}
n_dropped = len([k for k in notes if k not in seq and k not in ("-1", "0")])
head_fx = fx[:fx.index("<w:footnote ")]
fx = head_fx + "".join(notes[k] for k in ("-1", "0")) + "".join(
    re.sub(r'w:id="\d+"', f'w:id="{new_id[k]}"', notes[k], count=1) for k in seq) + "</w:footnotes>"

assert "⟦" not in x_new
(OUT / "word/document.xml").write_text(x_new, encoding="utf-8")
(OUT / "word/footnotes.xml").write_text(fx, encoding="utf-8")
print({"tables": {o: n for o, n in TMAP.items() if o != n}, "equations": sorted(set(eq_log)),
       "citations_renumbered": n_moved, "footnotes_added": len(new_fn), "footnotes_dropped": n_dropped,
       "moved_to_appendix": sum(1 for s in app if s in P)})
