# -*- coding: utf-8 -*-
"""Request d194 (29 Azar 1405): the monthly version of the policy simulator leaves the thesis.

    python apply_requests_d194.py <unpacked main thesis> main <figure 3-1 png>
    python apply_requests_d194.py <unpacked full ch3-4 copy (RQ1-RQ4)> full <figure 3-1 png>

The RQ1-RQ2 review copy is not changed. Only the simulator: the monthly design of RQ1 and RQ2 stays.
What changes (requests.md has the reasons):
  - 3-4-14 «اهرم‌ها» → «اهرم»: one lever; the sentence on the bus lever (monthly version) goes;
  - table (3-6): the five rows «(نسخه ماهانه)» go; reference Litman 2004 (cited only there) goes, later references
    move up by one;
  - 3-4-14 «پاداش»: «چهار جزء» → «سه جزء»; relation (3-7) loses −μ·ΔE/E; table (3-7) loses the row «انرژی»;
    «وزن‌های λ، μ و κ» → «وزن‌های λ و κ»;
  - «نسخه‌های پیشین» → «نسخه پیشین» (3-4-16, 3-5, 4-3-4; main also 1-8, 5-2, 5-4, the Persian abstract);
    3-5: the travel-time weight sensitivity (monthly version only) goes;
  - figure (3-1): the simulator box reads «روزانه» (the image is given; it is the old image with the word «روزانه»
    of its own lettering moved to the centre, since B Nazanin is not in the repository);
  - appendix B: title, the opening sentence, the paragraph «طرح ماهانه با دو اهرم» goes, «نسخه دوم» → «این نسخه».
The script refuses a file that already has d194.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apply_requests_d161 as L  # noqa: E402
from apply_requests_d179_d190 import Doc, PARA, TBL, cells, EN, FA  # noqa: E402

OLD_PL = "نسخه‌های پیشین عامل یادگیری تقویتی"
NEW_PL = "نسخه پیشین عامل یادگیری تقویتی"
BUS = ("اهرم دوم، افزایش خدمات اتوبوس، تنها در نسخه ماهانه شبیه‌ساز به کار رفت، زیرا خدمات اتوبوس روزبه‌روز "
       "تغییر نمی‌کند (پیوست ب).")
MU = re.compile(r"<m:r>(?:(?!<m:r>).)*?<m:t>-</m:t></m:r><m:r>(?:(?!<m:r>).)*?<m:t>μ</m:t></m:r>"
                r"<m:f>(?:(?!</m:f>).)*?ΔE(?:(?!</m:f>).)*?</m:f>", re.S)


def sub1(s: str, a: str, b: str) -> str:
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)


def drop_rows(d: Doc, caption: str, pred) -> int:
    cap = d.find(caption)
    tm = TBL.search(d.x, cap.end())
    assert d.x[cap.end():tm.start()].strip() == ""
    tb = tm.group(0)
    rows = re.findall(r"<w:tr\b.*?</w:tr>", tb, re.S)
    gone = [r for r in rows[1:] if pred(L.ptext(cells(r)[0]).strip())]
    tb2 = tb
    for r in gone:
        tb2 = tb2.replace(r, "", 1)
    d.x = d.x[:tm.start()] + tb2 + d.x[tm.end():]
    return len(gone)


def drop_reference(d: Doc, author: str) -> int:
    """the reference entry of author goes; its citations must be gone; later numbers move up by one."""
    x = d.x
    h = [m for m in PARA.finditer(x) if 'w:val="Heading1"' in m.group(0) and L.ptext(m.group(0)).strip() == "مراجع"]
    assert len(h) == 1
    A = h[0].end()
    ents = [m for m in PARA.finditer(x, A) if re.match(r"\[\d+\]", L.ptext(m.group(0)))]
    hit = [m for m in ents if author in L.ptext(m.group(0))]
    assert len(hit) == 1
    n = int(re.match(r"\[(\d+)\]", L.ptext(hit[0].group(0))).group(1))
    head = x[:A]
    assert f"[{str(n).translate(FA)}]" not in "".join(L.ptext(m.group(0)) for m in PARA.finditer(head)), "still cited"
    head = re.sub(r"\[([۰-۹]+)\]", lambda mm: "[" + (str(int(mm.group(1).translate(EN)) - 1).translate(FA)
                                                       if int(mm.group(1).translate(EN)) > n else mm.group(1)) + "]",
                  head)
    # the entry and the space before it go; later labels move up
    prev = ents[ents.index(hit[0]) - 1]
    tail = x[A:]
    seg_start = prev.end() - A
    seg_end = hit[0].end() - A
    tail = tail[:seg_start] + tail[seg_end:]

    def relabel(m):
        p = m.group(0)
        k = re.match(r"\[(\d+)\]", L.ptext(p))
        if k and int(k.group(1)) > n:
            p, c = re.subn(r"<w:t>\[\d+\]</w:t>", f"<w:t>[{int(k.group(1)) - 1}]</w:t>", p, count=1)
            assert c == 1
        return p
    tail = PARA.sub(relabel, tail)
    d.x = head + tail
    return n


def main(folder: str, which: str, fig: str) -> None:
    assert which in ("main", "full")
    d = Doc(Path(folder))
    x0 = d.x
    assert OLD_PL in d.x, "this file already has d194"
    changed = []

    def ed(start, f, label, contains=None):
        changed.append((label, *d.edit(start, f, label=label, contains=contains)))

    # 3-4-14: one lever
    ed("اهرم‌ها. اهرم اصلی", lambda s: sub1(sub1(sub1(s, "اهرم‌ها.", "اهرم."), " اصلی، مشابه", "، مشابه"),
                                              " " + BUS, ""), "lever")
    # table (3-6): five bus rows; reference Litman goes
    k = drop_rows(d, "جدول (۳-۶) پارامترهای رفتاری", lambda t: "(نسخه ماهانه)" in t)
    assert k == 5, k
    n_ref = drop_reference(d, "T. Litman")
    # reward
    ed("پاداش. پاداش", lambda s: sub1(s, "از چهار جزء", "از سه جزء"), "reward a")
    d.x, c = MU.subn("", d.x)
    assert c == 1, c
    assert drop_rows(d, "جدول (۳-۷) اجزای پاداش", lambda t: t.startswith("انرژی")) == 1
    ed("ضریب s شدت آلودگی همان روز", lambda s: sub1(s, "وزن‌های λ، μ و κ", "وزن‌های λ و κ"), "weights")
    # 3-4-16, 3-5
    ed("ارزیابی. هر سیاست روی ۳۰ دوره", lambda s: sub1(s, "نسخه‌های پیشین عامل در پیوست ب آمده‌اند.",
                                                        "نسخه پیشین عامل در پیوست ب آمده است."), "3-4-16")
    ed("صحت‌سنجی در چهار سطح", lambda s: sub1(s, "وزن زمان سفر و ضریب تنزیل در نسخه‌های پیشین عامل تغییر داده شدند",
                                              "ضریب تنزیل در نسخه پیشین عامل تغییر داده شد"), "3-5")
    # 4-3-4
    ed("نسخه‌های پیشین عامل (پیوست ب) نشان دادند", lambda s: sub1(
        s, "نسخه‌های پیشین عامل (پیوست ب) نشان دادند", "نسخه پیشین عامل (پیوست ب) نشان داد"), "4-3-4 a")
    ed("دو پیام روش‌شناختی", lambda s: sub1(s, "پس از دیدن نسخه‌های پیشین", "پس از دیدن نسخه پیشین"), "4-3-4 b")
    if which == "main":
        ed("این پژوهش کمی و محاسباتی است", lambda s: sub1(s, "پس از دو نسخه پیشین (پیوست ب)",
                                                          "پس از یک نسخه پیشین (پیوست ب)"), "abstract")
        ed("این پایان‌نامه از پنج فصل", lambda s: sub1(s, "پیوست ب " + OLD_PL, "پیوست ب " + NEW_PL), "1-8")
        ed("پرسش سوم. یادگیری تقویتی", lambda s: sub1(s, "نسخه‌های پیشین (پیوست ب) نشان دادند",
                                                       "نسخه پیشین (پیوست ب) نشان داد"), "5-2")
        ed("طرح و انتخاب‌ها.", lambda s: sub1(s, "نتایج نسخه‌های پیشین", "نتایج نسخه پیشین"), "5-4")
    # appendix B
    # the title (with a bookmark) and its entry in the table of contents: text only
    n_t = d.x.count(OLD_PL + "<")
    d.x = d.x.replace(OLD_PL + "<", NEW_PL + "<")
    assert n_t == 2, n_t
    ed("پیش از طرح نهایی پرسش سوم", lambda s: sub1(s, "دو نسخه دیگر از عامل ساخته و آزموده شد",
                                                    "نسخه دیگری از عامل ساخته و آزموده شد"), "appendix B open")
    m = d.find("طرح ماهانه با دو اهرم.")
    d.x = d.x[:m.start()] + d.x[m.end():]
    ed("عامل روزانه‌ای که از صفر می‌آموخت.", lambda s: sub1(s, "نسخه دوم همان شبیه‌ساز", "این نسخه همان شبیه‌ساز"),
       "appendix B v2")
    # figure (3-1)
    cap = d.find("شکل (۳-۱) چارچوب پژوهش")
    before = [mm for mm in PARA.finditer(d.x[:cap.start()])][-1].group(0)
    rid = re.findall(r'r:embed="([^"]+)"', before)
    assert len(rid) == 1
    rels = (Path(folder) / "word/_rels/document.xml.rels").read_text(encoding="utf-8")
    tgt = re.search(rf'Id="{rid[0]}"[^>]*Target="([^"]+)"', rels) or re.search(
        rf'Target="([^"]+)"[^>]*Id="{rid[0]}"', rels)
    media = Path(folder) / "word" / tgt.group(1)
    assert d.x.count(f'r:embed="{rid[0]}"') == 1 and media.exists()
    media.write_bytes(Path(fig).read_bytes())

    # ---------------------------------------------------------- checks
    text1 = "\n".join(L.ptext(mm.group(0)) for mm in PARA.finditer(d.x))
    for w in ("نسخه‌های پیشین", "نسخه ماهانه", "ΔE", "اتوبوس، تنها", "Litman", "دو نسخه", "اهرم دوم", "پاداش هر روز از چهار جزء"):
        assert w not in text1, w
    assert "<m:t>ΔE</m:t>" not in d.x and d.x.count("<m:t>μ</m:t>") == x0.count("<m:t>μ</m:t>") - 1
    assert d.x.count("<m:oMath") == x0.count("<m:oMath")
    assert d.x.count("<w:tbl>") == x0.count("<w:tbl>")
    for tag in ("<w:footnoteReference", "fldChar", "<w:drawing"):
        assert x0.count(tag) == d.x.count(tag), tag
    bs = lambda xx: re.findall(r'<w:bookmarkStart w:id="(\d+)" w:name="([^"]+)"', xx)  # noqa: E731
    assert bs(x0) == bs(d.x)
    d.doc.write_text(d.x, encoding="utf-8")
    print(f"{which}: paragraphs {len(changed)}; reference [{n_ref}] dropped; figure {media.name}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
