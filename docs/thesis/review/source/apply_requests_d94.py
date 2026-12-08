# -*- coding: utf-8 -*-
"""Request د۹۴ of the review (docs/thesis/review/requests.md): chapter 4 from 4-1 to 4-2-4 (introduction, data and
implementation, inventory, traffic model, sectors in the NO2 hotspots), checked against the code and the run outputs,
on the main thesis and on the review copy:

    python apply_requests_d94.py <unpacked dir> main|review

Run once on a file with د۹۳ and without د۹۴ (it stops with an error otherwise), then tocfix_v2.py structure and pages.
Paragraphs are changed in place (morph): only the text of their runs changes, so footnotes, fields, bookmarks and
equations stay. Three rows of table 4-2 that repeat numbers of chapter 3 are removed, and so is the reference to
table 4-2 in 3-4-5; one reference to table 3-3 is added (4-2-2). The ratio of model to reported district speeds in
table 4-2 comes from the traffic model output: check_speed_ratio.py.
"""
import difflib
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape, unescape

D, which = Path(sys.argv[1]), sys.argv[2]
assert which in ("main", "review"), which
DOC = D / "word/document.xml"
x = DOC.read_text(encoding="utf-8")
PARA = re.compile(r"<w:p\b(?:(?!<w:p\b).)*?</w:p>", re.S)
TEXT = re.compile(r"(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)")
RUN = re.compile(r"<w:r\b[^>]*>(?:(?!</w:r>).)*?</w:r>", re.S)
FIELD = re.compile(r'<w:r\b[^>]*>(?:(?!</w:r>).)*?w:fldCharType="begin".*?w:fldCharType="end"/></w:r>', re.S)
LIST = re.compile(r'w:pStyle w:val="(?:TOC\d|TableofFigures)"')
RPR = '<w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr>'




def ptext(p):
    return unescape("".join(m.group(2) for m in TEXT.finditer(p)))


def para_sub(p, pat, repl):
    """every match of pat in the text of paragraph p replaced (also across runs). (new paragraph, matches)"""
    ts = list(TEXT.finditer(p))
    texts = [unescape(m.group(2)) for m in ts]
    chars = [(ch, k) for k, t in enumerate(texts) for ch in t]
    ms = list(re.finditer(pat, "".join(texts)))
    for m in reversed(ms):
        new = repl(m) if callable(repl) else repl
        k = chars[m.start()][1]
        k2 = chars[m.end() - 1][1]
        between = p[ts[k].end():ts[k2].start()]
        assert "<w:footnoteReference" not in between and "fldChar" not in between, ("match spans a footnote/field", m.group(0)[:60])
        chars[m.start():m.end()] = [(ch, k) for ch in new]
    if not ms:
        return p, 0
    out = ["".join(ch for ch, j in chars if j == k) for k in range(len(texts))]
    res, last = [], 0
    for t, tm, old in zip(out, ts, texts):
        res.append(p[last:tm.start()])
        tag = tm.group(1)
        if t != old and "xml:space" not in tag:
            tag = '<w:t xml:space="preserve">'
        res.append(tag + escape(t) + tm.group(3))
        last = tm.end()
    res.append(p[last:])
    return "".join(res), len(ms)


def body_paras():
    """paragraphs of the text (entries of the table of contents and of the lists left out)"""
    return [m for m in PARA.finditer(x) if not LIST.search(m.group(0)[:400])]


def the_para(key, start=False, whole=False, after=None):
    def hit(t):
        return t == key if whole else (t.startswith(key) if start else key in t)
    ps = body_paras()
    if after:
        a = [m for m in ps if after in ptext(m.group(0))]
        assert len(a) == 1, (after, len(a))
        ps = [m for m in ps if m.start() > a[0].start()][:60]
    ms = [m for m in ps if hit(ptext(m.group(0)))]
    if after:
        ms = ms[:1]
    assert len(ms) == 1, (key, len(ms))
    return ms[0]


def replace_para(m, new):
    global x
    x = x[:m.start()] + new + x[m.end():]


def sub(old, new, after=None, inpara=None):
    """the one body paragraph containing old (or containing inpara, if given): old replaced by new"""
    m = the_para(inpara or old, after=after)
    p, k = para_sub(m.group(0), re.escape(old), new)
    assert k == 1, (old, k)
    replace_para(m, p)


