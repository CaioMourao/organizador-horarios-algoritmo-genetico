# Grade Acadêmica | Tema 3

Universidade Federal do Ceará, Campus Crateús · Inteligência Artificial · Professor Wellington Franco.

O organizador ajuda uma coordenação de curso a distribuir as aulas da semana entre salas e períodos. Ele compara a alocação gulosa com um algoritmo genético, aponta os conflitos por recurso e registra as grades para consulta. O protótipo usa os horários de referência da Universidade de Udine.

## Abrir o sistema

1. Abra a pasta do projeto. Se recebeu um ZIP, extraia todos os arquivos. Use Python 3.10 ou superior com SQLite habilitado e um navegador. A revisão foi testada em Windows 11 com CPython 3.15.3. O servidor, os experimentos e o verificador usam a biblioteca padrão de Python.
2. Abra um terminal na pasta que contém `app.py` e execute `python app.py`. No Windows, também pode usar `py -3 app.py`. Em Linux/macOS, use `python3 app.py` conforme sua instalação.
3. O navegador abre em **http://127.0.0.1:8765** com a grade vazia. Clique em **Gerar horário** para calcular e salvar uma execução no histórico. Para baixar essa grade como arquivo, clique em **Exportar JSON**. Mantenha o terminal aberto enquanto usa o sistema. Ctrl+C encerra o servidor.
4. Se a porta estiver ocupada, use `python app.py --porta 8766`. Para iniciar sem abrir o navegador automaticamente, acrescente `--sem-navegador`. A execução funciona sem internet.

Para rodar somente o exemplo no terminal, use `py -3 exec.py` no Windows ou `python3 exec.py` no Linux ou macOS.

## Demonstração reproduzível

- Selecione **comp01 · 10 disciplinas**, algoritmo genético, população 16, 30 gerações, mutação 0,35 e semente 0. Gere o horário. A saída esperada tem **52 aulas, zero conflitos e penalidade 13**. Mude o dia para inspecionar as diferentes salas. O guloso simples dá penalidade 15 no mesmo recorte.
- Exporte o JSON. Em **Verificar grade exportada**, selecione esse arquivo usando a mesma instância e os mesmos bloqueios. O verificador deve confirmar os totais. Em **Histórico**, use **Consultar** para abrir a grade salva. A exportação inclui parâmetros, instância efetiva, grade, curva, auditoria e tempo.
- Selecione **Caso-limite sintético**, população 4 e 2 gerações. A e B disputam a sala R e o professor T. O período de A é indisponível e há um currículo em comum. Esperam-se quatro violações e a mensagem de que o método não encontrou solução viável. As duas aulas aparecem na mesma célula.
- Escolha **Importar arquivo ECTT** e carregue `dados/limite.ectt`. Abra **Indisponibilidades adicionais** e bloqueie B no dia 1, período 1. Gere novamente. Esperam-se cinco violações. Para testar erro de entrada, carregue um arquivo de texto sem o terminador END. A interface identifica o problema.
- A tela numera dias e períodos a partir de 1. Os arquivos ECTT e JSON usam índices a partir de zero. No histórico, o painel da esquerda continua representando a entrada da próxima execução. Ao auditar uma grade com bloqueios adicionais, configure os mesmos bloqueios ou utilize a CLI com uma instância equivalente.

## Reproduzir e conferir

Execute na pasta do projeto:

```text
python dados.py
python experimentos.py --salvar-grades
python verificar.py dados/comp01-10.json resultados/grades/10-genetico-0.json
python verificar.py dados/limite.ectt resultados/caso-limite.json
```

O primeiro comando verifica o SHA-256 do ECTT e prepara os cinco recortes de entrada. O experimento grava as tabelas, o ambiente e o caso-limite em `resultados/`. A opção `--salvar-grades` também gera os JSON individuais, incluindo a grade usada pelo terceiro comando. A auditoria retorna código 0 para a grade viável e 1 para o caso-limite. No Windows, pode-se usar `py -3` no lugar de `python` nesses comandos.

## Estrutura

| Arquivo ou pasta | Função |
|---|---|
| dados.py, dados/ | Importação, validação e recortes. Metadados e licença em DADOS.md. |
| motor.py | Codificação, avaliação, alocação gulosa, refinamento e algoritmo genético. |
| verificar.py | Auditoria independente da grade exportada, com contagens e localização dos conflitos. |
| app.py, web/ | Serviço HTTP em Python e interface Angular com PrimeNG. Código editável em web/src e versão compilada em web/dist. |
| persistencia.py | Histórico SQLite criado em historico.sqlite3 na primeira consulta ou gravação. |
| experimentos.py, resultados/ | Execução em lote sob demanda. O script grava as novas medidas nessa pasta. |
| evidencias/ | Grades exportadas, capturas do navegador e tabelas da execução de 08/12/2026. Consulte [as evidências](evidencias/README.md). |
| relatorio.pdf, relatorio/ | Relatório técnico e fontes LaTeX. O arquivo principal é `relatorio/main.tex`, com as imagens em `relatorio/assets/`. Para compilar localmente, execute `tectonic main.tex` dentro de `relatorio/`. |
| USO_DE_FERRAMENTAS.md | Fontes, bibliotecas e uso de IA generativa. |

## Alterar a interface

A versão compilada do frontend acompanha o projeto e funciona offline com `python app.py`. Para editar a interface, use Node.js 24 e pnpm 11. Na pasta `web`, execute `pnpm install --frozen-lockfile` e depois `pnpm run build`. O segundo comando atualiza `web/dist`. Recarregue o navegador para ver a mudança. O compilador também gera os avisos de licença das bibliotecas em `web/dist/3rdpartylicenses.txt`.

## Equipe de entrega

| Integrante | Matrícula |
|---|---|
| FRANCISCO GUILHERME DE SENA MOURAO | 555476 |
| CAIO TIBÉRIUS DE SENA MOURAO | 552508 |
| VITORIA MARIA RIBEIRO DE CARVALHO | 537529 |
