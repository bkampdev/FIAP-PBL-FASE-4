#!/usr/bin/env python3
"""Gerador da documentação técnica complementar do SIGIC (Aurora Siger).

Produz ``documentacao_complementar.pdf`` (PDF 1.4 vetorial, 5 páginas em A4
retrato) usando exclusivamente a biblioteca padrão do Python 3.11+, com
verificação opcional ao vivo contra o código integrado da branch ``main``
(``df353507f1d80d2f6e574f73f5fda78a814f883b``) ou diretório de referência.

Escopo do documento:
- Arquitetura, estruturas de dados, inventário nominal e ligação com o mapa
  separado (``rede_colonia.pdf``);
- Modelagem matemática de perdas energéticas ``L(x) = a*x^2 + b*(D - x)^2``,
  derivadas de 1a e 2a ordem, ponto estacionário, restrições de capacidade e
  curva vetorial de perdas;
- Casos integrados reais (nominal, falha e escassez) reproduzindo exatamente
  as saídas do menu ``codigo_fonte.py`` e distinguindo escassez energética de
  isolamento topológico;
- Análise ESG (Social, Ambiental e Governança), procedimentos operacionais,
  gatilhos human-in-the-loop e separação entre resultados simulados e
  melhorias propostas.

Sem dados pessoais e sem URL do vídeo.
"""

from __future__ import annotations

import argparse
import hashlib
import math
from pathlib import Path
import sys
import zlib

# Dimensões A4 retrato em pontos tipográficos (1 pt = 1/72 in)
PAGE_W = 595.28
PAGE_H = 841.89
MARGIN = 34.0
CONTENT_W = PAGE_W - 2.0 * MARGIN

# Referência oficial do código integrado (main)
MAIN_COMMIT_REF = "df353507f1d8"
NOME_OFICIAL_SIGIC = "Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia"

# Larguras aproximadas de glifos (milésimos de em) — Adobe Type 1 WinAnsiEncoding
_HELV_WIDTHS: dict[str, int] = {
    " ": 278, "!": 278, '"': 355, "#": 556, "$": 556, "%": 889, "&": 667,
    "'": 191, "(": 333, ")": 333, "*": 389, "+": 584, ",": 278, "-": 333,
    ".": 278, "/": 278, "0": 556, "1": 556, "2": 556, "3": 556, "4": 556,
    "5": 556, "6": 556, "7": 556, "8": 556, "9": 556, ":": 278, ";": 278,
    "<": 584, "=": 584, ">": 584, "?": 556, "@": 1015,
    "A": 667, "B": 667, "C": 722, "D": 722, "E": 667, "F": 611, "G": 778,
    "H": 722, "I": 278, "J": 500, "K": 667, "L": 556, "M": 833, "N": 722,
    "O": 778, "P": 667, "Q": 778, "R": 722, "S": 667, "T": 611, "U": 722,
    "V": 667, "W": 944, "X": 667, "Y": 667, "Z": 611,
    "[": 278, "\\": 278, "]": 278, "^": 469, "_": 556, "`": 333,
    "a": 556, "b": 556, "c": 500, "d": 556, "e": 556, "f": 278, "g": 556,
    "h": 556, "i": 222, "j": 222, "k": 500, "l": 222, "m": 833, "n": 556,
    "o": 556, "p": 556, "q": 556, "r": 333, "s": 500, "t": 278, "u": 556,
    "v": 500, "w": 722, "x": 500, "y": 500, "z": 500,
    "{": 334, "|": 260, "}": 334, "~": 584,
    "Á": 667, "À": 667, "Â": 667, "Ã": 667, "É": 667, "Ê": 667, "Í": 278,
    "Ó": 778, "Ô": 778, "Õ": 778, "Ú": 722, "Ç": 722,
    "á": 556, "à": 556, "â": 556, "ã": 556, "é": 556, "ê": 556, "í": 222,
    "ó": 556, "ô": 556, "õ": 556, "ú": 556, "ç": 500,
    "–": 556, "—": 1000, "·": 278, "•": 350, "°": 400, "²": 333, "×": 584,
    "º": 365, "ª": 370, "«": 556, "»": 556,
}

_HELV_BOLD_WIDTHS: dict[str, int] = {
    " ": 278, "!": 333, '"': 474, "#": 556, "$": 556, "%": 889, "&": 722,
    "'": 238, "(": 333, ")": 333, "*": 389, "+": 584, ",": 278, "-": 333,
    ".": 278, "/": 278, "0": 556, "1": 556, "2": 556, "3": 556, "4": 556,
    "5": 556, "6": 556, "7": 556, "8": 556, "9": 556, ":": 333, ";": 333,
    "<": 584, "=": 584, ">": 584, "?": 611, "@": 975,
    "A": 722, "B": 722, "C": 722, "D": 722, "E": 667, "F": 611, "G": 778,
    "H": 722, "I": 278, "J": 556, "K": 722, "L": 611, "M": 833, "N": 722,
    "O": 778, "P": 667, "Q": 778, "R": 722, "S": 667, "T": 611, "U": 722,
    "V": 667, "W": 944, "X": 667, "Y": 667, "Z": 611,
    "[": 333, "\\": 278, "]": 333, "^": 584, "_": 556, "`": 333,
    "a": 556, "b": 611, "c": 556, "d": 611, "e": 556, "f": 333, "g": 611,
    "h": 611, "i": 278, "j": 278, "k": 556, "l": 278, "m": 889, "n": 611,
    "o": 611, "p": 611, "q": 611, "r": 389, "s": 556, "t": 333, "u": 611,
    "v": 556, "w": 778, "x": 556, "y": 556, "z": 500,
    "{": 389, "|": 280, "}": 389, "~": 584,
    "Á": 722, "À": 722, "Â": 722, "Ã": 722, "É": 667, "Ê": 667, "Í": 278,
    "Ó": 778, "Ô": 778, "Õ": 778, "Ú": 722, "Ç": 722,
    "á": 556, "à": 556, "â": 556, "ã": 556, "é": 556, "ê": 556, "í": 278,
    "ó": 611, "ô": 611, "õ": 611, "ú": 611, "ç": 556,
    "–": 556, "—": 1000, "·": 278, "•": 350, "°": 400, "²": 333, "×": 584,
    "º": 365, "ª": 370, "«": 556, "»": 556,
}

# Paleta visual consistente com rede_colonia.pdf (RGB 0..1)
COLORS: dict[str, tuple[float, float, float]] = {
    "navy": (0.059, 0.090, 0.165),       # #0F172A
    "slate_900": (0.118, 0.161, 0.231),  # #1E293B
    "slate_700": (0.200, 0.255, 0.333),  # #334155
    "slate_600": (0.278, 0.333, 0.412),  # #475569
    "slate_500": (0.392, 0.455, 0.545),  # #64748B
    "slate_300": (0.796, 0.835, 0.882),  # #CBD5E1
    "slate_200": (0.886, 0.910, 0.941),  # #E2E8F0
    "slate_100": (0.945, 0.961, 0.976),  # #F1F5F9
    "slate_50": (0.973, 0.980, 0.988),   # #F8FAFC
    "white": (1.0, 1.0, 1.0),
    "cyan": (0.024, 0.714, 0.831),       # #06B6D4
    "sky_600": (0.008, 0.518, 0.780),    # #0284C7
    "sky_100": (0.878, 0.949, 0.996),    # #E0F2FE
    "sky_50": (0.941, 0.976, 1.000),     # #F0F9FF
    "blue_600": (0.145, 0.388, 0.922),   # #2563EB
    "blue_50": (0.937, 0.965, 1.000),    # #EFF6FF
    "amber_600": (0.851, 0.467, 0.024),  # #D97706
    "amber_100": (0.996, 0.953, 0.780),  # #FEF3C7
    "amber_50": (1.000, 0.984, 0.922),   # #FFFBEB
    "rose_600": (0.863, 0.149, 0.149),   # #DC2626
    "rose_100": (0.996, 0.886, 0.886),   # #FEE2E2
    "rose_50": (0.996, 0.949, 0.949),    # #FEF2F2
    "orange_600": (0.918, 0.345, 0.047), # #EA580C
    "orange_50": (1.000, 0.969, 0.929),  # #FFF7ED
    "green_600": (0.086, 0.639, 0.290),  # #16A34A
    "green_100": (0.863, 0.988, 0.906),  # #DCFCE7
    "green_50": (0.941, 0.992, 0.957),   # #F0FDF4
}


def text_width(text: str, font: str, size: float) -> float:
    """Calcula a largura estimada do texto em pontos tipográficos."""
    if font in ("F3", "F4"):
        return len(text) * 0.60 * size
    table = _HELV_BOLD_WIDTHS if font == "F2" else _HELV_WIDTHS
    return sum(table.get(ch, 556) for ch in text) * (size / 1000.0)


def wrap_text(text: str, font: str, size: float, max_width: float) -> list[str]:
    """Quebra texto em linhas que cabem em ``max_width``."""
    paragraphs = text.split("\n")
    result: list[str] = []
    for para in paragraphs:
        words = para.split()
        if not words:
            result.append("")
            continue
        current = words[0]
        for word in words[1:]:
            candidate = f"{current} {word}"
            if text_width(candidate, font, size) <= max_width:
                current = candidate
            else:
                result.append(current)
                current = word
        result.append(current)
    return result


def pdf_escape(text: str) -> str:
    """Codifica texto estritamente em WinAnsiEncoding (cp1252) para literal PDF."""
    try:
        raw = text.encode("cp1252", errors="strict")
    except UnicodeEncodeError as exc:
        raise ValueError(f"Caractere fora de WinAnsiEncoding (cp1252) em {text!r}: {exc}") from exc
    out: list[str] = []
    for byte in raw:
        if byte in (40, 41, 92):
            out.append("\\" + chr(byte))
        elif 32 <= byte <= 126:
            out.append(chr(byte))
        else:
            out.append(f"\\{byte:03o}")
    return "".join(out)


