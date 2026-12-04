#!/usr/bin/env python3
"""Empacotador e validador oficial da entrega do Grupo 34 (FIAP PBL Fase 4).

Gera em ``entregaveis/`` (workspace local, fora do Git público) o arquivo ZIP
pronto para upload no FIAP ON, contendo na raiz:
- ``codigo_fonte.py``
- ``rede_colonia.pdf``
- ``link_video.txt`` (gerado a partir de arquivo de entrada privado)
- ``documentacao_complementar.pdf`` (quando utilizado/presente)
- ``arquivos_auxiliares/`` (pacote Python e recursos auxiliares do SIGIC)

Um vídeo MP4 renderizado pode ser validado e copiado opcionalmente para
``entregaveis/`` **fora do ZIP**, evitando inflar o upload do portal.

Usa exclusivamente Python 3.11+ e biblioteca padrão.
"""

from __future__ import annotations

import argparse
import ast
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Any
import urllib.error
import urllib.parse
import urllib.request
import zipfile

NOME_ZIP_PADRAO = "FIAP_PBL_Fase4_Grupo34_Aurora_Siger.zip"
NOME_MANIFESTO_PADRAO = "manifesto_entrega.json"

ARQUIVO_CODIGO_FONTE = "codigo_fonte.py"
ARQUIVO_MAPA_PDF = "rede_colonia.pdf"
ARQUIVO_LINK_VIDEO_ZIP = "link_video.txt"
ARQUIVO_DOC_COMPLEMENTAR = "documentacao_complementar.pdf"
DIRETORIO_AUXILIAR = "arquivos_auxiliares"

ARQUIVOS_OBRIGATORIOS_RAIZ = (
    ARQUIVO_CODIGO_FONTE,
    ARQUIVO_MAPA_PDF,
    ARQUIVO_LINK_VIDEO_ZIP,
)

