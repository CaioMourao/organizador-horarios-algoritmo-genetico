"""Auditoria independente da grade pública. Não importa o motor de busca."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path


def verificar(i, grade):
    if not isinstance(grade, list):
        raise ValueError("A grade deve ser uma lista de aulas.")
    esperadas = {(c, a) for c, v in i["cursos"].items() for a in range(1, v["aulas"]+1)}
    vistas, mensagens = set(), []
    h = dict(estruttura=0, professor=0, sala=0, curriculo=0, indisponivel=0)
    s = dict(capacidade=0, dias=0, isoladas=0, estabilidade=0)
    bloqueios = set(map(tuple, i["bloqueios"]))
    por_recurso = {k: defaultdict(list) for k in ("professor", "curriculo", "sala")}
    dias, salas = defaultdict(set), defaultdict(set)
    for pos, row in enumerate(grade, 1):
        if not isinstance(row, dict):
            raise ValueError(f"Linha {pos}: esperado um objeto.")
        c, a, d, p, r = (row.get(k) for k in ("curso", "aula", "dia", "periodo", "sala"))
        if not (isinstance(c, str) and type(a) is int and (c,a) in esperadas and (c,a) not in vistas
                and type(d) is int and 0 <= d < i["dias"] and type(p) is int and 0 <= p < i["periodos"]
                and isinstance(r, str) and r in i["salas"]):
            h["estrutura"] += 1
            mensagens.append(f"Linha {pos}: aula repetida, desconhecida ou alocação invalida.")
            continue
        vistas.add((c,a))
        ref = f"{c} #{a}"
        prof = i["cursos"][c]["prof"]
        por_recurso["professor"][prof,d,p].append(ref)
        por_recurso["sala"][r,d,p].append(ref)
        for q, cs in i["curriculos"].items():
            if c in cs:
                por_recurso["curriculo"][q,d,p].append(ref)
        if (c,d,p) in bloqueios:
            h["indisponivel"] += 1
            mensagens.append(f"{ref}: dia {d+1}, período {p+1} indisponível.")
        s["capacidade"] += max(0, i["cursos"][c]["alunos"] - i["salas"][r]["capacidade"])
        dias[c].add(d)
        salas[c].add(r)
    for c, a in sorted(esperadas - vistas):
        h["estrutura"] += 1
        mensagens.append(f"Falta a aula {a} de {c}.")
    for tipo, grupos in por_recurso.items():
        for (nome,d,p), refs in grupos.items():
            n = len(refs)
            if n > 1:
                h[tipo] += n*(n-1)//2
                mensagens.append(f"{tipo} {nome} · dia {d+1}, período {p+1}: {', '.join(refs)}.")
    ocupacao = por_recurso["curriculo"]
    s["isoladas"] = sum(len(refs) for (q,d,p), refs in ocupacao.items()
                        if (q,d,p-1) not in ocupacao and (q,d,p+1) not in ocupacao)
    for c, curso in i["cursos"].items():
        s["dias"] += max(0, curso["minimo"] - len(dias[c]))
        s["estabilidade"] += max(0, len(salas[c])-1)
    return dict(obrigatorias=h, preferencias=s, conflitos=sum(h.values()),
                penalidade=s["capacidade"] + 5*s["dias"] + 2*s["isoladas"] + s["estabilidade"],
                detalhes=mensagens, viavel=not any(h.values()))


if __name__ == "__main__":
    from dados import importar

    parser = argparse.ArgumentParser(description="Verifica uma grade JSON contra uma instância de referência.")
    parser.add_argument("instancia", type=Path)
    parser.add_argument("grade", type=Path)
    args = parser.parse_args()
    texto = args.instancia.read_text(encoding="utf-8-sig")
    i = importar(texto) if args.instancia.suffix == ".ectt" else json.loads(texto)
    resultado = json.loads(args.grade.read_text(encoding="utf-8-sig"))
    audit = verificar(i, resultado["grade"] if isinstance(resultado, dict) else resultado)
    print(json.dumps(audit, indent=2, ensure_ascii=False))
    raise SystemExit(0 if audit["viavel"] else 1)