class PageCanvas:
    """Construtor vetorial PDF 1.4 para uma página A4 retrato."""

    def __init__(self, width: float = PAGE_W, height: float = PAGE_H) -> None:
        self.width = width
        self.height = height
        self.ops: list[str] = []

    def _rgb(self, color: tuple[float, float, float]) -> str:
        return f"{color[0]:.3f} {color[1]:.3f} {color[2]:.3f}"

    def set_fill(self, color: tuple[float, float, float]) -> None:
        self.ops.append(f"{self._rgb(color)} rg")

    def set_stroke(self, color: tuple[float, float, float]) -> None:
        self.ops.append(f"{self._rgb(color)} RG")

    def set_line_width(self, width: float) -> None:
        self.ops.append(f"{width:.2f} w")

    def set_dash(self, pattern: tuple[float, ...] | None = None) -> None:
        if not pattern:
            self.ops.append("[] 0 d")
        else:
            nums = " ".join(f"{v:.2f}" for v in pattern)
            self.ops.append(f"[{nums}] 0 d")

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: tuple[float, float, float] | None = None,
        stroke: tuple[float, float, float] | None = None,
        line_width: float = 0.8,
    ) -> None:
        self.ops.append("q")
        if fill is not None:
            self.set_fill(fill)
        if stroke is not None:
            self.set_stroke(stroke)
            self.set_line_width(line_width)
        self.ops.append(f"{x:.2f} {y:.2f} {w:.2f} {h:.2f} re")
        if fill is not None and stroke is not None:
            self.ops.append("B")
        elif fill is not None:
            self.ops.append("f")
        elif stroke is not None:
            self.ops.append("S")
        self.ops.append("Q")

    def rounded_rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        r: float = 5.0,
        fill: tuple[float, float, float] | None = None,
        stroke: tuple[float, float, float] | None = None,
        line_width: float = 0.8,
    ) -> None:
        r = min(r, w / 2.0, h / 2.0)
        k = r * 0.55228475
        self.ops.append("q")
        if fill is not None:
            self.set_fill(fill)
        if stroke is not None:
            self.set_stroke(stroke)
            self.set_line_width(line_width)
        self.ops.extend([
            f"{x + r:.2f} {y:.2f} m",
            f"{x + w - r:.2f} {y:.2f} l",
            f"{x + w - r + k:.2f} {y:.2f} {x + w:.2f} {y + r - k:.2f} {x + w:.2f} {y + r:.2f} c",
            f"{x + w:.2f} {y + h - r:.2f} l",
            f"{x + w:.2f} {y + h - r + k:.2f} {x + w - r + k:.2f} {y + h:.2f} {x + w - r:.2f} {y + h:.2f} c",
            f"{x + r:.2f} {y + h:.2f} l",
            f"{x + r - k:.2f} {y + h:.2f} {x:.2f} {y + h - r + k:.2f} {x:.2f} {y + h - r:.2f} c",
            f"{x:.2f} {y + r:.2f} l",
            f"{x:.2f} {y + r - k:.2f} {x + r - k:.2f} {y:.2f} {x + r:.2f} {y:.2f} c",
            "h",
        ])
        if fill is not None and stroke is not None:
            self.ops.append("B")
        elif fill is not None:
            self.ops.append("f")
        elif stroke is not None:
            self.ops.append("S")
        self.ops.append("Q")

    def circle(
        self,
        cx: float,
        cy: float,
        r: float,
        fill: tuple[float, float, float] | None = None,
        stroke: tuple[float, float, float] | None = None,
        line_width: float = 1.0,
    ) -> None:
        self.rounded_rect(cx - r, cy - r, 2 * r, 2 * r, r, fill=fill, stroke=stroke, line_width=line_width)

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        color: tuple[float, float, float],
        width: float = 0.8,
        dash: tuple[float, ...] | None = None,
    ) -> None:
        self.ops.append("q")
        self.set_stroke(color)
        self.set_line_width(width)
        self.ops.append("1 J")
        if dash:
            self.set_dash(dash)
        self.ops.append(f"{x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S")
        self.ops.append("Q")

    def polyline(
        self,
        points: list[tuple[float, float]],
        color: tuple[float, float, float],
        width: float = 1.6,
        dash: tuple[float, ...] | None = None,
    ) -> None:
        if len(points) < 2:
            return
        self.ops.append("q")
        self.set_stroke(color)
        self.set_line_width(width)
        self.ops.append("1 J 1 j")
        if dash:
            self.set_dash(dash)
        self.ops.append(f"{points[0][0]:.2f} {points[0][1]:.2f} m")
        for px, py in points[1:]:
            self.ops.append(f"{px:.2f} {py:.2f} l")
        self.ops.append("S")
        self.ops.append("Q")

    def text(
        self,
        x: float,
        y: float,
        content: str,
        font: str = "F1",
        size: float = 8.5,
        color: tuple[float, float, float] = COLORS["slate_900"],
        align: str = "left",
    ) -> None:
        w = text_width(content, font, size)
        if align == "center":
            x -= w / 2.0
        elif align == "right":
            x -= w
        escaped = pdf_escape(content)
        self.ops.append("q")
        self.set_fill(color)
        self.ops.append(f"BT /{font} {size:.2f} Tf 1 0 0 1 {x:.2f} {y:.2f} Tm ({escaped}) Tj ET")
        self.ops.append("Q")

    def text_block(
        self,
        x: float,
        top_y: float,
        content: str,
        max_width: float,
        font: str = "F1",
        size: float = 8.2,
        leading: float = 11.2,
        color: tuple[float, float, float] = COLORS["slate_700"],
    ) -> float:
        """Desenha texto com quebra automática a partir de ``top_y`` e retorna o y final."""
        lines = wrap_text(content, font, size, max_width)
        y = top_y
        for line in lines:
            if line:
                self.text(x, y, line, font=font, size=size, color=color)
            y -= leading
        return y

    def stream_bytes(self) -> bytes:
        return ("\n".join(self.ops) + "\n").encode("ascii")


def build_pdf(pages: list[PageCanvas], title: str, author: str, subject: str) -> bytes:
    """Empacota as páginas em um documento PDF 1.4 determinístico."""
    objects: list[bytes] = []

    def add_obj(body: bytes) -> int:
        objects.append(body)
        return len(objects)

    add_obj(b"")  # 1: Catalog
    add_obj(b"")  # 2: Pages

    f1 = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
    f2 = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")
    f3 = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >>")
    f4 = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier-Bold /Encoding /WinAnsiEncoding >>")
    font_dict = f"<< /F1 {f1} 0 R /F2 {f2} 0 R /F3 {f3} 0 R /F4 {f4} 0 R >>"

    page_ids: list[int] = []
    for page in pages:
        compressed = zlib.compress(page.stream_bytes(), level=9)
        content_obj = (
            f"<< /Length {len(compressed)} /Filter /FlateDecode >>\nstream\n".encode("ascii")
            + compressed
            + b"\nendstream"
        )
        content_id = add_obj(content_obj)
        page_obj = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {page.width:.2f} {page.height:.2f}] "
            f"/Resources << /Font {font_dict} >> /Contents {content_id} 0 R >>"
        ).encode("ascii")
        page_ids.append(add_obj(page_obj))

    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    objects[0] = b"<< /Type /Catalog /Pages 2 0 R >>"
    objects[1] = f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode("ascii")

    info_id = add_obj(
        (
            f"<< /Title ({pdf_escape(title)}) "
            f"/Author ({pdf_escape(author)}) "
            f"/Subject ({pdf_escape(subject)}) "
            f"/Creator (scripts/gerar_documentacao_complementar.py - Python 3.11 stdlib) >>"
        ).encode("ascii")
    )

    chunks: list[bytes] = [b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"]
    offsets: list[int] = [0]
    for idx, body in enumerate(objects, start=1):
        offsets.append(sum(len(c) for c in chunks))
        chunks.append(f"{idx} 0 obj\n".encode("ascii") + body + b"\nendobj\n")

    xref_offset = sum(len(c) for c in chunks)
    xref_lines = [f"xref\n0 {len(objects) + 1}\n", "0000000000 65535 f \n"]
    for off in offsets[1:]:
        xref_lines.append(f"{off:010d} 00000 n \n")
    chunks.append("".join(xref_lines).encode("ascii"))
    chunks.append(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R /Info {info_id} 0 R >>\n"
            f"startxref\n{xref_offset}\n%%EOF\n"
        ).encode("ascii")
    )
    return b"".join(chunks)


# =============================================================================
# Componentes reutilizáveis de layout
# =============================================================================


def draw_footer(page: PageCanvas, page_num: int, total_pages: int) -> None:
    page.line(MARGIN, 34.0, PAGE_W - MARGIN, 34.0, COLORS["slate_200"], 0.7)
    page.text(
        MARGIN,
        21.0,
        f"SIGIC · Aurora Siger (FIAP PBL Fase 4 · Grupo 34) · Base main {MAIN_COMMIT_REF} · Dados sintéticos didáticos",
        font="F1",
        size=7.0,
        color=COLORS["slate_500"],
    )
    page.text(
        PAGE_W - MARGIN,
        21.0,
        f"Página {page_num} de {total_pages}",
        font="F2",
        size=7.2,
        color=COLORS["slate_600"],
        align="right",
    )


def draw_slim_header(page: PageCanvas, section_tag: str, subtitle: str) -> float:
    bar_h = 44.0
    page.rect(0, PAGE_H - bar_h, PAGE_W, bar_h, fill=COLORS["navy"])
    page.rect(0, PAGE_H - bar_h - 2.5, PAGE_W, 2.5, fill=COLORS["cyan"])
    page.text(MARGIN, PAGE_H - 18.0, f"AURORA SIGER — {section_tag}", font="F2", size=11.0, color=COLORS["white"])
    page.text(MARGIN, PAGE_H - 32.5, subtitle, font="F1", size=7.6, color=COLORS["slate_300"])
    page.text(
        PAGE_W - MARGIN,
        PAGE_H - 22.0,
        "SIGIC · Grupo 34",
        font="F2",
        size=8.0,
        color=COLORS["cyan"],
        align="right",
    )
    return PAGE_H - bar_h - 18.0


def draw_section_title(page: PageCanvas, y: float, title: str, right_note: str = "") -> float:
    page.rect(MARGIN, y - 2.0, 3.2, 12.0, fill=COLORS["cyan"])
    page.text(MARGIN + 8.0, y, title, font="F2", size=10.0, color=COLORS["navy"])
    if right_note:
        page.text(PAGE_W - MARGIN, y + 0.5, right_note, font="F1", size=7.2, color=COLORS["slate_500"], align="right")
    page.line(MARGIN, y - 5.5, PAGE_W - MARGIN, y - 5.5, COLORS["slate_200"], 0.6)
    return y - 16.0


def draw_table(
    page: PageCanvas,
    top_y: float,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float],
    col_aligns: list[str] | None = None,
    col_fonts: list[str] | None = None,
    font_size: float = 7.4,
    header_h: float = 17.0,
    row_pad_y: float = 4.2,
    leading: float = 9.4,
    highlight_last: bool = False,
    row_bg_overrides: dict[int, tuple[float, float, float]] | None = None,
) -> float:
    """Desenha uma tabela com quebra automática de linha por célula e retorna o y inferior."""
    assert abs(sum(col_widths) - CONTENT_W) < 1.5, f"Soma col_widths={sum(col_widths)} != {CONTENT_W}"
    aligns = col_aligns or ["left"] * len(headers)
    fonts = col_fonts or ["F1"] * len(headers)
    x0 = MARGIN

    # Cabeçalho
    page.rect(x0, top_y - header_h, CONTENT_W, header_h, fill=COLORS["navy"])
    cx = x0
    for idx, (hdr, cw, al) in enumerate(zip(headers, col_widths, aligns)):
        tx = cx + 4.5 if al == "left" else (cx + cw / 2.0 if al == "center" else cx + cw - 4.5)
        page.text(tx, top_y - header_h + 5.6, hdr, font="F2", size=font_size, color=COLORS["white"], align=al)
        cx += cw

    cur_y = top_y - header_h
    for r_idx, row in enumerate(rows):
        is_last = highlight_last and (r_idx == len(rows) - 1)
        wrapped_cells: list[list[str]] = []
        max_lines = 1
        for c_idx, (val, cw) in enumerate(zip(row, col_widths)):
            f = "F2" if is_last else fonts[c_idx]
            lines = wrap_text(val, f, font_size, cw - 8.5)
            wrapped_cells.append(lines)
            max_lines = max(max_lines, len(lines))

        row_h = max_lines * leading + 2.0 * row_pad_y
        if row_bg_overrides and r_idx in row_bg_overrides:
            bg = row_bg_overrides[r_idx]
        elif is_last:
            bg = COLORS["slate_100"]
        else:
            bg = COLORS["white"] if r_idx % 2 == 0 else COLORS["slate_50"]

        page.rect(x0, cur_y - row_h, CONTENT_W, row_h, fill=bg)
        page.line(x0, cur_y - row_h, x0 + CONTENT_W, cur_y - row_h, COLORS["slate_200"], 0.5)

        cx = x0
        for c_idx, (lines, cw, al) in enumerate(zip(wrapped_cells, col_widths, aligns)):
            f = "F2" if is_last else fonts[c_idx]
            col_color = COLORS["navy"] if is_last else COLORS["slate_900"]
            if not is_last and f in ("F3", "F4"):
                col_color = COLORS["slate_700"]
            if not is_last and row[c_idx] in ("Sim (P1)", "Sim", "Crítica (suporte à vida)"):
                col_color = COLORS["rose_600"]
                f = "F2"
            ty = cur_y - row_pad_y - font_size + 0.8
            for line in lines:
                tx = cx + 4.5 if al == "left" else (cx + cw / 2.0 if al == "center" else cx + cw - 4.5)
                page.text(tx, ty, line, font=f, size=font_size, color=col_color, align=al)
                ty -= leading
            cx += cw
        cur_y -= row_h

    page.rect(x0, cur_y, CONTENT_W, top_y - cur_y, stroke=COLORS["slate_300"], line_width=0.6)
    return cur_y


