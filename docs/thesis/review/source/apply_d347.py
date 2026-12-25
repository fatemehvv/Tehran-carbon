"""d347: list of abbreviations without the short names that the text does not use.

    python3 docs/thesis/review/source/apply_d347.py <unpacked docx folder>

Main file only (the other two files have no list). A row goes only if its short name is in no paragraph after the list,
apart from the titles in the list of references; the footnotes that explain the full name stay.
"""
import re
import sys
from pathlib import Path

DROP = ["AQCC", "BPR", "BRT", "CNG", "HDD", "IDW", "ISS", "IVE", "LEZ", "OSM", "PCU", "POI", "WRF"]
TEXT = re.compile(r"<w:t(?: [^>]*)?>([^<]*)</w:t>")
path = Path(sys.argv[1]) / "word" / "document.xml"
x = path.read_text(encoding="utf-8")
rows = {}
for m in re.finditer(r"<w:tr[ >](?:(?!</w:tr>).)*</w:tr>", x, re.S):
    cells = TEXT.findall(m[0])
    if len(cells) == 3 and cells[2] in DROP:
        assert cells[2] not in rows
        rows[cells[2]] = m
assert sorted(rows) == DROP
end = max(m.end() for m in rows.values())
for p in re.split(r"(?=<w:p[ >])", x[end:]):
    t = "".join(TEXT.findall(p))
    assert re.match(r"\[\d+\]|\[[۰-۹]+\]", t) or not re.search(rf"(?<![A-Za-z])(?:{'|'.join(DROP)})(?![A-Za-z])", t), t
for m in sorted(rows.values(), key=lambda m: -m.start()):
    x = x[:m.start()] + x[m.end():]
path.write_text(x, encoding="utf-8")
print("applied d347")