def sub_tail(key, old_start, new):
    """paragraph containing key: everything from old_start to its end replaced by new"""
    m = the_para(key)
    p, k = para_sub(m.group(0), re.escape(old_start) + ".*$", new)
    assert k == 1, (old_start, k)
    replace_para(m, p)


def cell(old, new, after=None):
    """a table cell paragraph whose whole text is old (the first after a caption, if after): run formatting kept"""
    m = the_para(old, whole=True, after=after)
    p, k = para_sub(m.group(0), "^" + re.escape(old) + "$", new)
    assert k == 1, old
    replace_para(m, p)


def run(t, va=None):
    rpr = RPR if not va else RPR.replace("</w:rPr>", f'<w:vertAlign w:val="{va}"/></w:rPr>')
    return f'<w:r>{rpr}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'


def rewrite(key, old_end, body, lead=None, n_fn=0, n_ref=0):
    """paragraph starting with key: paragraph properties (and the bold lead-in, if lead) kept, the rest replaced by
    body, with «{fn}» where its footnote runs go (in order), «{ref}» where its REF fields go (in order),
    «{sup:..}» / «{sub:..}» for super- / subscript text and «{para}» where a new paragraph with the same paragraph
    properties starts."""
    m = the_para(key, start=True)
    p = m.group(0)
    assert ptext(p).endswith(old_end), ptext(p)[-80:]
    fns = [r for r in RUN.findall(p) if "<w:footnoteReference" in r]
    assert len(fns) == n_fn, (key, len(fns))
    refs = FIELD.findall(p)
    assert len(refs) == n_ref and all(" REF _Ref" in r for r in refs), (key, len(refs))
    head = re.match(r"<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?", p, re.S).group(0)
    head2 = re.sub(r' w14:(?:paraId|textId)="[^"]*"', "", head)
    lead_xml = ""
    if lead:
        rest, got, first = p[len(head):], "", None
        while got != lead:
            r = re.match(r"(?:<w:bookmark(?:Start|End)[^>]*/>)*(<w:r\b[^>]*>(?:(?!</w:r>).)*?</w:r>)", rest, re.S)
            assert r and "<w:b/>" in r.group(1), (key, got)
            first = first or r.group(1)
            got += ptext(r.group(1))
            rest = rest[r.end():]
            assert len(got) <= len(lead), (key, got)
        assert len(TEXT.findall(first)) == 1, key
        lead_xml = TEXT.sub(lambda t: t.group(1) + escape(lead) + t.group(3), first).replace("<w:lastRenderedPageBreak/>", "")
    out, fi, ri = [], iter(fns), iter(refs)
    for piece in re.split(r"(\{fn\}|\{ref\}|\{para\}|\{su[pb]:[^}]+\})", body):
        if piece == "{fn}":
            out.append(next(fi))
        elif piece == "{ref}":
            out.append(next(ri))
        elif piece == "{para}":
            out.append("</w:p>" + head2)
        elif piece.startswith("{sup:") or piece.startswith("{sub:"):
            out.append(run(piece[5:-1], "superscript" if piece[3] == "p" else "subscript"))
        elif piece:
            out.append(run(piece))
    assert next(fi, None) is None and next(ri, None) is None, key
    replace_para(m, head + lead_xml + "".join(out) + "</w:p>")



FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
CITE_MAIN = {3: 18, 17: 161, 18: 37, 32: 10, 36: 49, 37: 176, 38: 11, 39: 66, 41: 180}
REV = which == "review"


def cite(n):
    """a citation by its number in the review copy, written with the number it has in this file"""
    return "[" + str(n if REV else CITE_MAIN[n]).translate(FA) + "]"


RUNSTART = re.compile(r"<w:r(?:\s[^>]*)?>")
EVENT = re.compile(r'<w:footnoteReference|w:fldCharType="(begin|end)"')
GROUP = re.compile(r"\[[۰-۹]+\](?:،\s*\[[۰-۹]+\])*")
TOK = re.compile("\x00|[\\w‌]+|\\s+|[^\\w\\s\x00]")
LOG = []


def plain(p, tm):
    """True if the run of text tm has no bold / super- or subscript / italic of its own"""
    i = max(k.start() for k in RUNSTART.finditer(p, 0, tm.start()))
    rpr = p[i:tm.start()]
    return not re.search(r"<w:b/>|<w:vertAlign|<w:i/>", rpr)


