#!/usr/bin/env python3
"""Gerador e validador do mapa ponderado da colônia Aurora Siger em PDF.

Consome diretamente ``MODULOS`` e ``ARESTAS`` (além de ``construir_grafo`` e
``matriz_adjacencia``) de ``arquivos_auxiliares/dados.py`` (#2) sem duplicar
dados da rede. Produz um PDF vetorial (PDF 1.4) de duas páginas em formato A4
paisagem usando apenas a biblioteca padrão do Python 3.11.

Uso típico (após integração de #2):
    python3 scripts/gerar_mapa.py
    python3 scripts/gerar_mapa.py --verificar rede_colonia.pdf

Uso apontando para um commit/ref Git ou arquivo explícito de dados (#2):
    python3 scripts/gerar_mapa.py --git-ref <sha_ou_ref> --saida rede_colonia.pdf
    python3 scripts/gerar_mapa.py --dados caminho/para/dados.py --verificar rede_colonia.pdf
"""

from __future__ import annotations

import argparse
from collections import deque
import copy
import heapq
import importlib.util
import math
from pathlib import Path
import re
import subprocess
import sys
import types
import zlib

# Dimensões A4 paisagem em pontos tipográficos (1 pt = 1/72 in)
PAGE_W = 841.89
PAGE_H = 595.28

# Larguras aproximadas de glifos (em milésimos de em) para Helvetica e Helvetica-Bold
# baseadas nas métricas padrão Adobe Type 1 (WinAnsiEncoding).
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
    "–": 556, "—": 1000, "·": 278, "•": 350, "°": 400,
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
    "–": 556, "—": 1000, "·": 278, "•": 350, "°": 400,
}

# Paleta visual sóbria de alta legibilidade (RGB 0..1)
COLORS = {
    "navy": (0.059, 0.090, 0.165),         # #0F172A
    "slate_900": (0.118, 0.161, 0.231),    # #1E293B
    "slate_700": (0.200, 0.255, 0.333),    # #334155
    "slate_600": (0.278, 0.333, 0.412),    # #475569
    "slate_500": (0.392, 0.455, 0.545),    # #64748B
    "slate_300": (0.796, 0.835, 0.882),    # #CBD5E1
    "slate_200": (0.886, 0.910, 0.941),    # #E2E8F0
    "slate_100": (0.945, 0.961, 0.976),    # #F1F5F9
    "slate_50": (0.973, 0.980, 0.988),     # #F8FAFC
    "white": (1.0, 1.0, 1.0),
    "cyan": (0.024, 0.714, 0.831),         # #06B6D4
    "sky_600": (0.008, 0.518, 0.780),      # #0284C7
    "sky_100": (0.878, 0.949, 0.996),      # #E0F2FE
    "sky_50": (0.941, 0.976, 1.000),       # #F0F9FF
    "blue_600": (0.145, 0.388, 0.922),     # #2563EB
    "blue_50": (0.937, 0.965, 1.000),      # #EFF6FF
    "amber_600": (0.851, 0.467, 0.024),    # #D97706
    "amber_100": (0.996, 0.953, 0.780),    # #FEF3C7
    "amber_50": (1.000, 0.984, 0.922),     # #FFFBEB
    "rose_600": (0.863, 0.149, 0.149),     # #DC2626
    "rose_100": (0.996, 0.886, 0.886),     # #FEE2E2
    "rose_50": (0.996, 0.949, 0.949),      # #FEF2F2
    "orange_600": (0.918, 0.345, 0.047),   # #EA580C
    "orange_100": (1.000, 0.929, 0.835),   # #FFEDD5
    "green_600": (0.086, 0.639, 0.290),    # #16A34A
    "green_100": (0.863, 0.988, 0.906),    # #DCFCE7
}

# Coordenadas semânticas planares (sem cruzamento de arestas) para o canvas
# da página 1. Servem apenas como dicas de posicionamento visual; se surgirem
# IDs extras, o layout calcula posições determinísticas automaticamente.
LAYOUT_CANVAS = (22.0, 72.0, 574.0, 444.0)  # x, y, width, height
SEMANTIC_POSITIONS: dict[str, tuple[float, float]] = {
    "oxigenio": (96.0, 466.0),
    "armazenamento": (308.0, 466.0),
    "controle": (188.0, 326.0),
    "habitat": (428.0, 326.0),
    "comunicacao": (96.0, 162.0),
    "medico": (308.0, 174.0),
    "agricultura": (520.0, 228.0),
    "laboratorio": (520.0, 112.0),
}

SHORT_LABELS: dict[str, str] = {
    "agricultura": "agric.",
    "armazenamento": "armaz.",
    "comunicacao": "comun.",
    "controle": "contr.",
    "habitat": "habit.",
    "laboratorio": "labor.",
    "medico": "medic.",
    "oxigenio": "oxig.",
}


def fmt_num(valor: float) -> str:
    """Formata número decimal no padrão pt-BR com uma casa decimal."""
    return f"{float(valor):.1f}".replace(".", ",")


def text_width(text: str, font: str, size: float) -> float:
    """Calcula a largura aproximada do texto em pontos tipográficos."""
    if font in ("F3", "F4"):  # Courier / Courier-Bold (monoespaçada)
        return len(text) * 0.6 * size
    table = _HELV_BOLD_WIDTHS if font == "F2" else _HELV_WIDTHS
    return sum(table.get(ch, 556) for ch in text) * (size / 1000.0)


def wrap_text(text: str, font: str, size: float, max_width: float) -> list[str]:
    """Quebra texto em linhas que respeitam ``max_width``."""
    words = text.split()
    if not words:
        return [""]
    lines: list[str] = []
    current = words[0]
    for word in words[1:]:
        candidate = f"{current} {word}"
        if text_width(candidate, font, size) <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def pdf_escape(text: str) -> str:
    """Codifica texto em WinAnsiEncoding (cp1252) para literal PDF."""
    raw = text.encode("cp1252", errors="replace")
    out: list[str] = []
    for byte in raw:
        if byte in (40, 41, 92):  # (, ), \
            out.append("\\" + chr(byte))
        elif 32 <= byte <= 126:
            out.append(chr(byte))
        else:
            out.append(f"\\{byte:03o}")
    return "".join(out)


