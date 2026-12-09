import { Component, Input, OnChanges } from '@angular/core';
import { Ponto } from './modelos';

@Component({
  selector: 'grade-curva',
  template: `<figure>
    <figcaption>{{ titulo }}</figcaption>
    <svg viewBox="0 0 300 74" role="img" [attr.aria-label]="titulo + ': ' + legenda">
      <path d="M4 60 H296" stroke="#d7e4e1" fill="none" />
      <polyline [attr.points]="linha" stroke="#127b68" stroke-width="2.6" fill="none" /></svg
    ><small>{{ legenda }}</small>
  </figure>`,
})
export class Curva implements OnChanges {
  @Input({ required: true }) pontos!: Ponto[];
  @Input({ required: true }) campo!: 'conflitos' | 'penalidade';
  @Input({ required: true }) titulo!: string;
  legenda = '';
  linha = '';
  ngOnChanges() {
    const valores = this.pontos.map((p) => p[this.campo]);
    if (!valores.length) return;
    const min = Math.min(...valores),
      max = Math.max(...valores);
    this.linha = valores
      .map(
        (v, i) =>
          4 +
          (292 * i) / Math.max(1, valores.length - 1) +
          ',' +
          (60 - (50 * (v - min)) / Math.max(1, max - min)),
      )
      .join(' ');
    this.legenda =
      'Etapas 0–' +
      this.pontos.at(-1)!.geracao +
      ' · Início ' +
      valores[0] +
      ' · Fim ' +
      valores.at(-1) +
      ' · Escala ' +
      min +
      '–' +
      max;
  }
}
