# -*- coding: utf-8 -*-
"""Request d191 (3 Dey 1405): figure (3-4), one day of the policy simulator, at the end of the first paragraph of 3-4-14.

    python apply_requests_d191.py <unpacked main thesis>
    python apply_requests_d191.py <unpacked full ch3-4 copy (RQ1-RQ4)>

The RQ1-RQ2 review copy is not changed. The picture is source/fig_daily_loop/fig_daily_loop.png
(draw_daily_loop.py). The first paragraph of 3-4-14 gets a reference sentence; the picture and its caption follow it,
in the form of figure (3-3): a centred picture paragraph and a "Caption" paragraph with the bookmarks _Reff_dailyloop
and _Reff_dailyloop_n (the reference is a REF field to the number, like the reference to figure 3-3).
Chapter 3 had three figures, so no figure number moves. Run tocfix_v2.py structure afterwards (list of figures).
The script refuses a file that already has the figure.
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "v2_source"))
from docxutil import body_elems, ptext  # noqa: E402

PNG = Path(__file__).resolve().parent / "fig_daily_loop" / "fig_daily_loop.png"
FIRST = "شبیه‌ساز در مقیاس ۲۲ منطقه شهرداری و برای ۱۴۰۲ و ۱۴۰۳ جداگانه ساخته شد."
END = "وارونگی دما آلاینده‌ها را نزدیک زمین نگه می‌دارد."
CAPTION = " یک روز شبیه‌ساز سیاست"
RUN = '<w:r><w:rPr><w:rFonts w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr><w:t xml:space="preserve">{}</w:t></w:r>'
FLD = '<w:r><w:rPr><w:rtl/></w:rPr><w:fldChar w:fldCharType="{}"/></w:r>'
REF = (RUN.format(" گام‌های یک روز شبیه‌ساز در شکل (") + FLD.format("begin")
       + '<w:r><w:rPr><w:rtl/></w:rPr><w:instrText xml:space="preserve"> REF _Reff_dailyloop_n \\h </w:instrText></w:r>'
       + FLD.format("separate") + RUN.format("۳-۴") + FLD.format("end") + RUN.format(") آمده است."))
WIDTH_EMU_PER_PX = 4663440 / 1524          # the scale of figure (3-3) (fig_four_step.png is 1524 px wide)


def main(D: Path) -> None:
    doc = D / "word/document.xml"
    rels_p = D / "word/_rels/document.xml.rels"
    x = doc.read_text(encoding="utf-8")
    rels = rels_p.read_text(encoding="utf-8")
    if "_Reff_dailyloop" in x:
        raise SystemExit(f"{D}: figure (3-4) is already there")
    E = body_elems(x)
    hits = [k for k, (a, b, t) in enumerate(E) if ptext(x[a:b]).startswith(FIRST)]
    assert len(hits) == 1, hits
    k = hits[0]
    a, b, _ = E[k]
    p = x[a:b]
    assert ptext(p).rstrip().endswith(END), ptext(p)[-80:]
    assert p.endswith("</w:p>")
    p_new = p[:-len("</w:p>")] + REF + "</w:p>"
    assert ptext(p_new).rstrip().endswith("گام‌های یک روز شبیه‌ساز در شکل (۳-۴) آمده است.")

    # the picture: a new media file and relationship
    media = D / "word/media/fig_daily_loop.png"
    assert not media.exists()
    shutil.copy(PNG, media)
    ids = [int(i) for i in re.findall(r'Id="rId(\d+)"', rels)]
    rid = f"rId{max(ids) + 1}"
    rels = rels.replace("</Relationships>", f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/'
                        f'officeDocument/2006/relationships/image" Target="media/fig_daily_loop.png"/></Relationships>')
    ct = D / "[Content_Types].xml"
    assert 'Extension="png"' in ct.read_text(encoding="utf-8")
    w, h = Image.open(PNG).size
    cx, cy = round(w * WIDTH_EMU_PER_PX), round(h * WIDTH_EMU_PER_PX)
    used = {int(i) for i in re.findall(r'<wp:docPr id="(\d+)"', x)}
    did = max(used | {9007}) + 1
    pic = (f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="600"/><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:noProof/>'
           f'</w:rPr><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
           f'<wp:effectExtent l="0" t="0" r="0" b="0"/><wp:docPr id="{did}" name="Figure {did}"/><wp:cNvGraphicFramePr>'
           f'<a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/>'
           f'</wp:cNvGraphicFramePr><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
           f'<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic xmlns:pic='
           f'"http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="{did}" '
           f'name="fig_daily_loop.png"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="{rid}"/><a:stretch>'
           f'<a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/>'
           f'</a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic>'
           f'</wp:inline></w:drawing></w:r></w:p>')
    bids = [int(i) for i in re.findall(r'<w:bookmarkStart w:id="(\d+)"', x)]
    b1, b2 = max(bids) + 1, max(bids) + 2
    cap = ('<w:p><w:pPr><w:pStyle w:val="Caption"/><w:keepLines/><w:spacing w:after="400"/><w:jc w:val="center"/>'
           '<w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>'
           f'<w:bookmarkStart w:id="{b1}" w:name="_Reff_dailyloop"/><w:r><w:rPr><w:rtl/></w:rPr>'
           '<w:t xml:space="preserve">شکل (</w:t></w:r>'
           f'<w:bookmarkStart w:id="{b2}" w:name="_Reff_dailyloop_n"/><w:r><w:rPr><w:rtl/></w:rPr><w:t>۳-۴</w:t></w:r>'
           f'<w:bookmarkEnd w:id="{b2}"/><w:r><w:rPr><w:rtl/></w:rPr><w:t>)</w:t></w:r><w:bookmarkEnd w:id="{b1}"/>'
           + RUN.format(CAPTION) + '</w:p>')
    x2 = x[:a] + p_new + pic + cap + x[b:]

    # checks
    n_cap = len(re.findall(r'w:val="Caption"', x))
    assert len(re.findall(r'w:val="Caption"', x2)) == n_cap + 1
    assert x2.count("<w:drawing>") == x.count("<w:drawing>") + 1
    caps = [ptext(x2[a_:b_]) for a_, b_, t in body_elems(x2) if 'w:val="Caption"' in x2[a_:b_][:400]]
    ch3 = [c for c in caps if c.startswith("شکل (۳-")]
    assert ch3 == ["شکل (۳-۱) چارچوب پژوهش", "شکل (۳-۲) کادر مطالعه و شبکه تحلیل",
                   "شکل (۳-۳) مدل ترافیک چهارمرحله‌ای", "شکل (۳-۴) یک روز شبیه‌ساز سیاست"], ch3
    assert x2.count("REF _Reff_dailyloop_n") == 1
    doc.write_text(x2, encoding="utf-8")
    rels_p.write_text(rels, encoding="utf-8")
    print(f"{D}: figure (3-4) added ({w}x{h} px, {cx / 360000:.1f} x {cy / 360000:.1f} cm, {rid})")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
