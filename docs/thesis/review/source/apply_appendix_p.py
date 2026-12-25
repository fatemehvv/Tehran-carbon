# -*- coding: utf-8 -*-
"""Appendix ت (پ before d339), deep learning and graph networks (d333-d335; main thesis only). apply_appendix_t.py and apply_appendix_c.py use build().

    python apply_appendix_p.py <unpacked docx dir>

Reads review/appendix_p_text.md (the approved text) and writes it at the end of the appendices: headings, paragraphs, numbered relations
(LaTeX of the text -> Word equations, `tex()` knows only the commands used there), figures with captions (from
source/fig_appendix_p), table-of-contents entries, and the sentence about the appendix in 1-11.
Order since d339: apply_appendix_c.py, apply_appendix_p.py, apply_appendix_t.py.
Run tocfix_v2.py structure, preview_docx.py and tocfix_v2.py pages afterwards.
"""
import re
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "v2_source")]
from apply_requests_d179_d190 import Doc, body_para  # noqa: E402
from docxutil import body_elems, esc, fa, ptext  # noqa: E402

NB = "\u00a0"
PPR = '<w:pPr><w:rPr><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr></w:pPr>'
CTRL = '<m:ctrlPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr></m:ctrlPr>'
P = dict(letter="ت", text="appendix_p_text.md", toc_after="پ-۳-",
         after_1_11="پیوست پ مفاهیم ردپای کربن و برآورد انتشار را تعریف می‌کند.",
         add_1_11=" پیوست ت مفاهیم یادگیری عمیق و شبکه عصبی گراف را تعریف می‌کند.",
         shrink={1: .76, 3: .84})          # tall figures: smaller, so that no page is left half empty

# ------------------------------------------------------------------ LaTeX -> Office Math
SYM = {"phi": "ϕ", "eta": "η", "lambda": "λ", "epsilon": "ϵ", "alpha": "α", "rho": "ρ", "delta": "δ", "Delta": "Δ",
       "partial": "∂", "times": "×", "in": "∈", "cup": "∪", "dots": "…", "top": "⊤", "quad": "\u2003", "qquad": "\u2003\u2003",
       "sim": "∼", "pi": "π", "theta": "θ", "gamma": "γ", "le": "≤", "ge": "≥", "tau": "τ", "approx": "≈", "to": "→",
       "nabla": "∇", "Phi": "Φ", "pm": "±", "mu": "μ", "sigma": "σ", "beta": "β", ",": "\u2009", ";": "\u2005", "{": "{", "}": "}", "%": "%"}
ACC = {"hat": "̂", "bar": "̅", "tilde": "̃"}
TOK = re.compile(r"\\[A-Za-z]+|\\.|[{}^_&]|\s+|[0-9.]+|.")


def run(t, plain=False, bold=False):
    sty = "b" if bold else "p" if plain else ""
    return ("<m:r>" + (f'<m:rPr><m:sty m:val="{sty}"/></m:rPr>' if sty else "") + '<w:rPr><w:rFonts w:ascii="Cambria Math" '
            f'w:hAnsi="Cambria Math"/></w:rPr><m:t xml:space="preserve">{esc(t)}</m:t></m:r>')