EXTENSOES_VIDEO_PROIBIDAS_NO_ZIP = frozenset(
    {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v"}
)
DIRETORIOS_IGNORADOS = frozenset(
    {"__pycache__", ".pytest_cache", ".mypy_cache", ".git", ".venv"}
)
ARQUIVOS_IGNORADOS = frozenset({".DS_Store", "Thumbs.db"})
EXTENSOES_IGNORADAS = frozenset({".pyc", ".pyo"})

HOSTS_PLACEHOLDER = frozenset(
    {
        "example.com",
        "www.example.com",
        "example.org",
        "www.example.org",
        "example.net",
        "www.example.net",
        "localhost",
        "127.0.0.1",
        "0.0.0.0",
        "test.com",
        "teste.com",
        "seu-link.com",
        "placeholder.com",
    }
)

TRECHOS_PLACEHOLDER = (
    "seu_link",
    "seu-link",
    "seu_video",
    "seu-video",
    "placeholder",
    "coloque_aqui",
    "inserir_link",
    "link_aqui",
    "todo",
    "tbd",
    "ficticio",
    "dummy",
    "fake",
)

IDS_YOUTUBE_FICTICIOS = frozenset(
    {
        "00000000000",
        "11111111111",
        "12345678901",
        "xxxxxxxxxxx",
        "abcdefghijk",
        "seu_id_aqui",
        "placeholder",
        "video_id_11",
    }
)

HOSTS_YOUTUBE = frozenset(
    {
        "youtube.com",
        "www.youtube.com",
        "m.youtube.com",
        "youtu.be",
    }
)

PADRAO_ID_YOUTUBE = re.compile(r"^[A-Za-z0-9_-]{11}$")


class ErroValidacaoEntrega(ValueError):
    """Erro levantado quando algum critério obrigatório da entrega falha."""


def calcular_sha256_bytes(dados: bytes) -> str:
    """Retorna o digest SHA-256 em hexadecimal para ``dados``."""
    return hashlib.sha256(dados).hexdigest()


def calcular_sha256_arquivo(caminho: Path) -> str:
    """Calcula o SHA-256 de um arquivo em blocos sem carregar tudo em memória."""
    h = hashlib.sha256()
    with caminho.open("rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def mascarar_url_para_log(url: str) -> str:
    """Retorna representação segura da URL para logs/manifestos sem expor o link."""
    parsed = urllib.parse.urlparse(url)
    host = parsed.netloc or "<host-desconhecido>"
    digest = calcular_sha256_bytes(url.encode("utf-8"))[:12]
    return f"{parsed.scheme}://{host}/<oculto:sha256={digest}>"


def arquivo_rastreado_no_git(caminho: Path, raiz_repo: Path) -> bool:
    """Retorna True se ``caminho`` estiver rastreado (tracked) no repositório Git."""
    try:
        caminho_resolvido = caminho.resolve()
        raiz_resolvida = raiz_repo.resolve()
        relativo = caminho_resolvido.relative_to(raiz_resolvida)
    except ValueError:
        return False

    try:
        proc = subprocess.run(
            ["git", "ls-files", "--error-unmatch", "--", str(relativo)],
            cwd=str(raiz_resolvida),
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return False
    return proc.returncode == 0


def obter_metadados_git(raiz_repo: Path) -> dict[str, Any]:
    """Coleta commit, branch e estado da worktree sem falhar fora de um repo Git."""
    info: dict[str, Any] = {
        "disponivel": False,
        "commit": None,
        "branch": None,
        "worktree_limpa": None,
    }
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=str(raiz_repo),
            capture_output=True,
            text=True,
            check=False,
        )
        if commit.returncode != 0:
            return info
        branch = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=str(raiz_repo),
            capture_output=True,
            text=True,
            check=False,
        )
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=str(raiz_repo),
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return info

    info["disponivel"] = True
    info["commit"] = commit.stdout.strip() or None
    info["branch"] = branch.stdout.strip() or None
    info["worktree_limpa"] = (status.stdout.strip() == "") if status.returncode == 0 else None
    return info


def validar_pdf(caminho: Path) -> dict[str, Any]:
    """Valida integridade básica de um arquivo PDF e retorna seus metadados."""
    if not caminho.exists():
        raise ErroValidacaoEntrega(f"Arquivo PDF obrigatório não encontrado: {caminho}")
    if not caminho.is_file():
        raise ErroValidacaoEntrega(f"Caminho de PDF não é um arquivo regular: {caminho}")
    if caminho.suffix.lower() != ".pdf":
        raise ErroValidacaoEntrega(f"Arquivo esperado com extensão .pdf: {caminho.name}")

    tamanho = caminho.stat().st_size
    if tamanho == 0:
        raise ErroValidacaoEntrega(f"Arquivo PDF está vazio: {caminho}")

    with caminho.open("rb") as f:
        cabecalho = f.read(16)
        if not cabecalho.startswith(b"%PDF-"):
            raise ErroValidacaoEntrega(
                f"Arquivo não possui assinatura PDF válida (%PDF-): {caminho.name}"
            )
        f.seek(max(0, tamanho - 4096))
        cauda = f.read(4096)
        if b"%%EOF" not in cauda:
            raise ErroValidacaoEntrega(
                f"Arquivo PDF parece truncado (marcador %%EOF ausente): {caminho.name}"
            )

    return {
        "caminho": str(caminho),
        "nome": caminho.name,
        "tamanho_bytes": tamanho,
        "sha256": calcular_sha256_arquivo(caminho),
    }


def validar_video_mp4(caminho_mp4: Path) -> dict[str, Any]:
    """Valida um arquivo MP4 opcional (mantido sempre fora do ZIP)."""
    if not caminho_mp4.exists():
        raise ErroValidacaoEntrega(f"Arquivo MP4 informado não encontrado: {caminho_mp4}")
    if not caminho_mp4.is_file():
        raise ErroValidacaoEntrega(f"Caminho MP4 não é um arquivo regular: {caminho_mp4}")
    if caminho_mp4.suffix.lower() != ".mp4":
        raise ErroValidacaoEntrega(
            f"O vídeo opcional deve ter extensão .mp4 (recebido: {caminho_mp4.name})."
        )

    tamanho = caminho_mp4.stat().st_size
    if tamanho < 12:
        raise ErroValidacaoEntrega(f"Arquivo MP4 inválido ou muito pequeno: {caminho_mp4}")

    with caminho_mp4.open("rb") as f:
        cabecalho = f.read(12)
    if cabecalho[4:8] != b"ftyp":
        raise ErroValidacaoEntrega(
            f"Arquivo não possui assinatura ISO BMFF/MP4 válida ('ftyp'): {caminho_mp4.name}"
        )

    return {
        "caminho": str(caminho_mp4),
        "nome": caminho_mp4.name,
        "tamanho_bytes": tamanho,
        "tamanho_mb": round(tamanho / (1024 * 1024), 2),
        "sha256": calcular_sha256_arquivo(caminho_mp4),
    }


def _extrair_id_youtube(parsed: urllib.parse.ParseResult) -> str:
    host = (parsed.hostname or "").lower()
    partes = [p for p in parsed.path.split("/") if p]

    if host == "youtu.be":
        if len(partes) != 1:
            raise ErroValidacaoEntrega(
                "URL curta youtu.be deve apontar diretamente para o ID do vídeo."
            )
        return partes[0]

    if partes == ["watch"]:
        query = urllib.parse.parse_qs(parsed.query)
        valores = query.get("v", [])
        if len(valores) != 1 or not valores[0]:
            raise ErroValidacaoEntrega(
                "URL do YouTube (/watch) deve conter o parâmetro único 'v=<ID>'."
            )
        return valores[0]

    if len(partes) == 2 and partes[0] in {"shorts", "live", "embed"}:
        return partes[1]

    raise ErroValidacaoEntrega(
        "Formato de URL do YouTube não reconhecido. Use https://youtu.be/<ID> ou "
        "https://www.youtube.com/watch?v=<ID>."
    )


def validar_url_video(
    url_bruta: str,
    *,
    permitir_outro_host: bool = False,
    verificar_acesso: bool = False,
    timeout_http: float = 10.0,
) -> str:
    """Valida a URL do vídeo de demonstração, rejeitando URLs fictícias."""
    url = url_bruta.strip()
    if not url:
        raise ErroValidacaoEntrega("A URL do vídeo está vazia.")
    if any(ch.isspace() for ch in url):
        raise ErroValidacaoEntrega("A URL do vídeo não pode conter espaços ou quebras de linha.")

    parsed = urllib.parse.urlparse(url)
    if parsed.scheme.lower() != "https":
        raise ErroValidacaoEntrega(
            "A URL do vídeo deve usar HTTPS (ex.: https://youtu.be/<ID>)."
        )

    host = (parsed.hostname or "").lower()
    if not host or "." not in host:
        raise ErroValidacaoEntrega("A URL do vídeo não possui um domínio público válido.")

    if host in HOSTS_PLACEHOLDER or host.endswith(".example") or host.endswith(".invalid"):
        raise ErroValidacaoEntrega(
            f"URL fictícia ou de exemplo não permitida ({host}). Informe a URL real do vídeo."
        )

    url_lower = url.lower()
    for trecho in TRECHOS_PLACEHOLDER:
        if trecho in url_lower:
            raise ErroValidacaoEntrega(
                f"URL parece ser um placeholder ('{trecho}'). Não use URL fictícia."
            )

    if not permitir_outro_host:
        if host not in HOSTS_YOUTUBE:
            raise ErroValidacaoEntrega(
                f"Host '{host}' não é do YouTube. Publique como Não listado no YouTube "
                "ou use --permitir-outro-host caso autorizado."
            )
        video_id = _extrair_id_youtube(parsed)
        if not PADRAO_ID_YOUTUBE.match(video_id) or video_id.lower() in IDS_YOUTUBE_FICTICIOS:
            raise ErroValidacaoEntrega(
                "ID do vídeo no YouTube inválido ou fictício. Verifique o link publicado."
            )
        if len(set(video_id.lower())) == 1:
            raise ErroValidacaoEntrega(
                "ID do vídeo no YouTube parece fictício (caracteres repetidos)."
            )

    if verificar_acesso:
        _verificar_acesso_http_url(url, host=host, timeout_http=timeout_http)

    return url


def _verificar_acesso_http_url(url: str, *, host: str, timeout_http: float) -> None:
    """Verifica via HTTP (stdlib) se o link responde sem exigir login."""
    if host in HOSTS_YOUTUBE:
        oembed = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(
            url, safe=""
        )
        req = urllib.request.Request(
            oembed,
            headers={"User-Agent": "SIGIC-Entrega-Validador/1.0"},
            method="GET",
        )
    else:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "SIGIC-Entrega-Validador/1.0"},
            method="HEAD",
        )
    try:
        with urllib.request.urlopen(req, timeout=timeout_http) as resp:
            status = getattr(resp, "status", 200)
            if not (200 <= status < 400):
                raise ErroValidacaoEntrega(
                    f"Verificação HTTP da URL retornou status inesperado: {status}."
                )
    except urllib.error.HTTPError as exc:
        raise ErroValidacaoEntrega(
            f"A URL do vídeo não abriu publicamente/não listada (HTTP {exc.code})."
        ) from exc
    except urllib.error.URLError as exc:
        raise ErroValidacaoEntrega(
            f"Falha de rede ao verificar a URL do vídeo: {exc.reason}"
        ) from exc


