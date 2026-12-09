export type Metodo = 'genetico' | 'guloso' | 'refinado';
export type Bloqueio = [string, number, number];

export interface Instancia {
  nome: string;
  dias: number;
  periodos: number;
  cursos: Record<string, { prof: string }>;
  salas: Record<string, { capacidade: number }>;
  curriculos: Record<string, string[]>;
  bloqueios: Bloqueio[];
}
export interface Aula {
  curso: string;
  aula: number;
  sala: string;
  dia: number;
  periodo: number;
}
export interface Auditoria {
  viavel: boolean;
  conflitos: number;
  penalidade: number;
  obrigatorias: Record<string, number>;
  preferencias: Record<string, number>;
  detalhes: string[];
}
export interface Ponto {
  geracao: number;
  conflitos: number;
  penalidade: number;
}
export interface Execucao {
  id: number;
  metodo: Metodo;
  instancia: Instancia;
  grade: Aula[];
  auditoria: Auditoria;
  parametros: { semente: number };
  curva: Ponto[];
  avaliacoes: number;
  segundos: number;
}
export interface Registro {
  id: number;
  nome: string;
  metodo: Metodo;
  data: string;
  conflitos: number;
  penalidade: number;
}

export function sequencia(n: number) {
  return Array.from({ length: n }, (_, k) => k);
}

export function montarGrade(execucao: Execucao, dia: number) {
  const { instancia, grade } = execucao;
  const aulasDoDia = grade.filter((a) => a.dia === dia);
  return sequencia(instancia.periodos).map((periodo) => {
    const simultaneas = aulasDoDia.filter((a) => a.periodo === periodo);
    return Object.keys(instancia.salas).map((sala) =>
      simultaneas
        .filter((a) => a.sala === sala)
        .map((a) => {
          const professor = instancia.cursos[a.curso].prof;
          const bloqueada = instancia.bloqueios.some(
            ([c, d, p]) => c === a.curso && d === dia && p === periodo,
          );
          const colisao = simultaneas.some(
            (b) =>
              b !== a &&
              (b.sala === sala ||
                instancia.cursos[b.curso].prof === professor ||
                Object.values(instancia.curriculos).some(
                  (cursos) => cursos.includes(a.curso) && cursos.includes(b.curso),
                )),
          );
          return { ...a, professor, conflito: bloqueada || colisao };
        }),
    );
  });
}

export async function api<T>(caminho: string, corpo?: unknown): Promise<T> {
  const opcoes =
    corpo === undefined
      ? {}
      : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corpo) };
  const resposta = await fetch(caminho, opcoes);
  const dados = await resposta.json();
  if (!resposta.ok) throw new Error(dados.erro || 'Falha ao acessar o servidor.');
  return dados;
}
