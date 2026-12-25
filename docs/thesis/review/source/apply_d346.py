"""d346: the traditional models also have English names (SLX-OLS, SLX-GBM, SLX-RF) in chapters 3 and 4.

    python3 docs/thesis/review/source/apply_d346.py <unpacked docx folder>

Run after apply_d345.py; the paragraph numbers are those of the main file after d345. "شبکه گراف سه‌لایه" and
"شبکه گراف پنج‌لایه", one given network, are GraphSAGE; "شبکه گراف" alone, the group, stays. Figure (4-3) is redrawn.
A right-to-left mark is put between an English name and a number after it, to keep their order.
"""
import re
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).parent
CUT, ADD = "cut", "add"
RLM = "\u200f"
OLS, GBM, RF = "وقفه مکانی با حداقل مربعات", "وقفه مکانی با تقویت گرادیانی", "وقفه مکانی با جنگل تصادفی"
SLX = "وقفه مکانی"
# (paragraph, text now, new text, times, footnote after the text)
RULES = [
    (1028, "تقویت گرادیانی", "تقویت گرادیانی (GBM)", 1, None),
    # table (3-5)
    (1039, "شبکه عصبی گراف چندمقیاسی (سه لایه)", "GraphSAGE سه‌لایه", 1, None),
    (1040, " [", " در سه مقیاس [", 1, None),
    (1042, "شبکه کانولوشنی گراف ", "", 1, None), (1042, "(GCN)", "GCN", 1, None),
    (1051, "مدل‌های وقفه مکانی متغیرهای توضیحی", "SLX-OLS، SLX-GBM و SLX-RF", 1, None),
    (1052, "تقویت گرادیانی", "تقویت گرادیانی (GBM)", 1, None),
    (1052, "حداقل مربعات", "حداقل مربعات (OLS)", 1, (ADD, "Ordinary Least Squares (OLS)")),
    (1052, "جنگل تصادفی", "جنگل تصادفی (RF)", 1, (ADD, "Random Forest (RF)")),
    (1055, "مدل‌های وقفه مکانی متغیرهای توضیحی", "مدل‌های وقفه مکانی متغیرهای توضیحی (SLX)", 1, None),
    (1056, "مدل وقفه مکانی", "مدل SLX", 1, None), (1056, "گراف سه‌لایه", "GraphSAGE سه‌لایه", 1, None),
    (1062, "جنگل تصادفی", "SLX-RF", 1, None),
    (1067, "شبکه گراف پنج‌لایه", "GraphSAGE پنج‌لایه", 1, None), (1067, RF, "SLX-RF", 1, None),
    (1276, "تقویت گرادیانی", "GBM", 1, None),
    (1309, "هر سه مدل سنتی وقفه مکانی دارند", "هر سه مدل سنتی از نوع وقفه مکانی (SLX) هستند", 1, None),
    (1334, GBM, "SLX-GBM", 1, None), (1339, OLS, "SLX-OLS", 1, None), (1344, RF, "SLX-RF", 1, None),
    (1349, GBM, "SLX-GBM", 1, None), (1352, "شبکه گراف", "GraphSAGE سه‌لایه", 1, None),
    (1353, GBM, "SLX-GBM", 1, None), (1392, GBM, "SLX-GBM", 1, None), (1403, GBM, "SLX-GBM", 1, None),
    (1423, OLS, "SLX-OLS", 1, None), (1428, GBM, "SLX-GBM", 1, None), (1434, OLS, "SLX-OLS", 1, None),
    (1436, "شبکه گراف پنج‌لایه", "GraphSAGE پنج‌لایه", 1, None), (1436, RF, "SLX-RF", 1, None),
    (1440, "شبکه گراف", "GraphSAGE", 1, None), (1442, OLS, "SLX-OLS", 1, None), (1444, RF, "SLX-RF", 1, None),
    (1446, GBM, "SLX-GBM", 1, None), (1450, "شبکه گراف", "GraphSAGE", 1, None), (1454, RF, "SLX-RF", 1, None),
    (1458, OLS, "SLX-OLS", 1, None),
    (1463, "شبکه گراف پنج‌لایه", "GraphSAGE پنج‌لایه", 1, None), (1463, RF, "SLX-RF", 1, None),
    (1463, OLS, "SLX-OLS", 1, None),
    (1470, "شبکه گراف سه‌لایه", "GraphSAGE سه‌لایه", 1, None), (1470, OLS, "SLX-OLS", 1, None),
    (1470, "شبکه گراف پنج‌لایه", "GraphSAGE پنج‌لایه", 1, None), (1470, "مدل‌های " + SLX, "مدل‌های SLX", 2, None),
    (1470, "مدل " + SLX, "مدل SLX", 1, None),
    (1655, "مدل " + SLX, "مدل SLX", 1, None), (1659, "مدل " + SLX, "مدل SLX", 1, None),
]
FIGURES = [("image12.png", "fig_d346/fig_4-3_models.png")]
# new rows of the list of abbreviations: (before this row, short name, full name, Persian)
ROWS = [("GCN", "GBM", "Gradient Boosting Machine", "تقویت گرادیانی"),
        ("OSM", "OLS", "Ordinary Least Squares", "حداقل مربعات"),
        ("RL", "RF", "Random Forest", "جنگل تصادفی")]