class PageCanvas:
    """Construtor de comandos vetoriais PDF 1.4 para uma única página."""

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
        line_width: float = 1.0,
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
        r: float,
        fill: tuple[float, float, float] | None = None,
        stroke: tuple[float, float, float] | None = None,
        line_width: float = 1.0,
    ) -> None:
        r = min(r, w / 2.0, h / 2.0)
        k = r * 0.55228475
        self.ops.append("q")
        if fill is not None:
            self.set_fill(fill)
        if stroke is not None:
            self.set_stroke(stroke)
            self.set_line_width(line_width)
        p = [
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
        ]
        self.ops.extend(p)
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

    def polygon(
        self,
        points: list[tuple[float, float]],
        fill: tuple[float, float, float] | None = None,
        stroke: tuple[float, float, float] | None = None,
        line_width: float = 1.0,
        dash: tuple[float, ...] | None = None,
    ) -> None:
        if len(points) < 3:
            return
        self.ops.append("q")
        if fill is not None:
            self.set_fill(fill)
        if stroke is not None:
            self.set_stroke(stroke)
            self.set_line_width(line_width)
            if dash:
                self.set_dash(dash)
        self.ops.append(f"{points[0][0]:.2f} {points[0][1]:.2f} m")
        for px, py in points[1:]:
            self.ops.append(f"{px:.2f} {py:.2f} l")
        self.ops.append("h")
        if fill is not None and stroke is not None:
            self.ops.append("B")
        elif fill is not None:
            self.ops.append("f")
        elif stroke is not None:
            self.ops.append("S")
        self.ops.append("Q")

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        color: tuple[float, float, float],
        width: float = 1.0,
        dash: tuple[float, ...] | None = None,
        cap_round: bool = True,
    ) -> None:
        self.ops.append("q")
        self.set_stroke(color)
        self.set_line_width(width)
        if cap_round:
            self.ops.append("1 J")
        if dash:
            self.set_dash(dash)
        self.ops.append(f"{x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S")
        self.ops.append("Q")

    def text(
        self,
        x: float,
        y: float,
        content: str,
        font: str = "F1",
        size: float = 9.0,
        color: tuple[float, float, float] = COLORS["navy"],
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

    def stream_bytes(self) -> bytes:
        return ("\n".join(self.ops) + "\n").encode("ascii")


def build_pdf(pages: list[PageCanvas], title: str, author: str, subject: str) -> bytes:
    """Empacota uma lista de ``PageCanvas`` em um arquivo PDF 1.4 determinístico."""
    objects: list[bytes] = []

    def add_obj(body: bytes) -> int:
        objects.append(body)
        return len(objects)

    # 1: Catalog (placeholder), 2: Pages (placeholder)
    add_obj(b"")
    add_obj(b"")

    # Fontes padrão Type 1 com WinAnsiEncoding (suporte total a acentuação pt-BR)
    f1 = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
    f2 = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")
    f3 = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >>")
    f4 = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier-Bold /Encoding /WinAnsiEncoding >>")

    font_dict = f"<< /F1 {f1} 0 R /F2 {f2} 0 R /F3 {f3} 0 R /F4 {f4} 0 R >>".encode("ascii")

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
            f"/Resources << /Font {font_dict.decode('ascii')} >> /Contents {content_id} 0 R >>"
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
            f"/Creator (scripts/gerar_mapa.py - Python 3.11 stdlib) >>"
        ).encode("ascii")
    )

    chunks: list[bytes] = [b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"]
    offsets: list[int] = [0]
    for idx, body in enumerate(objects, start=1):
        offsets.append(sum(len(c) for c in chunks))
        chunks.append(f"{idx} 0 R".encode("ascii")[:0])  # noop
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


def carregar_dados(
    repo_root: Path,
    dados_path: Path | None = None,
    git_ref: str | None = None,
) -> tuple[types.ModuleType, str]:
    """Carrega ``arquivos_auxiliares/dados.py`` sem duplicar dados da rede."""
    if git_ref:
        sha = subprocess.check_output(
            ["git", "rev-parse", git_ref], cwd=repo_root, text=True
        ).strip()
        source = subprocess.check_output(
            ["git", "show", f"{sha}:arquivos_auxiliares/dados.py"],
            cwd=repo_root,
            text=True,
        )
        modulo = types.ModuleType("dados_colonia_ref")
        exec(compile(source, f"{sha}:arquivos_auxiliares/dados.py", "exec"), modulo.__dict__)
        origem_desc = f"arquivos_auxiliares/dados.py @ {sha[:12]}"
        return modulo, origem_desc

    caminho = dados_path or (repo_root / "arquivos_auxiliares" / "dados.py")
    if not caminho.is_file():
        raise FileNotFoundError(
            f"Arquivo de dados não encontrado em {caminho}. "
            "Integre o PR #2 ou informe --dados <caminho> ou --git-ref <ref>."
        )
    spec = importlib.util.spec_from_file_location("dados_colonia", caminho)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Não foi possível carregar o módulo de dados: {caminho}")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    rel = caminho.relative_to(repo_root) if caminho.is_relative_to(repo_root) else caminho
    return modulo, str(rel)


def _bfs(grafo: dict[str, dict[str, float]], origem: str) -> set[str]:
    visitados = {origem}
    fila = deque([origem])
    while fila:
        atual = fila.popleft()
        for vizinho in sorted(grafo[atual]):
            if vizinho not in visitados:
                visitados.add(vizinho)
                fila.append(vizinho)
    return visitados


def _dijkstra(
    grafo: dict[str, dict[str, float]], origem: str, destino: str
) -> tuple[list[str], float] | None:
    distancias = {origem: 0.0}
    anteriores: dict[str, str] = {}
    fila: list[tuple[float, str]] = [(0.0, origem)]
    while fila:
        dist, atual = heapq.heappop(fila)
        if dist != distancias[atual]:
            continue
        if atual == destino:
            caminho = [atual]
            while atual in anteriores:
                atual = anteriores[atual]
                caminho.append(atual)
            return caminho[::-1], dist
        for vizinho in sorted(grafo[atual]):
            nova = dist + grafo[atual][vizinho]
            if nova < distancias.get(vizinho, math.inf):
                distancias[vizinho] = nova
                anteriores[vizinho] = atual
                heapq.heappush(fila, (nova, vizinho))
    return None


def analisar_topologia(
    modulos: dict[str, dict],
    arestas: list[tuple[str, str, float]],
    grafo: dict[str, dict[str, float]],
) -> dict:
    """Deriva métricas, pontes críticas e rotas alternativas diretamente do grafo."""
    origem_base = "armazenamento" if "armazenamento" in grafo else sorted(grafo)[0]
    alcance_nominal = _bfs(grafo, origem_base)

    pontes: dict[tuple[str, str], list[str]] = {}
    for a, b, _ in arestas:
        chave = tuple(sorted((a, b)))
        copia = {m: dict(v) for m, v in grafo.items()}
        del copia[a][b]
        del copia[b][a]
        isolados = sorted(alcance_nominal - _bfs(copia, origem_base))
        if isolados:
            pontes[chave] = isolados

    # Calcula rota mínima e rota alternativa (removendo nó intermediário) entre
    # armazenamento e medico, quando presentes na topologia.
    rota_minima = None
    rota_alternativa = None
    if "armazenamento" in grafo and "medico" in grafo:
        rota_minima = _dijkstra(grafo, "armazenamento", "medico")
        if rota_minima and len(rota_minima[0]) >= 3:
            intermediario = rota_minima[0][1]
            copia_sem_inter = {
                m: {v: p for v, p in viz.items() if v != intermediario}
                for m, viz in grafo.items()
                if m != intermediario
            }
            rota_alternativa = _dijkstra(copia_sem_inter, "armazenamento", "medico")

    arestas_minima: set[tuple[str, str]] = set()
    if rota_minima:
        caminho = rota_minima[0]
        for u, v in zip(caminho, caminho[1:]):
            arestas_minima.add(tuple(sorted((u, v))))

    arestas_alternativa: set[tuple[str, str]] = set()
    if rota_alternativa:
        caminho = rota_alternativa[0]
        for u, v in zip(caminho, caminho[1:]):
            arestas_alternativa.add(tuple(sorted((u, v))))

    consumo_total = sum(float(m["consumo_kwh"]) for m in modulos.values())
    consumo_essenciais = sum(
        float(m["consumo_kwh"]) for m in modulos.values() if m.get("essencial")
    )
    capacidade_total = sum(float(m["capacidade_kwh"]) for m in modulos.values())
    extensao_total = sum(float(d) for _, _, d in arestas)
    essenciais = [mid for mid, d in modulos.items() if d.get("essencial")]
    hub_armazenamento = max(modulos, key=lambda mid: float(modulos[mid]["capacidade_kwh"]))

    return {
        "origem_base": origem_base,
        "pontes": pontes,
        "rota_minima": rota_minima,
        "rota_alternativa": rota_alternativa,
        "arestas_minima": arestas_minima,
        "arestas_alternativa": arestas_alternativa,
        "consumo_total": consumo_total,
        "consumo_essenciais": consumo_essenciais,
        "capacidade_total": capacidade_total,
        "extensao_total": extensao_total,
        "essenciais": sorted(essenciais),
        "hub_armazenamento": hub_armazenamento,
    }


def calcular_posicoes(modulos: dict[str, dict]) -> dict[str, tuple[float, float]]:
    """Retorna posições (x, y) sem sobreposição para todos os módulos."""
    cx, cy, cw, ch = LAYOUT_CANVAS
    posicoes: dict[str, tuple[float, float]] = {}
    desconhecidos: list[str] = []
    for mid in modulos:
        if mid in SEMANTIC_POSITIONS:
            posicoes[mid] = SEMANTIC_POSITIONS[mid]
        else:
            desconhecidos.append(mid)

    if desconhecidos:
        center_x = cx + cw / 2.0
        center_y = cy + ch / 2.0
        rx = cw * 0.36
        ry = ch * 0.36
        total = len(desconhecidos)
        for idx, mid in enumerate(sorted(desconhecidos)):
            ang = 2.0 * math.pi * idx / total - math.pi / 2.0
            posicoes[mid] = (center_x + rx * math.cos(ang), center_y + ry * math.sin(ang))
    return posicoes


def _categoria_modulo(mid: str, dados: dict, hub_id: str) -> tuple[str, tuple[float, float, float], tuple[float, float, float]]:
    if mid == hub_id:
        return ("Reserva", COLORS["amber_600"], COLORS["amber_50"])
    if dados.get("essencial"):
        return ("Essencial", COLORS["rose_600"], COLORS["rose_50"])
    return ("Operacional", COLORS["blue_600"], COLORS["blue_50"])


def desenhar_cabecalho(
    page: PageCanvas,
    titulo: str,
    subtitulo: str,
    kpis: list[tuple[str, str]],
) -> None:
    header_h = 62.0
    header_y = PAGE_H - header_h
    page.rect(0, header_y, PAGE_W, header_h, fill=COLORS["navy"])
    page.rect(0, header_y, PAGE_W, 3.0, fill=COLORS["cyan"])

    page.text(24.0, PAGE_H - 26.0, titulo, font="F2", size=14.5, color=COLORS["white"])
    page.text(24.0, PAGE_H - 43.0, subtitulo, font="F1", size=8.2, color=COLORS["slate_300"])

    # Badges KPI alinhados à direita
    pill_h = 34.0
    pill_y = header_y + (header_h - pill_h) / 2.0 + 1.5
    cursor_x = PAGE_W - 22.0
    for valor, rotulo in reversed(kpis):
        w = max(text_width(valor, "F2", 9.0), text_width(rotulo, "F1", 6.8)) + 18.0
        cursor_x -= w
        page.rounded_rect(
            cursor_x, pill_y, w, pill_h, 5.0,
            fill=COLORS["slate_900"], stroke=COLORS["slate_700"], line_width=0.8
        )
        page.text(cursor_x + w / 2.0, pill_y + 19.0, valor, font="F2", size=9.0, color=COLORS["white"], align="center")
        page.text(cursor_x + w / 2.0, pill_y + 7.5, rotulo, font="F1", size=6.6, color=COLORS["slate_300"], align="center")
        cursor_x -= 7.0


def desenhar_rodape(page: PageCanvas, pagina_atual: int, total_paginas: int) -> None:
    page.line(22.0, 42.0, PAGE_W - 22.0, 42.0, COLORS["slate_200"], width=0.8)
    page.text(
        22.0, 26.0,
        "Fonte única: arquivos_auxiliares/dados.py (MODULOS e ARESTAS) · Unidades: kWh/intervalo, kWh e km · Dados sintéticos didáticos (FIAP PBL Fase 4 · Grupo 34)",
        font="F1", size=7.2, color=COLORS["slate_500"],
    )
    page.text(
        PAGE_W - 22.0, 26.0,
        f"Página {pagina_atual} de {total_paginas}",
        font="F2", size=7.5, color=COLORS["slate_600"], align="right",
    )


def desenhar_pagina_1(
    modulos: dict[str, dict],
    arestas: list[tuple[str, str, float]],
    analise: dict,
) -> PageCanvas:
    page = PageCanvas()
    page.rect(0, 0, PAGE_W, PAGE_H, fill=COLORS["white"])

    kpis = [
        (f"{len(modulos)} Módulos", f"{len(analise['essenciais'])} essenciais (P1)"),
        (f"{len(arestas)} Ligações", f"{fmt_num(analise['extensao_total'])} km totais"),
        (f"{fmt_num(analise['consumo_total'])} kWh", "Consumo / intervalo"),
        (f"{fmt_num(analise['capacidade_total'])} kWh", "Reserva total"),
    ]
    desenhar_cabecalho(
        page,
        "AURORA SIGER — Mapa Ponderado da Rede de Energia",
        "SIGIC · Grafo não dirigido (conexões bidirecionais, sem setas) · Peso único = distância em km · Menor P = maior prioridade",
        kpis,
    )

    # 1. Área do grafo (esquerda)
    cx, cy, cw, ch = LAYOUT_CANVAS
    page.rounded_rect(cx, cy, cw, ch, 8.0, fill=COLORS["slate_50"], stroke=COLORS["slate_300"], line_width=1.0)

    # Grade técnica discreta
    gx = cx + 24.0
    while gx < cx + cw - 8.0:
        page.line(gx, cy + 8.0, gx, cy + ch - 26.0, COLORS["slate_200"], width=0.35)
        gx += 32.0
    gy = cy + 24.0
    while gy < cy + ch - 26.0:
        page.line(cx + 8.0, gy, cx + cw - 8.0, gy, COLORS["slate_200"], width=0.35)
        gy += 32.0

    # Barra interna de título do canvas
    page.text(
        cx + 12.0, cy + ch - 17.0,
        "TOPOLOGIA NOMINAL DA COLÔNIA (NÃO DIRIGIDA · PESO = DISTÂNCIA EM KM)",
        font="F2", size=7.6, color=COLORS["slate_600"],
    )
    page.text(
        cx + cw - 12.0, cy + ch - 17.0,
        "Sem setas: transmissão bidirecional",
        font="F1", size=7.2, color=COLORS["slate_500"], align="right",
    )

    posicoes = calcular_posicoes(modulos)

    # Destaque suave do anel redundante central, se os 4 vértices estiverem presentes
    anel_ids = ["armazenamento", "controle", "medico", "habitat"]
    if all(mid in posicoes for mid in anel_ids):
        pts = [posicoes[mid] for mid in anel_ids]
        page.polygon(pts, fill=COLORS["sky_50"], stroke=COLORS["sky_100"], line_width=1.0)
        mid_x = sum(p[0] for p in pts) / 4.0
        mid_y = sum(p[1] for p in pts) / 4.0
        page.text(mid_x, mid_y + 5.0, "ANEL REDUNDANTE", font="F2", size=7.2, color=COLORS["sky_600"], align="center")
        page.text(mid_x, mid_y - 5.5, "(rotas alternativas)", font="F1", size=6.6, color=COLORS["slate_500"], align="center")

    # 2. Arestas e rótulos de peso em km
    for origem, destino, distancia in arestas:
        x1, y1 = posicoes[origem]
        x2, y2 = posicoes[destino]
        chave = tuple(sorted((origem, destino)))
        is_ponte = chave in analise["pontes"]
        is_minima = chave in analise["arestas_minima"]
        is_alt = chave in analise["arestas_alternativa"]

        if is_ponte:
            edge_color = COLORS["orange_600"]
            edge_width = 2.2
            edge_dash = (5.5, 3.0)
            pill_fill = COLORS["orange_100"]
            pill_stroke = COLORS["orange_600"]
            pill_text = COLORS["orange_600"]
        elif is_minima:
            edge_color = COLORS["sky_600"]
            edge_width = 2.8
            edge_dash = None
            pill_fill = COLORS["sky_100"]
            pill_stroke = COLORS["sky_600"]
            pill_text = COLORS["sky_600"]
        elif is_alt:
            edge_color = COLORS["slate_600"]
            edge_width = 2.2
            edge_dash = None
            pill_fill = COLORS["white"]
            pill_stroke = COLORS["slate_500"]
            pill_text = COLORS["slate_700"]
        else:
            edge_color = COLORS["slate_500"]
            edge_width = 1.8
            edge_dash = None
            pill_fill = COLORS["white"]
            pill_stroke = COLORS["slate_300"]
            pill_text = COLORS["slate_700"]

        page.line(x1, y1, x2, y2, edge_color, width=edge_width, dash=edge_dash)

        # Posição da pílula de peso (ponto médio da aresta)
        mx = (x1 + x2) / 2.0
        my = (y1 + y2) / 2.0
        label = f"{fmt_num(distancia)} km"
        pw = text_width(label, "F2", 7.8) + 12.0
        ph = 15.5
        page.rounded_rect(
            mx - pw / 2.0, my - ph / 2.0, pw, ph, 7.5,
            fill=pill_fill, stroke=pill_stroke, line_width=0.95,
        )
        page.text(mx, my - 2.6, label, font="F2", size=7.8, color=pill_text, align="center")

    # 3. Cartões dos módulos (vértices)
    card_w = 132.0
    card_h = 54.0
    hub_id = analise["hub_armazenamento"]
    for mid, dados in modulos.items():
        px, py = posicoes[mid]
        x0 = px - card_w / 2.0
        y0 = py - card_h / 2.0
        categoria, accent, tint = _categoria_modulo(mid, dados, hub_id)

        # Sombra sutil
        page.rounded_rect(x0 + 2.0, y0 - 2.0, card_w, card_h, 6.0, fill=COLORS["slate_200"])
        # Corpo do cartão
        page.rounded_rect(x0, y0, card_w, card_h, 6.0, fill=COLORS["white"], stroke=accent, line_width=1.4)
        # Faixa superior colorida de cabeçalho
        page.rounded_rect(x0 + 1.0, y0 + card_h - 17.5, card_w - 2.0, 16.5, 4.5, fill=tint)
        page.line(x0 + 1.0, y0 + card_h - 17.5, x0 + card_w - 1.0, y0 + card_h - 17.5, COLORS["slate_200"], width=0.6)

        # Nome de exibição ajustado ao cartão (com folga segura até o indicador de status)
        nome = str(dados["nome"])
        max_nome_w = card_w - 30.0
        nome_size = 7.9 if text_width(nome, "F2", 7.9) <= max_nome_w else 7.0
        page.text(x0 + 6.5, y0 + card_h - 12.2, nome, font="F2", size=nome_size, color=COLORS["navy"])

        # Indicador de status ativo
        status_color = COLORS["green_600"] if dados.get("status") == "ativo" else COLORS["rose_600"]
        page.circle(x0 + card_w - 8.5, y0 + card_h - 9.2, 3.0, fill=status_color)

        # Linha intermediária: ID + Prioridade + Categoria (com separação garantida)
        prio = f"P{dados['prioridade']}"
        badge_txt = f"{prio} · {categoria}"
        badge_size = 5.9
        bw = text_width(badge_txt, "F2", badge_size) * 1.08 + 7.5
        badge_x = x0 + card_w - bw - 5.5

        id_txt = f"ID: {mid}"
        id_size = 6.0
        max_id_w = (badge_x - (x0 + 6.5)) - 6.0
        id_w = text_width(id_txt, "F3", id_size)
        if id_w > max_id_w > 0:
            id_size = max(5.0, id_size * (max_id_w / id_w))
        page.text(x0 + 6.5, y0 + 24.5, id_txt, font="F3", size=id_size, color=COLORS["slate_600"])

        page.rounded_rect(badge_x, y0 + 22.0, bw, 10.5, 3.0, fill=accent)
        page.text(badge_x + bw / 2.0, y0 + 25.1, badge_txt, font="F2", size=badge_size, color=COLORS["white"], align="center")

        # Linha inferior: Consumo e Capacidade de Armazenamento
        cons = fmt_num(dados["consumo_kwh"])
        cap = fmt_num(dados["capacidade_kwh"])
        page.text(x0 + 6.5, y0 + 13.0, f"Consumo: {cons} kWh", font="F1", size=6.7, color=COLORS["slate_700"])
        cap_color = COLORS["amber_600"] if mid == hub_id else COLORS["slate_600"]
        cap_font = "F2" if mid == hub_id else "F1"
        page.text(x0 + 6.5, y0 + 4.5, f"Armaz.: {cap} kWh", font=cap_font, size=6.7, color=cap_color)
        com_txt = "Com: Sim" if dados.get("comunicacao") else "Com: Não"
        page.text(x0 + card_w - 6.0, y0 + 4.5, com_txt, font="F1", size=6.4, color=COLORS["slate_500"], align="right")

    # 4. Painel lateral direito (Legenda + Explicação + Conexões Críticas)
    sx = cx + cw + 12.0
    sw = PAGE_W - sx - 22.0  # ~212 pt

    # Card A: Legenda
    leg_h = 148.0
    leg_y = cy + ch - leg_h
    page.rounded_rect(sx, leg_y, sw, leg_h, 7.0, fill=COLORS["white"], stroke=COLORS["slate_300"], line_width=0.9)
    page.rounded_rect(sx + 1.0, leg_y + leg_h - 21.0, sw - 2.0, 20.0, 5.5, fill=COLORS["slate_100"])
    page.text(sx + 10.0, leg_y + leg_h - 14.2, "LEGENDA DO MAPA", font="F2", size=8.0, color=COLORS["navy"])

    y_cur = leg_y + leg_h - 34.0
    hub_cap_txt = fmt_num(modulos[hub_id]["capacidade_kwh"])
    node_items = [
        (COLORS["amber_600"], COLORS["amber_50"], f"Armazenamento (hub central · {hub_cap_txt} kWh)"),
        (COLORS["rose_600"], COLORS["rose_50"], "Módulo Essencial (crítico · P1)"),
        (COLORS["blue_600"], COLORS["blue_50"], "Módulo Operacional (P2–P4)"),
    ]
    for stroke_c, fill_c, desc in node_items:
        page.rounded_rect(sx + 10.0, y_cur - 2.5, 13.0, 9.5, 2.5, fill=fill_c, stroke=stroke_c, line_width=1.2)
        page.text(sx + 28.0, y_cur, desc, font="F1", size=7.1, color=COLORS["slate_700"])
        y_cur -= 16.5

    page.line(sx + 10.0, y_cur + 7.0, sx + sw - 10.0, y_cur + 7.0, COLORS["slate_200"], width=0.6)
    y_cur -= 4.0

    edge_items = [
        (COLORS["sky_600"], 2.4, None, "Rota mínima (anel redundante)"),
        (COLORS["slate_600"], 2.0, None, "Rota alternativa (anel redundante)"),
        (COLORS["orange_600"], 2.0, (4.5, 2.5), "Conexão crítica / ponte (isola módulos)"),
    ]
    for color_e, lw_e, dash_e, desc in edge_items:
        page.line(sx + 10.0, y_cur + 2.5, sx + 26.0, y_cur + 2.5, color_e, width=lw_e, dash=dash_e)
        page.text(sx + 31.0, y_cur, desc, font="F1", size=7.1, color=COLORS["slate_700"])
        y_cur -= 16.0

    page.circle(sx + 16.5, y_cur + 2.5, 2.8, fill=COLORS["green_600"])
    page.text(sx + 28.0, y_cur, "Status ativo · Peso único em km (sem setas)", font="F1", size=6.9, color=COLORS["slate_500"])

    # Card B: Desenho da Rede e Rotas Alternativas
    desc_h = 154.0
    desc_y = leg_y - 10.0 - desc_h
    page.rounded_rect(sx, desc_y, sw, desc_h, 7.0, fill=COLORS["white"], stroke=COLORS["slate_300"], line_width=0.9)
    page.rounded_rect(sx + 1.0, desc_y + desc_h - 21.0, sw - 2.0, 20.0, 5.5, fill=COLORS["slate_100"])
    page.text(sx + 10.0, desc_y + desc_h - 14.2, "DESENHO E ROTAS ALTERNATIVAS", font="F2", size=8.0, color=COLORS["navy"])

    y_cur = desc_y + desc_h - 33.5
    p1 = (
        "A malha nominal combina um anel redundante central (armazenamento, controle, "
        "medico e habitat) com ramais radiais para oxigenio, comunicacao, agricultura e laboratorio."
    )
    for line in wrap_text(p1, "F1", 7.1, sw - 20.0):
        page.text(sx + 10.0, y_cur, line, font="F1", size=7.1, color=COLORS["slate_700"])
        y_cur -= 10.0

    y_cur -= 4.0
    if analise["rota_minima"]:
        cam_min, dist_min = analise["rota_minima"]
        page.rounded_rect(sx + 9.0, y_cur - 15.0, sw - 18.0, 23.0, 4.0, fill=COLORS["sky_50"], stroke=COLORS["sky_100"], line_width=0.8)
        page.text(sx + 14.0, y_cur - 1.5, f"Rota mínima ({fmt_num(dist_min)} km):", font="F2", size=7.0, color=COLORS["sky_600"])
        page.text(sx + 14.0, y_cur - 11.0, " -> ".join(cam_min), font="F3", size=6.6, color=COLORS["navy"])
        y_cur -= 28.0

    if analise["rota_alternativa"]:
        cam_alt, dist_alt = analise["rota_alternativa"]
        page.rounded_rect(sx + 9.0, y_cur - 15.0, sw - 18.0, 23.0, 4.0, fill=COLORS["slate_50"], stroke=COLORS["slate_200"], line_width=0.8)
        page.text(sx + 14.0, y_cur - 1.5, f"Rota alternativa ({fmt_num(dist_alt)} km):", font="F2", size=7.0, color=COLORS["slate_700"])
        page.text(sx + 14.0, y_cur - 11.0, " -> ".join(cam_alt), font="F3", size=6.6, color=COLORS["navy"])
        y_cur -= 27.0

    nota = "Nota: Dijkstra minimiza distância (km), indicador distinto da perda energética."
    for line in wrap_text(nota, "F1", 6.6, sw - 20.0):
        page.text(sx + 10.0, y_cur, line, font="F1", size=6.6, color=COLORS["slate_500"])
        y_cur -= 9.0

    # Card C: Conexões Críticas (Pontes)
    crit_y = cy
    crit_h = desc_y - 10.0 - cy
    page.rounded_rect(sx, crit_y, sw, crit_h, 7.0, fill=COLORS["white"], stroke=COLORS["slate_300"], line_width=0.9)
    page.rounded_rect(sx + 1.0, crit_y + crit_h - 21.0, sw - 2.0, 20.0, 5.5, fill=COLORS["orange_100"])
    page.text(
        sx + 10.0, crit_y + crit_h - 14.2,
        f"CONEXÕES CRÍTICAS ({len(analise['pontes'])} PONTES)",
        font="F2", size=8.0, color=COLORS["orange_600"],
    )

    y_cur = crit_y + crit_h - 33.5
    # Ordena pontes destacando primeiro as que isolam módulos essenciais
    pesos_map = {tuple(sorted((a, b))): d for a, b, d in arestas}
    pontes_ord = sorted(
        analise["pontes"].items(),
        key=lambda item: (
            not any(modulos[m].get("essencial") for m in item[1]),
            item[0],
        ),
    )
    for (u, v), isolados in pontes_ord:
        dist = pesos_map[(u, v)]
        tem_essencial = any(modulos[m].get("essencial") for m in isolados)
        badge_c = COLORS["rose_600"] if tem_essencial else COLORS["orange_600"]
        page.circle(sx + 13.5, y_cur + 2.4, 2.4, fill=badge_c)
        page.text(sx + 20.0, y_cur, f"{u} – {v} ({fmt_num(dist)} km)", font="F2", size=6.9, color=COLORS["navy"])
        isol_txt = ", ".join(isolados)
        sufixo = " [ESSENCIAL]" if tem_essencial else ""
        page.text(sx + 20.0, y_cur - 9.0, f"Isola: {isol_txt}{sufixo}", font="F1", size=6.5, color=badge_c if tem_essencial else COLORS["slate_600"])
        y_cur -= 23.0

    desenhar_rodape(page, 1, 2)
    return page


def desenhar_pagina_2(
    modulos: dict[str, dict],
    arestas: list[tuple[str, str, float]],
    grafo: dict[str, dict[str, float]],
    ids_matriz: list[str],
    matriz: list[list[float | None]],
    analise: dict,
) -> PageCanvas:
    page = PageCanvas()
    page.rect(0, 0, PAGE_W, PAGE_H, fill=COLORS["white"])

    kpis = [
        (f"{fmt_num(analise['consumo_essenciais'])} kWh", "Consumo essenciais"),
        (f"{len(analise['pontes'])} Pontes", "Conexões críticas"),
        (f"{len(ids_matriz)}x{len(ids_matriz)}", "Matriz simétrica"),
    ]
    desenhar_cabecalho(
        page,
        "AURORA SIGER — Inventário de Módulos, Arestas e Matriz de Adjacência",
        "Auditoria de correspondência direta com MODULOS, ARESTAS e matriz_adjacencia de arquivos_auxiliares/dados.py",
        kpis,
    )

    # 1. Tabela de Módulos (metade superior)
    tx = 22.0
    tw = PAGE_W - 44.0  # 797.89 pt
    top_y = 516.0
    page.text(tx, top_y, "1. MÓDULOS DA COLÔNIA (MODULOS)", font="F2", size=9.2, color=COLORS["navy"])
    page.text(
        tx + tw, top_y,
        "Prioridade menor = atendimento primeiro · Consumo por intervalo (kWh)",
        font="F1", size=7.4, color=COLORS["slate_500"], align="right",
    )

    cols = [
        ("ID", 96.0, "left"),
        ("Módulo", 154.0, "left"),
        ("Consumo (kWh)", 88.0, "right"),
        ("Armazen. (kWh)", 92.0, "right"),
        ("Prioridade", 68.0, "center"),
        ("Comunicação", 78.0, "center"),
        ("Status", 64.0, "center"),
        ("Classificação", 96.0, "center"),
        ("Grau", 61.89, "center"),
    ]
    row_h = 20.5
    header_y = top_y - 24.0
    page.rounded_rect(tx, header_y, tw, row_h, 4.0, fill=COLORS["navy"])
    cx = tx
    for label, w, align in cols:
        lx = cx + 7.0 if align == "left" else (cx + w - 7.0 if align == "right" else cx + w / 2.0)
        page.text(lx, header_y + 7.0, label, font="F2", size=7.5, color=COLORS["white"], align=align)
        cx += w

    hub_id = analise["hub_armazenamento"]
    ordenados = sorted(modulos.items(), key=lambda kv: (kv[1]["prioridade"], kv[0]))
    y_row = header_y - row_h
    for idx, (mid, d) in enumerate(ordenados):
        bg = COLORS["slate_50"] if idx % 2 == 1 else COLORS["white"]
        page.rect(tx, y_row, tw, row_h, fill=bg, stroke=COLORS["slate_200"], line_width=0.5)
        categoria, accent, tint = _categoria_modulo(mid, d, hub_id)
        valores = [
            (mid, "F3", COLORS["navy"]),
            (str(d["nome"]), "F2" if d.get("essencial") or mid == hub_id else "F1", COLORS["navy"]),
            (f"{fmt_num(d['consumo_kwh'])} kWh", "F1", COLORS["slate_700"]),
            (f"{fmt_num(d['capacidade_kwh'])} kWh", "F2" if mid == hub_id else "F1", COLORS["amber_600"] if mid == hub_id else COLORS["slate_700"]),
            (f"P{d['prioridade']}", "F2", accent if d.get("essencial") else COLORS["slate_700"]),
            ("Sim" if d.get("comunicacao") else "Não", "F1", COLORS["slate_700"]),
            (str(d["status"]), "F2", COLORS["green_600"] if d.get("status") == "ativo" else COLORS["rose_600"]),
            ("Essencial" if d.get("essencial") else ("Reserva (Hub)" if mid == hub_id else "Operacional"), "F2", accent),
            (str(len(grafo[mid])), "F2", COLORS["slate_700"]),
        ]
        cx = tx
        for (val, fnt, col), (_, w, align) in zip(valores, cols):
            lx = cx + 7.0 if align == "left" else (cx + w - 7.0 if align == "right" else cx + w / 2.0)
            page.text(lx, y_row + 6.8, val, font=fnt, size=7.4, color=col, align=align)
            cx += w
        y_row -= row_h

    # Linha de totais dos módulos
    page.rect(tx, y_row, tw, row_h, fill=COLORS["slate_100"], stroke=COLORS["slate_300"], line_width=0.8)
    total_modulos = max(len(modulos), 1)
    com_ativos = sum(1 for d in modulos.values() if d.get("comunicacao"))
    com_pct = int(round(100.0 * com_ativos / total_modulos))
    ativos_count = sum(1 for d in modulos.values() if d.get("status") == "ativo")
    status_resumo = "Ativos" if ativos_count == len(modulos) else f"{ativos_count}/{len(modulos)} ativos"
    totais = [
        (f"{len(modulos)} módulos", "F2", COLORS["navy"]),
        (f"{len(analise['essenciais'])} essenciais ({fmt_num(analise['consumo_essenciais'])} kWh)", "F2", COLORS["rose_600"]),
        (f"{fmt_num(analise['consumo_total'])} kWh", "F2", COLORS["navy"]),
        (f"{fmt_num(analise['capacidade_total'])} kWh", "F2", COLORS["amber_600"]),
        ("P1–P4", "F2", COLORS["slate_600"]),
        (f"{com_pct}% Sim", "F1", COLORS["slate_600"]),
        (status_resumo, "F2", COLORS["green_600"] if ativos_count == len(modulos) else COLORS["rose_600"]),
        ("Rede nominal", "F1", COLORS["slate_600"]),
        (f"Soma={2 * len(arestas)}", "F1", COLORS["slate_600"]),
    ]
    cx = tx
    for (val, fnt, col), (_, w, align) in zip(totais, cols):
        lx = cx + 7.0 if align == "left" else (cx + w - 7.0 if align == "right" else cx + w / 2.0)
        page.text(lx, y_row + 6.8, val, font=fnt, size=7.3, color=col, align=align)
        cx += w

    # 2. Metade inferior: Esquerda = Lista de Arestas; Direita = Matriz de Adjacência
    sec2_top = y_row - 18.0
    left_w = 392.0
    right_x = tx + left_w + 16.0
    right_w = tw - left_w - 16.0

    page.text(tx, sec2_top, "2. CONEXÕES PONDERADAS (ARESTAS)", font="F2", size=9.0, color=COLORS["navy"])
    page.text(
        tx + left_w, sec2_top,
        "Não dirigidas · Peso em km",
        font="F1", size=7.2, color=COLORS["slate_500"], align="right",
    )

    ecols = [
        ("#", 22.0, "center"),
        ("Origem", 86.0, "left"),
        ("Destino", 80.0, "left"),
        ("Peso", 48.0, "right"),
        ("Papel na Rede", 156.0, "left"),
    ]
    erow_h = 19.0
    eh_y = sec2_top - 22.0
    page.rounded_rect(tx, eh_y, left_w, erow_h, 4.0, fill=COLORS["navy"])
    cx = tx
    for label, w, align in ecols:
        lx = cx + 5.5 if align == "left" else (cx + w - 5.5 if align == "right" else cx + w / 2.0)
        page.text(lx, eh_y + 6.2, label, font="F2", size=7.2, color=COLORS["white"], align=align)
        cx += w

    ey = eh_y - erow_h
    for idx, (u, v, dist) in enumerate(arestas, start=1):
        bg = COLORS["slate_50"] if idx % 2 == 0 else COLORS["white"]
        page.rect(tx, ey, left_w, erow_h, fill=bg, stroke=COLORS["slate_200"], line_width=0.5)
        chave = tuple(sorted((u, v)))
        if chave in analise["pontes"]:
            isol = ", ".join(analise["pontes"][chave])
            papel = f"Ponte (isola {isol})"
            pcolor = COLORS["orange_600"]
        elif chave in analise["arestas_minima"]:
            papel = "Anel redundante (rota mínima)"
            pcolor = COLORS["sky_600"]
        elif chave in analise["arestas_alternativa"]:
            papel = "Anel redundante (alternativa)"
            pcolor = COLORS["slate_700"]
        else:
            papel = "Ligação nominal"
            pcolor = COLORS["slate_600"]

        evals = [
            (str(idx), "F2", COLORS["slate_500"]),
            (u, "F3", COLORS["navy"]),
            (v, "F3", COLORS["navy"]),
            (f"{fmt_num(dist)} km", "F2", COLORS["navy"]),
            (papel, "F2" if chave in analise["pontes"] else "F1", pcolor),
        ]
        cx = tx
        for (val, fnt, col), (_, w, align) in zip(evals, ecols):
            lx = cx + 5.5 if align == "left" else (cx + w - 5.5 if align == "right" else cx + w / 2.0)
            page.text(lx, ey + 6.2, val, font=fnt, size=7.0, color=col, align=align)
            cx += w
        ey -= erow_h

    # Total das arestas
    page.rect(tx, ey, left_w, erow_h, fill=COLORS["slate_100"], stroke=COLORS["slate_300"], line_width=0.8)
    page.text(tx + 8.0, ey + 6.2, f"Total: {len(arestas)} ligações não dirigidas", font="F2", size=7.2, color=COLORS["navy"])
    page.text(tx + 230.5, ey + 6.2, f"{fmt_num(analise['extensao_total'])} km", font="F2", size=7.2, color=COLORS["navy"], align="right")
    page.text(tx + 241.5, ey + 6.2, f"{len(analise['pontes'])} pontes · {len(arestas) - len(analise['pontes'])} no anel", font="F1", size=7.0, color=COLORS["slate_600"])

    # 3. Matriz de Adjacência (direita)
    page.text(right_x, sec2_top, "3. MATRIZ DE ADJACÊNCIA (EM KM)", font="F2", size=9.0, color=COLORS["navy"])
    page.text(
        right_x + right_w, sec2_top,
        "Ordem alfabética · — = None",
        font="F1", size=7.2, color=COLORS["slate_500"], align="right",
    )

    n = len(ids_matriz)
    label_col_w = 72.0
    cell_w = (right_w - label_col_w) / max(n, 1)
    cell_h = 19.0
    mh_y = sec2_top - 22.0

    # Cabeçalho da matriz
    page.rounded_rect(right_x, mh_y, right_w, cell_h, 4.0, fill=COLORS["navy"])
    page.text(right_x + 6.0, mh_y + 6.2, "ID \\ ID", font="F2", size=7.0, color=COLORS["white"])
    for j, col_id in enumerate(ids_matriz):
        abrev = SHORT_LABELS.get(col_id, col_id[:6])
        cx_cell = right_x + label_col_w + j * cell_w + cell_w / 2.0
        page.text(cx_cell, mh_y + 6.2, abrev, font="F2", size=6.6, color=COLORS["white"], align="center")

    my = mh_y - cell_h
    for i, row_id in enumerate(ids_matriz):
        page.rect(right_x, my, label_col_w, cell_h, fill=COLORS["slate_100"], stroke=COLORS["slate_200"], line_width=0.5)
        page.text(right_x + 5.0, my + 6.2, row_id, font="F3", size=6.6, color=COLORS["navy"])
        for j, col_id in enumerate(ids_matriz):
            val = matriz[i][j]
            x_cell = right_x + label_col_w + j * cell_w
            if i == j:
                fill_c = COLORS["slate_100"]
                txt = "0"
                tcol = COLORS["slate_500"]
                fnt = "F1"
            elif val is None:
                fill_c = COLORS["white"]
                txt = "—"
                tcol = COLORS["slate_300"]
                fnt = "F1"
            else:
                chave = tuple(sorted((row_id, col_id)))
                if chave in analise["pontes"]:
                    fill_c = COLORS["orange_100"]
                    tcol = COLORS["orange_600"]
                else:
                    fill_c = COLORS["sky_100"]
                    tcol = COLORS["sky_600"]
                txt = fmt_num(val)
                fnt = "F2"
            page.rect(x_cell, my, cell_w, cell_h, fill=fill_c, stroke=COLORS["slate_200"], line_width=0.5)
            page.text(x_cell + cell_w / 2.0, my + 6.2, txt, font=fnt, size=6.9, color=tcol, align="center")
        my -= cell_h

    # Legenda abaixo da matriz
    page.rect(right_x, my, right_w, cell_h, fill=COLORS["slate_50"], stroke=COLORS["slate_300"], line_width=0.8)
    page.text(
        right_x + 6.0, my + 6.2,
        "Azul: anel redundante · Laranja: ponte crítica · 0: diagonal · —: ausente (None)",
        font="F1", size=6.7, color=COLORS["slate_600"],
    )

    desenhar_rodape(page, 2, 2)
    return page


def gerar_bytes_pdf(modulo_dados: types.ModuleType) -> tuple[bytes, dict]:
    """Gera o conteúdo binário completo do PDF sem mutar os dados recebidos."""
    modulos_orig = copy.deepcopy(modulo_dados.MODULOS)
    arestas_orig = copy.deepcopy(modulo_dados.ARESTAS)

    grafo = modulo_dados.construir_grafo(modulo_dados.MODULOS, modulo_dados.ARESTAS)
    ids_matriz, matriz = modulo_dados.matriz_adjacencia(grafo)
    analise = analisar_topologia(modulo_dados.MODULOS, modulo_dados.ARESTAS, grafo)

    if modulo_dados.MODULOS != modulos_orig or modulo_dados.ARESTAS != arestas_orig:
        raise AssertionError("Os dados de entrada MODULOS/ARESTAS foram mutados durante a geração.")

    p1 = desenhar_pagina_1(modulo_dados.MODULOS, modulo_dados.ARESTAS, analise)
    p2 = desenhar_pagina_2(modulo_dados.MODULOS, modulo_dados.ARESTAS, grafo, ids_matriz, matriz, analise)
    pdf_bytes = build_pdf(
        [p1, p2],
        title="Aurora Siger - Mapa Ponderado da Rede de Energia (SIGIC)",
        author="Davi Coninck Cassaro (Grupo 34 - FIAP PBL Fase 4)",
        subject="Topologia ponderada, módulos críticos, rotas alternativas e matriz de adjacência",
    )
    return pdf_bytes, analise


def _extrair_textos_pdf(pdf_bytes: bytes) -> tuple[int, list[str]]:
    """Extrai o número de páginas e todos os literais de texto dos streams PDF."""
    if not pdf_bytes.startswith(b"%PDF-1.4") or not pdf_bytes.rstrip().endswith(b"%%EOF"):
        raise AssertionError("Arquivo PDF inválido (cabeçalho %PDF-1.4 ou rodapé %%EOF ausente).")

    page_matches = re.findall(rb"/Type /Page\b", pdf_bytes)
    streams = re.findall(rb"stream\n(.*?)\nendstream", pdf_bytes, flags=re.DOTALL)
    textos: list[str] = []
    for raw_stream in streams:
        decoded = zlib.decompress(raw_stream).decode("ascii")
        for match in re.finditer(r"\(((?:\\.|[^\\()])*)\)\s*Tj", decoded):
            raw_lit = match.group(1)
            out = bytearray()
            i = 0
            while i < len(raw_lit):
                ch = raw_lit[i]
                if ch == "\\" and i + 1 < len(raw_lit):
                    nxt = raw_lit[i + 1]
                    if nxt in "01234567" and i + 3 < len(raw_lit):
                        out.append(int(raw_lit[i + 1 : i + 4], 8))
                        i += 4
                        continue
                    out.append(ord(nxt))
                    i += 2
                else:
                    out.append(ord(ch))
                    i += 1
            textos.append(out.decode("cp1252"))
    return len(page_matches), textos


def verificar_pdf(
    pdf_path: Path,
    modulo_dados: types.ModuleType,
    origem_desc: str,
) -> dict:
    """Compara o PDF existente com os dados reais de ``MODULOS`` e ``ARESTAS``."""
    esperado_bytes, analise = gerar_bytes_pdf(modulo_dados)
    atual_bytes = pdf_path.read_bytes()

    if atual_bytes != esperado_bytes:
        raise AssertionError(
            f"{pdf_path} diverge do PDF gerado a partir de {origem_desc}. "
            "Regere o arquivo antes de empacotar."
        )

    num_paginas, textos = _extrair_textos_pdf(atual_bytes)
    if num_paginas != 2:
        raise AssertionError(f"Esperadas 2 páginas, encontradas {num_paginas}.")

    blob = "\n".join(textos)
    # Verifica presença de todos os vértices, nomes, consumos e capacidades
    for mid, d in modulo_dados.MODULOS.items():
        for esperado in (
            mid,
            str(d["nome"]),
            f"{fmt_num(d['consumo_kwh'])} kWh",
            f"{fmt_num(d['capacidade_kwh'])} kWh",
            f"P{d['prioridade']}",
        ):
            if esperado not in blob:
                raise AssertionError(f"Informação do módulo {mid!r} ausente no PDF: {esperado!r}")

    # Verifica presença de todas as arestas e seus pesos em km
    for u, v, dist in modulo_dados.ARESTAS:
        peso_txt = f"{fmt_num(dist)} km"
        if u not in blob or v not in blob or peso_txt not in blob:
            raise AssertionError(f"Aresta ({u}, {v}, {dist}) ausente no PDF.")

    # Verifica totais e rotas alternativas
    for esperado in (
        f"{fmt_num(analise['extensao_total'])} km",
        f"{fmt_num(analise['consumo_total'])} kWh",
        f"{fmt_num(analise['capacidade_total'])} kWh",
        "Grafo não dirigido",
        "LEGENDA DO MAPA",
    ):
        if esperado not in blob:
            raise AssertionError(f"Elemento obrigatório ausente no PDF: {esperado!r}")

    if analise["rota_minima"]:
        cam, dist = analise["rota_minima"]
        if " -> ".join(cam) not in blob or f"{fmt_num(dist)} km" not in blob:
            raise AssertionError("Rota mínima ausente no PDF.")
    if analise["rota_alternativa"]:
        cam, dist = analise["rota_alternativa"]
        if " -> ".join(cam) not in blob or f"{fmt_num(dist)} km" not in blob:
            raise AssertionError("Rota alternativa ausente no PDF.")

    return {
        "arquivo": str(pdf_path),
        "tamanho_bytes": len(atual_bytes),
        "paginas": num_paginas,
        "modulos": len(modulo_dados.MODULOS),
        "arestas": len(modulo_dados.ARESTAS),
        "extensao_km": analise["extensao_total"],
        "pontes": len(analise["pontes"]),
        "origem": origem_desc,
    }


def main(argv: list[str] | None = None) -> int:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Gera e verifica o mapa ponderado da colônia Aurora Siger em PDF."
    )
    parser.add_argument(
        "--dados",
        type=Path,
        default=None,
        help="Caminho alternativo para dados.py (padrão: arquivos_auxiliares/dados.py).",
    )
    parser.add_argument(
        "--git-ref",
        type=str,
        default=None,
        help="Commit ou ref Git contendo arquivos_auxiliares/dados.py (#2).",
    )
    parser.add_argument(
        "--saida",
        type=Path,
        default=repo_root / "rede_colonia.pdf",
        help="Caminho de saída do PDF (padrão: rede_colonia.pdf na raiz do repositório).",
    )
    parser.add_argument(
        "--verificar",
        type=Path,
        default=None,
        help="Valida correspondência exata do PDF indicado contra os dados da rede sem sobrescrevê-lo.",
    )
    args = parser.parse_args(argv)

    modulo_dados, origem_desc = carregar_dados(repo_root, dados_path=args.dados, git_ref=args.git_ref)

    if args.verificar is not None:
        resumo = verificar_pdf(args.verificar, modulo_dados, origem_desc)
        print(
            f"OK: {resumo['arquivo']} validado ({resumo['paginas']} páginas, "
            f"{resumo['tamanho_bytes']} bytes, {resumo['modulos']} módulos, "
            f"{resumo['arestas']} arestas, {fmt_num(resumo['extensao_km'])} km, "
            f"{resumo['pontes']} pontes) contra {resumo['origem']}."
        )
        return 0

    pdf_bytes, analise = gerar_bytes_pdf(modulo_dados)
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    args.saida.write_bytes(pdf_bytes)
    print(
        f"Gerado: {args.saida} ({len(pdf_bytes)} bytes, 2 páginas) a partir de {origem_desc} "
        f"[{len(modulo_dados.MODULOS)} módulos, {len(modulo_dados.ARESTAS)} arestas, "
        f"{fmt_num(analise['extensao_total'])} km, {len(analise['pontes'])} pontes]."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
