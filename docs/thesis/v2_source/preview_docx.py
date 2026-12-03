# -*- coding: utf-8 -*-
"""A copy of an unpacked thesis for the LibreOffice preview only:

    python preview_docx.py <unpacked dir> <preview.docx> [variant]

LibreOffice can loop on some layouts of this document and never finish the PDF (Word does not); which layout depends
on the text, so a build tries the variants in order until one converts:
  w   widow and orphan control off in the Normal style (the default; it moves a line here and there)
  n   footnotes numbered continuously instead of per page (moves no text)
  nw  both
The page numbers of the preview serve tocfix_v2.py pages; Word refreshes them on opening (updateFields). The thesis file
itself keeps widow control and the per-page footnote numbering of the university template.
"""
import re
import sys
import zipfile
from pathlib import Path

src, out = Path(sys.argv[1]), Path(sys.argv[2])
variant = sys.argv[3] if len(sys.argv) > 3 else "w"
assert set(variant) <= {"n", "w"}, variant
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(src.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(src).as_posix()
        data = f.read_bytes()
        if "n" in variant and rel in ("word/document.xml", "word/settings.xml"):
            data = re.sub(rb'<w:numRestart w:val="eachPage"/>', b"", data)
            data = data.replace(b"<w:footnotePr></w:footnotePr>", b"")
        if "w" in variant and rel == "word/styles.xml":
            s = data.decode("utf-8")
            m = re.search(r'<w:style [^>]*w:styleId="Normal".*?</w:style>', s, flags=re.S)
            blk = m.group(0).replace("<w:pPr><w:bidi/>", '<w:pPr><w:widowControl w:val="0"/><w:bidi/>', 1)
            assert blk != m.group(0), "Normal style without bidi"
            data = (s[:m.start()] + blk + s[m.end():]).encode("utf-8")
        z.writestr(rel, data)
