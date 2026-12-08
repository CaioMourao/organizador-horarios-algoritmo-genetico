from copy import deepcopy
import unittest

from verificar import verificar


class VerificarGradeTest(unittest.TestCase):
    def setUp(self):
        self.instancia = {
            "dias": 1,
            "periodos": 1,
            "cursos": {
                "A": {"prof": "P1", "aulas": 1, "minimo": 1, "alunos": 15},
                "B": {"prof": "P2", "aulas": 1, "minimo": 1, "alunos": 15},
            },
            "salas": {"R1": {"capacidade": 20}, "R2": {"capacidade": 20}},
            "curriculos": {"Q1": ["A"], "Q2": ["B"]},
            "bloqueios": [],
        }
        self.grade = [
            {"curso": "A", "aula": 1, "dia": 0, "periodo": 0, "sala": "R1"},
            {"curso": "B", "aula": 1, "dia": 0, "periodo": 0, "sala": "R2"},
        ]

    def test_grade_valida(self):
        resultado = verificar(self.instancia, self.grade)
        self.assertEqual(resultado["conflitos"], 0)
        self.assertTrue(resultado["viavel"])

    def test_professores_curriculos_salas_e_bloqueios_sao_contados_separadamente(self):
        mesmo_professor = deepcopy(self.instancia)
        mesmo_professor["cursos"]["B"]["prof"] = "P1"
        mesmo_curriculo = deepcopy(self.instancia)
        mesmo_curriculo["curriculos"]["Q1"].append("B")
        mesma_sala = [self.grade[0], dict(self.grade[1], sala="R1")]
        periodo_bloqueado = deepcopy(self.instancia)
        periodo_bloqueado["bloqueios"].append(["A", 0, 0])

        for tipo, instancia, grade in (
            ("professor", mesmo_professor, self.grade),
            ("curriculo", mesmo_curriculo, self.grade),
            ("sala", mesma = mesma_sala, self.grade),
            ("indisponivel", periodo_bloqueado, self.grade),
        ):
            with self.subTest(tipo=tipo):
                resultado = verificar(instancia, grade)
                self.assertEqual(resultado["obrigatorias"][tipo], 1)
                self.assertEqual(resultado["conflitos"], 1)
                self.assertFalse(resultado["viavel"])

if __name__ == "__main__":
    unittest.main()
