"""d345: names of data sets, tools and networks in English in chapters 1 to 4; figures (3-3), (3-4) and (4-3) redrawn.

    python3 docs/thesis/review/source/apply_d345.py <unpacked docx folder>

Persian terms stay for concepts. A network has its short name in parentheses at the first use and only the short name
after that; the full English name is in the footnote. Paragraphs are found by their number: the main file is the
reference, and chapters 3 and 4 have the same paragraphs in the other two files, at a fixed distance.
An English name is written in its own left-to-right run.
"""
import re
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).parent
Z = "\u200c"
CUT, ADD = "cut", "add"             # the footnote after the text: removed; or a new one, with its text

S5 = ("سنتینل-۵ پیش‌درآمد", "Sentinel-5P")
O, E = ("ادیاک", "ODIAC"), ("ادگار", "EDGAR")
T, M = ("تروپومی", "TROPOMI"), ("نقشه باز خیابان", "OpenStreetMap")
GAT = ("شبکه توجه گراف", "شبکه GAT")
PPO = "بهینه‌سازی سیاست مجاور"
# (paragraph, text now, new text, times, footnote after the text)
RULES = [
    (486, PPO, PPO + " (PPO)", 1, (ADD, "Proximal Policy Optimization (PPO)")),
    (556, "روش نمونه‌گیری و تجمیع همسایگان", "روش نمونه‌گیری و تجمیع همسایگان (GraphSAGE)", 1, CUT),
    (558, PPO, PPO + " (PPO)", 1, None),
    (562, *T, 1, None), (562, *S5, 1, None), (563, *S5, 1, None),
    (566, *O, 2, None), (566, *E, 2, None), (568, *O, 1, None),
    (571, "مدل هِنس", "مدل HENCE", 1, CUT), (571, "پایگاه دارت", "پایگاه DARTE", 1, CUT),
    (571, "اوپن‌کربن", "OpenCarbon", 1, CUT), (571, *O, 1, None),
    (572, "ادیاک یا دارت", "ODIAC یا DARTE", 1, None), (575, *S5, 1, None),
    (581, "پرسپترون چندلایه", "پرسپترون چندلایه (MLP)", 1, (ADD, "Multi-Layer Perceptron (MLP)")),
    (593, "اکوام‌آرال", "EcoMRL", 1, CUT), (593, "سومو", "SUMO", 1, None),
    (593, "شبکه کیو عمیق دوگانه با معماری دوئلی", "شبکه کیو عمیق پیشرفته‌تری به نام 3DQN", 1, None),
    (593, "شبکه کیو عمیق ساده", "شبکه کیو عمیق ساده (DQN)", 1, None),
    (593, PPO, "PPO", 1, None),
    (605, *E, 1, None), (606, *S5, 1, None), (610, *O, 1, None),
    (652, *O, 1, None), (654, *O, 1, None), (675, "دارت", "DARTE", 1, None), (682, *O, 1, None),
    (828, "پایتون", "Python", 1, CUT), (828, "سامانه پردازش ابری گوگل", "سامانه Google Earth Engine", 1, CUT),
    (831, *T, 1, CUT), (837, "رصدخانه مداری کربن ۲", "OCO-2", 1, None),
    (841, "رصدخانه مداری کربن ۳", "OCO-3", 1, None), (845, *O, 1, CUT), (849, *E, 1, CUT), (857, *T, 1, None),
    (870, *O, 1, None), (870, *M, 1, None), (884, *T, 1, None), (889, "ویرز", "VIIRS", 1, None),
    (894, "لایه جهانی سکونتگاه انسانی", "GHSL", 1, None), (899, *M, 1, None),
    (904, "ارا۵–لند", "ERA5-Land", 1, None), (933, *T, 1, None), (934, "ارا۵–لند", "ERA5-Land", 1, None),
    (934, "اوپن‌متئو", "Open-Meteo", 1, None), (976, *M, 1, None), (981, "لایه سکونتگاه", "لایه GHSL", 1, None),
    (982, *M, 1, None),
    (1004, "لایه سکونتگاه انسانی؛ ویرز؛ نقشه باز خیابان؛ ارا۵–لند", "GHSL؛ VIIRS؛ OpenStreetMap؛ ERA5-Land", 1, None),
    (1019, "پرسپترون چندلایه", "پرسپترون چندلایه (MLP)", 1, None),
    (1022, "سافت‌مکس", "Softmax", 1, CUT), (1026, "آدام با کاهش وزن جداشده", "AdamW", 1, CUT),
    (1026, "شبکه توجه گراف", "شبکه توجه گراف (GAT)", 1, (ADD, "Graph Attention Network (GAT)")),
    (1029, "سه لایه شبکه عصبی گراف با", "سه لایه GraphSAGE، یعنی شبکه عصبی گراف با", 1, None),
    (1029, "تجمیع همسایگان", "تجمیع همسایگان", 1, CUT), (1029, "] داده می‌شود", "]، داده می‌شود", 1, None),
    (1037, "سه لایه نمونه‌گیری و تجمیع همسایگان", "سه لایه GraphSAGE", 1, None),
    (1039, "شبکه کانولوشنی گراف", "شبکه کانولوشنی گراف (GCN)", 1, (ADD, "Graph Convolutional Network (GCN)")),
    (1042, "شبکه توجه گراف", "GAT", 1, None), (1045, "پرسپترون چندلایه", "MLP", 1, None), (1057, *GAT, 1, None),
    (1153, PPO, PPO + " (PPO)", 1, None), (1153, "پرسپترون چندلایه", "MLP", 1, None), (1160, *GAT, 1, None),
    (1167, "ادیاک و ادگار", "ODIAC و EDGAR", 1, None), (1214, "ادیاک و ادگار", "ODIAC و EDGAR", 2, None),
    (1306, "پرسپترون چندلایه", "شبکه MLP", 1, None),
    (1316, "شبکه گراف سه‌لایه", "GraphSAGE سه‌لایه", 1, None), (1321, "شبکه توجه گراف", "GAT", 1, None),
    (1326, "شبکه کانولوشنی گراف", "GCN", 1, None), (1384, "شبکه گراف سه‌لایه", "GraphSAGE سه‌لایه", 1, None),
    (1394, "پرسپترون چندلایه", "MLP", 1, None), (1403, *GAT, 1, None), (1410, "شبکه توجه گراف", "GAT", 1, None),
    (1415, "شبکه توجه گراف", "GAT", 1, None), (1431, *GAT, 1, None), (1652, "پرسپترون چندلایه", "شبکه MLP", 1, None),
]
FIGURES = [("image12.png", "fig_d345/fig_4-3_models.png"), ("fig_four_step.png", "fig_d345/fig_four_step.png"),
           ("fig_networks.png", "fig_networks/fig_networks.png")]