def draw_callout(
    page: PageCanvas,
    x: float,
    top_y: float,
    w: float,
    title: str,
    body: str,
    bg: tuple[float, float, float],
    accent: tuple[float, float, float],
    title_size: float = 8.2,
    body_size: float = 7.7,
    leading: float = 10.6,
) -> float:
    lines = wrap_text(body, "F1", body_size, w - 20.0)
    h = 19.0 + len(lines) * leading + 7.0
    page.rounded_rect(x, top_y - h, w, h, r=4.0, fill=bg, stroke=accent, line_width=0.7)
    page.rect(x, top_y - h, 3.5, h, fill=accent)
    page.text(x + 10.5, top_y - 13.0, title, font="F2", size=title_size, color=accent)
    ty = top_y - 25.0
    for line in lines:
        if line:
            page.text(x + 10.5, ty, line, font="F1", size=body_size, color=COLORS["slate_900"])
        ty -= leading
    return top_y - h


# =============================================================================
# Páginas do documento (5 páginas A4 retrato)
# =============================================================================


def build_page_1(total_pages: int) -> PageCanvas:
    p = PageCanvas()

    # Cabeçalho principal (estilo rede_colonia.pdf)
    banner_h = 84.0
    p.rect(0, PAGE_H - banner_h, PAGE_W, banner_h, fill=COLORS["navy"])
    p.rect(0, PAGE_H - banner_h - 3.0, PAGE_W, 3.0, fill=COLORS["cyan"])

    p.text(MARGIN, PAGE_H - 24.0, "AURORA SIGER — Documentação Técnica Complementar", font="F2", size=14.0, color=COLORS["white"])
    p.text(
        MARGIN,
        PAGE_H - 39.5,
        f"{NOME_OFICIAL_SIGIC} (SIGIC)",
        font="F2",
        size=8.4,
        color=COLORS["cyan"],
    )
    p.text(
        MARGIN,
        PAGE_H - 53.0,
        f"FIAP PBL Fase 4 · Grupo 34 · Modelagem de Perdas, Cenários Integrados e ESG · Base main {MAIN_COMMIT_REF}",
        font="F1",
        size=7.4,
        color=COLORS["slate_300"],
    )

    # 4 KPI chips na faixa inferior do banner
    kpis = [
        ("8 Módulos", "4 essenciais (P1 = 50 kWh)"),
        ("80,0 kWh", "Demanda nominal / intervalo"),
        ("7,68 kWh", "Perda ótima nom. (-4,0%)"),
        ("4 Pontes", "Críticas na malha (14 km)"),
    ]
    chip_gap = 7.0
    chip_w = (CONTENT_W - 3.0 * chip_gap) / 4.0
    chip_y = PAGE_H - banner_h + 4.5
    for idx, (big, sub) in enumerate(kpis):
        cx = MARGIN + idx * (chip_w + chip_gap)
        p.rounded_rect(cx, chip_y, chip_w, 22.0, r=3.5, fill=COLORS["slate_900"], stroke=COLORS["slate_700"], line_width=0.6)
        p.text(cx + 7.0, chip_y + 12.2, big, font="F2", size=8.3, color=COLORS["white"])
        p.text(cx + 7.0, chip_y + 3.5, sub, font="F1", size=6.3, color=COLORS["slate_300"])

    y = PAGE_H - banner_h - 14.0

    # Aviso de escopo didático
    y = draw_callout(
        p,
        MARGIN,
        y,
        CONTENT_W,
        "ESCOPO DIDÁTICO, INTEGRIDADE DE UNIDADES E ARTEFATOS SEPARADOS",
        (
            "Todos os valores de consumo (kWh/intervalo), capacidade de armazenamento (kWh), distâncias (km) e "
            "coeficientes de perda (1/kWh) são sintéticos e didáticos, construídos para demonstrar algoritmos de grafos, "
            "otimização convexa e governança em smart grid; não representam medições físicas reais. O mapa topológico "
            "ponderado é entregue separadamente em rede_colonia.pdf e o código executável em codigo_fonte.py + "
            "arquivos_auxiliares/ (Python 3.11+, biblioteca padrão). Este documento não contém dados pessoais nem URL de vídeo."
        ),
        bg=COLORS["sky_50"],
        accent=COLORS["sky_600"],
        body_size=7.4,
        leading=10.0,
    )
    y -= 12.0

    # Seção 1: Estruturas de Dados e Contratos
    y = draw_section_title(p, y, "1. Estruturas de Dados, Contratos e Separação de Indicadores", "arquivos_auxiliares/dados.py")

    col_gap = 10.0
    half_w = (CONTENT_W - col_gap) / 2.0
    card_h = 138.0
    # Card esquerdo: Estruturas
    p.rounded_rect(MARGIN, y - card_h, half_w, card_h, r=4.5, fill=COLORS["slate_50"], stroke=COLORS["slate_200"], line_width=0.7)
    p.text(MARGIN + 9.0, y - 13.5, "Representação da Rede (Fonte Única)", font="F2", size=8.2, color=COLORS["navy"])
    bullets_l = [
        "• MODULOS (dict por ID fixo): consulta O(1) para nome, consumo_kwh, prioridade (menor = primeiro), capacidade_kwh, comunicacao, status e essencial.",
        "• ARESTAS (lista de tuplas imutáveis): pares não dirigidos (u, v, distancia_km) com pesos finitos e não negativos; 8 ligações somando 14,0 km.",
        "• construir_grafo(): deriva lista de adjacência simétrica dict[str, dict[str, float]] para BFS, DFS e Dijkstra sem mutar os dados originais.",
        "• matriz_adjacencia(): gera matriz 8x8 em ordem alfabética (0 na diagonal, None para ausência de conexão).",
    ]
    ty = y - 25.5
    for b in bullets_l:
        ty = p.text_block(MARGIN + 9.0, ty, b, half_w - 16.0, font="F1", size=7.1, leading=9.2, color=COLORS["slate_700"]) - 2.0

    # Card direito: Separação de indicadores + saídas de conectividade
    rx = MARGIN + half_w + col_gap
    p.rounded_rect(rx, y - card_h, half_w, card_h, r=4.5, fill=COLORS["amber_50"], stroke=COLORS["amber_600"], line_width=0.7)
    p.text(rx + 9.0, y - 13.5, "Menor Distância (km) != Menor Perda (kWh)", font="F2", size=8.2, color=COLORS["amber_600"])
    bullets_r = [
        "• Dijkstra (rotas.py) minimiza exclusivamente a soma de distâncias em km: Rota A (armazenamento -> controle -> medico) mede 3,0 km; Rota B (via habitat) mede 5,0 km.",
        "• otimizar_perdas (energia.py) minimiza perdas quadráticas em kWh dividindo a carga entre rotas independentes; coeficientes em 1/kWh não derivam da distância.",
        "• BFS/DFS (exploracao.py) inspecionam alcançabilidade sem usar pesos; conexoes_criticas() testa a retirada individual de cada aresta em cópia isolada.",
        "• Simulações de falha ou manutenção removem arestas apenas em cópia, mantendo a malha nominal intacta.",
    ]
    ty = y - 25.5
    for b in bullets_r:
        ty = p.text_block(rx + 9.0, ty, b, half_w - 16.0, font="F1", size=7.1, leading=9.2, color=COLORS["slate_900"]) - 2.0

    y -= card_h + 14.0

    # Seção 2: Inventário Nominal dos 8 Módulos
    y = draw_section_title(p, y, "2. Inventário Nominal da Colônia Aurora Siger", "Correspondência exata com rede_colonia.pdf e dados.py")

    mod_headers = ["ID (fixo)", "Módulo", "Consumo", "Capac.", "Prio.", "Essenc.", "Grau", "Papel Operacional"]
    mod_widths = [69.0, 88.0, 45.0, 44.0, 29.0, 38.0, 26.0, CONTENT_W - (69 + 88 + 45 + 44 + 29 + 38 + 26)]
    mod_aligns = ["left", "left", "right", "right", "center", "center", "center", "left"]
    mod_fonts = ["F3", "F2", "F1", "F1", "F2", "F1", "F1", "F1"]
    mod_rows = [
        ["controle", "Controle", "8,0 kWh", "3,0 kWh", "P1", "Sim", "4", "Telemetria, proteção e articulação (oxigenio/comun.)"],
        ["habitat", "Habitação", "18,0 kWh", "5,0 kWh", "P1", "Sim", "3", "Abrigo coletivo, pressurização e controle térmico"],
        ["medico", "Suporte médico", "9,0 kWh", "4,0 kWh", "P1", "Sim", "2", "Equipamentos vitais e atendimento de emergência"],
        ["oxigenio", "Produção de oxigênio", "15,0 kWh", "4,0 kWh", "P1", "Sim", "1", "Atmosfera respirável; depende da ponte controle-oxigenio"],
        ["armazenamento", "Armazenamento de energia", "2,0 kWh", "150,0 kWh", "P2", "Não", "2", "Banco central de baterias e despacho para o anel"],
        ["comunicacao", "Comunicação", "6,0 kWh", "2,0 kWh", "P2", "Não", "1", "Coordenação de incidentes; depende de comunicacao-controle"],
        ["agricultura", "Agricultura", "12,0 kWh", "2,0 kWh", "P3", "Não", "2", "Segurança alimentar; ponte intermediária para laboratorio"],
        ["laboratorio", "Laboratório", "10,0 kWh", "2,0 kWh", "P4", "Não", "1", "Pesquisa científica; primeira carga adiável em déficit"],
        ["Total (8)", "4 essenciais (P1 = 50 kWh)", "80,0 kWh", "172,0 kWh", "P1-P4", "4 / 8", "16", "Todos ativos (comunicacao=True); 150 central + 22 locais"],
    ]
    y = draw_table(
        p,
        y,
        mod_headers,
        mod_rows,
        mod_widths,
        col_aligns=mod_aligns,
        col_fonts=mod_fonts,
        font_size=7.0,
        header_h=16.5,
        row_pad_y=3.5,
        leading=8.8,
        highlight_last=True,
    )
    y -= 11.0

    # Quadro resumo de conectividade real (saida-candidata.txt, opção 3)
    box_h = 84.0
    p.rounded_rect(MARGIN, y - box_h, CONTENT_W, box_h, r=4.5, fill=COLORS["slate_50"], stroke=COLORS["slate_300"], line_width=0.7)
    p.text(MARGIN + 10.0, y - 13.0, "Evidência Real de Conectividade (codigo_fonte.py · opção 3 · origem armazenamento)", font="F2", size=8.0, color=COLORS["navy"])
    p.text(
        MARGIN + 10.0,
        y - 25.0,
        "BFS: armazenamento -> controle -> habitat -> comunicacao -> medico -> oxigenio -> agricultura -> laboratorio",
        font="F3",
        size=6.8,
        color=COLORS["slate_700"],
    )
    p.text(
        MARGIN + 10.0,
        y - 36.0,
        "DFS: armazenamento -> controle -> comunicacao -> medico -> habitat -> agricultura -> laboratorio -> oxigenio",
        font="F3",
        size=6.8,
        color=COLORS["slate_700"],
    )
    p.line(MARGIN + 10.0, y - 43.0, MARGIN + CONTENT_W - 10.0, y - 43.0, COLORS["slate_200"], 0.5)
    p.text(
        MARGIN + 10.0,
        y - 54.0,
        "4 Conexões Críticas (pontes detectadas): controle-oxigenio (2 km, isola oxigenio [ESSENCIAL]) · comunicacao-controle (1 km, isola comunicacao) ·",
        font="F1",
        size=7.2,
        color=COLORS["slate_900"],
    )
    p.text(
        MARGIN + 10.0,
        y - 64.5,
        "agricultura-habitat (2 km, isola agricultura e laboratorio) · agricultura-laboratorio (1 km, isola laboratorio).",
        font="F1",
        size=7.2,
        color=COLORS["slate_900"],
    )
    p.text(
        MARGIN + 10.0,
        y - 76.0,
        "Anel redundante (sem pontes): armazenamento-controle-medico-habitat (8 km), garantindo 2 rotas disjuntas de armazenamento até medico.",
        font="F2",
        size=7.2,
        color=COLORS["sky_600"],
    )

    draw_footer(p, 1, total_pages)
    return p


