# -*- coding: utf-8 -*-
"""Requests d304 to d320 (logged 5 Dey 1405): chapter 5, and what the other chapters need to agree with it.

    python apply_requests_d304_d320.py <unpacked docx dir> main|full|ch35 [changes.json]

  d304 5-1; d305 to d310 5-2; d312 5-3 (title and text); d313, d314 5-4; d315 5-5; d316 one sentence each in 3-4-5 and
  3-4-6; main thesis only: d311 Liu and Xu (2026) in 2-3-5, 2-3-8 and table (2-1), d317 1-3, d318 2-4, d319, d320 the
  two abstracts.
The texts are read from review/requests.md, so that the file and the log cannot differ.  In the main thesis the new
source is put in the reference list and all citations are numbered again in the order of first citation.
Run tocfix_v2.py structure and pages afterwards.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import apply_requests_d161 as L  # noqa: E402
from apply_requests_d179_d190 import Doc, NB, PARA, TBL, body_para, cells, set_cell  # noqa: E402
from apply_requests_d204_d219 import refs_section, renumber_notes, set_first_text, tidy_refs  # noqa: E402
from apply_requests_d228_d237 import one  # noqa: E402
from apply_requests_d238_d251 import section  # noqa: E402
from apply_requests_d271_d280 import IS_TOC  # noqa: E402

ALL, CH5, MAIN = "هر سه فایل", "نسخه اصلی و فایل فصل ۳ تا ۵", "نسخه اصلی"
PPR = '<w:pPr><w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>'
NOTE_X = "L. Liu and Z. Xu"
FAD = "۰۱۲۳۴۵۶۷۸۹"


def line(req: str, start: str) -> str:
    """the text between the first « and the last » (or the straight quotes) of the one line that starts so"""
    hit = [ln for ln in section(req).split("\n") if ln.strip().startswith(start)]
    assert len(hit) == 1, (req, start, len(hit))
    m = re.search(r"«(.*)»", hit[0][len(start):]) or re.search(r'"(.*)"$', hit[0])
    return m.group(1)


def items(req: str, after: str, n: int, first: int = 1) -> list[str]:
    """the numbered lines «first» to «first + n - 1» after a label"""
    s = section(req)
    s = s[s.index(after):]
    out = []
    for k in range(first, first + n):
        out.append(re.search(rf"(?m)^  {k}\. «(.*)»$", s).group(1))
    return out


def main(folder: str, which: str, save: str | None = None) -> None:
    assert which in ("main", "full", "ch35")
    d = Doc(Path(folder))
    x0, f0 = d.x, d.fx
    assert "اثر سرعت با سرعت میانگین روزانه هر معبر حساب شد" not in d.x, "this file already has d304 to d320"
    ch: dict[str, list] = {}

    def note(req, where, o, n, files=ALL):
        ch.setdefault(req, []).append((where, files, o, n))

    def swap(req, where, olds, news, files=CH5):
        """whole neighbouring paragraphs, without notes, fields or section ends, for new ones"""
        ms = [d.find(o[:60]) for o in olds]
        for m, o in zip(ms, olds):
            assert L.ptext(m.group(0)).strip() == o, (req, "the current text is not the logged one", o[:50])
            assert not re.search("footnoteReference|bookmark|sectPr|fldChar|<w:drawing", m.group(0)), req
        assert all(d.x[a.end():b.start()].strip() == "" for a, b in zip(ms, ms[1:])), (req, "not neighbours")
        d.x = d.x[:ms[0].start()] + "".join(body_para(PPR, t, d) for t in news) + d.x[ms[-1].end():]
        note(req, where, "\n".join(olds), "\n".join(L.plain_text(t) for t in news), files)

    def bold(label, text):
        assert text.startswith(label), (label, text[:40])
        return f"**{label}**" + text[len(label):]

    # ---------------------------------------------------------------- chapter 5
    if which != "full":
        swap("د۳۰۴", "۵-۱", [line("د۳۰۴", "- **متن فعلی (یک پاراگراف):**")],
             [line("د۳۰۴", f"- **متن تازه (پاراگراف {k}):**") for k in "۱۲"])
        for req, where, label in (("د۳۰۵", "۵-۲، پرسش اول", "پرسش اول."), ("د۳۰۶", "۵-۲، پرسش دوم", "پرسش دوم."),
                                  ("د۳۰۷", "۵-۲، کانون NO₂ و کربن", "کانون NO₂ و کربن."),
                                  ("د۳۰۸", "۵-۲، پرسش سوم", "پرسش سوم."), ("د۳۰۹", "۵-۲، پرسش چهارم", "پرسش چهارم."),
                                  ("د۳۱۰", "۵-۲، پیامد سیاستی", "پیامد سیاستی."), ("د۳۱۳", "۵-۴، داده‌ها", "داده‌ها.")):
            s = section(req)
            news = re.findall(r"(?m)^- \*\*متن تازه \([^\n]*?\):\*\* «(.*)»$", s)
            assert len(news) == (2 if req in ("د۳۰۸", "د۳۰۹") else 1), req
            swap(req, where, [line(req, "- **متن فعلی (پاراگراف کامل):**")], [bold(label, news[0])] + news[1:])

        m = d.find("۵-۳- ")
        p = m.group(0)
        a, b = line("د۳۱۲", "- **عنوان فعلی:**"), line("د۳۱۲", "- **عنوان تازه:**")
        assert L.ptext(p) == a and 'w:val="Heading2"' in p
        q = one(one(p, "نوآوری‌های پ</w:t>", b[len("۵-۳- "):] + "</w:t>"), "<w:t>ژوهش</w:t>", "<w:t></w:t>")
        assert L.ptext(q) == b
        d.x = d.x[:m.start()] + q + d.x[m.end():]
        note("د۳۱۲", "عنوان ۵-۳", a, b, CH5)
        num = lambda ts: [f"**{FAD[k]}. {t[2:]}" for k, t in enumerate(ts, 1)]  # noqa: E731
        s = section("د۳۱۲")
        intro = re.search(r"(?m)^  «(این پژوهش چارچوبی.*)»$", s).group(1)
        tail = re.search(r"پاراگراف دوم مورد ۵: «(.*)»", s).group(1)
        swap("د۳۱۲", "۵-۳", items("د۳۱۲", "- **متن فعلی", 6), [intro] + num(items("د۳۱۲", "- **متن تازه", 5)) + [tail])
        swap("د۳۱۴", "۵-۴، پس از داده‌ها", items("د۳۱۴", "- **متن فعلی", 4, 2), items("د۳۱۴", "- **متن تازه", 6, 2))
        swap("د۳۱۵", "۵-۵", items("د۳۱۵", "- **متن فعلی", 2), num(items("د۳۱۵", "- **متن تازه", 2)))

    # ---------------------------------------------------------------- d316, chapter 3
    t = line("د۳۱۶", "- **۳-۴-۶، «تبدیل‌ها»، افزوده در آغاز پاراگراف، پس از «تبدیل‌ها.» و پیش از «متغیرهای انتشار، …»:**")
    note("د۳۱۶", "۳-۴-۶", *d.edit("تبدیل‌ها. متغیرهای انتشار", lambda v: one(v, "متغیرهای انتشار، جمعیت", t + " متغیرهای انتشار، جمعیت")))
    t2 = line("د۳۱۶", "- **۳-۴-۵، پاراگراف «انتشار خودروهای سبک …»، افزوده پس از «… و اثر سرعت بر مصرف سوخت [۷۳] هم در نظر گرفته شد.»:**")
    key = "هم در نظر گرفته شد. این کار تنها توزیع"
    note("د۳۱۶", "۳-۴-۵", *d.edit("انتشار خودروهای سبک در دو بخش", lambda v: one(v, key, f"هم در نظر گرفته شد. {t2} این کار تنها توزیع")))

    # ---------------------------------------------------------------- main thesis only
    if which == "main":
        A, ents = refs_section(d)
        X = len(ents) + 1                                       # a number for the time being; tidy_refs gives the real one
        X = "[" + "".join(FAD[int(c)] for c in str(X)) + "]"
        cite = lambda s: re.sub(r" (\[(?:[۰-۹]+|X)\])", NB + r"\1", s).replace("[X]", X)  # noqa: E731
        s = section("د۳۱۱")

        def adding(where):
            return cite(re.search(rf"(?m)^- \*\*{where}[^\n]*?:\*\* «(.*)»$", s).group(1))
        a35, a38 = adding("۲-۳-۵، افزوده"), adding("۲-۳-۸، افزوده")
        a35 = one(a35, "لیو و شو (۲۰۲۶)", "لیو و شو{FN:%s} (۲۰۲۶)" % NOTE_X)
        note("د۳۱۱", "۲-۳-۵", *d.edit("گائو و همکاران (۲۰۲۵) میدان", lambda v: v.rstrip() + " " + a35, new_fns=[NOTE_X]), MAIN)
        end38 = "این کار به پژوهش حاضر نزدیک است: مدل گراف درون حلقه بهینه‌سازی به کار رفته است."
        note("د۳۱۱", "۲-۳-۸", *d.edit("جونگ و همکاران (۲۰۲۵) در اکوام", lambda v: one(v, end38, end38 + " " + a38)), MAIN)
        o, n = (re.search(rf"(?m)^- \*\*۲-۳-۸، جمع‌بندی، متن {k}:\*\* «(.*)»$", s).group(1) for k in ("فعلی", "تازه"))
        sp = lambda v: v.replace(NB, " ")  # noqa: E731
        note("د۳۱۱", "۲-۳-۸، جمع‌بندی",
             *d.edit("اهرم‌های یادگیری تقویتی در حمل‌ونقل", lambda v: cite(one(sp(v), o, n))), MAIN)
        row = [c.strip() for c in re.search(r"(?m)^- \*\*جدول \(۲-۱\)[^\n]*?:\*\* (.*)$", s).group(1).split(" | ")]
        assert len(row) == 6
        tm = [m for m in TBL.finditer(d.x) if "کبیری و همکاران، ۲۰۱۹" in L.ptext(m.group(0))]
        assert len(tm) == 1
        trs = list(re.finditer(r"<w:tr[ >](?:(?!</w:tr>).)*</w:tr>", tm[0].group(0), re.S))
        assert len(trs) == 25 and "لی و همکاران، ۲۰۲۵" in L.ptext(trs[18].group(0))
        fa = lambda k: "".join(FAD[int(c)] for c in str(k))  # noqa: E731
        name, title = row[0].replace(" [X]", " "), row[1:]
        new = trs[18].group(0)
        cs = cells(new)
        two = one(one(cs[1], "لی و همکاران، ۲۰۲۵", name.strip()), "[۵۴]", X)
        for a, b in zip(cs, [set_cell(cs[0], "۱۹"), two] + [set_cell(c, v) for c, v in zip(cs[2:], title)]):
            new = one(new, a, b)
        parts = [r.group(0) for r in trs]
        for k in range(19, 25):
            c0 = cells(parts[k])[0]
            assert L.ptext(c0).strip() == fa(k)
            parts[k] = parts[k].replace(c0, set_first_text(c0, fa(k + 1)), 1)
        parts.insert(19, new)
        tb = tm[0].group(0)
        tb = tb[:trs[0].start()] + "".join(parts) + tb[trs[-1].end():]
        d.x = d.x[:tm[0].start()] + tb + d.x[tm[0].end():]
        note("د۳۱۱", "جدول (۲-۱)", "", " | ".join(["۱۹"] + row), MAIN)
        src = re.search(r"(?m)^- \*\*منبع تازه[^\n]*?:\*\* (.*)$", s).group(1)
        A, ents = refs_section(d)
        last = ents[-1].group(0)
        lab, txt = L.ptext(last)[:len(f"[{len(ents)}]")], L.ptext(last)[len(f"[{len(ents)}]"):]
        e = one(last, f"<w:t>{lab}</w:t>", f"<w:t>[{len(ents) + 1}]</w:t>")
        body = re.findall(r"<w:t(?: [^>]*)?>[^<]*</w:t>", e)
        assert len(body) == 2 and txt.strip(), "the last reference has one text run"
        e = e.replace(body[1], '<w:t xml:space="preserve">' + L.escape(src) + "</w:t>")
        d.insert_after(ents[-1].end(), e)
        note("د۳۱۱", "مراجع", "", src, MAIN)

        o, n = line("د۳۱۷", "- **متن فعلی (مورد سوم فهرست):**"), line("د۳۱۷", "- **متن تازه:**")
        note("د۳۱۷", "۱-۳", *d.edit("پیوند دو شکاف: مدل گراف", lambda v: one(v, o, n)), MAIN)
        s = section("د۳۱۸")
        anchor = "جانشین‌های مرورشده از شبیه‌ساز دیگری آموخته‌اند، نه از اندازه‌گیری مستقل."
        n = cite(re.search(r"(?m)^- \*\*افزوده در پاراگراف.*?:\*\* «(.*)»$", s).group(1))
        note("د۳۱۸", "۲-۴", *d.edit("ششم، شبیه‌سازی پیش از اجرا", lambda v: one(v, anchor, anchor + " " + n)), MAIN)
        for req, where in (("د۳۱۹", "چکیده"), ("د۳۲۰", "Abstract")):
            for k in "۱۲":
                o, n = line(req, f"- **متن فعلی (پاراگراف {k}):**"), line(req, f"- **متن تازه (پاراگراف {k}):**")
                note(req, f"{where}، پاراگراف {k}", *english(d, o, n) if req == "د۳۲۰" else d.edit(o[:60], lambda v: one(v, o, n)), MAIN)

    # ---------------------------------------------------------------- references, notes, checks
    dropped = tidy_refs(d)
    assert dropped[0] == [] and (which == "main" or dropped[1] == 0), dropped
    if which == "main":
        renumber_notes(d)

    def text(x):
        return "\n".join(L.ptext(q.group(0)) for q in PARA.finditer(x) if not IS_TOC.search(q.group(0)[:400]))
    t0, t1 = text(x0), text(d.x)
    assert not re.search(r"\*\*|⟦|\[X\]|\u064b(?<!\u064b\u0627)", t1), "markup left"
    for w in ("مانند", "برای نمونه", "مثلا", "از جمله", "تأ", "أ"):
        assert t1.count(w) <= t0.count(w), w
    ids = lambda x: re.findall(r'<w:footnoteReference w:id="(\d+)"/>', x)  # noqa: E731
    marks = lambda x: sorted(re.findall(r'<w:bookmarkStart w:id="\d+" w:name="([^"]+)"', x))  # noqa: E731
    refs = lambda x: sorted(re.findall(r"(_Re\w+) \\h", x))  # noqa: E731
    assert len(ids(d.x)) - len(ids(x0)) == (1 if which == "main" else 0) and marks(d.x) == marks(x0) and refs(d.x) == refs(x0)
    assert which == "main" or d.fx == f0
    assert len(TBL.findall(d.x)) == len(TBL.findall(x0)) and d.x.count("<w:drawing") == x0.count("<w:drawing")
    assert d.x.count("<w:sectPr") == x0.count("<w:sectPr")
    d.doc.write_text(d.x, encoding="utf-8")
    d.fnx.write_text(d.fx, encoding="utf-8")
    if save:
        Path(save).write_text(json.dumps(ch, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{which}: {', '.join(sorted(ch))}; words {len(t0.split())} -> {len(t1.split())}; references moved {dropped[1]}")


def english(d: Doc, old: str, new: str) -> tuple[str, str]:
    """an English paragraph: the text in its first run, its properties and look kept"""
    m = d.find(old[:60])
    p = m.group(0)
    assert L.ptext(p).strip() == old and not re.search("footnoteReference|fldChar|sectPr|<w:drawing", p)
    first = re.search(r"<w:r\b[^>]*>(?:<w:rPr>.*?</w:rPr>)?", p, re.S)
    end = p.rindex("</w:r>")
    look = set(re.findall(r"<w:r\b[^>]*>(<w:rPr>.*?</w:rPr>)?", p, re.S))
    assert len(look) == 1, "one look in the paragraph"
    q = p[:first.end()] + '<w:t xml:space="preserve">' + L.escape(new) + "</w:t>" + p[end:]
    d.x = d.x[:m.start()] + q + d.x[m.end():]
    return old, new


if __name__ == "__main__":
    main(*sys.argv[1:])
