# Dados e preparação

**Base.** Curriculum-Based Course Timetabling, família comp. A instância Fis0506-1 descreve disciplinas, recursos, currículos e períodos de indisponibilidade. Responsável pela distribuição: laboratório de otimização da Universidade de Udine (iolab-uniud). Acesso em 02/12/2026.

**Referência do conjunto de dados.** Ceschia, S., Da Ros, F., Di Gaspero, L., & Schaerf, A. (2026). *Revisiting Local Search for Curriculum-Based Course Timetabling Repository* [Dataset]. Versão usada: commit `9cb3eb63040241fd1954ba49abcaba64461702f6`. [Repositório](https://github.com/iolab-uniud/cb-ctt) · [Arquivo exato](https://github.com/iolab-uniud/cb-ctt/blob/9cb3eb63040241fd1954ba49abcaba64461702f6/instances/comp/comp01.ectt)

**Artigo indicado pelo fornecedor.** Ceschia, S., Da Ros, F., Di Gaspero, L., & Schaerf, A. (2026). *Revisiting Local Search for Curriculum-Based Course Timetabling*. Computers & Operations Research. [Referência](https://github.com/iolab-uniud/cb-ctt#citation).

**Licença.** CC BY 4.0. Aviso original preservado em `dados/LICENCA-FONTE.txt`. O ECTT está inalterado. Os cinco arquivos JSON são adaptações por seleção de disciplinas e filtragem de relações. [Licença](https://creativecommons.org/licenses/by/4.0/)

**Integridade e reprodução.** Baixe o arquivo bruto da revisão indicada ou extraia `instances/comp/comp01.ectt` do ZIP dessa revisão. Salve como `dados/comp01.ectt`. SHA-256 dos bytes: `fb5101c01bf3d2b0de3ac634cab9c087bd23f43f39f0c543aea94840ba144868`. O arquivo já acompanha a entrega. Execute `python dados.py`.

## Recorte

Ordenar os identificadores de disciplina como texto (IDs têm zeros à esquerda), selecionar os primeiros N, manter todas as suas aulas, professores, salas, dias e períodos, filtrar indisponibilidades e restrições adicionais de sala. Interseccionar cada currículo com as disciplinas selecionadas e retirar os currículos vazios. Cada aula dura um período. Não houve imputação nem exclusão de registros por falta de dados. O recorte de 20 não inclui todos os professores da instância original.

| Disciplinas | Aulas | Professores | Currículos não vazios | Indisponibilidades | Relações da seção ROOM_CONSTRAINTS |
|---:|---:|---:|---:|---:|---:|
| 30 (original) | 160 | 24 | 14 | 53 | 23 |
| 10 | 52 | 10 | 4 | 28 | 7 |
| 12 | 62 | 12 | 6 | 28 | 8 |
| 15 | 74 | 15 | 7 | 38 | 10 |
| 18 | 91 | 18 | 10 | 38 | 14 |
| 20 | 102 | 20 | 12 | 38 | 15 |

Todos preservam seis salas, cinco dias e seis períodos por dia. A grade física tem 180 combinações de sala e período. Currículos podem sobrepor-se. O confronto entre duas aulas pode envolver mais de um recurso.

## Dicionário ECTT e JSON

| Origem no ECTT | Campos e interpretação | Representação no JSON |
|---|---|---|
| Name, Courses, Rooms, Days, Periods_per_day, Curricula | Nome e cardinalidades. Dias e períodos inteiros positivos. | nome, dias, periodos e comprimentos das coleções |
| Min_Max_Daily_Lectures | Par do formato estendido para limites diários de aulas. | faixa_diaria (metadado) |
| COURSES | ID da disciplina, ID de professor, número de aulas, mínimo de dias, alunos, indicador de aulas duplas. | cursos[id] com prof, aulas, minimo, alunos, duplas |
| ROOMS | ID, capacidade e identificador da sede. | salas[id] com capacidade e sede |
| CURRICULA | ID, quantidade e lista de disciplinas. Representa um conjunto de estudantes que precisa poder cursá-las. | curriculos[id] com lista de IDs |
| UNAVAILABILITY_CONSTRAINTS | Disciplina, dia e período com origem zero. Contagem declarada em UnavailabilityConstraints. | bloqueios com triplas [disciplina, dia, período] |
| ROOM_CONSTRAINTS | Relações do formato estendido entre disciplina e sala, contadas em RoomConstraints. | restricoes_sala com pares; preservadas para rastreabilidade |
| END. | Fim do arquivo. | Consumido na importação |

O modelo aplica as quatro regras obrigatórias e quatro preferências pedidas no tema 3. Sede, indicador de aulas duplas, faixa diária e a seção adicional ROOM_CONSTRAINTS são metadados do formato estendido e não entram na pontuação adotada. A importação valida seções, contagens, IDs, referências e limites dos índices. Um arquivo inconsistente é recusado com mensagem de erro. Os bloqueios novos da interface entram na mesma lista de indisponibilidades e ficam registrados na instância efetiva da execução. [Descrição das restrições](https://docs.timefold.ai/timefold-solver/0.8.x/use-cases-and-examples/course-timetabling/course-timetabling)

## Saídas

Cada linha de `grade` tem curso, aula (ordinal a partir de 1), dia, periodo (a partir de 0) e sala. O histórico e o JSON da interface guardam a instância efetiva, método, população, gerações, mutação, semente, avaliações, segundos, curva e auditoria. Em medidas.csv, capacidade, dias, isoladas e estabilidade são contagens brutas. A penalidade aplica pesos 1, 5, 2 e 1. Em evolucao.csv, cada linha é a melhor nota acumulada numa etapa, incluindo a inicialização. A referência determinística usa 0 no campo semente apenas como identificador. O cenário em limite.ectt é sintético e está fora das médias.

