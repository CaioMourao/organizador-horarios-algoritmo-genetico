import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import dados


class DadosTest(unittest.TestCase):
    def test_preparo_reproduz_cinco_recortes_publicados(self):
        original = dados.DADOS / "comp01.ectt"
        base = dados.importar(original.read_text(encoding="utf-8"))
        aulas_por_recorte = {10: 52, 12: 62, 15: 74, 18: 91, 20: 102}

        with TemporaryDirectory() as pasta:
            destino = Path(pasta)
            (destino / original.name).write_bytes(original.read_bytes())
            with patch.object(dados, "DADOS", destino):
                dados.preparar()

            self.assertEqual(
                {arquivo.name for arquivo in destino.glob("*.json")},
                {f"comp01-{n}.json" for n in aulas_por_recorte},
            )
            for n, aulas_esperadas in aulas_por_recorte.items():
                with self.subTest(recorte=n):
                    nome = f"comp01-{n}.json"
                    recorte = json.loads((destino / nome).read_text(encoding="utf-8"))
                    publicado = json.loads((dados.DADOS / nome).read_text(encoding="utf-8"))
                    ids = sorted(base["cursos"])[:n]
                    self.assertEqual(recorte, publicado)
                    self.assertEqual(list(recorte["cursos"]), ids)
                    self.assertEqual(sum(c["aulas"] for c in recorte["cursos"].values()), aulas_esperadas)
                    self.assertEqual(recorte["salas"], base["salas"])
                    self.assertEqual(recorte["dias"], base["dias"])
                    self.assertEqual(recorte["periodos"], base["periodos"])
                    self.assertTrue(all(c in ids for c, _, _ in recorte["bloqueios"]))

    def test_preparo_recusa_base_com_hash_diferente_sem_mudar_recortes(self):
        with TemporaryDirectory() as pasta:
            destino = Path(pasta)
            (destino / "comp01.ectt").write_text("base alterada", encoding="utf-8")
            recorte = destino / "comp01-10.json"
            recorte.write_text("original", encoding="utf-8")

            with patch.object(dados, "DADOS", destino):
                with self.assertRaisesRegex(ValueError, "SHA-256"):
                    dados.preparar()

            self.assertEqual(recorte.read_text(encoding="utf-8"), "original")
            self.assertEqual(list(destino.glob("*.json")), [recorte])
