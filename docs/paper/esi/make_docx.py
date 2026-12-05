"""Word version of the Earth Science Informatics paper: paper_esi_humanize.tex -> paper_esi_humanize.docx.

    python docs/paper/esi/make_docx.py [paper_esi_humanize.tex]

The LaTeX file stays the source. It is compiled once in a temporary folder to read the numbers of sections, figures,
tables and equations from the .aux file; a copy of the text is then simplified for pandoc (Springer class commands,
column types, two-line cells, table notes), the vector figures are rendered to 300-dpi PNG, and pandoc writes the .docx
with Word equations and with citations and references built from references.bib in the Springer basic author-year
style (springer-basic-author-date.csl). python-docx then sets the fonts, the table rules and the page numbers.
Table 1, printed in two parts in the PDF, is one table in Word.

Needs TeX Live with latexmk, pandoc, pdftoppm (poppler) and python-docx.
"""
from __future__ import annotations

import copy
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
TEX = HERE / (sys.argv[1] if len(sys.argv) > 1 else "paper_esi_humanize.tex")
OUT = TEX.with_suffix(".docx")
BIB, CSL = HERE / "references.bib", HERE / "springer-basic-author-date.csl"
NOTE = "TABLENOTE::"  # marks a table note until python-docx styles it
FONT = "Times New Roman"


# ---------------------------------------------------------------- LaTeX helpers

def group(text: str, start: int) -> tuple[str, int]:
    """Content of the brace group opening at text[start] == '{', and the index just after it."""
    assert text[start] == "{", text[start:start + 30]
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "\\":
            continue
        if text[i] == "{" and text[i - 1] != "\\":
            depth += 1
        elif text[i] == "}" and text[i - 1] != "\\":
            depth -= 1
            if depth == 0:
                return text[start + 1:i], i + 1
    raise ValueError("unbalanced braces at " + text[start:start + 40])


def replace_command(text: str, name: str, nargs: int, fn) -> str:
    """Replaces every \\name{a}{b}... (nargs brace groups) by fn(a, b, ...)."""
    out, pos = [], 0
    pat = re.compile(r"\\" + name + r"(?![A-Za-z])\s*")
    while (m := pat.search(text, pos)) is not None:
        args, end = [], m.end()
        for _ in range(nargs):
            while text[end] in " \n":
                end += 1
            a, end = group(text, end)
            args.append(a)
        out += [text[pos:m.start()], fn(*args)]
        pos = end
    return "".join(out) + text[pos:]


def compile_labels(tex: Path, tmp: Path) -> dict[str, str]:
    """Compiles the paper in tmp and returns label -> printed number from the .aux file."""
    build = tmp / "build"
    build.mkdir()
    for name in (tex.name, "references.bib", "sn-jnl.cls", "sn-basic.bst"):
        shutil.copy(HERE / name, build / name)
    shutil.copytree(HERE / "figures", build / "figures")
    subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", tex.name], cwd=build,
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    aux = (build / tex.with_suffix(".aux").name).read_text(encoding="utf-8")
    return dict(re.findall(r"\\newlabel\{([^}]+)\}\{\{([^{}]*)\}", aux))


def render_figures(tmp: Path) -> Path:
    png = tmp / "png"
    png.mkdir()
    for f in sorted((HERE / "figures").glob("Fig*.*")):
        if f.suffix == ".pdf":
            subprocess.run(["pdftoppm", "-png", "-r", "300", "-singlefile", str(f), str(png / f.stem)], check=True,
                           stderr=subprocess.DEVNULL)  # matplotlib's Type 3 glyphs give harmless bounding-box warnings
        elif f.suffix == ".png":
            shutil.copy(f, png / f.name)
    return png


def column_spec(spec: str, x: bool) -> str:
    """tabularx/tabular column specification -> pandoc-readable one (p columns with relative widths for tabularx)."""
    spec = spec.replace("@{}", "")
    cols = re.findall(r"Y\{([\d.]+)\}|L\{([\d.]+)cm\}|([lcr])", spec)
    if not x:
        return "".join("l" if (y or cm) else c for y, cm, c in cols)
    text_cm = 13.0
    fixed = sum(float(cm) for _, cm, _ in cols if cm) / text_cm
    ysum = sum(float(y) for y, _, _ in cols if y)
    widths = [float(cm) / text_cm if cm else (1 - fixed) * float(y) / ysum for y, cm, _ in cols]
    return "".join(f"p{{{w:.3f}\\linewidth}}" for w in widths)


