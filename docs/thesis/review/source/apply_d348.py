"""d348: small corrections found in the final audit.

    python3 docs/thesis/review/source/apply_d348.py <unpacked docx folder>

Reference 23 gets its published record (AAAI 2024; checked with Crossref, doi 10.1609/aaai.v38i20.30257) in place of the
arXiv number, as table 2-1 already names that conference. One spelling in 1-5 (main file only).
"""
import sys
from pathlib import Path

EDITS = [
    ('origin-destination flow data," arXiv:2402.05153, 2024.',
     'origin-destination flow data," in Proceedings of the AAAI Conference on Artificial Intelligence, vol. 38, no. 20, '
     'pp. 22493–22501, 2024.', True),
    ("تطبیقی موثرتری نسبت", "تطبیقی مؤثرتری نسبت", False),
]
path = Path(sys.argv[1]) / "word" / "document.xml"
x = path.read_text(encoding="utf-8")
for old, new, required in EDITS:
    n = x.count(old)
    assert n == 1 or (n == 0 and not required), (n, old)
    x = x.replace(old, new)
path.write_text(x, encoding="utf-8")
print("applied d348")