def carregar_e_validar_url_video(
    caminho_privado: Path,
    *,
    raiz_repo: Path | None = None,
    verificar_git: bool = True,
    permitir_outro_host: bool = False,
    verificar_acesso: bool = False,
    timeout_http: float = 10.0,
) -> str:
    """Lê a URL de um arquivo local privado e valida formato e privacidade."""
    if not caminho_privado.exists():
        raise ErroValidacaoEntrega(
            f"Arquivo privado de link do vídeo não encontrado: {caminho_privado}"
        )
    if not caminho_privado.is_file():
        raise ErroValidacaoEntrega(
            f"O caminho de link do vídeo não é um arquivo regular: {caminho_privado}"
        )

    if verificar_git and raiz_repo is not None and arquivo_rastreado_no_git(caminho_privado, raiz_repo):
        raise ErroValidacaoEntrega(
            f"O arquivo de URL '{caminho_privado}' está rastreado no Git! "
            "Mova o arquivo com o link não listado para fora do versionamento público "
            "(ex.: fora do repositório ou em caminho privado não rastreado)."
        )

    try:
        conteudo = caminho_privado.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise ErroValidacaoEntrega(
            f"O arquivo de link do vídeo deve estar codificado em UTF-8: {caminho_privado}"
        ) from exc

    linhas = [linha.strip() for linha in conteudo.splitlines() if linha.strip()]
    if not linhas:
        raise ErroValidacaoEntrega(
            f"O arquivo privado de link do vídeo está vazio: {caminho_privado}"
        )
    if len(linhas) > 1:
        raise ErroValidacaoEntrega(
            f"O arquivo privado de link deve conter exatamente uma URL (encontradas {len(linhas)} linhas)."
        )

    return validar_url_video(
        linhas[0],
        permitir_outro_host=permitir_outro_host,
        verificar_acesso=verificar_acesso,
        timeout_http=timeout_http,
    )