class Tex:
    def __init__(self, s):
        self.t = [k for k in TOK.findall(s) if not k.isspace()]
        self.raw, self.i = s, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def next(self):
        self.i += 1
        return self.t[self.i - 1]

    def group(self):
        if self.peek() != "{":
            return self.atom()
        self.next()
        out = self.seq({"}"})
        self.next()
        return out

    def word(self):
        """the letters of \\mathrm{...} or \\text{...}"""
        assert self.next() == "{"
        out = ""
        while self.peek() != "}":
            out += self.next()
        self.next()
        return out

    def seq(self, stop):
        out = ""
        while self.peek() is not None and self.peek() not in stop:
            out += self.item(stop)
        return out

    def item(self, stop):
        if self.peek() == r"\sum":
            self.next()
            lo = up = ""
            while self.peek() in ("_", "^"):
                if self.next() == "_":
                    lo = self.group()
                else:
                    up = self.group()
            body = self.seq(stop | {"=", ",", r"\qquad", r"\quad", "+", "-"})
            hide = "" if up else '<m:supHide m:val="1"/>'
            return (f'<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/>{hide}{CTRL}</m:naryPr>'
                    f"<m:sub>{lo}</m:sub><m:sup>{up}</m:sup><m:e>{body}</m:e></m:nary>")
        if self.t[self.i:self.i + 2] == [r"\max", "_"]:
            self.i += 2
            return (f'<m:limLow><m:limLowPr>{CTRL}</m:limLowPr><m:e>{run("max", plain=True)}</m:e><m:lim>{self.group()}</m:lim>'
                    "</m:limLow>")
        base = self.atom()
        lo = up = None
        while self.peek() in ("_", "^"):
            if self.next() == "_":
                lo = self.group()
            else:
                up = self.group()
        if lo and up:
            return (f"<m:sSubSup><m:sSubSupPr>{CTRL}</m:sSubSupPr><m:e>{base}</m:e><m:sub>{lo}</m:sub><m:sup>{up}</m:sup>"
                    "</m:sSubSup>")
        if lo:
            return f"<m:sSub><m:sSubPr>{CTRL}</m:sSubPr><m:e>{base}</m:e><m:sub>{lo}</m:sub></m:sSub>"
        if up:
            return f"<m:sSup><m:sSupPr>{CTRL}</m:sSupPr><m:e>{base}</m:e><m:sup>{up}</m:sup></m:sSup>"
        return base

    def fence(self, a, b, body, sep=""):
        a, b = {r"\{": "{", ".": ""}.get(a, a), {r"\}": "}", ".": ""}.get(b, b)
        return (f'<m:d><m:dPr><m:begChr m:val="{a}"/>{sep}<m:endChr m:val="{b}"/>{CTRL}</m:dPr><m:e>{body}</m:e></m:d>')

    def atom(self):
        k = self.next()
        if k == "{":
            self.i -= 1
            return self.group()
        if k == r"\frac":
            a, b = self.group(), self.group()
            return f"<m:f><m:fPr>{CTRL}</m:fPr><m:num>{a}</m:num><m:den>{b}</m:den></m:f>"
        if k == r"\sqrt":
            return f'<m:rad><m:radPr><m:degHide m:val="1"/>{CTRL}</m:radPr><m:deg/><m:e>{self.group()}</m:e></m:rad>'
        if k[1:] in ACC and k[0] == "\\":
            return f'<m:acc><m:accPr><m:chr m:val="{ACC[k[1:]]}"/>{CTRL}</m:accPr><m:e>{self.group()}</m:e></m:acc>'
        if k == r"\mathbf":
            return run(self.word(), bold=True)
        if k in (r"\max", r"\min"):
            return run(k[1:], plain=True)
        if k == r"\log":
            return run("log\u2009", plain=True)
        if k == r"\mathrm":
            return run(self.word(), plain=True)
        if k == r"\mathcal":
            return run({"N": "𝒩"}[self.word()])
        if k == r"\left":
            a = self.next()
            body = self.seq({r"\right", r"\mid"})
            if self.peek() == r"\mid":                              # a conditional: one bracket with two parts
                self.next()
                body += "</m:e><m:e>" + self.seq({r"\right"})
                self.next()
                return self.fence(a, self.next(), body, '<m:sepChr m:val="|"/>')
            self.next()
            return self.fence(a, self.next(), body)
        if k == r"\begin":
            assert self.word() == "cases"
            rows, cells = [], []
            while True:
                cells.append(self.case_cell())
                end = self.next()
                if end in (r"\\", r"\end"):
                    rows.append(cells)
                    cells = []
                if end == r"\end":
                    self.word()
                    break
            m = "".join("<m:mr>" + "".join(f"<m:e>{c}</m:e>" for c in r) + "</m:mr>" for r in rows)
            m = (f'<m:m><m:mPr><m:mcs><m:mc><m:mcPr><m:count m:val="2"/><m:mcJc m:val="left"/></m:mcPr></m:mc></m:mcs>{CTRL}'
                 f"</m:mPr>{m}</m:m>")
            return self.fence("{", ".", m)
        if k[0] == "\\":
            return run(SYM[k[1:]], plain=k[1:] in ("quad", "qquad", ",", ";"))
        return run({"-": "−", "%": "%"}.get(k, k), plain=not k.isalpha())

    def case_cell(self):
        out = ""
        while self.peek() not in ("&", r"\\", r"\end"):
            if self.peek() == r"\text":
                self.next()
                self.word()
                out += run("with probability ", plain=True)
            else:
                out += self.item({"&", r"\\", r"\end"})
        return out


