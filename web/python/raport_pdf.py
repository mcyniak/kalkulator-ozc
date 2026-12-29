"""PDF z gotowego raportu Word bez Worda — odwzorowuje raport tworzony przez ozc/raport_word.py.

Czyta sam plik .docx (akapity, tabele, wykresy, logo), więc treść PDF i Worda jest zawsze ta sama. To nie jest ogólny
konwerter: zna tylko style, których używa nasz raport.
"""
from __future__ import annotations

import io
from pathlib import Path

import matplotlib
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph
from fpdf import FPDF

CZCIONKI = Path(__file__).resolve().parent / "czcionki"
GRECKIE = Path(matplotlib.get_data_path()) / "fonts" / "ttf"  # Poppins nie ma liter Φ, θ, Δ
PT = 25.4 / 72
EMU = 1 / 36000
NIEBIESKI, CIEMNY, PASEK = (79, 129, 189), (54, 95, 145), (211, 223, 238)
WIERSZ = 5.35     # wysokość wiersza tekstu [mm] przy 10 pt
WCIECIE = 1.9


class _Pdf(FPDF):
    logo: bytes | None = None

    def header(self):
        if self.logo:
            self.image(io.BytesIO(self.logo), x=self.l_margin, y=12.7, w=63.5)

    def footer(self):
        self.set_y(-17)
        self.set_font("Poppins", "", 10)
        self.set_text_color(0)
        self.cell(0, 5, f"Strona {self.page_no()} z {{nb}}", align="C")


def _obraz(czesc, element) -> tuple[bytes, float, float] | None:
    blip = element.find(".//" + qn("a:blip"))
    if blip is None:
        return None
    rozmiar = element.find(".//" + qn("wp:extent"))
    return (czesc.related_parts[blip.get(qn("r:embed"))].blob,
            int(rozmiar.get("cx")) * EMU, int(rozmiar.get("cy")) * EMU)


def _miejsce(pdf: _Pdf, wysokosc: float) -> None:
    if pdf.get_y() + wysokosc > pdf.h - pdf.b_margin:
        pdf.add_page()


def _tabela(pdf: _Pdf, t: Table) -> None:
    ciemny_naglowek = t.style.name.startswith("Medium Shading")
    szer = pdf.epw / 2
    wiersze = []
    for i, w in enumerate(t.rows):
        scalony = w.cells[0]._tc is w.cells[1]._tc
        komorki = []
        for j, k in enumerate(w.cells[:1] if scalony else w.cells):
            gruba = j == 0 or i == 0 or any(r.bold for r in k.paragraphs[0].runs)
            pdf.set_font("Poppins", "B" if gruba else "", 10)
            tekst = k.text
            linie = pdf.multi_cell((2 if scalony else 1) * szer - 2 * WCIECIE, WIERSZ, tekst, dry_run=True,
                                   output="LINES", align="L")
            komorki.append((gruba, tekst, max(1, len(linie))))
        wiersze.append((komorki, max(k[2] for k in komorki) * WIERSZ + .6))
    _miejsce(pdf, sum(h for _, h in wiersze))
    pdf.set_draw_color(*NIEBIESKI)
    for i, (komorki, h) in enumerate(wiersze):
        x, y = pdf.l_margin, pdf.get_y()
        naglowek = ciemny_naglowek and i == 0
        pdf.set_line_width(.18)
        if naglowek or i % 2:
            pdf.set_fill_color(*(NIEBIESKI if naglowek else PASEK))
            pdf.rect(x, y, pdf.epw, h, style="F")
        pdf.rect(x, y, pdf.epw, h)
        if not ciemny_naglowek:
            pdf.line(x + szer, y, x + szer, y + h)
            if i == 0:
                pdf.set_line_width(.5)
                pdf.line(x, y + h, x + pdf.epw, y + h)
        pdf.set_text_color(*((255, 255, 255) if naglowek else (0, 0, 0)))
        for j, (gruba, tekst, _) in enumerate(komorki):
            pdf.set_font("Poppins", "B" if gruba else "", 10)
            pdf.set_xy(x + j * szer + WCIECIE, y + .3)
            pdf.multi_cell((szer if len(komorki) > 1 else pdf.epw) - 2 * WCIECIE, WIERSZ, tekst, align="L")
        pdf.set_xy(x, y + h)
    pdf.set_text_color(0)