def morph_para(p, target, label):
    """paragraph p with its text turned into target («{FN}» where its footnote marks stand, in their order);
    every footnote mark, field, bookmark and equation stays, only the text of its runs changes"""
    ts = list(TEXT.finditer(p))
    texts = [unescape(m.group(2)) for m in ts]
    chars, depth, last = [], 0, 0          # (char, text index or -1 for a footnote mark, protected)
    for k, tm in enumerate(ts + [None]):
        seg = p[last:tm.start() if tm else len(p)]
        for e in EVENT.finditer(seg):
            if e.group(1) == "begin":
                depth += 1
            elif e.group(1) == "end":
                depth -= 1
            else:
                chars.append(("\x00", -1, False))
        if tm is None:
            break
        chars.extend((ch, k, depth > 0) for ch in texts[k])
        last = tm.end()
    A = "".join(c for c, _, _ in chars)
    T = target.replace("{FN}", "\x00")
    ga, gt = GROUP.findall(A), GROUP.findall(T)
    assert len(ga) == len(gt), (label, ga, gt)
    it = iter(ga)
    T = GROUP.sub(lambda m: next(it), T).replace("{C17}", cite(17))
    assert A.count("\x00") == T.count("\x00"), (label, "footnote marks", A.count("\x00"), T.count("\x00"))
    ta, tb = TOK.findall(A), TOK.findall(T)
    oa = [0]
    for t in ta:
        oa.append(oa[-1] + len(t))
    out = []
    for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, ta, tb, autojunk=False).get_opcodes():
        c1, c2 = oa[a1], oa[a2]
        if op == "equal":
            out.extend(chars[c1:c2])
            continue
        new = "".join(tb[b1:b2])
        old = chars[c1:c2]
        assert "\x00" not in new and all(k >= 0 for _, k, _ in old), (label, "a footnote mark moves", new[:40])
        assert not any(pr for _, _, pr in old), (label, "a field changes", "".join(c for c, _, _ in old))
        if old:
            cand = [k for _, k, _ in old]
        else:
            nxt = [k for _, k, pr in chars[c1:c1 + 1] if k >= 0 and not pr]
            prv = [k for _, k, pr in chars[c1 - 1:c1] if k >= 0 and not pr] if c1 else []
            cand = nxt + prv
            assert cand, (label, "no run to insert into", new[:40])
        good = [k for k in cand if plain(p, ts[k])]
        k = good[0] if good else cand[0]
        if not good:
            LOG.append((label, new[:50]))
        out.extend((ch, k, False) for ch in new)
    res, last = [], 0
    for k, tm in enumerate(ts):
        t = "".join(c for c, j, _ in out if j == k)
        res.append(p[last:tm.start()])
        tag = tm.group(1)
        if t != texts[k] and "xml:space" not in tag:
            tag = '<w:t xml:space="preserve">'
        res.append(tag + escape(t) + tm.group(3))
        last = tm.end()
    res.append(p[last:])
    newp = "".join(res)
    assert ptext(newp) == T.replace("\x00", ""), (label, ptext(newp)[:80])
    return newp


def morph(key, target, whole=False, after=None):
    m = the_para(key, start=not whole, whole=whole, after=after)
    replace_para(m, morph_para(m.group(0), target, key[:30]))


def new_para_before(key, text):
    """a new paragraph, with the paragraph properties of the one starting with key, just before it"""
    m = the_para(key, start=True)
    head = re.sub(r' w14:(?:paraId|textId)="[^"]*"', "",
                  re.match(r"<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?", m.group(0), re.S).group(0))
    global x
    x = x[:m.start()] + head + run(text) + "</w:p>" + x[m.start():]




def new_para_after(m_end, head, text):
    """a new paragraph with paragraph properties head, at position m_end (just after a paragraph)"""
    global x
    x = x[:m_end] + head + run(text) + "</w:p>" + x[m_end:]


def para_head(p):
    return re.sub(r' w14:(?:paraId|textId)="[^"]*"', "", re.match(r"<w:p\b[^>]*>(?:<w:pPr>.*?</w:pPr>)?", p, re.S).group(0))


TR = re.compile(r"<w:tr\b(?:(?!<w:tr\b).)*?</w:tr>", re.S)


