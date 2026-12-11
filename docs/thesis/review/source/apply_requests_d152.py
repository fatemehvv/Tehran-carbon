# -*- coding: utf-8 -*-
"""Request d152: table header cells in a light petrol blue (D3E6EE) instead of peach (FFD6C1), to match the figures.

  python apply_requests_d152.py <unpacked docx dir>

D3E6EE is the lightest step of the figure palette's sequential ramp (d151). Only the w:fill of the header cells
changes; it works on the main thesis, the RQ1-RQ2 review copy and the full ch3-4 copy. Earlier steps
(build_v2.py, apply_proposal.py, apply_chart_data.py) wrote FFD6C1; build_v2.py now writes D3E6EE, and this step
fixes everything written before it.
"""
import sys
from pathlib import Path

OLD, NEW = 'w:fill="FFD6C1"', 'w:fill="D3E6EE"'


def main(D):
    f = D / "word/document.xml"
    x = f.read_text(encoding="utf-8")
    n = x.count(OLD)
    f.write_text(x.replace(OLD, NEW), encoding="utf-8")
    assert OLD not in f.read_text(encoding="utf-8")
    print(f"d152: {n} header cells now {NEW}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
