"""Testes automatizados para o empacotador da entrega (#10 — Grupo 34)."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

RAIZ_REPO = Path(__file__).resolve().parent.parent
if str(RAIZ_REPO) not in sys.path:
    sys.path.insert(0, str(RAIZ_REPO))

from scripts import montar_entrega as empacotador

PDF_MINIMO_VALIDO = (
    b"%PDF-1.4\n"
    b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n"
    b"2 0 obj << /Type /Pages /Kids [] /Count 0 >> endobj\n"
    b"xref\n0 3\n0000000000 65535 f \n"
    b"trailer << /Size 3 /Root 1 0 R >>\nstartxref\n108\n%%EOF\n"
)

MP4_MINIMO_VALIDO = b"\x00\x00\x00\x18ftypisom\x00\x00\x02\x00isomiso2mp41"

CODIGO_FONTE_MINIMO = """\
from arquivos_auxiliares.dados import MODULOS


def main() -> None:
    while True:
        try:
            opcao = input("Opcao: ").strip()
        except EOFError:
            break
        if opcao == "1":
            print(f"Modulos: {len(MODULOS)}")
        elif opcao == "0":
            print("Encerrando SIGIC.")
            break


if __name__ == "__main__":
    main()
"""

DADOS_AUXILIARES_MINIMO = """\
MODULOS = (
    "habitat",
    "controle",
    "armazenamento",
    "agricultura",
    "laboratorio",
    "comunicacao",
    "medico",
    "oxigenio",
)
"""

URL_YOUTUBE_SINTETICA = "https://youtu.be/k9LmN2pQrSt"


def _criar_projeto_exemplo(
    raiz: Path,
    *,
    incluir_doc_complementar: bool = False,
    codigo_fonte: str = CODIGO_FONTE_MINIMO,
) -> None:
    (raiz / "codigo_fonte.py").write_text(codigo_fonte, encoding="utf-8")
    (raiz / "rede_colonia.pdf").write_bytes(PDF_MINIMO_VALIDO)
    aux = raiz / "arquivos_auxiliares"
    aux.mkdir(parents=True, exist_ok=True)
    (aux / "__init__.py").write_text("", encoding="utf-8")
    (aux / "dados.py").write_text(DADOS_AUXILIARES_MINIMO, encoding="utf-8")
    # Artefatos que devem ser ignorados automaticamente ao montar o ZIP
    pycache = aux / "__pycache__"
    pycache.mkdir(exist_ok=True)
    (pycache / "dados.cpython-311.pyc").write_bytes(b"pyc-fake")
    (aux / ".DS_Store").write_bytes(b"ds-store")

    if incluir_doc_complementar:
        (raiz / "documentacao_complementar.pdf").write_bytes(
            PDF_MINIMO_VALIDO.replace(b"108", b"109")
        )


class TestValidadoresIndividuais(unittest.TestCase):
    def test_validar_pdf_aceita_valido_e_rejeita_invalidos(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            valido = pasta / "rede_colonia.pdf"
            valido.write_bytes(PDF_MINIMO_VALIDO)
            meta = empacotador.validar_pdf(valido)
            self.assertEqual(meta["nome"], "rede_colonia.pdf")
            self.assertEqual(meta["tamanho_bytes"], len(PDF_MINIMO_VALIDO))

            sem_cabecalho = pasta / "invalido.pdf"
            sem_cabecalho.write_bytes(b"nao e pdf %%EOF")
            with self.assertRaises(empacotador.ErroValidacaoEntrega):
                empacotador.validar_pdf(sem_cabecalho)

            truncado = pasta / "truncado.pdf"
            truncado.write_bytes(b"%PDF-1.4\nconteudo sem marcador final")
            with self.assertRaises(empacotador.ErroValidacaoEntrega):
                empacotador.validar_pdf(truncado)

            extensao_errada = pasta / "mapa.txt"
            extensao_errada.write_bytes(PDF_MINIMO_VALIDO)
            with self.assertRaises(empacotador.ErroValidacaoEntrega):
                empacotador.validar_pdf(extensao_errada)

    def test_validar_url_video_aceita_youtube_e_rejeita_ficticias(self) -> None:
        self.assertEqual(
            empacotador.validar_url_video(URL_YOUTUBE_SINTETICA),
            URL_YOUTUBE_SINTETICA,
        )
        url_watch = "https://www.youtube.com/watch?v=k9LmN2pQrSt"
        self.assertEqual(empacotador.validar_url_video(url_watch), url_watch)

        invalidas = [
            "",
            "http://youtu.be/k9LmN2pQrSt",
            "https://example.com/video",
            "https://localhost/watch?v=k9LmN2pQrSt",
            "https://youtu.be/00000000000",
            "https://youtu.be/XXXXXXXXXXX",
            "https://youtu.be/SEU_LINK_11",
            "https://www.youtube.com/watch?v=curto",
            "https://vimeo.com/123456789",
            "https://youtu.be/k9LmN2pQrSt extra",
        ]
        for url in invalidas:
            with self.subTest(url=url):
                with self.assertRaises(empacotador.ErroValidacaoEntrega):
                    empacotador.validar_url_video(url)

        self.assertEqual(
            empacotador.validar_url_video(
                "https://vimeo.com/123456789", permitir_outro_host=True
            ),
            "https://vimeo.com/123456789",
        )

    def test_validar_codigo_python_bloqueia_import_externo_e_erro_sintaxe(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            ok = pasta / "ok.py"
            ok.write_text(
                "import json\nfrom arquivos_auxiliares import dados\n",
                encoding="utf-8",
            )
            empacotador.validar_codigo_python(
                ok, modulos_locais_permitidos={"arquivos_auxiliares"}
            )

            externo = pasta / "externo.py"
            externo.write_text("import requests\n", encoding="utf-8")
            with self.assertRaises(empacotador.ErroValidacaoEntrega) as ctx:
                empacotador.validar_codigo_python(
                    externo, modulos_locais_permitidos={"arquivos_auxiliares"}
                )
            self.assertIn("requests", str(ctx.exception))

            quebrado = pasta / "quebrado.py"
            quebrado.write_text("def f(:\n    pass\n", encoding="utf-8")
            with self.assertRaises(empacotador.ErroValidacaoEntrega):
                empacotador.validar_codigo_python(quebrado)

    def test_rejeita_arquivo_link_rastreado_no_git(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            subprocess.run(["git", "init", "-q"], cwd=str(repo), check=True)
            link_rastreado = repo / "link_video.txt"
            link_rastreado.write_text(f"{URL_YOUTUBE_SINTETICA}\n", encoding="utf-8")
            subprocess.run(
                ["git", "add", "link_video.txt"], cwd=str(repo), check=True
            )

            with self.assertRaises(empacotador.ErroValidacaoEntrega) as ctx:
                empacotador.carregar_e_validar_url_video(
                    link_rastreado, raiz_repo=repo, verificar_git=True
                )
            self.assertIn("rastreado no Git", str(ctx.exception))


class TestMontagemEValidacaoEntrega(unittest.TestCase):
    def test_montar_entrega_completa_com_mp4_fora_do_zip_e_doc_complementar(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            projeto = base / "projeto"
            projeto.mkdir()
            privado = base / "privado"
            privado.mkdir()
            saida = projeto / "entregaveis"

            _criar_projeto_exemplo(projeto, incluir_doc_complementar=True)
            arquivo_link = privado / "link_privado.txt"
            arquivo_link.write_text(f"{URL_YOUTUBE_SINTETICA}\n", encoding="utf-8")
            arquivo_mp4 = privado / "demo_sigic.mp4"
            arquivo_mp4.write_bytes(MP4_MINIMO_VALIDO)

            manifesto = empacotador.montar_entrega(
                projeto,
                saida_dir=saida,
                caminho_link_video=arquivo_link,
                exigir_doc_complementar=True,
                caminho_video_mp4=arquivo_mp4,
                entradas_stdin="1\n0\n",
            )

            caminho_zip = Path(manifesto["zip"]["caminho"])
            self.assertTrue(caminho_zip.exists())
            self.assertTrue(manifesto["documentacao_complementar_incluida"])
            self.assertFalse(manifesto["video_mp4_externo"]["incluido_no_zip"])
            self.assertTrue((saida / "demo_sigic.mp4").exists())

            with zipfile.ZipFile(caminho_zip, "r") as zf:
                nomes = set(zf.namelist())
                self.assertEqual(
                    nomes,
                    {
                        "codigo_fonte.py",
                        "rede_colonia.pdf",
                        "link_video.txt",
                        "documentacao_complementar.pdf",
                        "arquivos_auxiliares/__init__.py",
                        "arquivos_auxiliares/dados.py",
                    },
                )
                self.assertEqual(zf.read("rede_colonia.pdf"), PDF_MINIMO_VALIDO)
                self.assertEqual(
                    zf.read("link_video.txt").decode("utf-8").strip(),
                    URL_YOUTUBE_SINTETICA,
                )

            exec_info = manifesto["validacao_pos_extracao"]["execucao_pasta_limpa"]
            self.assertEqual(exec_info["returncode"], 0)
            self.assertIn("Modulos: 8", exec_info["stdout_amostra"])
            self.assertIn("Encerrando SIGIC.", exec_info["stdout_amostra"])

            # Manifesto nao deve vazar a URL em texto claro
            texto_manifesto = Path(manifesto["manifesto_path"]).read_text(encoding="utf-8")
            self.assertNotIn("k9LmN2pQrSt", texto_manifesto)
            self.assertIn("<oculto:sha256=", texto_manifesto)

    def test_rejeita_video_mp4_dentro_de_arquivos_auxiliares(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            projeto = base / "projeto"
            projeto.mkdir()
            _criar_projeto_exemplo(projeto)
            (projeto / "arquivos_auxiliares" / "bruto.mp4").write_bytes(MP4_MINIMO_VALIDO)
            link = base / "link.txt"
            link.write_text(f"{URL_YOUTUBE_SINTETICA}\n", encoding="utf-8")

            with self.assertRaises(empacotador.ErroValidacaoEntrega) as ctx:
                empacotador.montar_entrega(
                    projeto,
                    saida_dir=projeto / "entregaveis",
                    caminho_link_video=link,
                )
            self.assertIn("Arquivo de vídeo", str(ctx.exception))

    def test_falha_quando_codigo_fonte_retorna_erro_na_execucao_do_zip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            projeto = base / "projeto"
            projeto.mkdir()
            _criar_projeto_exemplo(
                projeto,
                codigo_fonte="import sys\nprint('falha simulada', file=sys.stderr)\nsys.exit(2)\n",
            )
            link = base / "link.txt"
            link.write_text(f"{URL_YOUTUBE_SINTETICA}\n", encoding="utf-8")

            with self.assertRaises(empacotador.ErroValidacaoEntrega) as ctx:
                empacotador.montar_entrega(
                    projeto,
                    saida_dir=projeto / "entregaveis",
                    caminho_link_video=link,
                )
            self.assertIn("falhou (código 2)", str(ctx.exception))

    def test_cli_verificar_dependencias_e_montagem(self) -> None:
        script = RAIZ_REPO / "scripts" / "montar_entrega.py"
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            projeto = base / "vazio"
            projeto.mkdir()

            proc_pendente = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "--raiz-projeto",
                    str(projeto),
                    "--verificar-dependencias",
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_pendente.returncode, 2)
            dados_pendente = json.loads(proc_pendente.stdout)
            self.assertFalse(dados_pendente["pronto_para_empacotar"])
            self.assertEqual(dados_pendente["pendencias_obrigatorias"], 4)

            _criar_projeto_exemplo(projeto)
            link = base / "link_privado.txt"
            link.write_text(f"{URL_YOUTUBE_SINTETICA}\n", encoding="utf-8")

            proc_pronto = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "--raiz-projeto",
                    str(projeto),
                    "--link-video",
                    str(link),
                    "--verificar-dependencias",
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_pronto.returncode, 0, proc_pronto.stderr)
            dados_pronto = json.loads(proc_pronto.stdout)
            self.assertTrue(dados_pronto["pronto_para_empacotar"])

            proc_montar = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "--raiz-projeto",
                    str(projeto),
                    "--link-video",
                    str(link),
                    "--entradas-teste",
                    "1\\n0\\n",
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_montar.returncode, 0, proc_montar.stderr)
            resultado = json.loads(proc_montar.stdout)
            self.assertEqual(resultado["validacao_pos_extracao"]["integridade_zip"], "ok")
            self.assertEqual(
                resultado["validacao_pos_extracao"]["execucao_pasta_limpa"]["returncode"],
                0,
            )


if __name__ == "__main__":
    unittest.main()