TEXT = re.compile(r"<w:t(?: [^>]*)?>([^<]*)</w:t>")
RUN = re.compile(r"<w:r>(?:<w:rPr>((?:(?!</w:rPr>).)*)</w:rPr>)?<w:t(?: [^>]*)?>([^<]*)</w:t></w:r>", re.S)
NOTE = re.compile(r'<w:r>(?:<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)?<w:footnoteReference w:id="(\d+)"/></w:r>', re.S)
NAME = r"\d?[A-Za-z][A-Za-z0-9]*(?:[ -][A-Za-z0-9]+)*"
LATIN = re.compile(rf"\({NAME}\)|{NAME}")        # the parentheses stay with a name that is alone in them
ANCHOR = "ابزارها. همه مراحل"           # paragraph 831 of the main file

folder = Path(sys.argv[1]) / "word"
x = (folder / "document.xml").read_text(encoding="utf-8").replace("<w:lastRenderedPageBreak/>", "")   # a hint only
notes = (folder / "footnotes.xml").read_text(encoding="utf-8")
starts = [m.start() for m in re.finditer(r"<w:p[ >]", x)] + [len(x)]
head, seg = x[:starts[0]], [x[a:b] for a, b in zip(starts, starts[1:])]
anchor = [i for i, p in enumerate(seg) if "".join(TEXT.findall(p)).startswith(ANCHOR)]
assert len(anchor) == 1
shift = anchor[0] - 831
main = shift == 0
new_id = max(int(i) for i in re.findall(r'<w:footnote [^>]*w:id="(-?\d+)"', notes))


def make(rpr, text, latin=False):
    if not text:
        return ""
    if latin:
        rpr = "<w:b/>" if "<w:b/>" in rpr else ""
    return f'<w:r>{f"<w:rPr>{rpr}</w:rPr>" if rpr else ""}<w:t xml:space="preserve">{text}</w:t></w:r>'


def cut_note(p, at):
    """Remove the footnote reference at this place of the paragraph, and the footnote."""
    global notes
    m = NOTE.match(p, at)
    assert m, p[at:at + 200]
    notes, n = re.subn(rf'<w:footnote w:id="{m[1]}">.*?</w:footnote>', "", notes, flags=re.S)
    assert n == 1
    return p[:at] + p[m.end():]


def add_note(text):
    global notes, new_id
    new_id += 1
    old = re.search(r'<w:footnote w:id="(\d+)">(?:(?!</w:footnote>).)*Residual policy learning</w:t>.*?</w:footnote>', notes, re.S)
    note = old[0].replace(f'w:id="{old[1]}"', f'w:id="{new_id}"').replace("Residual policy learning", text)
    notes = notes.replace("</w:footnotes>", note + "</w:footnotes>")
    return ('<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/><w:rtl/></w:rPr>'
            f'<w:footnoteReference w:id="{new_id}"/></w:r>')