def validar_codigo_python(
    caminho: Path,
    *,
    modulos_locais_permitidos: set[str] | None = None,
    permitir_vazio: bool = False,
) -> dict[str, Any]:
    """Valida sintaxe Python 3.11 e garante uso exclusivo da biblioteca padrão + pacote local."""
    if not caminho.exists():
        raise ErroValidacaoEntrega(f"Arquivo Python obrigatório não encontrado: {caminho}")
    if not caminho.is_file():
        raise ErroValidacaoEntrega(f"Caminho Python não é um arquivo regular: {caminho}")

    try:
        codigo = caminho.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise ErroValidacaoEntrega(f"Arquivo Python não está em UTF-8 válido: {caminho}") from exc

    if not codigo.strip() and not permitir_vazio:
        raise ErroValidacaoEntrega(f"Arquivo Python está vazio: {caminho}")

    try:
        arvore = ast.parse(codigo, filename=str(caminho))
    except SyntaxError as exc:
        raise ErroValidacaoEntrega(
            f"Erro de sintaxe em {caminho.name} (linha {exc.lineno}): {exc.msg}"
        ) from exc

    permitidos = set(sys.stdlib_module_names) | {"__future__"}
    if modulos_locais_permitidos:
        permitidos |= modulos_locais_permitidos

    externos: set[str] = set()
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            for alias in no.names:
                raiz_modulo = alias.name.split(".")[0]
                if raiz_modulo not in permitidos:
                    externos.add(raiz_modulo)
        elif isinstance(no, ast.ImportFrom):
            if no.level and no.level > 0:
                continue
            if no.module:
                raiz_modulo = no.module.split(".")[0]
                if raiz_modulo not in permitidos:
                    externos.add(raiz_modulo)

    if externos:
        lista = ", ".join(sorted(externos))
        raise ErroValidacaoEntrega(
            f"Imports externos não permitidos em {caminho.name}: {lista}. "
            "O projeto deve rodar apenas com biblioteca padrão do Python 3.11."
        )

    return {
        "caminho": str(caminho),
        "nome": caminho.name,
        "tamanho_bytes": caminho.stat().st_size,
        "sha256": calcular_sha256_arquivo(caminho),
    }


def coletar_arquivos_auxiliares(diretorio_auxiliar: Path) -> list[Path]:
    """Coleta e valida arquivos de ``arquivos_auxiliares/`` para inclusão no ZIP."""
    if not diretorio_auxiliar.exists():
        raise ErroValidacaoEntrega(
            f"Diretório obrigatório não encontrado: {diretorio_auxiliar}"
        )
    if not diretorio_auxiliar.is_dir():
        raise ErroValidacaoEntrega(
            f"O caminho esperado para arquivos auxiliares não é um diretório: {diretorio_auxiliar}"
        )

    arquivos: list[Path] = []
    for raiz, dirs, nomes in os.walk(diretorio_auxiliar):
        dirs[:] = sorted(d for d in dirs if d not in DIRETORIOS_IGNORADOS)
        for nome in sorted(nomes):
            if nome in ARQUIVOS_IGNORADOS:
                continue
            caminho = Path(raiz) / nome
            sufixo = caminho.suffix.lower()
            if sufixo in EXTENSOES_IGNORADAS:
                continue
            if sufixo in EXTENSOES_VIDEO_PROIBIDAS_NO_ZIP:
                raise ErroValidacaoEntrega(
                    f"Arquivo de vídeo não pode ficar em {DIRETORIO_AUXILIAR}/ "
                    f"nem entrar no ZIP: {caminho.name}"
                )
            arquivos.append(caminho)

    arquivos_py = [p for p in arquivos if p.suffix.lower() == ".py"]
    if not arquivos_py:
        raise ErroValidacaoEntrega(
            f"Diretório {DIRETORIO_AUXILIAR}/ não contém módulos Python (.py)."
        )

    stems_locais = {DIRETORIO_AUXILIAR} | {p.stem for p in arquivos_py}
    for arq_py in arquivos_py:
        validar_codigo_python(
            arq_py,
            modulos_locais_permitidos=stems_locais,
            permitir_vazio=(arq_py.name == "__init__.py"),
        )

    return arquivos


