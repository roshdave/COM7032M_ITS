"""Small formatting layer over python-docx used to build the COM7032M report."""
import re

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

NAVY = RGBColor(0x1F, 0x2F, 0x5C)
BLUE = RGBColor(0x29, 0x52, 0xCC)
GREY = RGBColor(0x5B, 0x65, 0x77)
FONT = "Calibri"


class Report:
    def __init__(self):
        self.doc = Document()
        self.fig_n = 0
        self.tab_n = 0
        self._setup()

    # ------------------------------------------------------------------ setup
    def _setup(self):
        d = self.doc
        sec = d.sections[0]
        sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
        for side in ("left_margin", "right_margin"):
            setattr(sec, side, Cm(2.3))
        sec.top_margin, sec.bottom_margin = Cm(2.2), Cm(2.2)
        st = d.styles
        normal = st["Normal"]
        normal.font.name = FONT
        normal.font.size = Pt(11)
        normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        pf = normal.paragraph_format
        pf.space_after = Pt(6)
        pf.line_spacing = 1.15
        for lvl, size, before, after, color in ((1, 16, 18, 8, NAVY), (2, 13, 14, 6, NAVY), (3, 11.5, 10, 4, BLUE)):
            h = st[f"Heading {lvl}"]
            h.font.name = FONT
            h.font.size = Pt(size)
            h.font.bold = True
            h.font.color.rgb = color
            rfonts = h.element.rPr.find(qn("w:rFonts"))
            if rfonts is None:
                rfonts = OxmlElement("w:rFonts")
                h.element.rPr.append(rfonts)
            for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                rfonts.set(qn(a), FONT)
            for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
                if rfonts.get(qn(a)) is not None:
                    del rfonts.attrib[qn(a)]
            h.paragraph_format.space_before = Pt(before)
            h.paragraph_format.space_after = Pt(after)
            h.paragraph_format.keep_with_next = True
        cap = st["Caption"]
        cap.font.name = FONT
        cap.font.size = Pt(9.5)
        cap.font.italic = True
        cap.font.bold = False
        cap.font.color.rgb = GREY
        self._footer()

    def _footer(self):
        p = self.doc.sections[0].footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run("COM7032M Artificial Intelligence Portfolio  |  Page ")
        r.font.size = Pt(8.5)
        r.font.color.rgb = GREY
        self._field(p, "PAGE", size=8.5)

    @staticmethod
    def _field(paragraph, instr, size=None):
        run = paragraph.add_run()
        if size:
            run.font.size = Pt(size)
        f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
        it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr
        f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate")
        t = OxmlElement("w:t"); t.text = "1" if instr == "PAGE" else "Right-click and choose Update Field to build the table of contents."
        f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end")
        for el in (f1, it, f2, t, f3):
            run._r.append(el)

    # ------------------------------------------------------------------ text
    _TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|`.+?`)")

    def _runs(self, p, text, size=None, color=None, bold=None):
        for part in self._TOKEN.split(text):
            if not part:
                continue
            if part.startswith("**") and part.endswith("**"):
                r = p.add_run(part[2:-2]); r.bold = True
            elif part.startswith("*") and part.endswith("*") and len(part) > 2:
                r = p.add_run(part[1:-1]); r.italic = True
            elif part.startswith("`") and part.endswith("`"):
                r = p.add_run(part[1:-1]); r.font.name = "Consolas"; r.font.size = Pt(9.5)
            else:
                r = p.add_run(part)
            if size:
                r.font.size = Pt(size)
            if color:
                r.font.color.rgb = color
            if bold:
                r.bold = True
        return p

    def h1(self, text, new_page=True):
        h = self.doc.add_heading(text, level=1)
        h.paragraph_format.page_break_before = new_page
        return h

    def h2(self, text):
        return self.doc.add_heading(text, level=2)

    def h3(self, text):
        return self.doc.add_heading(text, level=3)

    def p(self, text, align_justify=True, size=None, italic=False, color=None, space_after=None):
        para = self.doc.add_paragraph()
        self._runs(para, text, size=size, color=color)
        if italic:
            for r in para.runs:
                r.italic = True
        if align_justify:
            para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if space_after is not None:
            para.paragraph_format.space_after = Pt(space_after)
        return para

    def reference(self, text, size=10):
        """Reference-list entry: inline *italic* plus a clickable link for the DOI/URL."""
        import re as _re
        m = _re.search(r"(https?://\S+?)(\.?)( \(Accessed:[^)]*\)\.?)?$", text)
        para = self.doc.add_paragraph()
        if not m:
            self._runs(para, text, size=size)
        else:
            self._runs(para, text[:m.start(1)], size=size)
            self.hyperlink(para, m.group(1), size=size)
            tail = (m.group(2) or "") + (m.group(3) or "")
            if tail:
                self._runs(para, tail, size=size)
        pf = para.paragraph_format
        pf.left_indent = Cm(0.75)
        pf.first_line_indent = Cm(-0.75)
        pf.space_after = Pt(5)
        return para

    def hyperlink(self, para, url, size=None):
        part = para.part
        r_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
        h = OxmlElement("w:hyperlink")
        h.set(qn("r:id"), r_id)
        run = OxmlElement("w:r")
        rpr = OxmlElement("w:rPr")
        st = OxmlElement("w:rStyle"); st.set(qn("w:val"), "Hyperlink"); rpr.append(st)
        col = OxmlElement("w:color"); col.set(qn("w:val"), "0563C1"); rpr.append(col)
        u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rpr.append(u)
        if size:
            sz = OxmlElement("w:sz"); sz.set(qn("w:val"), str(int(size * 2))); rpr.append(sz)
        run.append(rpr)
        t = OxmlElement("w:t"); t.text = url; t.set(qn("xml:space"), "preserve"); run.append(t)
        h.append(run)
        para._p.append(h)

    def bullets(self, items, style="List Bullet"):
        for it in items:
            para = self.doc.add_paragraph(style=style)
            self._runs(para, it)
            para.paragraph_format.space_after = Pt(3)

    def numbered(self, items):
        for i, it in enumerate(items, start=1):
            para = self.doc.add_paragraph()
            self._runs(para, f"{i}.\t" + it)
            pf = para.paragraph_format
            pf.left_indent = Cm(0.75)
            pf.first_line_indent = Cm(-0.75)
            pf.tab_stops.add_tab_stop(Cm(0.75))
            pf.space_after = Pt(3)

    def code(self, text):
        para = self.doc.add_paragraph()
        para.paragraph_format.space_after = Pt(6)
        para.paragraph_format.left_indent = Cm(0.4)
        self._shade(para, "F3F5F9")
        lines = text.strip("\n").split("\n")
        for i, line in enumerate(lines):
            r = para.add_run(line)
            r.font.name = "Consolas"
            r.font.size = Pt(8.5)
            if i < len(lines) - 1:
                r.add_break()
        return para

    def callout(self, text, fill="FFF4CC", border="E0B000"):
        t = self.doc.add_table(rows=1, cols=1)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        c = t.cell(0, 0)
        c.paragraphs[0].text = ""
        self._runs(c.paragraphs[0], text, size=10)
        self._cell_fill(c, fill)
        self._table_borders(t, border)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    @staticmethod
    def _shade(paragraph, fill):
        ppr = paragraph._p.get_or_add_pPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill)
        ppr.append(shd)

    def page_break(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def toc(self):
        para = self.doc.add_paragraph()
        self._field(para, 'TOC \\o "1-3" \\h \\z \\u')

    # ------------------------------------------------------------------ figures and tables
    def figure(self, path, caption, width_cm=15.5):
        self.fig_n += 1
        self.doc.add_picture(str(path), width=Cm(width_cm))
        self.doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        self.doc.paragraphs[-1].paragraph_format.keep_with_next = True
        cap = self.doc.add_paragraph(style="Caption")
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._runs(cap, f"Figure {self.fig_n}: {caption}")
        return self.fig_n

    def next_fig(self):
        return self.fig_n + 1

    def next_tab(self):
        return self.tab_n + 1

    @staticmethod
    def _cell_fill(cell, fill):
        tcpr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill)
        tcpr.append(shd)

    @staticmethod
    def _table_borders(table, color="BFC7D5"):
        tblpr = table._tbl.tblPr
        borders = OxmlElement("w:tblBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), "single"); el.set(qn("w:sz"), "4"); el.set(qn("w:space"), "0"); el.set(qn("w:color"), color)
            borders.append(el)
        tblpr.append(borders)

    def table(self, header, rows, widths_cm=None, caption=None, font_size=9, header_fill="1F2F5C"):
        if caption:
            self.tab_n += 1
            cap = self.doc.add_paragraph(style="Caption")
            self._runs(cap, f"Table {self.tab_n}: {caption}")
            cap.paragraph_format.keep_with_next = True
        t = self.doc.add_table(rows=1 + len(rows), cols=len(header))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        self._table_borders(t)
        for i, h in enumerate(header):
            c = t.cell(0, i)
            c.paragraphs[0].text = ""
            self._runs(c.paragraphs[0], h, size=font_size, color=RGBColor(0xFF, 0xFF, 0xFF), bold=True)
            self._cell_fill(c, header_fill)
        # repeat header row across pages
        trpr = t.rows[0]._tr.get_or_add_trPr()
        th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trpr.append(th)
        for ri, row in enumerate(rows, start=1):
            for ci, val in enumerate(row):
                c = t.cell(ri, ci)
                c.paragraphs[0].text = ""
                lines = str(val).split("\n")
                for li, line in enumerate(lines):
                    para = c.paragraphs[0] if li == 0 else c.add_paragraph()
                    self._runs(para, line, size=font_size)
                    para.paragraph_format.space_after = Pt(1)
                    para.paragraph_format.line_spacing = 1.0
                if ri % 2 == 0:
                    self._cell_fill(c, "F3F5F9")
        if widths_cm:
            for row in t.rows:
                for i, w in enumerate(widths_cm):
                    row.cells[i].width = Cm(w)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)
        return t

    def save(self, path):
        self.doc.save(str(path))
