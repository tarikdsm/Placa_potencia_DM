"""Testa a triagem em pastas temporárias. Não altera a caixa do projeto."""
import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fotos import entrada


class Triagem(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.raiz = Path(pasta.name)
        self.caixa = self.raiz / "_InBOX"
        self.base = self.raiz / "acervo/recebidos"
        self.assertEqual(0, self.fila())

    def fila(self, **opcoes):
        with contextlib.redirect_stdout(io.StringIO()), patch.object(entrada, "MIN_IDADE", 0):
            return entrada.executar_fila(self.raiz, **opcoes)

    def ler(self):
        return [json.loads(p.read_text()) for p in self.base.glob("*/ficha.json")]

    def test_subpasta_duplicata_e_conclusao(self):
        sub = self.caixa / "Ângulos"
        sub.mkdir()
        (sub / "placa 1.txt").write_text("Medição")
        (self.caixa / "outra.txt").write_text("Medição")
        self.assertEqual(0, self.fila(listar=True))
        self.assertEqual([], self.ler())
        self.assertEqual(0, self.fila())
        self.assertEqual([], list(self.caixa.iterdir()))
        [dados] = self.ler()
        self.assertEqual(2, len(dados["entradas"]))
        chave = dados["sha256"]
        self.assertEqual(chave, entrada.sha(self.base / chave / "original" / dados["arquivo"]))
        self.assertTrue(dados["pendente"])
        self.fila(concluir=[chave[:16], "Conferido."])
        self.assertFalse(self.ler()[0]["pendente"])
        (self.caixa / "outra.txt").write_text("Outro conteúdo")
        self.assertEqual(0, self.fila())
        self.assertEqual(2, len(self.ler()))

    def test_link_e_incompleto(self):
        externo = self.raiz / "externo.txt"
        externo.write_text("Não seguir")
        (self.caixa / "link").symlink_to(externo)
        (self.caixa / "pasta").symlink_to(self.base, target_is_directory=True)
        (self.caixa / "filme.mov.part").write_bytes(b"pendente")
        self.assertEqual(1, self.fila())
        self.assertEqual([], self.ler())
        self.assertEqual(3, len(list(self.caixa.iterdir())))
        self.assertEqual("Não seguir", externo.read_text())

    def test_copia_recente_e_aberta(self):
        arquivo = self.caixa / "grande.bin"
        with arquivo.open("wb") as f:
            f.write(b"primeira")
            f.flush()
            self.assertTrue(entrada.em_escrita(arquivo.stat()))
            self.assertEqual(1, self.fila())
            f.write(b"segunda")
        self.assertEqual(0, self.fila())
        self.assertEqual(15, self.ler()[0]["bytes"])

    def test_falha_integridade_preserva_entrada(self):
        arquivo = self.caixa / "amostra.txt"
        arquivo.write_text("original")
        with patch.object(entrada, "sha", return_value="divergente"):
            self.assertEqual(1, self.fila())
        self.assertEqual("original", arquivo.read_text())
        self.assertEqual(0, self.fila())

    def test_troca_da_origem(self):
        arquivo = self.caixa / "teste"
        arquivo.write_text("primeiro")

        def trocar(_):
            arquivo.write_text("segundo")
            return {}

        with patch.object(entrada, "identificar", side_effect=trocar):
            self.assertEqual(1, self.fila())
        self.assertEqual("segundo", arquivo.read_text())
        self.assertEqual(0, self.fila())
        self.assertEqual(2, len(self.ler()))

    def test_imagem_pdf_e_video(self):
        alvos = ("fotos/originais/01.jpg", "revisao09/3d/frente.png",
                 "fotos/originais/WhatsApp_170105.mp4", "revisao09/kicad/Circuitos.pdf")
        for nome in alvos:
            shutil.copyfile(entrada.RAIZ / nome, self.caixa / Path(nome).name)
        self.assertEqual(0, self.fila())
        dados = {f["arquivo"]: f["dados"] for f in self.ler()}
        self.assertFalse(any("conferir_formato" in i for i in dados.values()))
        self.assertEqual("PNG", dados["frente.png"]["formato"])
        self.assertEqual("JPEG", dados["01.jpg"]["formato"])
        self.assertGreater(dados["Circuitos.pdf"]["paginas"], 0)
        self.assertIn("midia", dados["WhatsApp_170105.mp4"])


if __name__ == "__main__":
    unittest.main()