def diagnosticar_dependencias(
    raiz_projeto: Path,
    *,
    caminho_link_video: Path | None = None,
    caminho_doc_complementar: Path | None = None,
    caminho_video_mp4: Path | None = None,
    permitir_outro_host: bool = False,
    verificar_git: bool = True,
) -> dict[str, Any]:
    """Inspeciona quais artefatos da entrega #10 já estão disponíveis e o que falta."""
    raiz = raiz_projeto.resolve()
    itens: list[dict[str, Any]] = []

    def registrar(
        chave: str,
        obrigatorio: bool,
        issues: str,
        caminho: Path | None,
        validador: Any,
        detalhe_ausente: str,
    ) -> None:
        if caminho is None:
            itens.append(
                {
                    "item": chave,
                    "obrigatorio": obrigatorio,
                    "issues": issues,
                    "status": "pendente" if obrigatorio else "nao_informado",
                    "detalhe": detalhe_ausente,
                }
            )
            return
        try:
            meta = validador(caminho)
            itens.append(
                {
                    "item": chave,
                    "obrigatorio": obrigatorio,
                    "issues": issues,
                    "status": "ok",
                    "detalhe": meta if isinstance(meta, str) else str(caminho),
                }
            )
        except ErroValidacaoEntrega as exc:
            itens.append(
                {
                    "item": chave,
                    "obrigatorio": obrigatorio,
                    "issues": issues,
                    "status": "pendente" if obrigatorio else "invalido",
                    "detalhe": str(exc),
                }
            )

    registrar(
        ARQUIVO_CODIGO_FONTE,
        True,
        "#1",
        raiz / ARQUIVO_CODIGO_FONTE,
        lambda p: validar_codigo_python(p, modulos_locais_permitidos={DIRETORIO_AUXILIAR}),
        "Aguardando integração do menu SIGIC (#1).",
    )
    registrar(
        f"{DIRETORIO_AUXILIAR}/",
        True,
        "#1, #2, #3, #4, #5, #8",
        raiz / DIRETORIO_AUXILIAR,
        coletar_arquivos_auxiliares,
        "Aguardando pacote de módulos auxiliares (#1, #2, #3, #4, #5, #8).",
    )
    registrar(
        ARQUIVO_MAPA_PDF,
        True,
        "#6",
        raiz / ARQUIVO_MAPA_PDF,
        validar_pdf,
        "Aguardando mapa ponderado da colônia em PDF (#6).",
    )
    registrar(
        "link_video_privado",
        True,
        "#9, #11",
        caminho_link_video,
        lambda p: mascarar_url_para_log(
            carregar_e_validar_url_video(
                p,
                raiz_repo=raiz,
                verificar_git=verificar_git,
                permitir_outro_host=permitir_outro_host,
            )
        ),
        "Informe --link-video <arquivo_privado> após publicar o vídeo Não listado (#9/#11).",
    )

    doc_path = caminho_doc_complementar or (raiz / ARQUIVO_DOC_COMPLEMENTAR)
    if caminho_doc_complementar is not None or doc_path.exists():
        registrar(
            ARQUIVO_DOC_COMPLEMENTAR,
            False,
            "#5, #7, #10",
            doc_path,
            validar_pdf,
            "Opcional — consolidar fontes de #5 e #7 quando prontas.",
        )
    else:
        itens.append(
            {
                "item": ARQUIVO_DOC_COMPLEMENTAR,
                "obrigatorio": False,
                "issues": "#5, #7, #10",
                "status": "nao_informado",
                "detalhe": "Opcional — ainda não gerado; combinar fontes com autores de #5 e #7.",
            }
        )

    registrar(
        "video_mp4_fora_do_zip",
        False,
        "#11",
        caminho_video_mp4,
        validar_video_mp4,
        "Opcional — informar com --video-mp4 para validar e manter fora do ZIP.",
    )

    pendencias = [i for i in itens if i["obrigatorio"] and i["status"] != "ok"]
    return {
        "raiz_projeto": str(raiz),
        "pronto_para_empacotar": len(pendencias) == 0,
        "pendencias_obrigatorias": len(pendencias),
        "itens": itens,
    }