def table_after(caption):
    """span (start, end) of the first table after the caption paragraph that starts with caption"""
    m = the_para(caption, start=True)
    a = x.index("<w:tbl>", m.end())
    return a, x.index("</w:tbl>", a) + len("</w:tbl>")


def row(caption, first):
    """the row of the table after caption whose first cell starts with first"""
    a, b = table_after(caption)
    rs = [r for r in TR.finditer(x, a, b) if ptext(r.group(0)).startswith(first)]
    assert len(rs) == 1, (first, len(rs))
    return rs[0]


def set_cells(r, texts):
    """row XML r with the text of its cells replaced by texts (one run per cell, formatting kept)"""
    cells = re.findall(r"<w:tc>.*?</w:tc>", r, re.S)
    assert len(cells) == len(texts), (len(cells), texts)
    out = r
    for c, t in zip(cells, texts):
        assert len(TEXT.findall(c)) == 1, c[:200]
        out = out.replace(c, TEXT.sub(lambda m: '<w:t xml:space="preserve">' + escape(t) + "</w:t>", c), 1)
    return out


def insert_ref(placeholder, bookmark, shown):
    """the run holding placeholder split around a REF field to bookmark (same form as the fields of the file)"""
    global x
    m = the_para(placeholder)
    p = m.group(0)
    r = next(r for r in RUN.finditer(p) if placeholder in ptext(r.group(0)))
    rx = r.group(0)
    t = TEXT.search(rx)
    a, b = unescape(t.group(2)).split(placeholder)
    part = lambda s: rx[:t.start()] + '<w:t xml:space="preserve">' + escape(s) + "</w:t>" + rx[t.end():]
    rpr = re.search(r"<w:rPr>.*?</w:rPr>", rx, re.S)
    rpr = rpr.group(0) if rpr else ""
    fld = (f'<w:r>{rpr}<w:fldChar w:fldCharType="begin"/></w:r>'
           f'<w:r>{rpr}<w:instrText xml:space="preserve"> REF {bookmark} \\h </w:instrText></w:r>'
           f'<w:r>{rpr}<w:fldChar w:fldCharType="separate"/></w:r>'
           f'<w:r>{rpr}<w:t xml:space="preserve">{escape(shown)}</w:t></w:r>'
           f'<w:r>{rpr}<w:fldChar w:fldCharType="end"/></w:r>')
    replace_para(m, p[:r.start()] + part(a) + fld + part(b) + p[r.end():])


BEFORE = "\n".join(ptext(m.group(0)) for m in body_paras())
assert "روش فصل سوم در مهر و آبان ۱۴۰۵" in x, "د۹۴ is already applied"
assert "در اجرای آزمایشی طرح با داده توسعه" in x, "د۹۳ is not applied"

# ================= 4-1 =================
INTRO2 = ("بخش بحث و تفسیر، علت هر نتیجه و نسبت آن با پژوهش‌های پیشین را بررسی می‌کند.")
if REV:
    morph("روش فصل سوم در مهر و آبان ۱۴۰۵",
          "در این فصل، نتایج اجرای روش فصل سوم گزارش و تفسیر می‌شود. در بخش یافته‌ها، ابتدا درستی داده‌ها و پیاده‌سازی و "
          "سیاهه انتشار، سپس نتایج پرسش‌های اول و دوم و ارزیابی روی سال ۱۴۰۴ آمده است، و این بخش با خلاصه مقایسه‌ها در "
          "جدول (۴-۱۱) پایان می‌یابد. " + INTRO2)
else:
    morph("روش فصل سوم در مهر و آبان ۱۴۰۵",
          "در این فصل، نتایج اجرای روش فصل سوم گزارش و تفسیر می‌شود. در بخش یافته‌ها، ابتدا درستی داده‌ها و پیاده‌سازی و "
          "سیاهه انتشار، سپس نتایج پرسش‌های اول و دوم، ارزیابی روی سال ۱۴۰۴ و نتایج پرسش‌های سوم و چهارم آمده است، و این "
          "بخش با خلاصه مقایسه‌ها در جدول (۴-۱۵) پایان می‌یابد. " + INTRO2)