def simplify(tex: str, labels: dict[str, str], png: Path) -> str:
    preamble, body = tex.split("\\begin{document}", 1)
    body = re.sub(r"(?m)^%.*\n", "", body)

    # title, authors, abstract, keywords
    body = re.sub(r"\\title\[[^\]]*\]", r"\\title", body)
    names = [f"{a} {b}" for a, b in re.findall(r"\\author\{\\fnm\{([^}]*)\} \\sur\{([^}]*)\}\}", body)]
    body = re.sub(r"\\author\{\\fnm\{[^}]*\} \\sur\{[^}]*\}\}\n", "", body)
    body = body.replace("\\maketitle", "\\author{" + " \\and ".join(names) + "}\n\\maketitle", 1)
    body = replace_command(body, "abstract", 1, lambda a: "\\begin{abstract}\n" + a + "\n\\end{abstract}")
    keywords = []
    body = replace_command(body, "keywords", 1, lambda a: keywords.append(a) or "")
    body = body.replace("\\maketitle", "\\maketitle\n\n\\textbf{Keywords} " + " · ".join(
        k.strip() for k in keywords[0].split(",")) + "\n", 1)

    # Table 1 in one piece: rows of the "(continued)" part go before the rule that ends the first part
    cont = re.search(r"\\begin\{table\*\}\[!htbp\]\n\\addtocounter\{table\}\{-1\}.*?\\midrule\n(.*?)\\botrule.*?"
                     r"\\end\{table\*\}\n\n", body, re.S)
    if cont:
        body = body[:cont.start()] + body[cont.end():]
        first_end = body.index("\\botrule", body.index("\\label{tab:audit}"))
        body = body[:first_end] + cont.group(1) + body[first_end:]

    # floats: number the captions, move table notes below the table, PNG figures
    def float_env(m: re.Match) -> str:
        kind, inner = m.group(1), m.group(2)
        label = re.search(r"\\label\{([^}]+)\}", inner)
        num = labels[label.group(1)] if label else "?"
        prefix = ("Fig. " if kind == "figure" else "Table ") + num
        inner = inner.replace("\\caption{", "\\caption{\\textbf{" + prefix + "} ", 1)
        notes = []
        inner = replace_command(inner, "footnotetext", 1, lambda a: notes.append(a) or "")
        inner = re.sub(r"\\includegraphics\[[^\]]*\]\{figures/(Fig\d)\.(?:pdf|png)\}",
                       lambda g: "\\includegraphics[width=" + ("0.77" if g.group(1) == "Fig3" else "")
                       + "\\textwidth]{" + str(png / (g.group(1) + ".png")) + "}", inner)
        out = "\\begin{" + kind + "}" + inner + "\\end{" + kind + "}\n"
        return out + "".join("\n" + NOTE + note + "\n" for note in notes)

    body = re.sub(r"\\begin\{(figure|table)\*?\}(?:\[[^\]]*\])?(.*?)\\end\{\1\*?\}\n", float_env, body, flags=re.S)
    body = re.sub(r"\\begin\{tabularx\}\{\\(?:textwidth|linewidth)\}\{(.*?)\}\n(.*?)\\end\{tabularx\}",
                  lambda m: "\\begin{tabular}{" + column_spec(m.group(1), True) + "}\n" + m.group(2) + "\\end{tabular}",
                  body, flags=re.S)
    body = re.sub(r"\\begin\{tabular\}\{(@\{\}.*?@\{\})\}",
                  lambda m: "\\begin{tabular}{" + column_spec(m.group(1), False) + "}", body)
    body = replace_command(body, "st", 2, lambda a, b: a + " " + b)
    body = body.replace("\\botrule", "\\bottomrule")
    body = re.sub(r"\\setlength\{\\tabcolsep\}\{[^}]*\}\n?|\\footnotesize\n?|\\centering\n?", "", body)

    # equations: printed number at the right, labels resolved
    def equation(m: re.Match) -> str:
        inner = m.group(1)
        if "\\begin{split}" in inner:  # one line: brackets that open on one line and close on another break some viewers
            inner = re.sub(r"\\(?:begin|end)\{split\}|&|\\qquad|\\\\\s*\n", " ", inner)
        label = re.search(r"\\label\{([^}]+)\}", inner)
        inner = re.sub(r"\s*\\label\{[^}]+\}", "", inner).rstrip()
        num = labels[label.group(1)] if label else ""
        return "\\begin{equation}" + inner + (f" \\qquad ({num})" if num else "") + "\n\\end{equation}"

    body = re.sub(r"\\begin\{equation\}(.*?)\\end\{equation\}", equation, body, flags=re.S)
    body = re.sub(r"\\ref\{([^}]+)\}", lambda m: labels[m.group(1)], body)
    body = re.sub(r"\\text\{([^{}]*)\}", lambda m: "\\text{" + m.group(1).replace("~", " ") + "}", body)
    body = re.sub(r"\\text\{([^{}]*?)\s*\(Eq\. (\d+)\)\}", r"\\text{\1} (\\text{Eq. }\2)", body)

    # back matter and small commands
    body = body.replace("\\backmatter\n", "")
    body = replace_command(body, "bmhead", 1, lambda a: "\\subsection*{" + a + "}")
    body = replace_command(body, "nolinkurl", 1, lambda a: "\\texttt{" + a.replace("_", "\\_") + "}")
    body = body.replace("\\begin{enumerate}[1.]", "\\begin{enumerate}")
    body = re.sub(r"\\bibliography\{[^}]*\}\n", "", body)
    title = re.search(r"\\title\{.*?\}\n", body).group(0)
    return "\\documentclass{article}\n\\usepackage{amsmath,amssymb}\n\\begin{document}\n" + body.replace(
        title, "", 1).replace("\\begin{abstract}", title + "\\begin{abstract}", 1)