def apply(p, old, new, times, note):
    done = 0
    while done < times:
        for m in RUN.finditer(p):
            at = m[2].find(old)
            if at >= 0:
                break
        else:
            raise AssertionError((old, "".join(TEXT.findall(p))))
        rpr, before, after = m[1] or "", m[2][:at], m[2][at + len(old):]
        out, pos = make(rpr, before), 0
        for w in LATIN.finditer(new):
            out += make(rpr, new[pos:w.start()]) + make(rpr, w[0], latin=True)
            pos = w.end()
        out += make(rpr, new[pos:])
        if note and note != CUT:
            out += add_note(note[1])
        if note == CUT:
            assert re.fullmatch(r"(?:[ \u00a0]\[[۰-۹]+\])?", after), after      # table (3-1): the note is after the reference
        p = p[:m.start()] + out + make(rpr, after) + p[m.end():]
        if note == CUT:
            p = cut_note(p, m.start() + len(out + make(rpr, after)))
        done += 1
        if old in new:
            break
    return p


for i, old, new, times, note in RULES:
    if i < 816 and not main:
        continue
    seg[i + shift] = apply(seg[i + shift], old, new, times, note)
x = head + "".join(seg)

a = "> Gradient Boosting</w:t>"
assert notes.count(a) == 1
notes = notes.replace(a, "> Gradient Boosting Machine (GBM)</w:t>")

# an English name, then a number: a right-to-left mark between them
x, n = re.subn(r'(<w:r>(?:<w:rPr><w:b/></w:rPr>)?<w:t xml:space="preserve">[A-Za-z0-9 -]+</w:t></w:r><w:r><w:rPr>'
               r'(?:(?!</w:rPr>).)*</w:rPr><w:t(?: [^>]*)?>)(?=[ \u00a0]?[\[(]?[۰-۹])', rf"\1{RLM}", x)
print("marks", n)

if main:
    for before, short, full, fa in ROWS:
        row = [m for m in re.finditer(r"<w:tr[ >](?:(?!</w:tr>).)*</w:tr>", x, re.S) if f">{before}</w:t>" in m[0]
               and len(TEXT.findall(m[0])) == 3]
        assert row and row[0].end() < x.index(ANCHOR.split()[0]), before      # the first is in the list, before the chapters
        cells = iter([fa, full, short])
        new = TEXT.sub(lambda m: m[0].replace(m[1], next(cells)), row[0][0])
        x = x[:row[0].start()] + new + x[row[0].start():]

rels = (folder / "_rels" / "document.xml.rels").read_text(encoding="utf-8")
for name, src in FIGURES:
    png = (HERE / src).read_bytes()
    w, h = struct.unpack(">II", png[16:24])
    shutil.copyfile(HERE / src, folder / "media" / name)
    rid = next(re.search(r'Id="([^"]*)"', r)[1] for r in re.findall(r"<Relationship [^>]*>", rels) if f"media/{name}" in r)
    k = x.index(f'r:embed="{rid}"')
    a, b = x.rindex("<w:drawing", 0, k), x.index("</w:drawing>", k)
    d = x[a:b]
    cx, cy = re.search(r'cx="(\d+)" cy="(\d+)"', d).groups()
    x = x[:a] + d.replace(f'cy="{cy}"', f'cy="{round(int(cx) * h / w)}"') + x[b:]

# the notes in the order of their references and numbered again without gaps: LibreOffice takes the number as the place
note_re = r'<w:footnote [^>]*w:id="(-?\d+)".*?</w:footnote>'
all_notes = {m[1]: m[0] for m in re.finditer(note_re, notes, re.S)}
order = re.findall(r'<w:footnoteReference [^>]*w:id="(\d+)"', x)
assert len(order) == len(set(order))
special = [k for k in all_notes if k not in order]
assert all("w:type=" in all_notes[k] for k in special)
a, b = notes.index("<w:footnote "), notes.index("</w:footnotes>")
assert "".join(all_notes.values()) == notes[a:b]
new_ids = {k: str(n) for n, k in enumerate(order, 1)}
assert not set(special) & set(new_ids.values())
notes = notes[:a] + "".join(all_notes[k] for k in special) + "".join(
    all_notes[k].replace(f'w:id="{k}"', f'w:id="{new_ids[k]}"', 1) for k in order) + notes[b:]
x = re.sub(r'(<w:footnoteReference [^>]*w:id=")(\d+)"', lambda m: f'{m[1]}{new_ids[m[2]]}"', x)

(folder / "document.xml").write_text(x, encoding="utf-8")
(folder / "footnotes.xml").write_text(notes, encoding="utf-8")
print("applied d346", "main" if main else f"shift {shift}")