def draw_loss_curve_chart(page: PageCanvas, x: float, top_y: float, w: float, h: float) -> float:
    """Desenha gráfico vetorial da curva L(x) = 0,002x² + 0,003(80-x)² no caso integrado (D = 80 kWh)."""
    bottom_y = top_y - h
    page.rounded_rect(x, bottom_y, w, h, r=5.0, fill=COLORS["white"], stroke=COLORS["slate_300"], line_width=0.8)

    # Título do gráfico
    page.text(
        x + 12.0,
        top_y - 14.5,
        "Gráfico 1 — Curva de Perda Energética L(x) no Caso Integrado (D = 80,0 kWh; a = 0,002/kWh; b = 0,003/kWh)",
        font="F2",
        size=8.2,
        color=COLORS["navy"],
    )
    page.text(
        x + 12.0,
        top_y - 25.0,
        "Eixo horizontal: energia x alocada na Rota A (kWh). Restante (80 - x) segue pela Rota B. Mínimo global em x* = 48,0 kWh (L = 7,68 kWh).",
        font="F1",
        size=7.0,
        color=COLORS["slate_500"],
    )

    # Área de plotagem
    px0 = x + 46.0
    py0 = bottom_y + 30.0
    pw = w - 70.0
    ph = h - 68.0

    x_min, x_max = 0.0, 80.0
    y_min, y_max = 0.0, 22.0

    def map_x(val: float) -> float:
        return px0 + (val - x_min) / (x_max - x_min) * pw

    def map_y(val: float) -> float:
        return py0 + (val - y_min) / (y_max - y_min) * ph

    # Grade horizontal (kWh de perda)
    for yv in (0, 5, 10, 15, 20):
        gy = map_y(yv)
        page.line(px0, gy, px0 + pw, gy, COLORS["slate_200"], 0.5, dash=(2.5, 2.5) if yv > 0 else None)
        page.text(px0 - 6.0, gy - 2.5, f"{yv}", font="F1", size=7.0, color=COLORS["slate_600"], align="right")

    # Grade vertical (x em kWh)
    for xv in (0, 16, 32, 40, 48, 64, 80):
        gx = map_x(xv)
        page.line(gx, py0, gx, py0 + ph, COLORS["slate_200"], 0.5, dash=(2.5, 2.5) if xv > 0 else None)
        lbl_col = COLORS["green_600"] if xv == 48 else (COLORS["amber_600"] if xv == 40 else COLORS["slate_600"])
        lbl_font = "F2" if xv in (40, 48) else "F1"
        page.text(gx, py0 - 11.5, f"{xv}", font=lbl_font, size=7.0, color=lbl_col, align="center")

    # Eixos principais
    page.line(px0, py0, px0 + pw, py0, COLORS["slate_700"], 0.9)
    page.line(px0, py0, px0, py0 + ph, COLORS["slate_700"], 0.9)

    # Rótulos dos eixos
    page.text(px0 + pw / 2.0, bottom_y + 7.0, "Energia enviada pela Rota A: x (kWh)   [Rota B recebe 80 - x]", font="F2", size=7.2, color=COLORS["slate_700"], align="center")
    page.text(x + 8.0, py0 + ph + 3.0, "L(x) [kWh]", font="F2", size=7.0, color=COLORS["slate_700"])

    # Linha vertical tracejada no mínimo global x* = 48
    opt_x, opt_y = map_x(48.0), map_y(7.68)
    page.line(opt_x, py0, opt_x, opt_y, COLORS["green_600"], 0.9, dash=(3.0, 2.0))
    page.line(px0, opt_y, opt_x, opt_y, COLORS["green_600"], 0.7, dash=(3.0, 2.0))

    # Curva suave L(x) = 0,002x² + 0,003(80-x)²
    pts: list[tuple[float, float]] = []
    steps = 80
    for i in range(steps + 1):
        xv = x_min + (x_max - x_min) * (i / steps)
        yv = 0.002 * xv * xv + 0.003 * (80.0 - xv) ** 2
        pts.append((map_x(xv), map_y(yv)))
    page.polyline(pts, COLORS["blue_600"], width=2.0)

    # Pontos destacados (sem sobreposição de rótulos!)
    markers = [
        (0.0, 19.20, COLORS["rose_600"], "Falha (x=0): 19,20 kWh", "100% Rota B (efic. 76%)", 10.0, 4.5, "left"),
        (40.0, 8.00, COLORS["amber_600"], "Ref. 50/50 (x=40): 8,00 kWh", "40/40 kWh (efic. 90,0%)", -10.0, 24.0, "right"),
        (48.0, 7.68, COLORS["green_600"], "Ótimo (x*=48): 7,68 kWh", "48/32 kWh (-0,32 kWh / -4%)", 10.0, -24.0, "left"),
        (80.0, 12.80, COLORS["sky_600"], "100% Rota A (x=80): 12,80 kWh", "Só menor km (+5,12 kWh)", -8.0, 14.0, "right"),
    ]
    for xv, yv, col, l1, l2, dx, dy, al in markers:
        mx, my = map_x(xv), map_y(yv)
        # Linha guia quando rótulo está deslocado
        if abs(dx) > 9.0 or abs(dy) > 9.0:
            page.line(mx, my, mx + dx * 0.75, my + dy * 0.75, col, 0.7)
        page.circle(mx, my, 3.6, fill=col, stroke=COLORS["white"], line_width=1.0)
        tx = mx + dx
        ty = my + dy
        page.text(tx, ty + 3.0, l1, font="F2", size=7.0, color=col, align=al)
        page.text(tx, ty - 5.5, l2, font="F1", size=6.5, color=COLORS["slate_600"], align=al)

    return bottom_y


def build_page_2(total_pages: int) -> PageCanvas:
    p = PageCanvas()
    y = draw_slim_header(
        p,
        "Modelagem Matemática de Perdas Energéticas",
        "Formulação quadrática, derivadas de 1ª e 2ª ordem, capacidades, curva L(x) e limites do modelo (arquivos_auxiliares/energia.py)",
    )

    y = draw_section_title(p, y, "3. Função de Perda, Derivada Analítica e Condição de Mínimo Global", "L(x) = a·x² + b·(D - x)²")

    # Quadro matemático destacado (2 colunas dentro de um painel)
    math_h = 152.0
    p.rounded_rect(MARGIN, y - math_h, CONTENT_W, math_h, r=5.0, fill=COLORS["slate_50"], stroke=COLORS["navy"], line_width=0.9)
    p.rect(MARGIN, y - 22.0, CONTENT_W, 22.0, fill=COLORS["navy"])
    p.text(MARGIN + 10.0, y - 14.5, "FORMULAÇÃO ANALÍTICA IMPLEMENTADA EM otimizar_perdas(demanda_kwh, coef_a, coef_b, cap_a, cap_b)", font="F2", size=7.8, color=COLORS["white"])

    # Sub-blocos de equações
    mid_x = MARGIN + CONTENT_W * 0.545
    p.line(mid_x, y - 28.0, mid_x, y - math_h + 8.0, COLORS["slate_200"], 0.7)

    # Esquerda: Equações passo a passo
    lx = MARGIN + 9.0
    ey = y - 36.0
    eq_rows = [
        ("Função objetivo (kWh):", "L(x) = a·x² + b·(D - x)²", COLORS["navy"]),
        ("Domínio viável (kWh):", "max(0, D - C_B) <= x <= min(D, C_A)", COLORS["slate_700"]),
        ("1ª derivada:", "L'(x) = 2ax - 2b(D - x) = 2(a+b)x - 2bD", COLORS["blue_600"]),
        ("Condição L'(x*) = 0:", "x* = b·D / (a + b)   (para a + b > 0)", COLORS["green_600"]),
        ("2ª derivada:", "L''(x) = 2(a + b) >= 0  (convexa)", COLORS["green_600"]),
        ("Economia sobre 50/50:", "(L(D/2) - L(x*)) / L(D/2) = (a-b)²/(a+b)²", COLORS["amber_600"]),
    ]
    for lbl, eq, col in eq_rows:
        p.text(lx, ey, lbl, font="F2", size=7.0, color=COLORS["slate_600"])
        p.text(lx + 86.0, ey, eq, font="F4", size=6.7, color=col)
        ey -= 18.2

    # Direita: Parâmetros da Aurora Siger e casos de contorno
    rx = mid_x + 10.0
    rw = MARGIN + CONTENT_W - rx - 8.0
    ry = y - 36.0
    p.text(rx, ry, "Parâmetros sintéticos na Aurora Siger (cenarios.py):", font="F2", size=7.6, color=COLORS["navy"])
    ry -= 12.0
    notes_r = [
        "• Rota A: armazenamento -> controle -> medico (3 km), a = 0,002 /kWh.",
        "• Rota B: armazenamento -> habitat -> medico (5 km), b = 0,003 /kWh.",
        "• Proporção ótima sem gargalo: x* = (0,003 / 0,005)·D = 0,60·D na Rota A e 0,40·D na Rota B; L''(x) = 0,010 > 0.",
        "• Economia relativa fixa sem gargalo: (0,001 / 0,005)² = 1/25 = 4,0% sobre a divisão de referência 50/50 (D/2 em cada rota).",
        "• Restrição de capacidade: o algoritmo avalia os extremos viáveis e x* (se interno); se inferior > superior, lança ValueError. Se a = b = 0, adota-se a referência.",
    ]
    for item in notes_r:
        ry = p.text_block(rx, ry, item, rw, font="F1", size=7.1, leading=9.3, color=COLORS["slate_700"]) - 2.2

    y -= math_h + 13.0

    # Gráfico vetorial da curva L(x) para D = 80 kWh
    y = draw_loss_curve_chart(p, MARGIN, y, CONTENT_W, 206.0)
    y -= 14.0

    # Seção 4: Verificação numérica comparativa (D=80 integrado vs D=100 didático vs extrapolação)
    y = draw_section_title(p, y, "4. Verificação Numérica: Caso Integrado vs. Exemplo Didático (#5) e Extrapolação", "Separação explícita de D")

    cmp_headers = ["Caso analisado", "D (kWh)", "C_A / C_B", "x_A / x_B (kWh)", "L_ref (kWh)", "L_ót (kWh)", "Economia", "Observação técnica"]
    cmp_widths = [95.0, 38.0, 50.0, 62.0, 48.0, 48.0, 46.0, CONTENT_W - (95 + 38 + 50 + 62 + 48 + 48 + 46)]
    cmp_aligns = ["left", "right", "center", "center", "right", "right", "right", "left"]
    cmp_fonts = ["F2", "F1", "F1", "F1", "F1", "F2", "F1", "F1"]
    cmp_rows = [
        ["Integrado Nominal", "80,0", "80 / 80", "48,0 / 32,0", "8,00", "7,68", "0,32 (4%)", "Caso real da execução (menu opção 5)"],
        ["Integrado Falha (A fora)", "80,0", "0 / 80", "0,0 / 80,0", "19,20", "19,20", "0,00 (0%)", "Concentração na Rota B (+150% perda)"],
        ["Integrado Escassez", "35,0", "35 / 35", "21,0 / 14,0", "1,53125", "1,47", "0,06125", "Calculado sobre 35 kWh alocados (P1)"],
        ["Exemplo didático #5", "100,0", "100 / 100", "60,0 / 40,0", "12,50", "12,00", "0,50 (4%)", "Exemplo unitário separado dos 80 kWh"],
        ["Gargalo de capacidade", "100,0", "40 / 100", "40,0 / 60,0", "14,00", "14,00", "0,00 (0%)", "x*=60 inviável; mínimo no extremo x=40"],
        ["Extrapolação (L > D)", "1.000,0", "1000/1000", "600,0 / 400,0", "1.250,00", "1.200,00", "50,00", "Prova limite físico: L > D fora da faixa"],
    ]
    y = draw_table(
        p,
        y,
        cmp_headers,
        cmp_rows,
        cmp_widths,
        col_aligns=cmp_aligns,
        col_fonts=cmp_fonts,
        font_size=6.85,
        header_h=16.5,
        row_pad_y=3.5,
        leading=8.8,
        row_bg_overrides={0: COLORS["green_50"], 1: COLORS["rose_50"], 2: COLORS["amber_50"]},
    )
    y -= 12.0

    # Quadro de hipóteses e ressalvas matemáticas (alinhado à conferência independente)
    y = draw_callout(
        p,
        MARGIN,
        y,
        CONTENT_W,
        "HIPÓTESES E LIMITES DO MODELO DE PERDAS (TRANSPARÊNCIA METODOLÓGICA)",
        (
            "1) Coeficientes hipotéticos: a = 0,002/kWh e b = 0,003/kWh são parâmetros sintéticos para demonstrar otimização "
            "convexa, não impedâncias medidas nem função automática de km.  "
            "2) Alocação vs. perda no simulador: simular() prioriza cargas pelo saldo de energia disponível e depois estima L(x) "
            "sobre a energia já alocada (D_aloc), sem descontar L do saldo de priorização; assim, 'módulos atendidos' indica "
            "alocação integral no simulador.  "
            "3) Faixa fisicamente coerente: a energia líquida (D - L) e a eficiência ((D - L)/D) são ilustrativas; como o modelo "
            "não impõe L <= D, extrapolações elevadas (ex.: D = 1.000 kWh -> L = 1.200 kWh) excedem o limite físico.  "
            "4) Independência de rotas: o modelo assume duas rotas disjuntas sem trechos compartilhados nem fluxo AC/DC real."
        ),
        bg=COLORS["amber_50"],
        accent=COLORS["amber_600"],
        body_size=7.3,
        leading=9.9,
    )

    draw_footer(p, 2, total_pages)
    return p


