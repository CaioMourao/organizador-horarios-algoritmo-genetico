# Organizador de horários com algoritmo genético

Trabalho final de Inteligência Artificial da Universidade Federal do Ceará, Campus Crateús. O projeto ajuda a coordenação acadêmica a distribuir aulas por sala e período. O motor compara uma alocação gulosa, um algoritmo genético e um refinamento da grade gulosa.

A pontuação prioriza conflitos de professor, currículo, sala e indisponibilidade. Entre grades com o mesmo número de conflitos, o motor minimiza a penalidade por capacidade das salas, dias mínimos, aulas isoladas de um currículo e trocas de sala.

## Execução do motor

Use Python 3.10 ou superior. Na raiz do repositório, execute o exemplo abaixo para gerar uma grade com o recorte de 10 disciplinas do Comp01.

```sh
python -c "import json; from pathlib import Path; from motor import resolver; instancia = json.loads(Path('dados/comp01-10.json').read_text(encoding='utf-8')); resultado = resolver(instancia, 'genetico'); print(len(resultado['grade']), resultado['aptidao'])"
```

A saída esperada é `52 [0, 13]`. São 52 aulas, zero conflitos obrigatórios e 13 pontos de penalidade por preferências.

## Interface e arquivos

- `motor.py` implementa o modelo de pontuação e os métodos de busca.
- `dados/` contém a instância Comp01, os recortes de 10, 12, 15, 18 e 20 disciplinas e o caso-limite sintético. [Licença da base](dados/LICENCA-FONTE.txt)
- `web/` contém o código da interface Angular e a versão compilada em `web/dist/browser/`.
- `resultados/` e `evidencias/` reservam espaço para as saídas dos experimentos e as verificações.

Para reconstruir a interface, use Node.js 24 e pnpm 11 e execute os comandos abaixo na pasta `web`. A execução completa da aplicação depende da integração com o servidor Python em `app.py`.

```sh
pnpm install --frozen-lockfile
pnpm run build
```

## Equipe e responsabilidades

| Integrante | Responsabilidades na integração |
| --- | --- |
| Caio Tibérius de Sena Mourão | Motor de geração de horários e interface web |
| Francisco Guilherme de Sena Mourao (`guilhermew15`) | Importação e preparação dos dados e persistência em SQLite |
| Vitória Maria Ribeiro de Carvalho (`vitzria`) | Verificação das grades e experimentos comparativos |

O relatório técnico é elaborado em conjunto. As contribuições são revisadas em branches próprias e integradas em `develop`.

As bibliotecas, as fontes externas e o apoio de IA estão registrados no arquivo [USO_DE_FERRAMENTAS.md](USO_DE_FERRAMENTAS.md).
