"""Busca de horários. Um gene inteiro representa um período semanal e uma sala."""
import random
from time import perf_counter


class Modelo:
    def __init__(self, instancia):
        self.i = instancia
        self.dias, self.periodos = instancia["dias"], instancia["periodos"]
        self.slots = self.dias * self.periodos
        self.salas = list(instancia["salas"])
        self.cap = [instancia["salas"][r]["capacidade"] for r in self.salas]
        self.nr = len(self.salas)
        self.ids = sorted(instancia["cursos"])
        professores = sorted({c["prof"] for c in instancia["cursos"].values()})
        indices_professores = {nome: indice for indice, nome in enumerate(professores)}
        indices_cursos = {nome: indice for indice, nome in enumerate(self.ids)}
        self.nprof = len(professores)
        self.prof, self.grupos, self.alunos, self.minimo = [], [], [], []
        self.proibido = [set() for _ in self.ids]
        self.aulas, self.chaves = [], []
        for c, nome in enumerate(self.ids):
            disc = instancia["cursos"][nome]
            self.prof.append(indices_professores[disc["prof"]])
            self.grupos.append([k for k, cs in enumerate(instancia["curriculos"].values()) if nome in cs])
            self.alunos.append(disc["alunos"])
            self.minimo.append(disc["minimo"])
            for numero in range(1, disc["aulas"] + 1):
                self.aulas.append(c)
                self.chaves.append((nome, numero))
        for nome, d, p in instancia["bloqueios"]:
            self.proibido[indices_cursos[nome]].add(d * self.periodos + p)
        self.nq = len(instancia["curriculos"])

    def avaliar(self, genes):
        """Conta pares pela quantidade de aulas anteriores em cada recurso/período."""
        sala = [0] * (self.slots * self.nr)
        prof = [[0] * self.slots for _ in range(self.nprof)]
        grupos = [[0] * self.slots for _ in range(self.nq)]
        dias = [set() for _ in self.ids]
        salas = [set() for _ in self.ids]
        h = capacidade = 0
        for c, gene in zip(self.aulas, genes):
            t, r = divmod(gene, self.nr)
            professor = prof[self.prof[c]]
            h += sala[gene] + professor[t] + (t in self.proibido[c])
            sala[gene] += 1
            professor[t] += 1
            for q in self.grupos[c]:
                h += grupos[q][t]
                grupos[q][t] += 1
            dias[c].add(t // self.periodos)
            salas[c].add(r)
            capacidade += max(0, self.alunos[c] - self.cap[r])
        isoladas = 0
        for slots in grupos:
            for t, n in enumerate(slots):
                if n and not (t % self.periodos and slots[t-1]) and not (
                        t % self.periodos < self.periodos-1 and slots[t+1]):
                    isoladas += n
        deficit = sum(max(0, minimo-len(ds)) for minimo, ds in zip(self.minimo, dias))
        extras = sum(max(0, len(rs)-1) for rs in salas)
        return h, capacidade + 5 * deficit + 2 * isoladas + extras

    def exportar(self, genes):
        linhas = []
        for (curso, aula), gene in zip(self.chaves, genes):
            t, r = divmod(gene, self.nr)
            d, p = divmod(t, self.periodos)
            linhas.append(dict(curso=curso, aula=aula, dia=d, periodo=p, sala=self.salas[r]))
        return linhas


def guloso(m):
    """Insere primeiro aulas restritas. Usa custo marginal exato para preferências."""
    livres = [0] * (m.slots * m.nr)
    prof = [[0] * m.slots for _ in range(m.nprof)]
    grupos = [[0] * m.slots for _ in range(m.nq)]
    dias = [set() for _ in m.ids]
    salas = [set() for _ in m.ids]
    genes = [0] * len(m.aulas)
    ordem = sorted(range(len(genes)), key=lambda a: (-len(m.proibido[m.aulas[a]]),
                   -len(m.grupos[m.aulas[a]]), -m.alunos[m.aulas[a]], a))
    for a in ordem:
        c = m.aulas[a]
        melhor = None
        for t in range(m.slots):
            d, p = divmod(t, m.periodos)
            h = int(t in m.proibido[c]) + prof[m.prof[c]][t]
            s = -5 * int(d not in dias[c] and len(dias[c]) < m.minimo[c])
            for q in m.grupos[c]:
                g = grupos[q]
                h += g[t]
                esq = g[t-1] if p else 0
                dir_ = g[t+1] if p+1 < m.periodos else 0
                if not esq and not dir_:
                    s += 2
                elif not g[t]:
                    if esq and (p < 2 or not g[t-2]):
                        s -= 2 * esq
                    if dir_ and (p+2 >= m.periodos or not g[t+2]):
                        s -= 2 * dir_
            for r in range(m.nr):
                gene = t * m.nr + r
                custo = (h + livres[gene], s + max(0, m.alunos[c]-m.cap[r])
                         + int(bool(salas[c]) and r not in salas[c]), gene)
                if melhor is None or custo < melhor:
                    melhor = custo
        gene = genes[a] = melhor[2]
        t, r = divmod(gene, m.nr)
        livres[gene] += 1
        prof[m.prof[c]][t] += 1
        for q in m.grupos[c]:
            grupos[q][t] += 1
        dias[c].add(t // m.periodos)
        salas[c].add(r)
    return genes


def mover(m, genes, rng):
    a = rng.randrange(len(genes))
    t, r = divmod(genes[a], m.nr)
    modo = rng.random()
    if modo < .30:
        # Troca duas colunas de tempo da semana mantendo as salas.
        # Preserva colisões entre aulas, mas pode mudar indisponibilidades.
        destino = rng.randrange(m.slots)
        for k, gene in enumerate(genes):
            periodo, sala = divmod(gene, m.nr)
            if periodo == t:
                genes[k] = destino * m.nr + sala
            elif periodo == destino:
                genes[k] = t * m.nr + sala
        return
    if modo < .80:
        t = rng.randrange(m.slots)
    else:
        r = rng.randrange(m.nr)
    genes[a] = t * m.nr + r


def resolver(instancia, metodo, pop=16, geracoes=30, mutacao=.35, semente=0):
    if metodo not in ("guloso", "genetico", "refinado"):
        raise ValueError("Método desconhecido.")
    if not (type(pop) is int and 2 <= pop <= 64 and type(geracoes) is int and 1 <= geracoes <= 200
            and type(mutacao) in (int, float) and 0 <= mutacao <= 1 and type(semente) is int):
        raise ValueError("Confira população (2–64), gerações (1–200), mutação (0–1) e semente inteira.")
    m = Modelo(instancia)
    rng = random.Random(semente)
    inicio = perf_counter()
    base = guloso(m)
    def avaliar(genes):
        return m.avaliar(genes), genes
    melhor = avaliar(base)
    avaliacoes = 1
    curva = []
    def registrar(g):
        curva.append(dict(geracao=g, avaliacoes=avaliacoes, conflitos=melhor[0][0], penalidade=melhor[0][1]))
    if metodo == "guloso":
        registrar(0)
    elif metodo == "refinado":
        registrar(0)
        for g in range(geracoes + 1):
            for _ in range(pop-1):
                vizinho = melhor[1].copy()
                mover(m, vizinho, rng)
                candidato = avaliar(vizinho)
                avaliacoes += 1
                if candidato[0] <= melhor[0]:
                    melhor = candidato
            registrar(g+1)
    else:
        individuos = [melhor]
        for _ in range(pop-1):
            genes = base.copy()
            for _ in range(rng.randint(1, max(2, len(genes)//10))):
                mover(m, genes, rng)
            individuos.append(avaliar(genes))
        avaliacoes = pop
        melhor = min(individuos, key=lambda x: x[0])
        registrar(0)
        def torneio():
            return min(rng.choices(individuos, k=3), key=lambda x: x[0])[1]
        for g in range(1, geracoes+1):
            filhos = [melhor]
            while len(filhos) < pop:
                pai, mae = torneio(), torneio()
                corte = rng.randrange(1, len(base)) if len(base) > 1 else 1
                genes = pai[:corte] + mae[corte:]
                if rng.random() < mutacao:
                    mover(m, genes, rng)
                filhos.append(avaliar(genes))
                avaliacoes += 1
            individuos = filhos
            melhor = min(individuos, key=lambda x: x[0])
            registrar(g)
    return dict(metodo=metodo, parametros=dict(pop=pop, geracoes=geracoes, mutacao=mutacao, semente=semente),
                segundos=perf_counter()-inicio, avaliacoes=avaliacoes, aptidao=list(melhor[0]), curva=curva,
                grade=m.exportar(melhor[1]))

