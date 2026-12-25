# Tasks: Restringir a CSP das páginas

- [x] 1. Testes que falham: código inline, política de scripts, analytics e host do console
  - Evidência: cinco falhas em `test_public_claims.py` antes da mudança.
- [x] 2. Verificação em navegador acusa a violação
  - Evidência: com a política nova e o código do Plausible ainda inline, `browser_check.mjs` registrou 20 falhas, restritas às nove páginas de solução afetadas.
- [x] 3. Código movido para arquivos e política restrita nas doze páginas
  - Evidência: `test_public_claims.py` e `browser_check.mjs` sem falhas.
- [x] 4. Testes comparam a política exata de cada página
  - Evidência: a revisão independente reabriu a política sem falha nos testes; as mesmas mutações passaram a falhar.
- [ ] 5. Revisão independente no SHA final
- [ ] 6. Integração e conferência em produção