def draw_scenario_charts(page: PageCanvas, x: float, top_y: float, w: float, h: float) -> float:
    """Desenha 2 gráficos lado a lado: (esq) Perdas por cenário; (dir) Pilha de carga 80 kWh vs Escassez 40 kWh."""
    bottom_y = top_y - h
    gap = 10.0
    lw = (w - gap) * 0.50
    rw = w - gap - lw

    # --- Painel esquerdo: Perda Otimizada vs Referência (kWh) ---
    page.rounded_rect(x, bottom_y, lw, h, r=4.5, fill=COLORS["white"], stroke=COLORS["slate_300"], line_width=0.7)
    page.text(x + 9.0, top_y - 13.0, "Gráfico 2A — Perdas Estimadas por Cenário (kWh)", font="F2", size=7.8, color=COLORS["navy"])
    page.text(x + 9.0, top_y - 22.5, "Referência 50/50 vs. Otimizado", font="F1", size=6.6, color=COLORS["slate_500"])

    # Legenda compacta à direita sem sobreposição
    page.rect(x + lw - 96.0, top_y - 23.5, 6.5, 5.5, fill=COLORS["slate_300"])
    page.text(x + lw - 87.0, top_y - 22.7, "Ref.", font="F1", size=6.4, color=COLORS["slate_600"])
    page.rect(x + lw - 62.0, top_y - 23.5, 6.5, 5.5, fill=COLORS["green_600"])
    page.text(x + lw - 53.0, top_y - 22.7, "Otimizado", font="F1", size=6.4, color=COLORS["slate_600"])

    px0 = x + 32.0
    py0 = bottom_y + 26.0
    pw = lw - 44.0
    ph = h - 62.0
    y_max = 22.0

    for yv in (0, 5, 10, 15, 20):
        gy = py0 + (yv / y_max) * ph
        page.line(px0, gy, px0 + pw, gy, COLORS["slate_200"], 0.45, dash=(2.0, 2.0) if yv > 0 else None)
        page.text(px0 - 5.0, gy - 2.3, str(yv), font="F1", size=6.6, color=COLORS["slate_600"], align="right")
    page.line(px0, py0, px0 + pw, py0, COLORS["slate_700"], 0.8)

    groups = [
        ("Nominal\n(D=80)", 8.00, 7.68, COLORS["green_600"]),
        ("Falha A\n(D=80)", 19.20, 19.20, COLORS["rose_600"]),
        ("Escassez\n(D=35)", 1.53125, 1.47, COLORS["amber_600"]),
    ]
    slot_w = pw / len(groups)
    bar_w = 18.0
    for idx, (label, v_ref, v_opt, col_opt) in enumerate(groups):
        center = px0 + (idx + 0.5) * slot_w
        h_ref = (v_ref / y_max) * ph
        h_opt = (v_opt / y_max) * ph
        # Barra referência
        page.rect(center - bar_w - 2.0, py0, bar_w, h_ref, fill=COLORS["slate_300"])
        page.text(center - bar_w / 2.0 - 2.0, py0 + h_ref + 3.0, f"{v_ref:.2f}".replace(".", ","), font="F1", size=6.3, color=COLORS["slate_600"], align="center")
        # Barra otimizada
        page.rect(center + 2.0, py0, bar_w, h_opt, fill=col_opt)
        page.text(center + bar_w / 2.0 + 2.0, py0 + h_opt + 3.0, f"{v_opt:.2f}".replace(".", ","), font="F2", size=6.4, color=col_opt, align="center")
        # Rótulo do grupo
        for l_idx, part in enumerate(label.split("\n")):
            page.text(center, py0 - 9.5 - l_idx * 8.0, part, font="F2" if l_idx == 0 else "F1", size=6.5, color=COLORS["slate_700"], align="center")

    # --- Painel direito: Demanda Nominal (80 kWh) vs Alocação na Escassez (40 kWh) ---
    rx = x + lw + gap
    page.rounded_rect(rx, bottom_y, rw, h, r=4.5, fill=COLORS["white"], stroke=COLORS["slate_300"], line_width=0.7)
    page.text(rx + 9.0, top_y - 13.0, "Gráfico 2B — Priorização na Escassez (40 vs. 80 kWh)", font="F2", size=7.8, color=COLORS["navy"])
    page.text(rx + 9.0, top_y - 22.5, "P1 (50 kWh) exige intervenção quando saldo (5 kWh) < oxigenio (15 kWh)", font="F1", size=6.5, color=COLORS["slate_500"])

    bx = rx + 12.0
    bw = rw - 24.0
    scale = bw / 80.0

    # Barra 1: Demanda Nominal (80 kWh)
    b1_y = top_y - 54.0
    bar_h = 20.0
    page.text(bx, b1_y + bar_h + 4.0, "Demanda nominal total: 80,0 kWh (P1=50 · P2=8 · P3=12 · P4=10)", font="F2", size=6.8, color=COLORS["slate_700"])
    segs_nom = [
        (8.0, "contr. 8", COLORS["rose_600"]),
        (18.0, "habitat 18", (0.78, 0.13, 0.13)),
        (9.0, "med 9", (0.90, 0.25, 0.25)),
        (15.0, "oxig. 15", (0.65, 0.09, 0.09)),
        (8.0, "P2:8", COLORS["amber_600"]),
        (12.0, "P3:12", COLORS["sky_600"]),
        (10.0, "P4:10", COLORS["slate_500"]),
    ]
    cx = bx
    for val, lbl, col in segs_nom:
        sw = val * scale
        page.rect(cx, b1_y, sw, bar_h, fill=col, stroke=COLORS["white"], line_width=0.6)
        if sw >= 20.0:
            page.text(cx + sw / 2.0, b1_y + 7.2, lbl, font="F2", size=5.7, color=COLORS["white"], align="center")
        cx += sw

    # Barra 2: Escassez (40 kWh disponíveis)
    b2_y = top_y - 98.0
    page.text(bx, b2_y + bar_h + 4.0, "Escassez (40,0 kWh disponíveis): 35,0 kWh alocados + 5,0 kWh de sobra", font="F2", size=6.8, color=COLORS["slate_700"])
    segs_esc = [
        (8.0, "contr. 8", COLORS["green_600"]),
        (18.0, "habitat 18", (0.07, 0.54, 0.25)),
        (9.0, "med 9", (0.14, 0.70, 0.35)),
        (5.0, "5*", COLORS["amber_100"]),
    ]
    cx = bx
    for val, lbl, col in segs_esc:
        sw = val * scale
        txt_col = COLORS["amber_600"] if lbl == "5*" else COLORS["white"]
        page.rect(cx, b2_y, sw, bar_h, fill=col, stroke=COLORS["white"], line_width=0.6)
        page.text(cx + sw / 2.0, b2_y + 7.2, lbl, font="F2", size=5.8, color=txt_col, align="center")
        cx += sw
    # Parte não coberta (40..80 kWh)
    page.rect(bx + 40.0 * scale, b2_y, 40.0 * scale, bar_h, fill=COLORS["rose_50"], stroke=COLORS["rose_600"], line_width=0.6)
    page.text(bx + 60.0 * scale, b2_y + 7.2, "Sem cobertura: oxig. (15) + P2-P4 (30)", font="F2", size=6.0, color=COLORS["rose_600"], align="center")

    # Linha vertical discreta apenas sobre a barra 2 e abaixo dela (sem cruzar títulos)
    x40 = bx + 40.0 * scale
    x50 = bx + 50.0 * scale
    page.line(x40, b2_y - 6.0, x40, b2_y + bar_h + 1.0, COLORS["amber_600"], 0.85, dash=(2.5, 2.0))
    page.line(x50, b2_y - 6.0, x50, b2_y + bar_h + 1.0, COLORS["rose_600"], 0.85, dash=(2.5, 2.0))
    page.text(x40 - 3.0, b2_y - 14.0, "Disp: 40 kWh", font="F2", size=6.2, color=COLORS["amber_600"], align="right")
    page.text(x50 + 3.0, b2_y - 14.0, "P1: 50 kWh", font="F2", size=6.2, color=COLORS["rose_600"], align="left")

    # Nota de rodapé do gráfico 2B
    page.text_block(
        bx,
        b2_y - 26.0,
        "*5 kWh remanescentes não atendem oxigenio (demanda indivisível de 15 kWh). Com déficit essencial ativo, P2-P4 ficam suspensas por prioridade.",
        bw,
        font="F1",
        size=6.5,
        leading=8.6,
        color=COLORS["slate_600"],
    )

    return bottom_y


