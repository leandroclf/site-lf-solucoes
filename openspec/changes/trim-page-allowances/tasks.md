# Tasks: Reduzir permissões sem uso e identificar a empresa em todas as páginas

- [x] 1. Teste que falha: hosts permitidos por página e CNPJ no rodapé
  - Evidência: `test_public_claims.py` falhou antes.
- [x] 2. CSP e rodapés corrigidos
  - Evidência: Cada página de API libera só o próprio host; CNPJ em todas, exceto a 404.
- [x] 3. Console sem violação de CSP no navegador
  - Evidência: `browser_check.mjs` sem violação nas três páginas.
