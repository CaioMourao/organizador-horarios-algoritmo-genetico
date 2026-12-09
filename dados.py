"""Importação do ECTT e geração dos cinco recortes do tema 3."""
import hashlib
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
DADOS = BASE / "dados"
TAMANHOS = (10, 12, 15, 18, 20)
SHA = "fb5101c01bf3d2b0de3ac634cab9c087bd23f43f39f0c543aea94840ba144868"


def exigir(condicao, mensagem):
    if not condicao:
        raise ValueError(mensagem)


def natural(valor, minimo=0):
    exigir(str(valor).isdigit(), f"Inteiro inválido: {valor}")
    n = int(valor)
    exigir(n >= minimo, f"Valor abaixo do mínimo {minimo}: {n}")
    return n


def importar(texto):
    cab, tabelas, secao = {}, {}, None
    secoes = ("COURSES", "ROOMS", "CURRICULA", "UNAVAILABILITY_CONSTRAINTS", "ROOM_CONSTRAINTS")
    linhas = [l.strip() for l in texto.lstrip("\ufeff").splitlines() if l.strip()]
    exigir(linhas and linhas[-1] == "END.", "Arquivo incompleto. Esperado END. na última linha.")
    for linha in linhas[:-1]:
        if linha.endswith(":") and linha[:-1] in secoes:
            secao = linha[:-1]
            exigir(secao not in tabelas, f"Seção duplicada: {secao}")
            tabelas[secao] = []
        elif secao is None:
            k, sep, v = linha.partition(":")
            exigir(sep and v.strip() and k not in cab, f"Cabeçalho inválido: {linha}")
            cab[k] = v.strip()
        else:
            tabelas[secao].append(linha.split())
    pares = zip(secoes, ("Courses", "Rooms", "Curricula", "UnavailabilityConstraints", "RoomConstraints"))
    for sec, chave in pares:
        exigir(sec in tabelas and chave in cab, f"Seção ou contagem ausente: {sec}")
        exigir(len(tabelas[sec]) == natural(cab[chave]), f"Contagem divergente: {sec}")
    exigir(all(k in cab for k in ("Name", "Days", "Periods_per_day")), "Faltam nome, dias ou períodos.")
    dias, periodos = natural(cab["Days"], 1), natural(cab["Periods_per_day"], 1)
    cursos, salas, curriculos = {}, {}, {}
    for row in tabelas["COURSES"]:
        exigir(len(row) == 6, "COURSES precisa de seis campos por disciplina.")
        c, t, n, m, a, duplas = row
        exigir(c not in cursos, f"Disciplina duplicada: {c}")
        cursos[c] = dict(prof=t, aulas=natural(n, 1), minimo=natural(m, 1), alunos=natural(a),
                         duplas=natural(duplas))
    for row in tabelas["ROOMS"]:
        exigir(len(row) == 3, "ROOMS precisa de três campos por sala.")
        r, cap, sede = row
        exigir(r not in salas, f"Sala duplicada: {r}")
        salas[r] = dict(capacidade=natural(cap), sede=natural(sede))
    exigir(cursos and salas, "A instância precisa de disciplinas e salas.")
    for row in tabelas["CURRICULA"]:
        exigir(len(row) >= 2, "Linha de currículo incompleta.")
        q, n, *cs = row
        exigir(q not in curriculos and natural(n) == len(cs) == len(set(cs)) and
               all(c in cursos for c in cs), f"Currículo inválido: {q}")
        curriculos[q] = cs
    bloqueios, restr_sala = [], []
    for row in tabelas["UNAVAILABILITY_CONSTRAINTS"]:
        exigir(len(row) == 3 and row[0] in cursos, "Indisponibilidade inválida.")
        c, d, p = row[0], natural(row[1]), natural(row[2])
        exigir(d < dias and p < periodos, "Indisponibilidade fora da semana.")
        bloqueios.append([c, d, p])
    for row in tabelas["ROOM_CONSTRAINTS"]:
        exigir(len(row) == 2 and row[0] in cursos and row[1] in salas, "Restrição de sala inválida.")
        restr_sala.append(row)
    exigir(len(set(map(tuple, bloqueios))) == len(bloqueios), "Indisponibilidade duplicada.")
    return dict(nome=cab["Name"], dias=dias, periodos=periodos, cursos=cursos, salas=salas,
                curriculos=curriculos, bloqueios=bloqueios, restricoes_sala=restr_sala,
                faixa_diaria=cab.get("Min_Max_Daily_Lectures", ""))


def recortar(base, n):
    ids = sorted(base["cursos"])[:n]
    curriculos = {q: [c for c in cs if c in ids] for q, cs in base["curriculos"].items()}
    return dict(base, nome=f"comp01-{n}", cursos={c: base["cursos"][c] for c in ids},
                curriculos={q: cs for q, cs in curriculos.items() if cs},
                bloqueios=[b for b in base["bloqueios"] if b[0] in ids],
                restricoes_sala=[r for r in base["restricoes_sala"] if r[0] in ids])


def preparar():
    bruto = (DADOS / "comp01.ectt").read_bytes()
    exigir(hashlib.sha256(bruto).hexdigest() == SHA, "SHA-256 da base diferente do registrado.")
    base = importar(bruto.decode())
    for n in TAMANHOS:
        (DADOS / f"comp01-{n}.json").write_text(json.dumps(recortar(base, n), indent=2), encoding="utf-8")


if __name__ == "__main__":
    preparar()
    print("Cinco recortes gerados a partir do arquivo original verificado.")