def build_page_3(total_pages: int) -> PageCanvas:
    p = PageCanvas()
    y = draw_slim_header(
        p,
        "Casos Integrados Reais: Nominal, Falha e Escassez",
        "Resultados observados em python3 codigo_fonte.py (opção 5) e reprodução exata de saida-candidata.txt",
    )

    y = draw_section_title(p, y, "5. Quadro Consolidado dos 3 Cenários Oficiais do Menu SIGIC", "arquivos_auxiliares/cenarios.py")

    sc_headers = [
        "Cenário (opção 5)",
        "Disp.",
        "Dem.",
        "Aloc.",
        "Rota médica (km)",
        "A / B (kWh)",
        "L_ref -> L_ót",
        "Efic. ilust.",
        "Atend. / Imp.",
    ]
    sc_widths = [82.0, 32.0, 32.0, 32.0, 124.0, 48.0, 68.0, 52.0, CONTENT_W - (82 + 32 + 32 + 32 + 124 + 48 + 68 + 52)]
    sc_aligns = ["left", "right", "right", "right", "left", "center", "center", "center", "center"]
    sc_fonts = ["F2", "F1", "F1", "F2", "F3", "F1", "F2", "F1", "F1"]
    sc_rows = [
        [
            "Nominal\n(Operação nominal)",
            "150,0",
            "80,0",
            "80,0",
            "armazenamento -> controle\n-> medico (3,0 km · A)",
            "48,0 / 32,0",
            "8,00 -> 7,68\n(-0,32 kWh)",
            "90,0% ->\n90,4%",
            "8 / 0\n(0 alertas)",
        ],
        [
            "Falha padrão\n(controle-medico)",
            "150,0",
            "80,0",
            "80,0",
            "armazenamento -> habitat\n-> medico (5,0 km · B)",
            "0,0 / 80,0",
            "19,20 -> 19,20\n(0,00 kWh)",
            "76,0% ->\n76,0%",
            "8 / 0\n(2 alertas)",
        ],
        [
            "Escassez padrão\n(40 kWh disp.)",
            "40,0",
            "80,0",
            "35,0",
            "armazenamento -> controle\n-> medico (3,0 km · A)",
            "21,0 / 14,0",
            "1,53125 -> 1,47\n(-0,06125)",
            "95,625% ->\n95,8%",
            "3 / 5\n(3 alertas)",
        ],
    ]
    y = draw_table(
        p,
        y,
        sc_headers,
        sc_rows,
        sc_widths,
        col_aligns=sc_aligns,
        col_fonts=sc_fonts,
        font_size=6.7,
        header_h=16.5,
        row_pad_y=4.0,
        leading=8.7,
        row_bg_overrides={0: COLORS["green_50"], 1: COLORS["rose_50"], 2: COLORS["amber_50"]},
    )
    y -= 11.0

    # Gráficos 2A e 2B
    y = draw_scenario_charts(p, MARGIN, y, CONTENT_W, 152.0)
    y -= 12.0

    # Detalhamento operacional e aritmético de cada cenário
    y = draw_section_title(p, y, "6. Análise Passo a Passo e Alertas Emitidos na Execução Real", "Sem mutação da rede nominal")

    cards = [
        (
            "CENÁRIO 1 — OPERAÇÃO NOMINAL (150 kWh disp. | 80 kWh alocados | 0 alertas)",
            (
                "Malha íntegra (8/8 módulos alcançáveis; modulos_sem_acesso = []). Rota mínima até suporte médico: "
                "armazenamento -> controle -> medico (3,0 km). Com rotas A e B ativas sobre D_aloc = 80,0 kWh, o mínimo "
                "analítico aloca x_A* = 48,0 kWh e x_B* = 32,0 kWh: L(48) = 0,002×48² + 0,003×32² = 4,608 + 3,072 = "
                "7,68 kWh, frente a L(40) = 8,00 kWh na divisão 50/50 (economia ilustrativa de 0,32 kWh ou 4,0%; eficiência "
                "ilustrativa sobe de 90,0% para 90,4%). Todos os 8 módulos são atendidos."
            ),
            COLORS["green_50"],
            COLORS["green_600"],
        ),
        (
            "CENÁRIO 2 — FALHA NA LIGAÇÃO controle-medico (150 kWh disp. | 80 kWh alocados | 2 alertas)",
            (
                "A aresta controle-medico é removida apenas em uma cópia do grafo. Nenhum módulo perde conectividade "
                "(modulos_sem_acesso = []) porque o anel redundante preserva o caminho alternativo armazenamento -> habitat "
                "-> medico (5,0 km, +2,0 km / +66,7% em distância). Como a Rota A fica indisponível (C_A = 0), toda a carga "
                "alocada (80,0 kWh) concentra-se na Rota B: L(0) = 0,003×80² = 19,20 kWh em ambas as estratégias (aumento "
                "de +11,52 kWh ou +150% frente ao ótimo nominal; eficiência ilustrativa cai para 76,0%). O terminal emite "
                "alertas de ativação da rota alternativa (5 km) e da perda concentrada de 19,2 kWh."
            ),
            COLORS["rose_50"],
            COLORS["rose_600"],
        ),
        (
            "CENÁRIO 3 — ESCASSEZ DE ENERGIA (40 kWh disp. | 80 kWh dem. | 35 kWh alocados | 3 alertas)",
            (
                "Com 50% da demanda nominal disponível (40,0 kWh), o simulador ordena essenciais (P1) por ID alfabético: "
                "controle (8,0) + habitat (18,0) + medico (9,0) = 35,0 kWh atendidos. O saldo remanescente de 5,0 kWh fica "
                "abaixo da demanda indivisível de 15,0 kWh de oxigenio, disparando 'ALERTA CRÍTICO: falta de cobertura "
                "energética para o módulo essencial oxigenio (demanda de 15 kWh)'. Havendo déficit essencial, as 4 cargas "
                "não essenciais (armazenamento, comunicacao, agricultura, laboratorio) ficam suspensas. Sobre D_aloc = 35,0 "
                "kWh, x_A* = 21,0 e x_B* = 14,0 kWh geram perda de 1,47 kWh vs. 1,53125 kWh na referência (-0,06125 kWh)."
            ),
            COLORS["amber_50"],
            COLORS["amber_600"],
        ),
    ]
    for title, body, bg, acc in cards:
        y = draw_callout(p, MARGIN, y, CONTENT_W, title, body, bg=bg, accent=acc, title_size=7.6, body_size=7.15, leading=9.6)
        y -= 7.5

    # Quadro de distinção: Escassez vs Isolamento Topológico (oxigenio e manutencao controle)
    y = draw_callout(
        p,
        MARGIN,
        y,
        CONTENT_W,
        "DISTINÇÃO ESSENCIAL: DÉFICIT ENERGÉTICO vs. ISOLAMENTO TOPOLÓGICO DE oxigenio",
        (
            "• Na escassez padrão (opção 5 -> escassez), oxigenio continua fisicamente conectado à rede (modulos_sem_acesso = []), "
            "mas fica sem cobertura energética porque 40 kWh não cobrem os 50 kWh do núcleo P1.  "
            "• O isolamento topológico de oxigenio é um evento distinto: ocorre na ruptura da ponte controle-oxigenio (identificada na "
            "opção 3 por conexoes_criticas e verificável em simular(..., aresta_removida=('controle', 'oxigenio')), onde "
            "modulos_sem_acesso = ['oxigenio'], D_aloc = 65 kWh e L_ót = 5,07 kWh mesmo com 150 kWh disponíveis).  "
            "• Em manutenção do nó controle (vértice de articulação), 3 módulos perdem acesso (comunicacao, controle, oxigenio; "
            "29 kWh), enquanto medico segue atendido pela Rota B (5 km, D_aloc = 51 kWh, L = 7,803 kWh)."
        ),
        bg=COLORS["sky_50"],
        accent=COLORS["sky_600"],
        title_size=7.6,
        body_size=7.1,
        leading=9.5,
    )

    draw_footer(p, 3, total_pages)
    return p


