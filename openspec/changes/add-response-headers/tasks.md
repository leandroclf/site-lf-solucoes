# Tasks: Declarar cabeçalhos de segurança no artefato

- [x] 1. Teste que falha: `_headers` ausente
  - Evidência: `test_publication_boundary` falhou sem o arquivo.
- [x] 2. Geração de `_headers`
  - Evidência: `SECURITY_HEADERS` no build.
- [x] 3. Conferência dos cabeçalhos no contêiner
  - Evidência: `local_runtime.py verify` confere os cabeçalhos em páginas e respostas 404. Em produção, `/ferramentas/` respondeu com os cinco cabeçalhos após o PR #37.
