import { Component, OnInit } from '@angular/core';
import { DatePipe, KeyValuePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { bootstrapApplication } from '@angular/platform-browser';
import { provideAnimationsAsync } from '@angular/platform-browser/animations/async';
import { providePrimeNG } from 'primeng/config';
import Aura from '@primeuix/themes/aura';
import { ButtonModule } from 'primeng/button';
import { SelectModule } from 'primeng/select';
import { InputTextModule } from 'primeng/inputtext';
import { TagModule } from 'primeng/tag';
import { Curva } from './curva';
import {
  api,
  Auditoria,
  Bloqueio,
  Execucao,
  Instancia,
  Metodo,
  montarGrade,
  Registro,
  sequencia,
} from './modelos';

@Component({
  selector: 'grade-app',
  imports: [
    FormsModule,
    ButtonModule,
    SelectModule,
    InputTextModule,
    TagModule,
    KeyValuePipe,
    DatePipe,
    Curva,
  ],
  templateUrl: './tela.html',
})
class Aplicacao implements OnInit {
  readonly metodos = {
    genetico: 'Algoritmo genético',
    guloso: 'Alocação gulosa',
    refinado: 'Guloso com refinamento',
  };
  readonly opcoesMetodo = Object.entries(this.metodos).map(([valor, nome]) => ({ valor, nome }));
  readonly recortes = [
    ...[10, 12, 15, 18, 20].map((n) => ({ valor: String(n), nome: 'comp01 · ' + n + ' disciplinas' })),
    { valor: 'limite', nome: 'Caso-limite sintético' },
    { valor: 'importado', nome: 'Importar arquivo ECTT…' },
  ];
  readonly nomes: Record<string, string> = {
    estrutura: 'Estrutura',
    professor: 'Professor',
    sala: 'Sala',
    curriculo: 'Currículo',
    indisponivel: 'Período indisponível',
    capacidade: 'Alunos excedentes',
    dias: 'Dias em falta',
    isoladas: 'Aulas isoladas',
    estabilidade: 'Salas adicionais',
  };
  readonly seq = sequencia;
  recorte = '10';
  metodo: Metodo = 'genetico';
  parametros = { pop: 16, geracoes: 30, mutacao: 0.35, semente: 0 };
  texto = '';
  bloqueios: Bloqueio[] = [];
  entrada?: Instancia;
  cursos: string[] = [];
  curso = '';
  diaBloqueio = 0;
  periodoBloqueio = 0;
  atual?: Execucao;
  salas: string[] = [];
  dia = 0;
  grade: ReturnType<typeof montarGrade> = [];
  historico = false;
  registros: Registro[] = [];
  carregandoHistorico = false;
  gerando = false;
  aviso = '';
  erroHistorico = '';
  conferencia = '';
  private revisao = 0;

  ngOnInit() {
    this.carregarEntrada();
  }
  private dados() {
    return { nome: this.recorte, texto: this.texto, bloqueios: this.bloqueios };
  }
  async carregarEntrada() {
    const versao = ++this.revisao;
    this.entrada = undefined;
    this.cursos = [];
    this.bloqueios = [];
    this.aviso = '';
    this.conferencia = '';
    if (this.recorte === 'importado' && !this.texto) {
      this.aviso = 'Selecione o arquivo ECTT.';
      return;
    }
    try {
      const i = await api<Instancia>('/entrada', this.dados());
      if (versao !== this.revisao) return;
      this.entrada = i;
      this.cursos = Object.keys(i.cursos);
      this.curso = this.cursos[0];
      this.diaBloqueio = 0;
      this.periodoBloqueio = 0;
    } catch (e) {
      if (versao === this.revisao) this.aviso = String(e instanceof Error ? e.message : e);
    }
  }
  async importar(evento: Event) {
    const arquivo = (evento.target as HTMLInputElement).files?.[0];
    this.texto = arquivo ? await arquivo.text() : '';
    await this.carregarEntrada();
  }
  bloquear() {
    if (!this.entrada) return;
    const b: Bloqueio = [this.curso, this.diaBloqueio, this.periodoBloqueio];
    if (
      [...this.entrada.bloqueios, ...this.bloqueios].some(
        ([c, d, p]) => c === b[0] && d === b[1] && p === b[2],
      )
    ) {
      this.aviso = 'Esse período já está bloqueado para a disciplina.';
      return;
    }
    this.bloqueios.push(b);
    this.aviso = '';
    this.conferencia = '';
  }
  async executar() {
    if (!this.entrada || this.gerando) return;
    this.gerando = true;
    this.aviso = '';
    try {
      const r = await api<Execucao>('/executar', {
        ...this.dados(),
        metodo: this.metodo,
        parametros: this.parametros,
      });
      this.exibir(r);
      this.aviso = 'Execução ' + r.id + ' salva no histórico.';
    } catch (e) {
      this.aviso = e instanceof Error ? e.message : String(e);
    } finally {
      this.gerando = false;
    }
  }
  exibir(r: Execucao) {
    this.atual = r;
    this.salas = Object.keys(r.instancia.salas);
    this.mudarDia(0);
    this.conferencia = '';
  }
  mudarDia(d: number) {
    this.dia = d;
    if (this.atual) this.grade = montarGrade(this.atual, d);
  }
  exportar() {
    if (!this.atual) return;
    const url = URL.createObjectURL(
      new Blob([JSON.stringify(this.atual, null, 2)], { type: 'application/json' }),
    );
    const a = document.createElement('a');
    a.href = url;
    a.download = 'grade-' + this.atual.id + '.json';
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  async verificar(evento: Event) {
    const arquivo = (evento.target as HTMLInputElement).files?.[0];
    if (!arquivo) return;
    try {
      const dado = JSON.parse(await arquivo.text());
      const v = await api<Auditoria>('/verificar', {
        ...this.dados(),
        grade: Array.isArray(dado) ? dado : dado.grade,
      });
      this.conferencia =
        (v.viavel ? 'Grade viável.' : 'Grade com violações.') +
        ' Conflitos: ' +
        v.conflitos +
        ' · Penalidade: ' +
        v.penalidade +
        '\n' +
        v.detalhes.join('\n');
    } catch (e) {
      this.conferencia = 'Não foi possível verificar. ' + (e instanceof Error ? e.message : e);
    }
    (evento.target as HTMLInputElement).value = '';
  }
  async abrirHistorico() {
    this.historico = true;
    this.carregandoHistorico = true;
    this.erroHistorico = '';
    try {
      this.registros = await api<Registro[]>('/historico');
    } catch (e) {
      this.erroHistorico = e instanceof Error ? e.message : String(e);
    } finally {
      this.carregandoHistorico = false;
    }
  }
  async consultar(id: number) {
    try {
      this.exibir(await api<Execucao>('/historico/' + id));
      this.historico = false;
    } catch (e) {
      this.erroHistorico = e instanceof Error ? e.message : String(e);
    }
  }
}

bootstrapApplication(Aplicacao, {
  providers: [
    provideAnimationsAsync(),
    providePrimeNG({
      theme: { preset: Aura, options: { darkModeSelector: false } },
    }),
  ],
}).catch(console.error);
