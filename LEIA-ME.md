# Tema 3 | Vitória (@vitzria)

Verificação e experimentos. Confira os casos de conflitos isolados e a opção que exporta as grades individuais durante o experimento.

## Preparar a cópia

Os arquivos principais vêm do `tema-3.zip`. O pacote inclui ajustes e testes preparados com ajuda do Codex. Revise, execute os testes e ajuste sua parte antes de registrar suas contribuições. A base está na branch [develop](https://github.com/CaioMourao/organizador-horarios-algoritmo-genetico/tree/develop). Use Git e Python 3.10 ou superior.

Extraia o ZIP e abra o PowerShell na pasta extraída. Use o nome e o e-mail da sua própria conta do GitHub.

```powershell
git clone -c core.autocrlf=false -b develop https://github.com/CaioMourao/organizador-horarios-algoritmo-genetico.git .\tema-3-vitoria
Set-Location .\tema-3-vitoria
git switch -c verificacao-experimentos
git config --local user.name "SEU NOME"
git config --local user.email "SEU EMAIL DO GITHUB"
Get-ChildItem -LiteralPath .\\alteracoes -Force | Copy-Item -Destination .
git status --short
python -m unittest -v test_verificar
```

## Registrar a contribuição

```powershell
git add -- verificar.py test_verificar.py
git diff --cached
git commit -m "Implementa e testa a verificação de conflitos"
git add -- experimentos.py
git diff --cached
git commit -m "Implementa os experimentos com exportação de grades"
git log -2 --format="%h %an %s"
```

Para publicar com accesso de leitura ao repositório da equipe, faça um fork no GitHub e adicione a URL do seu fork. Abra um PR do fork para `develop` no repositório da equipe.

```powershell
git remote add meu-fork https://github.com/vitzria/organizador-horarios-algoritmo-genetico.git
git push -u meu-fork verificacao-experimentos
```

Se você receber acesso de escrita ao repositório da equipe, pode usar `git push -u origin verificacao-experimentos` e abrir o PR dentro desse mesmo repositório.

==# Testar com as outras contribuições

Depois que `dados.py` entrar em `develop`, atualize sua branch e rode `python experimentos.py --salvar-grades`. Para atualizar sua branch, use `git fetch origin` e `git merge origin/develop`.