def validar_zip_extraido(
    caminho_zip: Path,
    *,
    pdfs_esperados: dict[str, str],
    url_esperada: str,
    executar_programa: bool = True,
    entradas_stdin: str = "0\n",
    timeout_execucao: float = 15.0,
) -> dict[str, Any]:
    """Extrai o ZIP em pasta limpa, confere integridade e executa ``codigo_fonte.py``."""
    if not caminho_zip.exists():
        raise ErroValidacaoEntrega(f"ZIP não encontrado para validação: {caminho_zip}")

    with zipfile.ZipFile(caminho_zip, "r") as zf:
        arquivo_corrompido = zf.testzip()
        if arquivo_corrompido is not None:
            raise ErroValidacaoEntrega(
                f"ZIP corrompido no membro '{arquivo_corrompido}'."
            )

        nomes = zf.namelist()
        conjunto_nomes = set(nomes)

        for nome in nomes:
            partes = Path(nome).parts
            if nome.startswith("/") or ".." in partes:
                raise ErroValidacaoEntrega(f"Caminho inseguro detectado no ZIP: {nome}")
            if Path(nome).suffix.lower() in EXTENSOES_VIDEO_PROIBIDAS_NO_ZIP:
                raise ErroValidacaoEntrega(
                    f"Arquivo de vídeo encontrado dentro do ZIP (proibido): {nome}"
                )

        for obrigatorio in ARQUIVOS_OBRIGATORIOS_RAIZ:
            if obrigatorio not in conjunto_nomes:
                raise ErroValidacaoEntrega(
                    f"Arquivo obrigatório ausente na raiz do ZIP: {obrigatorio}"
                )

        prefixo_aux = f"{DIRETORIO_AUXILIAR}/"
        if not any(n.startswith(prefixo_aux) and n.endswith(".py") for n in nomes):
            raise ErroValidacaoEntrega(
                f"Pacote '{prefixo_aux}' sem módulos .py dentro do ZIP."
            )

        for nome_pdf in pdfs_esperados:
            if nome_pdf not in conjunto_nomes:
                raise ErroValidacaoEntrega(
                    f"PDF esperado ausente na raiz do ZIP: {nome_pdf}"
                )

        with tempfile.TemporaryDirectory(prefix="sigic_validacao_zip_") as tmp_dir:
            pasta_limpa = Path(tmp_dir)
            zf.extractall(pasta_limpa)

            pdfs_verificados: dict[str, dict[str, Any]] = {}
            for nome_pdf, sha_original in pdfs_esperados.items():
                pdf_extraido = pasta_limpa / nome_pdf
                meta_extraido = validar_pdf(pdf_extraido)
                if meta_extraido["sha256"] != sha_original:
                    raise ErroValidacaoEntrega(
                        f"Divergência de integridade no PDF extraído '{nome_pdf}': "
                        "os bytes extraídos não coincidem com o original."
                    )
                pdfs_verificados[nome_pdf] = {
                    "tamanho_bytes": meta_extraido["tamanho_bytes"],
                    "sha256": meta_extraido["sha256"],
                    "preservado_byte_a_byte": True,
                }

            link_extraido = (pasta_limpa / ARQUIVO_LINK_VIDEO_ZIP).read_text(
                encoding="utf-8"
            ).strip()
            if link_extraido != url_esperada:
                raise ErroValidacaoEntrega(
                    "O conteúdo de link_video.txt no ZIP difere da URL validada."
                )

            resultado_execucao: dict[str, Any] = {
                "executado": False,
                "returncode": None,
                "stdout_linhas": 0,
                "stderr": "",
            }

            if executar_programa:
                env_limpo = {
                    "PATH": os.environ.get("PATH", ""),
                    "PYTHONNOUSERSITE": "1",
                    "PYTHONIOENCODING": "utf-8",
                    "LANG": os.environ.get("LANG", "C.UTF-8"),
                }
                comando = [sys.executable, "-E", "-s", ARQUIVO_CODIGO_FONTE]
                try:
                    proc = subprocess.run(
                        comando,
                        cwd=str(pasta_limpa),
                        env=env_limpo,
                        input=entradas_stdin,
                        capture_output=True,
                        text=True,
                        timeout=timeout_execucao,
                        check=False,
                    )
                except subprocess.TimeoutExpired as exc:
                    raise ErroValidacaoEntrega(
                        f"Execução de 'python3 {ARQUIVO_CODIGO_FONTE}' a partir do ZIP "
                        f"excedeu o timeout de {timeout_execucao}s. "
                        "Ajuste --entradas-teste para encerrar o menu de forma limpa."
                    ) from exc

                resultado_execucao = {
                    "executado": True,
                    "comando": f"python3 -E -s {ARQUIVO_CODIGO_FONTE}",
                    "returncode": proc.returncode,
                    "stdout_linhas": len(proc.stdout.splitlines()),
                    "stdout_amostra": proc.stdout[:600],
                    "stderr": proc.stderr[:600],
                }
                if proc.returncode != 0:
                    raise ErroValidacaoEntrega(
                        f"Execução de '{ARQUIVO_CODIGO_FONTE}' a partir do ZIP falhou "
                        f"(código {proc.returncode}). stderr: {proc.stderr.strip() or '(vazio)'}"
                    )

    return {
        "integridade_zip": "ok",
        "total_arquivos_zip": len(nomes),
        "arquivos_zip": sorted(nomes),
        "pdfs_verificados": pdfs_verificados,
        "link_video_validado": mascarar_url_para_log(url_esperada),
        "execucao_pasta_limpa": resultado_execucao,
    }


