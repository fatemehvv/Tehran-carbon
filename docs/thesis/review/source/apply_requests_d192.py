# -*- coding: utf-8 -*-
"""Request d192 (applied 5 Dey 1405): figure (3-4), the monthly and the daily graph model, at the end of 3-4-12; and the
picture of figure (3-3) with the word «کالیبراسیون» (left over from d183).

    python apply_requests_d192.py <unpacked docx dir>

For the main thesis, the full ch3-4 copy (RQ1-RQ4) and the ch3-5 copy.  The RQ1-RQ2 review copy keeps «واسنجی» in its
text and in its figure.  Pictures: fig_networks/fig_networks.png and fig_four_step/fig_3-3_four_step.png.  The last
paragraph of 3-4-12 gets a reference sentence (a REF field); the picture and its caption follow it, in the form of
figure (3-3).  The simulator day, figure (3-4) until now, becomes (3-5), in its caption and in the reference to it.
Run tocfix_v2.py structure and pages afterwards.
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "v2_source"))
from apply_requests_d191 import FLD, RUN, WIDTH_EMU_PER_PX  # noqa: E402
from docxutil import body_elems, ptext  # noqa: E402

NET, FOUR = HERE / "fig_networks/fig_networks.png", HERE / "fig_four_step/fig_3-3_four_step.png"
FIRST, END = "ویژگی‌های روزانه. ", "۱۳ روز نخست فروردین هم افزوده شدند."
CAPTION = " معماری مدل‌های گراف در طرح ماهانه و طرح روزانه"
REF = (RUN.format(" معماری مدل‌های گراف دو طرح در شکل (") + FLD.format("begin")
       + '<w:r><w:rPr><w:rtl/></w:rPr><w:instrText xml:space="preserve"> REF _Reff_networks_n \\h </w:instrText></w:r>'
       + FLD.format("separate") + RUN.format("۳-۴") + FLD.format("end") + RUN.format(") آمده است."))
A = "http://schemas.openxmlformats.org/drawingml/2006"


def renumber_daily_loop(x: str) -> str:
    """«۳-۴» becomes «۳-۵» in the caption number and in the cached result of the REF field of the simulator day."""
    x, n = re.subn(r'(w:name="_Reff_dailyloop_n"/>(?:(?!<w:bookmarkEnd).)*?<w:t[^>]*>)۳-۴(</w:t>)', r"\1۳-۵\2", x, flags=re.S)
    assert n == 1, n
    x, n = re.subn(r'(REF _Reff_dailyloop_n (?:(?!fldCharType="end").)*?fldCharType="separate"/></w:r>'
                   r'(?:(?!fldCharType="end").)*?<w:t[^>]*>)۳-۴(</w:t>)', r"\1۳-۵\2", x, flags=re.S)
    assert n == 1, n
    return x


def main(D: Path) -> None:
    doc, rels_p = D / "word/document.xml", D / "word/_rels/document.xml.rels"
    x, rels = doc.read_text(encoding="utf-8"), rels_p.read_text(encoding="utf-8")
    if "_Reff_networks" in x:
        raise SystemExit(f"{D}: the figure is already there")
    x0 = x
    four = D / "word/media/fig_four_step.png"
    assert Image.open(four).size == Image.open(FOUR).size          # same place and size on the page
    shutil.copy(FOUR, four)
    x = renumber_daily_loop(x)

    E = [(a, b) for a, b, _ in body_elems(x) if ptext(x[a:b]).startswith(FIRST) and ptext(x[a:b]).rstrip().endswith(END)]
    assert len(E) == 1, E
    a, b = E[0]
    p = x[a:b]
    assert p.endswith("</w:p>")
    p_new = p[:-len("</w:p>")] + REF + "</w:p>"

    media = D / "word/media/fig_networks.png"
    assert not media.exists()
    shutil.copy(NET, media)
    rid = f'rId{max(int(i) for i in re.findall(r"rId([0-9]+)", rels)) + 1}'
    rels = rels.replace("</Relationships>", f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/'
                        f'officeDocument/2006/relationships/image" Target="media/fig_networks.png"/></Relationships>')
    w, h = Image.open(NET).size
    cx, cy = round(w * WIDTH_EMU_PER_PX), round(h * WIDTH_EMU_PER_PX)
    did = max({int(i) for i in re.findall(r'<wp:docPr id="(\d+)"', x)} | {9007}) + 1
    pic = (f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="600"/><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:noProof/>'
           f'</w:rPr><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
           f'<wp:effectExtent l="0" t="0" r="0" b="0"/><wp:docPr id="{did}" name="Figure {did}" descr="{CAPTION.strip()}"/>'
           f'<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="{A}/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
           f'<a:graphic xmlns:a="{A}/main"><a:graphicData uri="{A}/picture"><pic:pic xmlns:pic="{A}/picture">'
           f'<pic:nvPicPr><pic:cNvPr id="{did}" name="fig_networks.png"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill>'
           f'<a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm>'
           f'<a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
           f'</pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')
    b1 = max(int(i) for i in re.findall(r'<w:bookmarkStart w:id="(\d+)"', x)) + 1
    b2 = b1 + 1
    cap = ('<w:p><w:pPr><w:pStyle w:val="Caption"/><w:keepLines/><w:spacing w:after="400"/><w:jc w:val="center"/>'
           '<w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>'
           f'<w:bookmarkStart w:id="{b1}" w:name="_Reff_networks"/><w:r><w:rPr><w:rtl/></w:rPr>'
           '<w:t xml:space="preserve">شکل (</w:t></w:r>'
           f'<w:bookmarkStart w:id="{b2}" w:name="_Reff_networks_n"/><w:r><w:rPr><w:rtl/></w:rPr><w:t>۳-۴</w:t></w:r>'
           f'<w:bookmarkEnd w:id="{b2}"/><w:r><w:rPr><w:rtl/></w:rPr><w:t>)</w:t></w:r><w:bookmarkEnd w:id="{b1}"/>'
           + RUN.format(CAPTION) + '</w:p>')
    x = x[:a] + p_new + pic + cap + x[b:]

    assert x.count("<w:drawing>") == x0.count("<w:drawing>") + 1
    caps = [ptext(x[i:j]) for i, j, _ in body_elems(x) if 'w:val="Caption"' in x[i:j][:400]]
    assert [c for c in caps if c.startswith("شکل (۳-")] == [
        "شکل (۳-۱) چارچوب پژوهش", "شکل (۳-۲) کادر مطالعه و شبکه تحلیل", "شکل (۳-۳) مدل ترافیک چهارمرحله‌ای",
        "شکل (۳-۴)" + CAPTION, "شکل (۳-۵) یک روز شبیه‌ساز سیاست"], caps
    doc.write_text(x, encoding="utf-8")
    rels_p.write_text(rels, encoding="utf-8")
    print(f"{D}: figure (3-4) added ({w}x{h} px, {cx / 360000:.1f} x {cy / 360000:.1f} cm, {rid})")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
