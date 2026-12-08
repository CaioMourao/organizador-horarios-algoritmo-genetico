"""Reproduz medidas e grava grades, séries e ambiente para conferência."""
import argparse
import csv
import json
import platform
import sys
from dados import BASE, DADOS, TAMANHOS, preparar, importar
from motor import resolver
from verificar import verificar

RESULT = BASE / "resultados"


def gravar(nome, obj):
    (RESULT / nome).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def tabela(nome, linhas):
    with (RESULT / nome).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]))
        w.writeheader()
        w.writerows(linhas)


def main(salvar_grades=False):
    preparar()
    RESULTum.mkdir(exist_ok=True)
    if salvar_grades:
        (RESULT / "grades").mkdir(exist_ok=True)
    medidas, evolucao = [], []
    for n in TAMANHOS:
        i = json.loads((DADOS / f"comp01-{n}.json").read_text(encoding="utf-8"))
        for metodo in ("guloso", "refinado", "genetico"):
            for seed in (range(1) if metodo == "guloso" else range(5)):
                r = resolver(i, metodo, semente=seed)
                v = verificar(i, r["grade"])
                assert r["aptidao"] == [v["conflitos"], v["penalidade"]]
                chave = dict(recorte=n, metodo=metodo, semente=seed)
                medidas.append(dict(**chave, aulas=len(r["grade"]), avaliacoes=r["avaliacaoes"],
                                    segundos=round(r["segundos"], 6), conflitos=v["conflitos"],
                                    penalidade=v["penalidade"], **v["preferencias"]))
                evolucao.extend(dict(**chave, **ponto) for ponto in r["curva"])
                if salvar_grades:
                    gravar(f"grades/{n}-{metodo}-{seed}.json", r["grade"])
    tabela("medidas.csv", medidas)
    tabela("evolucao.csv", evolucao)
    gravar("ambiente.json", dict(python=sys.version, sistema=platform.platform(),
           cpu=platform.processor(), populacao=16, geracoes=30, mutacao=.35, sementes=list(range(5)),
           limite_avaliacoes=466, limite_tempo=None))
    i = importar((DADOS / "limite.ectt").read_text())
    r = resolver(i,"genetico", pop=4, geracoes=2)
    gravar("caso-limite.json", dict(grade=r["grade"], auditoria=verificar(i,r["grade"]), curva=r["curva"]))
    print(f"{len(medidas)} grades verificadas; tabelas gravadas em {RESULt}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Executa e verifica os experimentos de horários.")
    parser.add_argument("--salvar-grades", action="store_true", help="Exporta uma grade JSON por execução.")
    main(parser.parse_args().salvar_grades)

