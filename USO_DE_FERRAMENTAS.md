# Uso de ferramentas e fontes

## Implementação

- **Python e biblioteca padrão.** O módulo `random` controla os sorteios da busca. A aplicação integrada usa `json` para intercâmbio de dados, `http.server` para servir a interface e `sqlite3` para registrar o histórico.
- **Angular 20.3.16 e PrimeNG 20.3.0.** A interface usa PrimeNG com o tema Aura. As versões das dependências e do compilador estão em `web/package.json` e `web/pnpm-lock.yaml`.
- **Playwright e Chrome.** Foram usados na verificação da interface e na captura de telas durante o desenvolvimento.
- **ReportLab.** Foi usado para gerar material gráfico do relatório em uma versão anterior.

## Dados e referências

A instância externa é `comp01.ectt`, da coleção de horários curriculares da Universidade de Udine. Os arquivos JSON selecionam subconjuntos de disciplinas da instância original. [Repositório da base](https://github.com/iolab-uniud/cb-ctt) · [Licença da base](dados/LICENCA-FONTE.txt)

A documentação do Timefold serviu de referência para interpretar as restrições. A busca gulosa, o algoritmo genético e o refinamento têm implementação própria em `motor.py`. [Documentação do Timefold](https://docs.timefold.ai/)

## Apoio de IA

O OpenAI Codex foi usado como ferramenta de apoio ao desenvolvimento, com sugestões de código, ajuda na configuração do ambiente e explicações sobre a lógica do sistema.