# ================= 4-2-1 =================
morph("داده‌های روزانه ۳۶۵ و ۳۶۶ روز داشتند",
      "در طرح روزانه، از ۳۶۵ روز سال ۱۴۰۲، ۲۸۶ روز و از ۳۶۶ روز سال ۱۴۰۳، ۲۹۳ روز به کار رفت؛ در هر یک از این روزها، "
      "دست‌کم نیمی از سلول‌های دامنه داده معتبر NO₂ داشتند.")
morph("نخستین اجراهای مدل‌های عصبی به دلیل توقف زودهنگام",
      "نخستین اجراهای مدل‌های عصبی ماهانه به دلیل تنظیم نادرست توقف زودهنگام{FN} پیش از پایان ۳۰۰ دور متوقف شده بودند. "
      "این اجراها کنار گذاشته شدند و همه نتایج این فصل از اجرای دوباره این مدل‌ها با ۳۰۰ دور کامل است.")

# ================= 4-2-2 =================
morph("انتشار دامنه یک محدوده مرکزی در ۱۴۰۲ برابر",
      "انتشار دامنه یک محدوده مرکزی در ۱۴۰۲ برابر ۴۰٫۰۳ میلیون تن (بازه صدک‌های ۵ تا ۹۵: ۳۸٫۶ تا ۴۱٫۵) و در ۱۴۰۳ برابر "
      "۴۳٫۱۸ میلیون تن (۴۱٫۷ تا ۴۴٫۸) است. سهم هر بخش در شکل (۴-۱) آمده است. انتشار ساختمان‌ها از ۱۹٫۰۹ به ۲۱٫۳۸ میلیون تن "
      "و انتشار حمل‌ونقل جاده‌ای از ۱۳٫۸۰ به ۱۴٫۴۸ میلیون تن رسید. صنعت ۴٫۲۷ و ۴٫۵۰ و نیروگاه‌های درون محدوده مرکزی ۲٫۸۴ "
      "و ۲٫۸۰ میلیون تن منتشر کردند. جمع، میانه مجموع بخش‌ها در شبیه‌سازی است و از این رو با جمع میانه بخش‌ها اندکی فرق "
      "دارد. از افزایش ۳٫۱۵ میلیون‌تنی انتشار در ۱۴۰۳، یعنی حدود ۸ درصد، ۲٫۲۹ میلیون تن از ساختمان‌هاست؛ درجه–روز گرمایش "
      "۱۴۰۳ حدود ۱۶ درصد بیشتر از ۱۴۰۲ بود. انتشار دامنه دو، یعنی برق مصرفی استان، جداگانه گزارش می‌شود: ۲۲٫۰ و ۲۳٫۲ "
      "میلیون تن، با ضریب انتشار بازسازی‌شده شبکه برق ۰٫۵۲۰ و ۰٫۵۲۸ تن بر مگاوات‌ساعت بر پایه تولید.")
morph("شکل (۴-۱) انتشار CO₂ دامنه یک محدوده مرکزی تهران",
      "شکل (۴-۱) انتشار CO₂ دامنه یک محدوده مرکزی تهران به تفکیک بخش؛ میله‌های خطا بازه صدک‌های ۵ تا ۹۵ شبیه‌سازی "
      "مونت‌کارلو را نشان می‌دهند")
morph("سیاهه با سیاهه پایین‌به‌بالای شهبازی",
      "سیاهه با سیاهه پایین‌به‌بالای شهبازی و همکاران برای سال ۱۳۹۶ [۱۸] مقایسه شد (جدول ۴-۱). انتشار ساختمان‌ها و "
      "حمل‌ونقل جاده‌ای در ۱۴۰۲ به ترتیب حدود ۴ و ۳ درصد بیشتر از برآورد ۱۳۹۶ آن پژوهش است. داده‌های دو سیاهه جدا هستند، "
      "جز انتشار گازوئیل سایر وسایل نقلیه سنگین که در ⟦T33⟧ از همان پژوهش گرفته شده است. صنعت و نیروگاه در این پژوهش "
      "کمترند و دلیل اصلی آن تفاوت تعریف است: آن سیاهه CO₂ تولید سیمان (۳٫۸ میلیون تن) و سوخت مایع صنایع را هم در بر "
      "دارد، در حالی که این سیاهه تنها گاز مصرفی صنایع را می‌شمارد؛ و دامنه آن نیروگاه منتظر قائم در غرب تهران را هم "
      "می‌پوشاند که بیرون از محدوده مرکزی این پژوهش است.")