def tex(s):
    p = Tex(s)
    out = p.seq(set())
    assert p.i == len(p.t), s
    return out


# ------------------------------------------------------------------ pieces of the document
def png_size(f):
    return struct.unpack(">II", f.read_bytes()[16:24])


def build(folder, ap):
    D, L = Path(folder), ap["letter"]
    d = Doc(D)
    assert f"پیوست {L}:" not in d.x, "the appendix is already there"
    E = [d.x[a:b] for a, b, t in body_elems(d.x)]
    bid = max(int(i) for i in re.findall(r'<w:bookmarkStart w:id="(\d+)"', d.x)) + 1
    pic = next(p for p in E if "fig_networks.png" in p)
    cap = E[E.index(pic) + 1]
    h2 = next(p for p in E if ptext(p).startswith("پیوست ب:") and "Heading2" in p)
    h3 = next(p for p in E if ptext(p).startswith("۳-۴-۱۷-") and "Heading3" in p)
    eqt = next(p for p in E if "<m:oMath>" in p and ptext(p).strip() == "(۴-۳)")
    bullet = re.search(r"<w:pPr>.*?</w:pPr>", next(p for p in E if ptext(p).startswith("ساختمان: گاز خانگی")), re.S).group(0)
    sect = E.index(h2)
    end = next(k for k in range(sect, len(E)) if "<w:sectPr" in E[k])
    rels = D / "word/_rels/document.xml.rels"
    rx = rels.read_text(encoding="utf-8")
    rid = max(int(i) for i in re.findall(r'Id="rId(\d+)"', rx)) + 1
    did = max(int(i) for i in re.findall(r'<wp:docPr id="(\d+)"', d.x)) + 1
    toc = []

    def heading(p, text, level):
        nonlocal bid
        name = f"_Toc9{bid:08d}"
        p = re.sub(r"<w:lastRenderedPageBreak/>", "", p)
        head = p[:p.index("</w:pPr>") + 8]
        rpr = re.search(r"<w:r>(<w:rPr>.*?</w:rPr>)", p[len(head):], re.S).group(1)
        toc.append((level, name, text))
        bid += 1
        return (f'{head}<w:bookmarkStart w:id="{bid - 1}" w:name="{name}"/><w:r>{rpr}<w:t xml:space="preserve">{esc(text)}</w:t>'
                f'</w:r><w:bookmarkEnd w:id="{bid - 1}"/></w:p>')

    out, neq, nfig = [], 0, 0
    text = (HERE.parent / ap["text"]).read_text(encoding="utf-8")
    notes = dict(re.findall(r"^\[\^(\d+)\]: (.*)$", text, re.M))           # [^n] -> a footnote
    text = re.sub(r"^\[\^\d+\]: .*$", "", text, flags=re.M)
    text = re.sub(r"\[\^(\d+)\]", lambda m: "{FN:" + notes[m.group(1)] + "}", text)
    blocks = [b.strip() for b in re.split(r"\n\s*\n", text) if b.strip()]
    skip = False
    for b in blocks:
        if skip:                                                    # the caption repeated under an image
            skip = False
            continue
        if b.startswith("## "):
            out.append(heading(h3, b[3:], 3))
        elif b.startswith("# "):
            out.append(heading(h2, b[2:], 2))
        elif b.startswith("$$"):
            neq += 1
            p = eqt[:eqt.index("<m:oMath>")] + "<m:oMath>" + tex(b.strip("$ \n")) + "</m:oMath>" + \
                eqt[eqt.index("</m:oMath>") + len("</m:oMath>"):]
            assert p.count("(۴-۳)</w:t>") == 1
            out.append(p.replace("(۴-۳)</w:t>", f"({fa(neq)}-{L})</w:t>"))
        elif b.startswith("!["):
            nfig += 1
            skip = True
            title, src = re.match(r"!\[(.*)\]\((.*)\)$", b).groups()
            label, rest = re.match(rf"(شکل \({L}-[۰-۹]+\))( .*)", title).groups()
            assert label == f"شکل ({L}-{fa(nfig)})"
            f = HERE.parent / src
            shutil.copy(f, D / "word/media" / f.name)
            rx = rx.replace("</Relationships>", f'<Relationship Id="rId{rid}" Type="http://schemas.openxmlformats.org/'
                            f'officeDocument/2006/relationships/image" Target="media/{f.name}"/></Relationships>')
            w, h = png_size(f)
            cx = int(min(w / 300 * 914400, 5760000) * ap["shrink"].get(nfig, 1))
            cy = int(cx * h / w)
            q = re.sub(r'r:embed="rId\d+"', f'r:embed="rId{rid}"', pic)
            q = re.sub(r'cx="\d+" cy="\d+"', f'cx="{cx}" cy="{cy}"', q)
            q = re.sub(r'<wp:docPr id="\d+" name="[^"]*" descr="[^"]*"/>',
                       f'<wp:docPr id="{did}" name="Figure {did}" descr="{esc(rest.strip())}"/>', q)
            q = re.sub(r'<pic:cNvPr id="\d+" name="[^"]*"/>', f'<pic:cNvPr id="{did}" name="{f.name}"/>', q)
            rid, did = rid + 1, did + 1
            name = f"_Toc9{bid:08d}"
            c = (cap[:cap.index("</w:pPr>") + 8] + f'<w:bookmarkStart w:id="{bid}" w:name="{name}"/><w:r><w:rPr><w:rFonts '
                 f'w:hint="cs"/><w:rtl/><w:lang w:bidi="fa-IR"/></w:rPr><w:t xml:space="preserve">{esc(title)}</w:t></w:r>'
                 f'<w:bookmarkEnd w:id="{bid}"/></w:p>')
            bid += 1
            out += [q, c]
        elif b.startswith("- "):
            out += [body_para(bullet, k[2:], d) for k in b.split("\n")]
        else:
            out.append(body_para(PPR, re.sub(r" \[(?=[۰-۹])", NB + "[", b), d))
    rels.write_text(rx, encoding="utf-8")

    # after appendix B, before the paragraph that ends the section
    k = d.x.index(E[end], d.x.index(h2))
    d.x = d.x[:k] + "".join(out) + d.x[k:]

    # 1-11
    assert d.x.count(ap["after_1_11"]) == 1
    d.x = d.x.replace(ap["after_1_11"], ap["after_1_11"] + ap["add_1_11"])

    # table of contents
    ent = {2: next(p for p in E if ptext(p).startswith("پیوست ب:") and "TOC2" in p),
           3: next(p for p in E if ptext(p).startswith("۳-۴-۱۷-") and "TOC3" in p)}
    add = ""
    for lv, name, t in toc:
        p = re.sub(r'w:anchor="[^"]+"', f'w:anchor="{name}"', ent[lv])
        p, c = re.subn(r"(<w:instrText[^>]*>)(\d{6,})( </w:instrText>)", r"\g<1>" + name[4:] + r"\3", p)
        assert c == 1
        a = p.index(">", p.index("<w:hyperlink")) + 1
        z = p.rfind("<w:r>", a, p.index("<w:tab/>", a))
        rpr = re.search(r"<w:rPr>.*?</w:rPr>", p[a:z], re.S).group(0)
        add += p[:a] + f'<w:r>{rpr}<w:t xml:space="preserve">{esc(t)}</w:t></w:r>' + p[z:]
    last = next(p for p in E if ptext(p).startswith(ap["toc_after"]) and re.search("TOC[23]", p))
    assert d.x.count(last) == 1
    d.x = d.x.replace(last, last + add)
    (D / "word/document.xml").write_text(d.x, encoding="utf-8")
    d.fnx.write_text(d.fx, encoding="utf-8")
    print("relations", neq, "figures", nfig, "headings", len(toc), "paragraphs", len(out))


if __name__ == "__main__":
    build(sys.argv[1], P)
