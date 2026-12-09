# Evidências de execução

Os testes foram executados em 8 de dezembro de 2026. Veja os parâmetros do lote em [ambiente.json](ambiente.json), os resultados das 55 execuções em [medidas.csv](medidas.csv) e a evolução em [evolucao.csv](evolucao.csv).

| Verificação | Entrada e saída esperada | Evidência |
|---|---|---|
| Grade viável | Recorte de 10 disciplinas, AG, população 16, 30 gerações, mutação 0,35 e semente 0. Gera 52 aulas, zero conflitos e penalidade 13. | [Captura](grade-viavel.png) · [JSON exportado](grade-viavel.json) · [Verificação no navegador](verificacao.png) |
| Caso-limite | `dados/limite.ectt`, AG, população 4, 2 gerações, mutação 0,35 e semente 0. Gera duas aulas e quatro violações obrigatórias. | [Captura](caso-limite.png) · [Violações por tipo](violacoes.png) · [JSON exportado](caso-limite.json) |
| Entrada inválida | [incompleto.ectt](incompleto.ectt). A interface recusa a importação e exibe uma mensagem de erro. | [Captura](entrada-invalida.png) |
| Histórico | Depois de duas execuções, o painel lista os resultados e permite reabrir uma grade. | [Captura](historico.png) |

## Verificação independente

Na raiz do projeto, execute:

```powershell
py -3 verificar.py dados/comp01-10.json evidencias/grade-viavel.json
py -3 verificar.py dados/limite.ectt evidencias/caso-limite.json
```

O primeiro comando retorna código de saída 0. O segundo retorna 1 porque a grade do caso sintético viola restrições obrigatórias.