# ---------------------------------------------------------------- Word styling

def reference_doc(path: Path) -> None:
    """pandoc's default reference.docx with the fonts, sizes and page set-up of the manuscript."""
    data = subprocess.run(["pandoc", "--print-default-data-file", "reference.docx"], check=True,
                          capture_output=True).stdout
    path.write_bytes(data)
    doc = Document(str(path))
    for st in doc.styles:
        if st.type != 1:  # paragraph styles only
            continue
        st.font.name = FONT
        st.font.color.rgb = RGBColor(0, 0, 0)
        rpr = st.element.get_or_add_rPr()
        fonts = rpr.find(qn("w:rFonts"))
        if fonts is None:
            fonts = OxmlElement("w:rFonts")
            rpr.insert(0, fonts)
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            fonts.set(qn(a), FONT)
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
            fonts.attrib.pop(qn(a), None)
    sizes = {"Normal": 12, "Body Text": 12, "First Paragraph": 12, "Compact": 12, "Title": 16, "Author": 12,
             "Abstract": 11, "Heading 1": 14, "Heading 2": 12, "Heading 3": 12, "Bibliography": 11,
             "Image Caption": 10, "Table Caption": 10, "Captioned Figure": 12}
    for name, size in sizes.items():
        try:
            st = doc.styles[name]
        except KeyError:
            continue
        st.font.size = Pt(size)
        pf = st.paragraph_format
        if name in ("Body Text", "First Paragraph", "Abstract", "Bibliography"):
            pf.line_spacing = 1.5 if name != "Bibliography" else 1.15
            pf.space_after = Pt(6)
        if name.startswith("Heading"):
            st.font.bold = True
            st.font.italic = name == "Heading 3"
            pf.space_before, pf.space_after, pf.keep_with_next = Pt(12), Pt(6), True
        if name in ("Image Caption", "Table Caption"):
            st.font.italic = False
            pf.space_before, pf.space_after = Pt(4), Pt(10)
            pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        if name == "Title":
            st.font.bold = True
    for sec in doc.sections:
        sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
        sec.left_margin = sec.right_margin = Cm(2.5)
        sec.top_margin = sec.bottom_margin = Cm(2.5)
    doc.save(str(path))


def page_number_footer(doc: Document) -> None:
    for sec in doc.sections:
        p = sec.footer.paragraphs[0] if sec.footer.paragraphs else sec.footer.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        for tag, text in (("begin", None), (None, "PAGE"), ("end", None)):
            if tag:
                el = OxmlElement("w:fldChar")
                el.set(qn("w:fldCharType"), tag)
            else:
                el = OxmlElement("w:instrText")
                el.set(qn("xml:space"), "preserve")
                el.text = text
            run._r.append(el)
        run.font.size = Pt(10)
        run.font.name = FONT


def set_border(parent, edge: str, size: int) -> None:
    borders = parent.find(qn("w:tblBorders" if parent.tag == qn("w:tblPr") else "w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tblBorders" if parent.tag == qn("w:tblPr") else "w:tcBorders")
        parent.append(borders)
    el = borders.find(qn("w:" + edge))
    if el is None:
        el = OxmlElement("w:" + edge)
        borders.append(el)
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(size))
    el.set(qn("w:space"), "0")
    el.set(qn("w:color"), "000000")