def build_page_4(total_pages: int) -> PageCanvas:
    p = PageCanvas()
    y = draw_slim_header(
        p,
        "Sustentabilidade Ambiental (E) e Pilar Social (S)",
        "Prioridades de suporte à vida, uso responsável do armazenamento e critérios objetivos de expansão N-1 (alinhado ao ESG)",
    )

    # Seção 7: Pilar Social (S)
    y = draw_section_title(p, y, "7. Pilar Social (S): Prioridade de Suporte à Vida e Proteção de Cargas Críticas", "Alinhado à política ESG")

    # Faixas acumuladas (4 cards compactos em linha)
    tiers = [
        ("P1 · Essenciais (4)", "50,0 kWh (62,5%)", "habitat (18), oxigenio (15), medico (9), controle (8)", COLORS["rose_50"], COLORS["rose_600"]),
        ("P1 + P2 (+2)", "58,0 kWh (72,5%)", "+ comunicacao (6) e armazenamento (2)", COLORS["amber_50"], COLORS["amber_600"]),
        ("P1..P3 (+1)", "70,0 kWh (87,5%)", "+ agricultura (12): segurança alimentar", COLORS["sky_50"], COLORS["sky_600"]),
        ("P1..P4 (Pleno)", "80,0 kWh (100%)", "+ laboratorio (10): pesquisa adiável", COLORS["slate_50"], COLORS["slate_600"]),
    ]
    tgap = 7.0
    tw = (CONTENT_W - 3.0 * tgap) / 4.0
    th = 54.0
    for idx, (t_hdr, t_val, t_desc, bg, acc) in enumerate(tiers):
        tx = MARGIN + idx * (tw + tgap)
        p.rounded_rect(tx, y - th, tw, th, r=4.0, fill=bg, stroke=acc, line_width=0.7)
        p.text(tx + 7.0, y - 12.0, t_hdr, font="F2", size=7.3, color=acc)
        p.text(tx + 7.0, y - 23.0, t_val, font="F2", size=8.4, color=COLORS["navy"])
        p.text_block(tx + 7.0, y - 33.0, t_desc, tw - 12.0, font="F1", size=6.5, leading=8.4, color=COLORS["slate_700"])
    y -= th + 10.0

    y = draw_callout(
        p,
        MARGIN,
        y,
        CONTENT_W,
        "REGRA SOCIAL DE CONTINGÊNCIA E TRANSPARÊNCIA NO DESEMPATE DE PRIORIDADE 1",
        (
            "• Nenhum módulo essencial (P1 = 50,0 kWh) pode ser desligado antes de esgotar o corte de P4 (laboratorio), "
            "P3 (agricultura) e P2 (comunicacao e auxiliar de armazenamento). A classificação de controle como essencial "
            "é social e topologicamente coerente, pois sua parada desconecta oxigenio e comunicacao do hub central.\n"
            "• Escassez moderada (60,0 kWh) vs. severa (40,0 kWh): com 60,0 kWh disponíveis, o simulador atende integralmente "
            "P1 + P2 (58,0 kWh; 6 módulos), corta apenas agricultura e laboratorio (22,0 kWh), estima perda de 4,0368 vs. 4,205 kWh "
            "(efic. 93,04% vs. 92,75%) e emite apenas alerta informativo (sem déficit essencial). Já com 40,0 kWh (< 50 kWh), o "
            "desempate alfabético em P1 (controle -> habitat -> medico -> oxigenio) é apenas diagnóstico para disparar o alerta crítico "
            "em oxigenio (15 kWh) e suspender P2-P4; em operação real, racionamento interno em P1 exige decisão humana imediata.\n"
            "• Autonomia dos buffers locais (dados.py): oxigenio tem 4,0 kWh frente a 15,0 kWh/intervalo (26,7%); habitat 5/18 (27,8%); "
            "controle 3/8 (37,5%); medico 4/9 (44,4%). Buffers dão janela de transição, mas não substituem redundância física."
        ),
        bg=COLORS["rose_50"],
        accent=COLORS["rose_600"],
        title_size=7.6,
        body_size=7.1,
        leading=9.4,
    )
    y -= 11.0

    # Seção 8: Pilar Ambiental (E)
    y = draw_section_title(p, y, "8. Pilar Ambiental (E): Eficiência, Armazenamento e Expansão com Redundância", "Menor desperdício + N-1")

    col_gap = 10.0
    half_w = (CONTENT_W - col_gap) / 2.0
    env_h = 134.0

    # Coluna esquerda: Redução de Perdas e Desperdício
    p.rounded_rect(MARGIN, y - env_h, half_w, env_h, r=4.5, fill=COLORS["green_50"], stroke=COLORS["green_600"], line_width=0.7)
    p.text(MARGIN + 9.0, y - 13.5, "Redução de Perdas e Desperdício Energético", font="F2", size=8.0, color=COLORS["green_600"])
    env_l = [
        "• Balanceamento convexo: dividir 80 kWh em 48/32 kWh reduz a perda nominal de 8,00 para 7,68 kWh (-4,0% sobre 50/50) e evita perdas quadráticas extremas — concentrar 80 kWh só na Rota A custa 12,80 kWh (+66,7%) e só na Rota B (falha) salta para 19,20 kWh (+150%).",
        "• Corte escalonado de cargas adiáveis: sob geração abaixo de 80 kWh, desconectar primeiro laboratorio (10 kWh, P4) e depois agricultura (12 kWh, P3), poupando reserva central.",
        "• Disciplina de unidades: auditar balanços sempre em kWh/intervalo, sem misturar distância (km) com perda (kWh).",
    ]
    ty = y - 25.5
    for item in env_l:
        ty = p.text_block(MARGIN + 9.0, ty, item, half_w - 16.0, font="F1", size=7.1, leading=9.3, color=COLORS["slate_900"]) - 2.5

    # Coluna direita: Uso Responsável do Armazenamento
    rx = MARGIN + half_w + col_gap
    p.rounded_rect(rx, y - env_h, half_w, env_h, r=4.5, fill=COLORS["amber_50"], stroke=COLORS["amber_600"], line_width=0.7)
    p.text(rx + 9.0, y - 13.5, "Uso Responsável do Armazenamento (172 kWh)", font="F2", size=8.0, color=COLORS["amber_600"])
    env_r = [
        "• Base atual (simulada): 150,0 kWh no hub armazenamento + 22,0 kWh em buffers locais (sendo 16,0 kWh nos 4 módulos P1).",
        "• Piso estratégico proposto (fora do código): proteger 50,0 kWh (33,3% do banco central) exclusivamente para assegurar ao menos 1 intervalo pleno de P1, bloqueando P3/P4 abaixo desse piso.",
        "• Preservação de buffers locais (proposta): manter os 16,0 kWh locais de P1 intactos para transições de falha súbita, sem usá-los em nivelamento rotineiro.",
        "• Vida útil das baterias (proposta): evitar descargas profundas recorrentes em cargas não essenciais durante escassez.",
    ]
    ty = y - 25.5
    for item in env_r:
        ty = p.text_block(rx + 9.0, ty, item, half_w - 16.0, font="F1", size=7.1, leading=9.3, color=COLORS["slate_900"]) - 2.0

    y -= env_h + 13.0

    # Tabela de Criticidade das 4 Pontes + Critérios de Expansão N-1
    y = draw_section_title(p, y, "9. Criticidade Topológica (conexoes_criticas) e Critérios de Expansão N-1", "Prioridade de investimento")

    br_headers = ["Ponte crítica (km)", "Módulos isolados", "Demanda isol.", "Afeta P1?", "Severidade ESG", "Ação de expansão proposta"]
    br_widths = [98.0, 90.0, 50.0, 44.0, 96.0, CONTENT_W - (98 + 90 + 50 + 44 + 96)]
    br_aligns = ["left", "left", "right", "center", "left", "left"]
    br_fonts = ["F3", "F3", "F1", "F1", "F2", "F1"]
    br_rows = [
        ["controle-oxigenio (2,0)", "oxigenio", "15,0 kWh", "Sim (P1)", "Crítica (suporte à vida)", "Prioridade #1: rota N-1 (ex.: habitat/medico-oxigenio)"],
        ["comunicacao-controle (1,0)", "comunicacao", "6,0 kWh", "Não (P2)", "Alta (telemetria/alertas)", "Prioridade #2: 2º canal (ex.: armaz./habitat-comun.)"],
        ["agricultura-habitat (2,0)", "agricultura, laboratorio", "22,0 kWh", "Não (P3+P4)", "Moderada (alimentação)", "Postergar até zerar pontes P1 e P2 (proporcionalidade)"],
        ["agricultura-laboratorio (1,0)", "laboratorio", "10,0 kWh", "Não (P4)", "Baixa (pesquisa adiável)", "Menor prioridade física; menor impacto de materiais"],
    ]
    y = draw_table(
        p,
        y,
        br_headers,
        br_rows,
        br_widths,
        col_aligns=br_aligns,
        col_fonts=br_fonts,
        font_size=6.85,
        header_h=16.5,
        row_pad_y=3.6,
        leading=8.8,
        row_bg_overrides={0: COLORS["rose_50"], 1: COLORS["amber_50"]},
    )
    y -= 10.0

    # 4 critérios objetivos resumidos
    y = draw_callout(
        p,
        MARGIN,
        y,
        CONTENT_W,
        "4 CRITÉRIOS OBJETIVOS PARA APROVAR OBRAS DE EXPANSÃO DA MALHA (PROPOSTA ESG)",
        (
            "1. Redundância N-1 obrigatória para P1: nenhum módulo essencial pode depender de ponte única (prioridade máxima: oxigenio).  "
            "2. Segundo caminho para telemetria (P2): manter comunicacao ativa mesmo em manutenção de controle.  "
            "3. Duplo ganho (confiabilidade + eficiência): priorizar arestas que simultaneamente eliminem pontes em conexoes_criticas() "
            "e criem pares independentes para divisão de fluxo em otimizar_perdas().  "
            "4. Proporcionalidade socioambiental: adiar redundância física em P3/P4 até eliminar pontos únicos de falha em P1/P2, "
            "reduzindo uso de cabos, materiais e intervenção ambiental."
        ),
        bg=COLORS["slate_50"],
        accent=COLORS["navy"],
        title_size=7.5,
        body_size=7.15,
        leading=9.6,
    )

    draw_footer(p, 4, total_pages)
    return p


