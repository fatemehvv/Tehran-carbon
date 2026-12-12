# Rebuild references_notes_v2.md and references_v2.ris after d154.
# Usage: python notes_d154.py <old unpacked main> <new unpacked main> <notes.md> <refs.ris>
import re, sys, html
from collections import OrderedDict
old_dir, new_dir, notes_path, ris_path = sys.argv[1:5]
EN = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

def walk(d):
    x = open(d + "/word/document.xml", encoding="utf-8").read()
    tbl = [(m.start(), 1) for m in re.finditer(r"<w:tbl>", x)] + [(m.start(), -1) for m in re.finditer(r"</w:tbl>", x)]
    tbl.sort()
    out = []
    for m in re.finditer(r"<w:p[ >].*?</w:p>", x, re.S):
        p = m.group(0)
        st = re.search(r'w:pStyle w:val="([^"]+)"', p)
        st = st.group(1) if st else ""
        depth = sum(s for pos, s in tbl if pos < m.start())
        t = "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", p))
        out.append((st, depth > 0, t))
    return out

def refs(d):
    r, mode = OrderedDict(), False
    for st, intbl, t in walk(d):
        if st == "Heading1":
            mode = t.strip() == "مراجع"; continue
        if mode:
            m = re.match(r"^\[([0-9]+)\](.*)", t)
            if m: r[int(m.group(1))] = html.unescape(m.group(2).strip())
    return r

def where(d):
    loc, sec, cap, body = {}, "?", None, False
    for st, intbl, t in walk(d):
        if st == "Heading1":
            body = t.strip() != "مراجع"
            continue
        if st.startswith("TOC") or st == "TableofFigures": continue
        if st.startswith("Heading"):
            m = re.match(r"([۰-۹]+(?:-[۰-۹]+)*)", t.strip())
            sec = m.group(1) if m else ("پیوست " + t.split(":")[0].replace("پیوست", "").strip() if t.startswith("پیوست") else sec)
            continue
        if st == "CaptionforTables":
            m = re.search(r"جدول \(([۰-۹]+-[۰-۹]+)\)", t)
            cap = "جدول (%s)" % m.group(1) if m else None
            continue
        if not body or re.match(r"^\[[0-9]+\]", t): continue
        for c in re.findall(r"\[([۰-۹]+)\]", t):
            n = int(c.translate(EN))
            lab = cap if (intbl and cap) else sec
            loc.setdefault(n, [])
            if lab not in loc[n]: loc[n].append(lab)
    return loc

old, new = refs(old_dir), refs(new_dir)
assert len(new) == 74, len(new)
text2old = {t: n for n, t in old.items()}
new2old = {}
for n, t in new.items():
    if t in text2old: new2old[n] = text2old[t]
    else:
        assert t.startswith("IPCC, 2006"), t
        new2old[n] = next(k for k, v in old.items() if v.startswith("IPCC, 2006") and "Volume 2: Energy" in v)
ipcc_merged = next(k for k, v in old.items() if v.startswith("IPCC, 2006") and "Uncertainties" in v)
loc = where(new_dir)
assert sorted(loc) == list(range(1, 75)), sorted(loc)

# ---- notes
src = open(notes_path, encoding="utf-8").read()
head, _, rest = src.partition("\n**[1]**")
blocks = {}
for b in re.split(r"\n(?=\*\*\[\d+\]\*\*)", "**[1]**" + rest):
    m = re.match(r"\*\*\[(\d+)\]\*\* (.*)", b)
    lines = [l for l in b.strip().split("\n")[1:] if l.strip()]
    blocks[int(m.group(1))] = lines
assert len(blocks) == 186

def strip_secs(l):   # drop a trailing list of section numbers that no longer holds, e.g. "(۲-۲، ۲-۳-۱۱، جدول ۱)."
    return re.sub(r" \((?:[۰-۹]+(?:-[۰-۹]+)+|جدول [۰-۹]+|جدول \([۰-۹-]+\))(?:، (?:[۰-۹]+(?:-[۰-۹]+)+|جدول [۰-۹]+|جدول \([۰-۹-]+\)))*\)\.$", ".", l)

STEP = "- شماره پیش از گام ۲۰ (آذر ۱۴۰۵): [%d]"
entries = []
for n, t in new.items():
    o = new2old[n]
    lines = ["**[%d]** %s" % (n, t), "- کجا: " + "، ".join(loc[n])]
    for l in blocks[o]:
        if l.startswith("- کجا:"): continue
        if l.startswith("- چرا:"): l = strip_secs(l)
        if l.startswith("- چرا:") and t.startswith("IPCC, 2006"):
            l = "- چرا: رهنمود IPCC ۲۰۰۶: رویکرد بخشی سطح یک برای انتشار CO₂ احتراق سوخت (جلد ۲) و روش ترکیب عدم قطعیت پارامترهای سیاهه و کران‌های ۹۵ درصدی آن‌ها (جلد ۱، فصل ۳)."
        lines.append(l)
    if o != n: lines.append(STEP % o)
    if t.startswith("IPCC, 2006"):
        lines.append("- در گام ۲۰ منبع جداگانه [%d] پیشین (جلد ۱، فصل ۳: عدم قطعیت‌ها، از همین رهنمود) در همین مدخل آمد." % ipcc_merged)
    entries.append("\n".join(lines))