insert_ref("⟦T33⟧", "_Reft_factors", "جدول (۳-۳)")
morph("صنعت، با سوخت پالایشگاه", "صنعت (گاز صنعتی، با گاز پالایشگاه)", whole=True,
      after="جدول (۴-۱) مقایسه سطح اول سیاهه")
morph("در ۱۴۰۳، محصول ادیاک برای ۲۲ منطقه",
      "در ۱۴۰۳، محصول ادیاک برای ۲۲ منطقه شهرداری ۳۰٫۳ میلیون تن در سال می‌دهد و سطح دوم این پژوهش برای همین ۲۲ منطقه "
      "۳۳٫۶ میلیون تن؛ یعنی برآورد ادیاک حدود ۱۰ درصد کمتر است. از فروردین تا آذر ۱۴۰۳، همبستگی الگوی ماهانه انتشار این "
      "پژوهش با ادگار ۰٫۹۷ و با ادیاک ‎-۰٫۶۸ بود؛ یعنی الگوی ماهانه ادیاک با دو سیاهه دیگر همخوان نیست.")
if not REV:   # appendix C of the main thesis: the same words for the interval
    sub("و بازه ۵ تا ۹۵ درصد شبیه‌سازی", "و بازه صدک‌های ۵ تا ۹۵ شبیه‌سازی")
    a, b = table_after("جدول (ج-۱) داده‌های شکل (۴-۱)")
    seg = x[a:b]
    assert seg.count(">بازه ۵ تا ۹۵ درصد<") == 2, seg.count(">بازه ۵ تا ۹۵ درصد<")
    x = x[:a] + seg.replace(">بازه ۵ تا ۹۵ درصد<", ">بازه صدک‌های ۵ تا ۹۵<") + x[b:]

# ================= 4-2-3 =================
morph("نتایج مدل ترافیک و تخصیص سطح دوم در",
      "نتایج مدل ترافیک و تخصیص مکانی انتشار در سطح دوم سیاهه در جدول (۴-۲) آمده است. در ماتریس سفر سال ۱۴۰۳، میانگین "
      "طول سفر ۹٫۴ کیلومتر بود و ۲۲ درصد سفرها درون همان منطقه انجام شد. سهم خودروی شخصی، تاکسی و موتورسیکلت از کل سفرها "
      "به ترتیب ۴۸٫۷، ۱۹٫۶ و ۷٫۱ درصد بود و کیلومتر–وسیله یک روز معمول برای این سه وسیله به ترتیب ۶۸٫۸، ۲۴٫۳ و ۱۲٫۸ "
      "میلیون برآورد شد.")
T42 = "جدول (۴-۲) نتایج مدل ترافیک و تخصیص سطح دوم"
for first in ("ضریب ساعت اوج", "شکاف نسبی تخصیص", "سرعت ساعت اوج شهر در مدل", "انتشار صنعت بیرون از قاب شبکه"):
    r = row(T42, first)
    x = x[:r.start()] + x[r.end():]
r = row(T42, "میانگین سرعت ساعت اوج گزارش‌شده مناطق")
x = x[:r.start()] + set_cells(r.group(0), ["نسبت سرعت مدل به سرعت گزارش‌شده مناطق (میانگین هندسی؛ هدف واسنجی ۱)",
                                           "۱٫۰۵", "۱٫۰۷"]) + x[r.end():]
r = row(T42, "کل سفرهای درون‌شهری")
assert ptext(r.group(0)).endswith("۲۰٫۲۷۲۱٫۰")
x = x[:r.start()] + set_cells(r.group(0), ["کل سفرهای درون‌شهری (میلیون سفر در روز)", "۲۰٫۲۷", "۲۱٫۰۰"]) + x[r.end():]
r = row(T42, "از آن: جاده؛ ساختمان مسکونی؛ ساختمان تجاری")
assert ptext(r.group(0)) == "از آن: جاده؛ ساختمان مسکونی؛ ساختمان تجاری۱۱٫۴۵؛ ۱۴٫۵۳؛ ۲٫۸۷۱۱٫۹۷؛ ۱۶٫۳۶؛ ۳٫۱۱"
rows = "".join(set_cells(r.group(0), c) for c in (
    ["از آن: حمل‌ونقل جاده‌ای", "۱۱٫۴۵", "۱۱٫۹۷"], ["از آن: ساختمان مسکونی", "۱۴٫۵۳", "۱۶٫۳۶"],
    ["از آن: ساختمان تجاری", "۲٫۸۷", "۳٫۱۱"], ["از آن: صنعت", "۱٫۳۸", "۱٫۳۸"], ["از آن: نیروگاه", "۱٫۱۱", "۰٫۷۹"]))