def build_page_5(total_pages: int) -> PageCanvas:
    p = PageCanvas()
    y = draw_slim_header(
        p,
        "Governança (G), Procedimentos Operacionais e Limites Didáticos",
        "Papéis institucionais sem dados pessoais, trilha auditável, gatilhos human-in-the-loop e separação simulado vs. proposto",
    )

    # Seção 10: Pilar de Governança (G)
    y = draw_section_title(p, y, "10. Pilar de Governança (G): Papéis Institucionais e Revisão de Prioridades", "Sem exposição de dados pessoais")

    gov_headers = ["Papel humano institucional", "Responsabilidade principal", "Periodicidade / Gatilho", "Evidência auditável"]
    gov_widths = [118.0, 198.0, 96.0, CONTENT_W - (118 + 198 + 96)]
    gov_aligns = ["left", "left", "left", "left"]
    gov_fonts = ["F2", "F1", "F1", "F1"]
    gov_rows = [
        [
            "Operador de Sala de Controle (Smart Grid)",
            "Monitorar indicadores do SIGIC, simular contingências em cópia, confirmar reroteamentos e autorizar manobras.",
            "Contínuo (por intervalo e a cada alerta emitido)",
            "Log de evento e confirmação assinada de manobra",
        ],
        [
            "Comitê Técnico-Social de Prioridades",
            "Definir e revisar prioridade, essencial, pisos de reserva do armazenamento e regras de corte em escassez.",
            "Por ciclo operacional e após qualquer incidente P1/P2",
            "Ata colegiada + PR versionado de MODULOS/política",
        ],
        [
            "Auditor de Governança e Segurança",
            "Auditar aderência entre política vigente, alertas do SIGIC e decisões humanas; validar planos N-1 e pós-incidente.",
            "Mensal e após todo incidente crítico",
            "Relatório de auditoria e plano de ações corretivas",
        ],
        [
            "Equipe de Manutenção e Campo",
            "Executar reparos físicos em conexões/módulos, conduzir janelas de manutenção e certificar retorno seguro a ativo.",
            "Sob demanda ou janela programada aprovada",
            "Ordem de serviço encerrada e laudo de reintegração",
        ],
    ]
    y = draw_table(
        p,
        y,
        gov_headers,
        gov_rows,
        gov_widths,
        col_aligns=gov_aligns,
        col_fonts=gov_fonts,
        font_size=6.85,
        header_h=16.5,
        row_pad_y=3.5,
        leading=8.8,
    )
    y -= 10.0

    # Dois blocos lado a lado: Gatilhos Human-in-the-Loop + Registro Auditável e Revisão
    col_gap = 10.0
    half_w = (CONTENT_W - col_gap) / 2.0
    box_h = 150.0

    # Esquerda: 5 Gatilhos Human-in-the-Loop
    p.rounded_rect(MARGIN, y - box_h, half_w, box_h, r=4.5, fill=COLORS["rose_50"], stroke=COLORS["rose_600"], line_width=0.7)
    p.text(MARGIN + 9.0, y - 13.0, "5 Gatilhos Obrigatórios Human-in-the-Loop", font="F2", size=7.8, color=COLORS["rose_600"])
    p.text(MARGIN + 9.0, y - 22.5, "SIGIC apoia a decisão; nunca decide autonomamente sobre vidas:", font="F1", size=6.7, color=COLORS["slate_600"])
    triggers = [
        "1. Déficit essencial: energia disponível < 50,0 kWh (P1) ou alerta crítico de cobertura energética (como em escassez 40 kWh).",
        "2. Isolamento de módulo P1: ruptura de ponte como controle-oxigenio ou falha que desconecte habitat, medico ou controle.",
        "3. Desempate interno em P1: ordem alfabética do código é apenas diagnóstica; racionamento entre P1 exige decisão humana.",
        "4. Manutenção em nó de articulação ou ponte crítica: parada programada em controle, habitat, armazenamento ou nas 4 pontes.",
        "5. Conflito entre indicadores: quando menor distância (km) conflitar com menor perda (kWh) ou limites físicos de capacidade.",
    ]
    ty = y - 34.0
    for tr in triggers:
        ty = p.text_block(MARGIN + 9.0, ty, tr, half_w - 16.0, font="F1", size=6.9, leading=9.0, color=COLORS["slate_900"]) - 2.2

    # Direita: Registro Auditável + Revisão de Prioridades + Procedimento Operacional
    rx = MARGIN + half_w + col_gap
    p.rounded_rect(rx, y - box_h, half_w, box_h, r=4.5, fill=COLORS["slate_50"], stroke=COLORS["slate_300"], line_width=0.7)
    p.text(rx + 9.0, y - 13.0, "Trilha Auditável e Revisão de Prioridades", font="F2", size=7.8, color=COLORS["navy"])
    audit_items = [
        "• Revisão em 3 etapas: (1) proposta fundamentada em kWh e suporte à vida; (2) simulação prévia em cópia nos cenários nominal, falha e escassez; (3) aprovação colegiada do Comitê + versionamento Git.",
        "• Campos mínimos do log de decisão: id_evento, timestamp_intervalo, versao_sistema (commit), papel_responsavel, cenario_e_indicadores (km/kWh), recomendacao_sigic vs. decisao_executada, motivo_decisao (obrigatório em overrides) e modulos_impactados.",
        "• Procedimento em falha/escassez: simular sempre em cópia -> checar BFS/Dijkstra/perdas -> escalonar cortes (P4->P3->P2) ou acionar buffer local + operador humano -> reintegrar só após laudo de segurança.",
    ]
    ty = y - 25.0
    for ai in audit_items:
        ty = p.text_block(rx + 9.0, ty, ai, half_w - 16.0, font="F1", size=6.95, leading=9.2, color=COLORS["slate_700"]) - 3.5

    y -= box_h + 13.0

    # Seção 11: Separação Clara — Simulado no SIGIC Atual vs Melhorias Propostas
    y = draw_section_title(p, y, "11. Separação Explícita: Implementado no SIGIC Atual vs. Melhorias Propostas", "Sem extrapolar resultados")

    sep_headers = ["Dimensão", "Resultado simulado / verificado no SIGIC atual (main df353507f1d8)", "Melhoria operacional / engenharia proposta (fora do código)"]
    sep_widths = [86.0, 224.0, CONTENT_W - (86 + 224)]
    sep_aligns = ["left", "left", "left"]
    sep_fonts = ["F2", "F1", "F1"]
    sep_rows = [
        [
            "Topologia e criticidade",
            "Malha nominal de 8 módulos e 8 arestas (14 km); 4 pontes via conexoes_criticas (incl. controle-oxigenio); rota alternativa 5 km via habitat.",
            "Construção de ligação N-1 para oxigenio (prioridade #1) e 2ª rota para comunicacao (#2), zerando pontes críticas em P1/P2.",
        ],
        [
            "Otimização de perdas",
            "otimizar_perdas minimiza L(x)=ax²+b(D-x)² em 2 rotas independentes: 7,68 vs 8,00 kWh (nominal), 19,20 (falha), 1,47 vs 1,53125 (escassez).",
            "Fluxo multiponto em malha completa, coeficientes calibrados em campo, modelagem de tensão/corrente e trechos compartilhados.",
        ],
        [
            "Armazenamento",
            "Atributo estático capacidade_kwh em MODULOS (150 kWh central + 22 kWh locais); alocação por prioridade sem curva temporal de baterias.",
            "Piso automático protegido de 50 kWh (33,3%) para P1, proteção rígida dos 16 kWh locais de P1 e gestão de ciclos/degradação.",
        ],
        [
            "Simulação e alertas",
            "Execução CLI local em Python 3.11 stdlib (codigo_fonte.py) sobre cópia isolada do grafo, com alertas textuais verificáveis no terminal.",
            "Integração SCADA/telemetria em tempo real, alarmes hierárquicos na sala de controle e atuação supervisionada em relés.",
        ],
        [
            "Governança e auditoria",
            "Contratos, testes automatizados, mapa PDF separado (rede_colonia.pdf) e documentação versionados em repositório Git revisado por pares.",
            "Log de auditoria imutável assinado por evento, workflow formal de aprovação de overrides e auditorias mensais automatizadas.",
        ],
    ]
    y = draw_table(
        p,
        y,
        sep_headers,
        sep_rows,
        sep_widths,
        col_aligns=sep_aligns,
        col_fonts=sep_fonts,
        font_size=6.8,
        header_h=16.5,
        row_pad_y=3.5,
        leading=8.7,
    )
    y -= 11.0

    # Bloco final: Limitações Didáticas e Reprodutibilidade
    y = draw_callout(
        p,
        MARGIN,
        y,
        CONTENT_W,
        "LIMITAÇÕES DIDÁTICAS E REPRODUTIBILIDADE DO PACOTE DE ENTREGA",
        (
            "• Limitações transparentes: (i) dados sintéticos de um único intervalo discreto em kWh, sem transientes elétricos ou curva "
            "solar/nuclear multi-ciclo; (ii) grafo ponderado por distância em km não modela queda de tensão, fator de potência ou fluxo "
            "AC/DC; (iii) perdas estimadas sobre energia alocada sem abatimento no saldo de priorização e com validade física restrita a "
            "L <= D; (iv) execução didática em CLI sem atuação em hardware real.\n"
            "• Reprodutibilidade em ambiente limpo (Python 3.11+, zero bibliotecas externas): na raiz extraída do ZIP, executar "
            "'python3 codigo_fonte.py' (opções 1 a 5 reproduzem integralmente os números deste documento) e, no repositório de código, "
            "'python3 -m unittest discover -s tests -v'. Consultar o mapa vetorial separado em 'rede_colonia.pdf'."
        ),
        bg=COLORS["sky_50"],
        accent=COLORS["sky_600"],
        title_size=7.6,
        body_size=7.1,
        leading=9.5,
    )

    draw_footer(p, 5, total_pages)
    return p


def verificar_contra_codigo(fonte_codigo: Path) -> None:
    """Confere ao vivo que os valores documentados coincidem com o código integrado."""
    sys.path.insert(0, str(fonte_codigo))
    try:
        from arquivos_auxiliares.dados import MODULOS, ARESTAS, construir_grafo
        from arquivos_auxiliares.exploracao import conexoes_criticas
        from arquivos_auxiliares.energia import otimizar_perdas
        from arquivos_auxiliares.cenarios import simular
    finally:
        sys.path.pop(0)

    g = construir_grafo()
    assert len(MODULOS) == 8 and len(ARESTAS) == 8
    assert sum(m["consumo_kwh"] for m in MODULOS.values()) == 80.0
    assert sum(m["capacidade_kwh"] for m in MODULOS.values()) == 172.0
    assert sum(m["consumo_kwh"] for m in MODULOS.values() if m["essencial"]) == 50.0
    assert sum(w for _, _, w in ARESTAS) == 14.0
    assert len(conexoes_criticas(g, "armazenamento")) == 4

    nom = simular(g, MODULOS, "nominal")
    fal = simular(g, MODULOS, "falha")
    esc = simular(g, MODULOS, "escassez")

    assert nom["rota_medico"] == (["armazenamento", "controle", "medico"], 3.0)
    assert nom["perdas_kwh"] == 7.68 and nom["perda_referencia_kwh"] == 8.0
    assert nom["eficiencia_otimizada_pct"] == 90.4 and nom["eficiencia_referencia_pct"] == 90.0

    assert fal["rota_medico"] == (["armazenamento", "habitat", "medico"], 5.0)
    assert fal["perdas_kwh"] == 19.2 and fal["eficiencia_otimizada_pct"] == 76.0
    assert fal["modulos_sem_acesso"] == []

    assert esc["energia_disponivel_kwh"] == 40.0 and esc["demanda_kwh"] == 80.0
    assert esc["modulos_atendidos"] == ["controle", "habitat", "medico"]
    assert esc["modulos_sem_acesso"] == []
    assert esc["perdas_kwh"] == 1.47 and esc["perda_referencia_kwh"] == 1.53125
    assert esc["eficiencia_otimizada_pct"] == 95.8 and esc["eficiencia_referencia_pct"] == 95.625

    esc60 = simular(g, MODULOS, {"id": "escassez", "energia_disponivel_kwh": 60.0})
    assert esc60["modulos_atendidos"] == ["controle", "habitat", "medico", "oxigenio", "armazenamento", "comunicacao"]
    assert esc60["modulos_impactados"] == ["agricultura", "laboratorio"]
    assert esc60["perdas_kwh"] == 4.0368 and esc60["perda_referencia_kwh"] == 4.205
    assert esc60["eficiencia_otimizada_pct"] == 93.04 and esc60["eficiencia_referencia_pct"] == 92.75

    ex5 = otimizar_perdas(100, 0.002, 0.003)
    assert ex5["perda_kwh"] == 12.0 and ex5["perda_referencia_kwh"] == 12.5
    extrap = otimizar_perdas(1000, 0.002, 0.003)
    assert extrap["perda_kwh"] == 1200.0

    ponte_ox = simular(g, MODULOS, {"id": "falha", "aresta_removida": ("controle", "oxigenio")})
    assert ponte_ox["modulos_sem_acesso"] == ["oxigenio"] and ponte_ox["perdas_kwh"] == 5.07

    manut_ctrl = simular(g, MODULOS, {"id": "falha", "modulo_manutencao": "controle"})
    assert manut_ctrl["modulos_sem_acesso"] == ["comunicacao", "controle", "oxigenio"]
    assert manut_ctrl["perdas_kwh"] == 7.803


def gerar_pdf(saida: Path, fonte_codigo: Path | None = None) -> dict[str, str | int]:
    if fonte_codigo is not None:
        verificar_contra_codigo(fonte_codigo)

    total_pages = 5
    pages = [
        build_page_1(total_pages),
        build_page_2(total_pages),
        build_page_3(total_pages),
        build_page_4(total_pages),
        build_page_5(total_pages),
    ]
    pdf_bytes = build_pdf(
        pages,
        title="Aurora Siger (SIGIC) - Documentacao Tecnica Complementar",
        author="Grupo 34 - FIAP PBL Fase 4",
        subject="Modelagem de perdas energeticas, cenarios integrados e ESG do SIGIC",
    )
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_bytes(pdf_bytes)
    sha = hashlib.sha256(pdf_bytes).hexdigest()
    return {"arquivo": str(saida), "paginas": total_pages, "bytes": len(pdf_bytes), "sha256": sha}


def main() -> int:
    parser = argparse.ArgumentParser(description="Gera documentacao_complementar.pdf do SIGIC.")
    parser.add_argument(
        "--saida",
        type=Path,
        default=Path("documentacao_complementar.pdf"),
        help="Caminho de saída do PDF (padrão: documentacao_complementar.pdf).",
    )
    parser.add_argument(
        "--fonte-codigo",
        type=Path,
        default=None,
        help="Diretório contendo arquivos_auxiliares/ para validação numérica ao vivo.",
    )
    args = parser.parse_args()
    meta = gerar_pdf(args.saida, fonte_codigo=args.fonte_codigo)
    print(f"PDF gerado: {meta['arquivo']} ({meta['paginas']} páginas, {meta['bytes']} bytes, sha256={meta['sha256'][:16]}...)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
