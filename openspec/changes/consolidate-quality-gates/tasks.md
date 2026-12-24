# Tasks: Unificar gates e corrigir documentação defasada

- [x] 1. `.gitignore` para artefatos gerados
  - Evidência: `git status` limpo após build e testes.
- [x] 2. `npm run check` e uso no CI
  - Evidência: 16 gates sem falhas; `npm ci --offline` gera `dist/` em clone limpo.
- [x] 3. Workflow do contêiner
  - Evidência: Workflow escrito com os mesmos comandos executados localmente. A execução no GitHub depende do push.
- [x] 4. Dependabot para imagens Docker
  - Evidência: Configuração adicionada; efeito só após integração.
- [x] 5. README e checklists atualizados
  - Evidência: README, checklists e status dos tickets atualizados.