ORDER = {  # child order the OOXML schema requires; Word can refuse a file whose properties are out of order
    "w:tblPr": "tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing "
               "tblInd tblBorders shd tblLayout tblCellMar tblLook tblCaption tblDescription",
    "w:trPr": "cnfStyle divId gridBefore gridAfter wBefore wAfter cantSplit trHeight tblHeader tblCellSpacing jc hidden",
    "w:tcPr": "cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark",
}


M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
MATH_ORDER = {M + "rPr": "lit nor scr sty brk aln", M + "mcPr": "count mcJc", M + "dPr": "begChr sepChr endChr grow shp"}


def schema_order(el) -> None:
    if el.tag in MATH_ORDER:
        order = [M + n for n in MATH_ORDER[el.tag].split()]
    else:
        order = [qn("w:" + n) for n in ORDER[el.tag.replace("{" + el.nsmap["w"] + "}", "w:")].split()]
    kids = sorted(el, key=lambda k: order.index(k.tag) if k.tag in order else len(order))
    for k in kids:
        el.append(k)


# pandoc's own reference.docx has a few children out of the order the schema requires; sorted here by local name
PART_ORDER = {
    "style": "name aliases basedOn next link autoRedefine hidden uiPriority semiHidden unhideWhenUsed qFormat locked "
             "personal personalCompose personalReply rsid pPr rPr tblPr trPr tcPr tblStylePr",
    "pPr": "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs "
           "suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi "
           "adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc textDirection "
           "textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange",
    "tcPr": ORDER["w:tcPr"],
    "settings": "writeProtection view zoom removePersonalInformation removeDateAndTime doNotDisplayPageBoundaries "
                "displayBackgroundShape printPostScriptOverText printFractionalCharacterWidth printFormsData "
                "embedTrueTypeFonts embedSystemFonts saveSubsetFonts saveFormsData mirrorMargins alignBordersAndEdges "
                "bordersDoNotSurroundHeader bordersDoNotSurroundFooter gutterAtTop hideSpellingErrors "
                "hideGrammaticalErrors activeWritingStyle proofState formsDesign attachedTemplate linkStyles "
                "stylePaneFormatFilter stylePaneSortMethod documentType mailMerge revisionView trackRevisions "
                "doNotTrackMoves doNotTrackFormatting documentProtection autoFormatOverride styleLockTheme "
                "styleLockQFSet defaultTabStop autoHyphenation consecutiveHyphenLimit hyphenationZone "
                "doNotHyphenateCaps showEnvelope summaryLength clickAndTypeStyle defaultTableStyle evenAndOddHeaders "
                "bookFoldRevPrinting bookFoldPrinting bookFoldPrintingSheets drawingGridHorizontalSpacing "
                "drawingGridVerticalSpacing displayHorizontalDrawingGridEvery displayVerticalDrawingGridEvery "
                "doNotUseMarginsForDrawingGridOrigin drawingGridHorizontalOrigin drawingGridVerticalOrigin "
                "doNotShadeFormData noPunctuationKerning characterSpacingControl printTwoOnOne strictFirstAndLastChars "
                "noLineBreaksAfter noLineBreaksBefore savePreviewPicture doNotValidateAgainstSchema saveInvalidXml "
                "ignoreMixedContent alwaysShowPlaceholderText doNotDemarcateInvalidXml saveXmlDataOnly "
                "useXSLTWhenSaving saveThroughXslt showXMLTags alwaysMergeEmptyNamespace updateFields hdrShapeDefaults "
                "footnotePr endnotePr compat docVars rsids mathPr attachedSchema themeFontLang clrSchemeMapping "
                "doNotIncludeSubdocsInStats doNotAutoCompressPictures forceUpgrade captions readModeInkLockDown "
                "smartTagType schemaLibrary shapeDefaults doNotEmbedSmartTags decimalSymbol listSeparator",
}


def local(el) -> str:
    return el.tag.rsplit("}", 1)[-1] if isinstance(el.tag, str) else ""


def order_part(root) -> None:
    for el in [root, *root.iter()]:
        if isinstance(el.tag, str) and el.tag.startswith("{" + el.nsmap.get("w", "")) and local(el) in PART_ORDER:
            order = PART_ORDER[local(el)].split()
            for k in sorted(el, key=lambda k: order.index(local(k)) if local(k) in order else len(order)):
                el.append(k)