TEXT = re.compile(r"<w:t(?: [^>]*)?>([^<]*)</w:t>")
RUN = re.compile(r"<w:r>(?:<w:rPr>((?:(?!</w:rPr>).)*)</w:rPr>)?<w:t(?: [^>]*)?>([^<]*)</w:t></w:r>", re.S)
NOTE = re.compile(r'<w:r>(?:<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)?<w:footnoteReference w:id="(\d+)"/></w:r>', re.S)
NAME = r"\d?[A-Za-z][A-Za-z0-9]*(?:[ -][A-Za-z0-9]+)*"
LATIN = re.compile(rf"\({NAME}\)|{NAME}")        # the parentheses stay with a name that is alone in them
ANCHOR = "ابزارها. همه مراحل"           # paragraph 828 of the main file

folder = Path(sys.argv[1]) / "word"
x = (folder / "document.xml").read_text(encoding="utf-8")
notes = (folder / "footnotes.xml").read_text(encoding="utf-8")
starts = [m.start() for m in re.finditer(r"<w:p[ >]", x)] + [len(x)]
head, seg = x[:starts[0]], [x[a:b] for a, b in zip(starts, starts[1:])]
anchor = [i for i, p in enumerate(seg) if "".join(TEXT.findall(p)).startswith(ANCHOR)]
assert len(anchor) == 1
shift = anchor[0] - 828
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
            if at >= 0 and (old != "دارت" or m[2][at - 2:at] != "پای"):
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

if main:
    a = " TROPOMI</w:t>"
    assert notes.count(a) == 1
    notes = notes.replace(a, " TROPOspheric Monitoring Instrument (TROPOMI)</w:t>")
    # list of abbreviations: GAT before GCN
    row = [m for m in re.finditer(r"<w:tr[ >](?:(?!</w:tr>).)*</w:tr>", x, re.S) if ">GCN<" in m[0] and
           ">Graph Convolutional Network<" in m[0]]
    assert len(row) == 1
    r = row[0]
    gat = (r[0].replace("شبکه کانولوشنی گراف", "شبکه توجه گراف").replace("Graph Convolutional", "Graph Attention")
           .replace(">GCN<", ">GAT<"))
    x = x[:r.start()] + gat + x[r.start():]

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
print("applied d345", "main" if main else f"shift {shift}")