def _akapit(pdf: _Pdf, p: Paragraph, nastepna_tabela: bool) -> None:
    obraz = _obraz(p.part, p._p)
    if obraz:
        tresc, w, h = obraz
        _miejsce(pdf, h + 3)
        pdf.image(io.BytesIO(tresc), x=pdf.l_margin, y=pdf.get_y(), w=w, h=h)
        pdf.set_y(pdf.get_y() + h + 3)
        return
    styl = p.style.name
    if styl.startswith("Heading"):
        pierwszy = styl == "Heading 1"
        _miejsce(pdf, 45 if nastepna_tabela else 25)  # tytuł nie zostaje sam na dole strony
        pdf.set_y(pdf.get_y() + (7 if pierwszy else 3))
        pdf.set_font("Poppins", "B", 12 if pierwszy else 11)
        pdf.set_text_color(*(CIEMNY if pierwszy else NIEBIESKI))
        pdf.multi_cell(0, 6, p.text, align="L", new_x="LMARGIN", new_y="NEXT")
        pdf.set_y(pdf.get_y() + .8)
    elif styl == "Intense Quote":
        pdf.set_y(pdf.get_y() + 3)
        pdf.set_font("Poppins", "B", 10)
        pdf.set_text_color(*NIEBIESKI)
        pdf.set_x(pdf.l_margin + 15)
        pdf.cell(pdf.epw - 30, 7, p.text, border="B")
        pdf.set_y(pdf.get_y() + 9)
    elif not p.text.strip():
        pdf.set_y(pdf.get_y() + 5)
    else:
        runy = [r for r in p.runs if r.text]
        pt = runy[0].font.size.pt if runy and runy[0].font.size else 10
        kolor = runy[0].font.color.rgb if runy and runy[0].font.color and runy[0].font.color.rgb else (0, 0, 0)
        srodek = p.alignment == WD_ALIGN_PARAGRAPH.CENTER
        pdf.set_font("Poppins", "B" if runy and runy[0].bold else "", pt)
        pdf.set_text_color(*kolor)
        wys = 6 * pt / 10
        linie = pdf.multi_cell(0, wys, p.text, dry_run=True, output="LINES")
        _miejsce(pdf, len(linie) * wys + 2)
        pdf.multi_cell(0, wys, p.text, align="C" if srodek else "L", new_x="LMARGIN", new_y="NEXT")
        pdf.set_y(pdf.get_y() + 2.2)
    pdf.set_text_color(0)


def docx_na_pdf(docx: Path, pdf: Path) -> bool:
    """Ten sam podpis co ozc.raport_word.docx_na_pdf (tam robi to zainstalowany Word)."""
    doc = Document(str(docx))
    s = doc.sections[0]
    p = _Pdf(unit="mm", format=(s.page_width * EMU, s.page_height * EMU))
    for styl in ("Regular", "Bold"):
        kod = "B" if styl == "Bold" else ""
        p.add_font("Poppins", kod, CZCIONKI / f"Poppins-{styl}.ttf")
        p.add_font("Greckie", kod, GRECKIE / ("DejaVuSans-Bold.ttf" if kod else "DejaVuSans.ttf"))
    p.set_fallback_fonts(["Greckie"], exact_match=False)
    p.set_margins(s.left_margin * EMU, 25.4, s.right_margin * EMU)
    p.set_auto_page_break(False, margin=22)
    p.set_title("Bilans cieplny budynku")
    p.set_creator("Kalkulator OZC")
    naglowek = _obraz(s.header.part, s.header._element)
    p.logo = naglowek[0] if naglowek else None
    p.add_page()
    elementy = [e for e in doc.element.body.iterchildren() if e.tag in (qn("w:p"), qn("w:tbl"))]
    for i, e in enumerate(elementy):
        if e.tag == qn("w:tbl"):
            _tabela(p, Table(e, doc))
        else:
            _akapit(p, Paragraph(e, doc), i + 1 < len(elementy) and elementy[i + 1].tag == qn("w:tbl"))
    p.output(str(pdf))
    return True