def finish(path: Path) -> None:
    doc = Document(str(path))
    for table in doc.tables:  # three rules as in the journal (booktabs), 9-pt text, full text width
        tbl_pr = table._tbl.tblPr
        set_border(tbl_pr, "top", 8)
        set_border(tbl_pr, "bottom", 8)
        width = tbl_pr.find(qn("w:tblW"))
        if width is not None:
            width.set(qn("w:type"), "pct")
            width.set(qn("w:w"), "5000")
        for r, row in enumerate(table.rows):
            tr_pr = row._tr.get_or_add_trPr()  # a row is not split across pages
            if tr_pr.find(qn("w:cantSplit")) is None:
                tr_pr.append(OxmlElement("w:cantSplit"))
            for cell in row.cells:
                if r == 0:
                    set_border(cell._tc.get_or_add_tcPr(), "bottom", 6)
                for p in cell.paragraphs:
                    p.paragraph_format.space_before = Pt(1)
                    p.paragraph_format.space_after = Pt(1)
                    p.paragraph_format.line_spacing = 1.0
                    for run in p.runs:
                        run.font.size = Pt(9)
                        if r == 0:
                            run.font.bold = True
    for p in doc.paragraphs:
        if p.text.startswith(NOTE):
            for run in p.runs:
                run.text = run.text.replace(NOTE, "")
                run.font.size = Pt(9)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_after = Pt(12)
        if p.text.startswith("Keywords "):
            p.paragraph_format.space_after = Pt(12)
    body = doc.element.body
    for tag in [qn(k) for k in ORDER] + list(MATH_ORDER):
        for el in body.iter(tag):
            schema_order(el)
    for rpr in body.iter(M + "rPr"):  # normal text (nor) and a style (sty) are alternatives in the schema
        if rpr.find(M + "nor") is not None:
            for sty in rpr.findall(M + "sty"):
                rpr.remove(sty)
    for t in body.iter(M + "t"):  # spaces at either end of math text are kept
        if t.text and t.text != t.text.strip():
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    order_part(doc.styles.element)
    order_part(doc.settings.element)
    for nsid in doc.part.numbering_part.element.iter(qn("w:nsid")):  # a list id is eight hex digits
        nsid.set(qn("w:val"), nsid.get(qn("w:val")).zfill(8))
    for sec in doc.sections:  # header, footer and gutter are required attributes of the page margins
        sec.header_distance, sec.footer_distance, sec.gutter = Cm(1.25), Cm(1.25), Cm(0)
    page_number_footer(doc)
    doc.core_properties.title = "Reach, more than the graph"
    doc.core_properties.author = "Vahid Khatibi; Fatemeh Vafaiean"
    doc.save(str(path))
    # drop the folder entries of the ZIP: Word has refused files that have them when opened through co-editing services
    tmp = path.with_suffix(".tmp.docx")
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if not item.filename.endswith("/"):
                zout.writestr(item, zin.read(item.filename))
    tmp.replace(path)


def word_bib(src: Path, dst: Path) -> None:
    """Copy of references.bib that prints in pandoc's citeproc as sn-basic.bst prints it in the PDF: the article
    number of an online-first paper (eid), arXiv numbers of preprints, conference names in their own case, and
    name particles (de Bruin) before the surname."""
    text = src.read_text(encoding="utf-8")
    text = re.sub(r"(?m)^  eid = (\{[^}]*\}),$", r"  pages = \1,", text)
    text = re.sub(r"@misc\{([^,]+),(.*?)howpublished = \{arXiv:([^}]*)\}", r"@article{\1,\2journal = {arXiv},\n  pages = {\3}",
                  text, flags=re.S)
    def particles(m: re.Match) -> str:  # "de Bruin, Sytze" -> "{de Bruin}, Sytze", printed as de Bruin S
        names = re.sub(r"(^|and )((?:de|van|von|der|da|di|du) [^,{}]+),", r"\1{\2},", m.group(2))
        return m.group(1) + names + m.group(3)
    text = re.sub(r"(?m)^(  author = \{)(.*)(\},)$", particles, text)
    text = re.sub(r"(?m)^  booktitle = \{(.*)\},?$", lambda m: "  booktitle = {{" + m.group(1) + "}},", text)
    dst.write_text(text, encoding="utf-8")


def main() -> None:
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        labels = compile_labels(TEX, tmp)
        png = render_figures(tmp)
        src = tmp / "paper_for_pandoc.tex"
        src.write_text(simplify(TEX.read_text(encoding="utf-8"), labels, png), encoding="utf-8")
        ref, bib = tmp / "reference.docx", tmp / "references.bib"
        reference_doc(ref)
        word_bib(BIB, bib)
        subprocess.run(["pandoc", str(src), "-f", "latex", "-t", "docx", "-o", str(OUT), "--citeproc",
                        "--bibliography", str(bib), "--csl", str(CSL), "--number-sections",
                        "--reference-doc", str(ref), "-M", "reference-section-title=References",
                        "-M", "link-citations=false"], check=True)
    finish(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