removed = [(k, v) for k, v in old.items() if k not in new2old.values() and k != ipcc_merged]
assert len(removed) == 111, len(removed)

note20 = ("> **گام ۲۰ (آذر ۱۴۰۵، د۱۵۴ در `review/requests.md`).** شمار منابع از ۱۸۶ به ۷۴ رسید. "
          "فصل ۲ شصت منبع، فصل ۳ سی‌وچهار و فصل ۴ چهارده منبع دارد (برخی در چند فصل)، و فصل‌های ۱ و ۵ و پیوست‌ها بی‌منبع‌اند. "
          "در فصل ۲ منابعی ماندند که کاری نزدیک به کار فنی این پژوهش کرده‌اند یا روش و داده آن بر آن‌ها تکیه دارد. "
          "بخش شهر هوشمند (۲-۳-۱۱ پیشین) در ۲-۲ و بخش شبیه‌سازی پیش از اجرا (۲-۳-۱۰ پیشین) در ۲-۳-۹ ادغام شد، و پژوهش‌های تهران اکنون ۲-۳-۱۰ است. "
          "در فصل ۳ تنها منابعی ماندند که عدد، روش یا داده آن‌ها به کار رفته است، و در فصل ۴ تنها مقایسه‌های اصلی؛ جاهای دیگر به بخش مرور ادبیات ارجاع می‌دهند. "
          "دو منبع IPCC ۲۰۰۶ در یک مدخل آمدند. منابع حذف‌شده در پایان این فایل، با شماره پیش از گام ۲۰، آمده‌اند. "
          "همه منابع به ترتیب نخستین ارجاع دوباره شماره خوردند و شماره پیشین هر منبع زیر آن آمده است؛ «کجا» از متن پس از این گام دوباره ساخته شد. "
          "جمله «چرا» از گام‌های پیشین است؛ فهرست بخش‌هایی که پیش‌تر در پرانتز پایان آن می‌آمد برداشته شد، چون «کجا» جای آن را دارد.")
title, _, after = head.partition("\n\n")
intro, _, notes_rest = after.partition("\n\n")
out = title + "\n\n" + intro + "\n\n" + note20 + "\n\n" + notes_rest.rstrip() + "\n\n" + "\n\n".join(entries) + "\n"
out += "\n## منابع حذف‌شده در گام ۲۰ (د۱۵۴)\n\nشماره‌ها، شماره پیش از گام ۲۰ است.\n\n"
out += "\n".join("- [%d] %s" % (k, v) for k, v in removed) + "\n"
open(notes_path, "w", encoding="utf-8").write(out)

# ---- RIS
ris = open(ris_path, encoding="utf-8").read()
recs = [r.strip("\n") for r in re.split(r"(?<=ER  - )\n", ris) if r.strip()]
def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower())
def rec_key(r):
    ti = re.search(r"^TI  - (.*)$", r, re.M)
    n1 = re.search(r"^N1  - (.*)$", r, re.M)
    return norm(ti.group(1)) if ti else norm(n1.group(1))
oldnorm = {k: norm(v) for k, v in old.items()}
rec_of = {}
for r in recs:
    k = rec_key(r)
    hits = [n for n, v in oldnorm.items() if k and k in v]
    if len(hits) != 1:
        print("RIS record unmatched/ambiguous:", hits, r.split("\n")[1][:80]); continue
    rec_of.setdefault(hits[0], r)
FIXED = {   # arXiv records whose title differs from the cited proceedings version
    "L. Grinsztajn": "TY  - CONF\nTI  - Why do tree-based models still outperform deep learning on typical tabular data?\nAU  - Grinsztajn, L.\nAU  - Oyallon, E.\nAU  - Varoquaux, G.\nPY  - 2022\nT2  - Advances in Neural Information Processing Systems 35, Datasets and Benchmarks Track\nUR  - https://arxiv.org/abs/2207.08815\nER  - ",
    "H. Mania": "TY  - CONF\nTI  - Simple random search of static linear policies is competitive for reinforcement learning\nAU  - Mania, H.\nAU  - Guy, A.\nAU  - Recht, B.\nPY  - 2018\nT2  - Advances in Neural Information Processing Systems 31\nUR  - https://arxiv.org/abs/1803.07055\nER  - ",
}
new_recs, made = [], []
for n, t in new.items():
    o = new2old[n]
    fx = next((v for k, v in FIXED.items() if t.startswith(k)), None)
    if fx:
        r = fx
    elif t.startswith("IPCC, 2006"):
        r = "TY  - GEN\nN1  - %s\nER  - " % t
    elif o in rec_of:
        r = rec_of[o]
    else:
        r = "TY  - GEN\nN1  - %s\nER  - " % t; made.append(n)
    new_recs.append(r)
open(ris_path, "w", encoding="utf-8").write("\n\n".join(new_recs) + "\n")
print("notes:", len(entries), "entries,", len(removed), "removed listed; RIS:", len(new_recs), "records,", "new GEN records for", made)
