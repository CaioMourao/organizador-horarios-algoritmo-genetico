from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import persistencia


def registro(nome, metodo="genetico", conflitos=0, penalidade=13):
    return {
        "instancia": {"nome": nome, "bloqueios": [["A", 0, 1]]},
        "metodo": metodo,
        "parametros": {"pop": 16, "geracoes": 30, "mutacao": 0.35, "semente": 0},
        "grade": [{"curso": "A", "dia": 1, "periodo": 2, "sala": "Auditório"}],
        "auditoria": {"conflitos": conflitos, "penalidade": penalidade},
    }


class PersistenciaTest(unittest.TestCase):
    def setUp(self):
        pasta = TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        banco = patch.object(persistencia, "ARQUIVO", Path(pasta.name) / "teste.sqlite3")
        banco.start()
        self.addCleanup(banco.stop)

    def test_salva_grade_parametros_e_auditoria_e_ordena_historico(self):
        self.assertEqual(persistencia.listar(), [])
        anterior = registro("Recorte 10")
        recente = registro("Instância com conflito", "guloso", 4, 5)
        primeiro_id = persistencia.salvar(anterior)
        segundo_id = persistencia.salvar(recente)

        historico = persistencia.listar()
        self.assertEqual([item["id"] for item in historico], [segundo_id, primeiro_id])
        self.assertEqual(historico[0]["nome"], "Instância com conflito")
        self.assertEqual(historico[0]["metodo"], "guloso")
        self.assertEqual(historico[0]["conflitos"], 4)
        self.assertEqual(historico[0]["penalidade"], 5)
        self.assertEqual(persistencia.obter(primeiro_id), dict(anterior, id=primeiro_id))
        self.assertEqual(persistencia.obter(segundo_id), dict(recente, id=segundo_id))

    def test_falha_ao_salvar_preserva_historico(self):
        valido = registro("Recorte 10")
        chave = persistencia.salvar(valido)
        invalido = registro("Execução inválida")
        invalido["parametros"]["semente"] = object()

        with self.assertRaises(TypeError):
            persistencia.salvar(invalido)

        self.assertEqual([item["id"] for item in persistencia.listar()], [chave])
        self.assertEqual(persistencia.obter(chave), dict(valido, id=chave))
        with self.assertRaisesRegex(ValueError, "Execução não encontrada"):
            persistencia.obter(chave + 1)
