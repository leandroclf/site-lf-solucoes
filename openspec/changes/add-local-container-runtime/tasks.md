# Tasks: Executar o site em Docker local

- [x] 1. Testes que falham: geração da configuração nginx
  - Evidência: `test_nginx_config` e `test_local_runtime` falharam antes da implementação.
- [x] 2. Gerador, Dockerfile, `.dockerignore` e Compose
  - Evidência: Imagem construída do conteúdo do commit.
- [x] 3. Verificador HTTP do runtime
  - Evidência: 24 rotas, 48 arquivos, 47 redirecionamentos e 15 caminhos internos, sem problemas.
- [x] 4. Comandos deploy, rollback, status e down
  - Evidência: Comandos exercitados, inclusive troca de porta.
- [x] 5. Deploy do commit final e verificação
  - Evidência: Deploy verificado por HTTP e em navegador (`local_runtime.py verify` e `browser_check.mjs`), sem falhas. O commit final é informado em `/healthz`.
- [x] 6. Rollback exercitado entre duas versões
  - Evidência: Rollback entre `5d79f1f` e a versão seguinte nos dois sentidos. Versões com redirecionamento errado e nginx inválido foram rejeitadas e a anterior voltou; sem versão verificada, o site foi parado.