x = x[:r.start()] + rows + x[r.end():]
morph("ترتیب سرعت مناطق در مدل با واقعیت همخوان است",
      "واسنجی، سرعت مدل را به‌طور میانگین با سرعت گزارش‌شده مناطق هم‌سطح کرد، ولی سرعت تک‌تک مناطق فاصله زیادی با آمار "
      "دارد (میانگین خطای نسبی حدود ۵۰ درصد) و ترتیب مناطق تنها تا حدی همخوان است (همبستگی رتبه‌ای ۰٫۶۵ و ۰٫۶۶). سرعت "
      "مدل در مناطق شمالی و هسته تجاری کمتر از آمار است؛ برای نمونه در ۱۴۰۳، در منطقه ۵ برابر ۹٫۱ در برابر ۲۶٫۶ و در منطقه "
      "۱۲ برابر ۶٫۶ در برابر ۱۳٫۲ کیلومتر بر ساعت. در مناطق جنوبی بیشتر از آمار است؛ برای نمونه در مناطق ۱۹ و ۲۱ برابر "
      "۵۵٫۱ و ۵۹٫۷ در برابر ۳۱٫۶ و ۳۰٫۸. این خطا با شبکه ساده‌شده و ناحیه‌بندی درشت سازگار است. نسبت بستار نشان می‌دهد "
      "که سفرهای ماتریس حدود ۵۸ درصد سوخت سبک فروخته‌شده در محدوده مرکزی را در ۱۴۰۲ و ۵۷ درصد را در ۱۴۰۳ مصرف می‌کنند. "
      "انتشار باقی‌مانده به‌صورت ترافیک زمینه، بر پایه ظرفیت و طول معابر و ضریب مصرف سوخت، روی شبکه پخش شد.")
# chapter 3: the industry outside the study frame is no longer a row of table 4-2; its numbers stay in 3-4-5
m = the_para("بخشی از چندضلعی‌های جنوب شهرستان ری بیرون از کادر مطالعه است")
p = m.group(0)
f = [g for g in FIELD.finditer(p) if "REF _Reft_traffic_res_n" in g.group(0)]
assert len(f) == 1
p = p[:f[0].start()] + p[f[0].end():]
p, k = para_sub(p, re.escape("روی شبکه نیامد (جدول ).") + "$", "روی شبکه نیامد.")
assert k == 1
replace_para(m, p)

# ================= 4-2-4 =================
morph("سهم هر بخش از انتشار دامنه و سهمی از آن",
      "سهم هر بخش از CO₂ سلول‌های دامنه و درصدی از انتشار هر بخش که در کانون‌های NO₂ همان ماه قرار گرفته است، در "
      "جدول (۴-۳) آمده است. این کانون‌ها حدود ۱۰ درصد سلول‌های دارای داده معتبرند.")
T43 = "جدول (۴-۳) سهم هر بخش از CO₂ درون کانون‌های NO₂"
for old, new in [("سهم از CO₂ دامنه (۱۴۰۲ / ۱۴۰۳)", "سهم از CO₂ سلول‌های دامنه (۱۴۰۲ / ۱۴۰۳)"),
                 ("درون کانون‌ها، ۱۴۰۲", "درصد انتشار همان بخش در کانون‌ها، ۱۴۰۲"),
                 ("درون کانون‌ها، ۱۴۰۳", "درصد انتشار همان بخش در کانون‌ها، ۱۴۰۳"),
                 ("همبستگی اسپیرمن با NO₂ (۱۴۰۲ / ۱۴۰۳)",
                  "همبستگی اسپیرمن با NO₂ در بهترین پهنای هموارسازی (۱۴۰۲ / ۱۴۰۳)"),
                 ("جاده", "حمل‌ونقل جاده‌ای")]:
    morph(old, new, whole=True, after=T43)
morph(T43, "جدول (۴-۳) سهم بخش‌ها از CO₂ سلول‌های دامنه، درصد انتشار هر بخش در کانون‌های NO₂ (بازه اطمینان ۹۵ درصد در "
           "پرانتز) و همبستگی با NO₂")
