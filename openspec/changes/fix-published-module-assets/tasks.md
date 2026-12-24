# Tasks: Publicar os módulos usados pelas páginas

- [x] 1. Teste que falha: import de módulo ausente em `dist/`
  - Evidência: `test_publication_boundary` falhou nas três páginas antes da correção.
- [x] 2. Teste que falha: resposta não JSON no console
  - Evidência: `test_api_sandbox.mjs` falhou antes da correção e passa em três casos.
- [x] 3. Allowlist de scripts no build
  - Evidência: `PUBLIC_SCRIPTS`; o teste compara a lista com `dist/scripts/`.
- [x] 4. Leitura única do corpo e rótulos acessíveis no console
  - Evidência: `readResponseText`; rótulos e contraste conferidos em navegador.
- [x] 5. Verificação em navegador nas três páginas
  - Evidência: `browser_check.mjs`: console visível nas três páginas, com erro claro quando a API não responde. As APIs reais não foram chamadas.