def montar_entrega(
    raiz_projeto: Path,
    *,
    saida_dir: Path,
    caminho_link_video: Path,
    nome_zip: str = NOME_ZIP_PADRAO,
    caminho_doc_complementar: Path | None = None,
    exigir_doc_complementar: bool = False,
    caminho_video_mp4: Path | None = None,
    entradas_stdin: str = "0\n",
    timeout_execucao: float = 15.0,
    verificar_git: bool = True,
    permitir_outro_host: bool = False,
    verificar_acesso_url: bool = False,
) -> dict[str, Any]:
    """Valida todos os insumos, gera o ZIP em ``saida_dir`` e testa a extração limpa."""
    raiz = raiz_projeto.resolve()
    saida = saida_dir.resolve()

    if not nome_zip.lower().endswith(".zip"):
        raise ErroValidacaoEntrega(f"O nome do pacote deve terminar com .zip: {nome_zip}")

    caminho_codigo = raiz / ARQUIVO_CODIGO_FONTE
    caminho_aux = raiz / DIRETORIO_AUXILIAR
    caminho_mapa = raiz / ARQUIVO_MAPA_PDF

    meta_codigo = validar_codigo_python(
        caminho_codigo, modulos_locais_permitidos={DIRETORIO_AUXILIAR}
    )
    arquivos_aux = coletar_arquivos_auxiliares(caminho_aux)
    meta_mapa = validar_pdf(caminho_mapa)

    url_validada = carregar_e_validar_url_video(
        caminho_link_video,
        raiz_repo=raiz,
        verificar_git=verificar_git,
        permitir_outro_host=permitir_outro_host,
        verificar_acesso=verificar_acesso_url,
    )

    pdfs_esperados: dict[str, str] = {ARQUIVO_MAPA_PDF: meta_mapa["sha256"]}
    doc_para_incluir: Path | None = None
    if caminho_doc_complementar is not None:
        meta_doc = validar_pdf(caminho_doc_complementar)
        doc_para_incluir = caminho_doc_complementar
        pdfs_esperados[ARQUIVO_DOC_COMPLEMENTAR] = meta_doc["sha256"]
    else:
        doc_padrao = raiz / ARQUIVO_DOC_COMPLEMENTAR
        if doc_padrao.exists():
            meta_doc = validar_pdf(doc_padrao)
            doc_para_incluir = doc_padrao
            pdfs_esperados[ARQUIVO_DOC_COMPLEMENTAR] = meta_doc["sha256"]
        elif exigir_doc_complementar:
            raise ErroValidacaoEntrega(
                f"Documentação complementar exigida, mas não encontrada em: {doc_padrao}"
            )

    meta_mp4_externo: dict[str, Any] | None = None
    if caminho_video_mp4 is not None:
        meta_mp4_externo = validar_video_mp4(caminho_video_mp4)

    saida.mkdir(parents=True, exist_ok=True)
    caminho_zip = saida / nome_zip

    with zipfile.ZipFile(caminho_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(caminho_codigo, arcname=ARQUIVO_CODIGO_FONTE)
        zf.write(caminho_mapa, arcname=ARQUIVO_MAPA_PDF)
        zf.writestr(ARQUIVO_LINK_VIDEO_ZIP, f"{url_validada}\n")
        if doc_para_incluir is not None:
            zf.write(doc_para_incluir, arcname=ARQUIVO_DOC_COMPLEMENTAR)
        for arq_aux in arquivos_aux:
            arcname = (
                Path(DIRETORIO_AUXILIAR) / arq_aux.relative_to(caminho_aux)
            ).as_posix()
            zf.write(arq_aux, arcname=arcname)

    info_mp4_saida: dict[str, Any] | None = None
    if caminho_video_mp4 is not None and meta_mp4_externo is not None:
        destino_mp4 = saida / caminho_video_mp4.name
        if caminho_video_mp4.resolve() != destino_mp4.resolve():
            shutil.copy2(caminho_video_mp4, destino_mp4)
        info_mp4_saida = {
            **meta_mp4_externo,
            "caminho_entregaveis": str(destino_mp4),
            "incluido_no_zip": False,
        }

    validacao = validar_zip_extraido(
        caminho_zip,
        pdfs_esperados=pdfs_esperados,
        url_esperada=url_validada,
        executar_programa=True,
        entradas_stdin=entradas_stdin,
        timeout_execucao=timeout_execucao,
    )

    manifesto: dict[str, Any] = {
        "projeto": "FIAP-PBL-FASE-4 — Grupo 34 — Aurora Siger (SIGIC)",
        "gerado_em_utc": datetime.now(timezone.utc).isoformat(),
        "git": obter_metadados_git(raiz),
        "zip": {
            "caminho": str(caminho_zip),
            "nome": caminho_zip.name,
            "tamanho_bytes": caminho_zip.stat().st_size,
            "sha256": calcular_sha256_arquivo(caminho_zip),
        },
        "codigo_fonte_sha256": meta_codigo["sha256"],
        "documentacao_complementar_incluida": doc_para_incluir is not None,
        "video_mp4_externo": info_mp4_saida,
        "validacao_pos_extracao": validacao,
    }

    caminho_manifesto = saida / NOME_MANIFESTO_PADRAO
    caminho_manifesto.write_text(
        json.dumps(manifesto, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    manifesto["manifesto_path"] = str(caminho_manifesto)
    return manifesto


def _decodificar_escapes_stdin(texto: str) -> str:
    return texto.replace("\\r\\n", "\n").replace("\\n", "\n").replace("\\t", "\t")


def _formatar_diagnostico_texto(relatorio: dict[str, Any]) -> str:
    linhas = [
        "=== Diagnóstico de Dependências da Entrega (#10 — Grupo 34) ===",
        f"Raiz do projeto: {relatorio['raiz_projeto']}",
        f"Pronto para empacotar: {'SIM' if relatorio['pronto_para_empacotar'] else 'NÃO'}",
        "",
    ]
    for item in relatorio["itens"]:
        tipo = "OBRIGATÓRIO" if item["obrigatorio"] else "OPCIONAL"
        linhas.append(
            f"[{item['status'].upper():13s}] ({tipo:11s}) {item['item']} "
            f"[{item['issues']}] -> {item['detalhe']}"
        )
    return "\n".join(linhas)


def _formatar_manifesto_texto(manifesto: dict[str, Any]) -> str:
    zip_info = manifesto["zip"]
    val = manifesto["validacao_pos_extracao"]
    exec_info = val["execucao_pasta_limpa"]
    linhas = [
        "=== Pacote de Entrega Validado (#10 — Grupo 34) ===",
        f"ZIP gerado: {zip_info['caminho']}",
        f"Tamanho: {zip_info['tamanho_bytes']} bytes | SHA-256: {zip_info['sha256']}",
        f"Commit Git: {manifesto['git'].get('commit') or 'N/A'} (branch: {manifesto['git'].get('branch') or 'N/A'})",
        f"Link validado (mascarado): {val['link_video_validado']}",
        f"Documentação complementar no ZIP: {'sim' if manifesto['documentacao_complementar_incluida'] else 'não'}",
        f"Arquivos dentro do ZIP ({val['total_arquivos_zip']}): {', '.join(val['arquivos_zip'])}",
        f"Execução em pasta limpa: rc={exec_info['returncode']} ({exec_info['stdout_linhas']} linhas de stdout)",
    ]
    if manifesto["video_mp4_externo"]:
        mp4 = manifesto["video_mp4_externo"]
        linhas.append(
            f"MP4 mantido FORA do ZIP: {mp4['caminho_entregaveis']} ({mp4['tamanho_mb']} MB)"
        )
    linhas.append(f"Manifesto salvo em: {manifesto['manifesto_path']}")
    return "\n".join(linhas)


def construir_parser() -> argparse.ArgumentParser:
    raiz_padrao = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description=(
            "Empacota e valida o ZIP da entrega do Grupo 34 (FIAP PBL Fase 4) "
            "na pasta local entregaveis/."
        )
    )
    parser.add_argument(
        "--raiz-projeto",
        type=Path,
        default=raiz_padrao,
        help="Diretório raiz do repositório contendo codigo_fonte.py e arquivos_auxiliares/.",
    )
    parser.add_argument(
        "--saida-dir",
        type=Path,
        default=None,
        help="Diretório de saída local para o ZIP e manifesto (padrão: <raiz-projeto>/entregaveis).",
    )
    parser.add_argument(
        "--zip-nome",
        default=NOME_ZIP_PADRAO,
        help=f"Nome do arquivo ZIP gerado (padrão: {NOME_ZIP_PADRAO}).",
    )
    parser.add_argument(
        "--link-video",
        type=Path,
        default=None,
        help="Arquivo privado local (fora do Git) contendo apenas a URL real do vídeo.",
    )
    parser.add_argument(
        "--doc-complementar",
        type=Path,
        default=None,
        help="Caminho explícito para documentacao_complementar.pdf (opcional; autodetectado na raiz).",
    )
    parser.add_argument(
        "--exigir-doc-complementar",
        action="store_true",
        help="Falha caso documentacao_complementar.pdf não esteja presente.",
    )
    parser.add_argument(
        "--video-mp4",
        type=Path,
        default=None,
        help="Arquivo MP4 opcional para validar e manter fora do ZIP em entregaveis/.",
    )
    parser.add_argument(
        "--entradas-teste",
        default="0\\n",
        help="Sequência enviada ao stdin ao executar codigo_fonte.py do ZIP extraído (padrão: '0\\n').",
    )
    parser.add_argument(
        "--arquivo-entradas-teste",
        type=Path,
        default=None,
        help="Arquivo de texto com as entradas de stdin para percorrer o menu no teste do ZIP.",
    )
    parser.add_argument(
        "--timeout-execucao",
        type=float,
        default=15.0,
        help="Timeout em segundos para o teste de execução em pasta limpa (padrão: 15).",
    )
    parser.add_argument(
        "--verificar-url",
        action="store_true",
        help="Verifica via HTTP se o link do vídeo responde sem exigir login.",
    )
    parser.add_argument(
        "--permitir-outro-host",
        action="store_true",
        help="Permite URL HTTPS fora do YouTube, mantendo bloqueio a placeholders.",
    )
    parser.add_argument(
        "--permitir-link-rastreado",
        action="store_true",
        help="Desativa o bloqueio quando o arquivo de link estiver rastreado no Git (use apenas em testes isolados).",
    )
    parser.add_argument(
        "--verificar-dependencias",
        action="store_true",
        help="Apenas verifica quais dependências da entrega já existem e o que ainda falta.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Exibe o resultado em formato JSON.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = construir_parser()
    args = parser.parse_args(argv)
    raiz = args.raiz_projeto.resolve()
    saida = (args.saida_dir or (raiz / "entregaveis")).resolve()

    if args.verificar_dependencias:
        relatorio = diagnosticar_dependencias(
            raiz,
            caminho_link_video=args.link_video,
            caminho_doc_complementar=args.doc_complementar,
            caminho_video_mp4=args.video_mp4,
            permitir_outro_host=args.permitir_outro_host,
            verificar_git=not args.permitir_link_rastreado,
        )
        if args.json:
            print(json.dumps(relatorio, ensure_ascii=False, indent=2))
        else:
            print(_formatar_diagnostico_texto(relatorio))
        return 0 if relatorio["pronto_para_empacotar"] else 2

    if args.link_video is None:
        print(
            "Erro: informe --link-video <arquivo_privado> com a URL real do vídeo "
            "(ou execute --verificar-dependencias para checar o estado atual).",
            file=sys.stderr,
        )
        return 1

    if args.arquivo_entradas_teste is not None:
        if not args.arquivo_entradas_teste.exists():
            print(
                f"Erro: arquivo de entradas de teste não encontrado: {args.arquivo_entradas_teste}",
                file=sys.stderr,
            )
            return 1
        entradas_stdin = args.arquivo_entradas_teste.read_text(encoding="utf-8")
    else:
        entradas_stdin = _decodificar_escapes_stdin(args.entradas_teste)

    try:
        manifesto = montar_entrega(
            raiz,
            saida_dir=saida,
            caminho_link_video=args.link_video,
            nome_zip=args.zip_nome,
            caminho_doc_complementar=args.doc_complementar,
            exigir_doc_complementar=args.exigir_doc_complementar,
            caminho_video_mp4=args.video_mp4,
            entradas_stdin=entradas_stdin,
            timeout_execucao=args.timeout_execucao,
            verificar_git=not args.permitir_link_rastreado,
            permitir_outro_host=args.permitir_outro_host,
            verificar_acesso_url=args.verificar_url,
        )
    except ErroValidacaoEntrega as exc:
        print(f"Falha na validação da entrega: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(manifesto, ensure_ascii=False, indent=2))
    else:
        print(_formatar_manifesto_texto(manifesto))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