P1 = ("حدود ۹۵ درصد کانون‌ها در دو بلوک از ۱۲ بلوک قرار دارند و به همین دلیل بازه‌های اطمینان گسترده‌اند. درصد انتشار "
      "حمل‌ونقل جاده‌ای در کانون‌ها در ۱۴۰۲، ۱٫۴ واحد درصد (بازه: ‎-۴٫۲ تا ‎+۴٫۹) و در ۱۴۰۳، ۰٫۸ واحد درصد (بازه: ‎-۶٫۳ تا "
      "‎+۴٫۲) بیشتر از ساختمان‌ها بود.")
P2 = ("با پهنای هموارسازی ۱۲ کیلومتر، که بهترین برازش را داد، اختلاف ضریب رگرسیون حمل‌ونقل جاده‌ای و ساختمان، یعنی ستون "
      "NO₂ (مول بر متر مربع) به ازای هر میلیون تن CO₂، در ۱۴۰۲ برابر ‎+۰٫۳۲ (بازه: ‎-۸٫۸ تا ‎+۱۰٫۲) و در ۱۴۰۳ برابر ‎-۳٫۶۷ "
      "(بازه: ‎-۱۲٫۶ تا ‎+۵٫۵) بود. بازه‌های هر دو مقایسه در هر دو سال صفر را در بر گرفتند؛ بنابراین بر اساس معیار از پیش "
      "نوشته‌شده در فصل سوم، شواهدی به دست نیامد که کانون‌های NO₂ انتشار ساختمان‌ها را کمتر از حمل‌ونقل جاده‌ای نشان دهند. "
      "این نتیجه نبود چنین اثری را ثابت نمی‌کند: همبستگی لایه‌های این دو بخش از ۰٫۵۸ پیش از هموارسازی به ۰٫۹۹۹ پس از آن "
      "می‌رسد، و با چنین شباهتی رگرسیون این دو بخش را به‌خوبی از هم جدا نمی‌کند.")
P3 = ("کانون‌های NO₂ در ۱۴۰۲ و ۱۴۰۳ به ترتیب ۲۷٫۶ و ۲۸٫۲ درصد CO₂ سلول‌های دامنه را در بر گرفتند. برای مقایسه، ۱۰ درصد "
      "سلول‌هایی که بر اساس خود سیاهه بیشترین انتشار را دارند، ۴۵٫۵ و ۴۴٫۷ درصد را در بر می‌گیرند.")
morph("دو بلوک از ۱۲ بلوک حدود ۹۵ درصد کانون‌ها", P1)
m = the_para(P1, whole=True)
p = m.group(0)
assert p.count("<w:b/>") == 1          # the verdict was bold; it moves to the next paragraph, bold
replace_para(m, p.replace("<w:b/>", "").replace("<w:bCs/>", ""))
m = the_para(P1, whole=True)
head = para_head(m.group(0))
new_para_after(m.end(), head, P3)
VERDICT = "شواهدی به دست نیامد که کانون‌های NO₂ انتشار ساختمان‌ها را کمتر از حمل‌ونقل جاده‌ای نشان دهند"
a, b = P2.split(VERDICT)
x = x[:m.end()] + head + run(a) + run(VERDICT).replace("<w:rtl/>", "<w:b/><w:bCs/><w:rtl/>") + run(b) + "</w:p>" + x[m.end():]

# ================= checks =================
for label, t in LOG:
    print("  check the format of:", label, "|", t)
allt = "\n".join(ptext(m.group(0)) for m in body_paras())
for gone in ("درجه‌روز", "بوت‌استرپ", "PR-AUC", "1402", "1403", "داده های", "سال های", "می شود", "مدل های", "  ", "تأیید"):
    assert allt.count(gone) <= BEFORE.count(gone), gone          # nothing of the kind added
for gone in ("مهر و آبان", "۱۹۵ اجرا", "۰٫۳۰ و ۰٫۴۲", "بدون ابر", "قاب شبکه", "شکاف نسبی تخصیص", "ضریب ساعت اوج۰",
             "مناطق مرکزی کندتر", "⟦"):
    assert gone not in allt, gone
DOC.write_text(x, encoding="utf-8")
print(f"{which}: request د۹۴ applied")
