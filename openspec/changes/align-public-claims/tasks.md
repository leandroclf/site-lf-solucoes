# Tasks: Alinhar o que o site afirma ao que existe

- [x] 1. Teste que falha com as expressões e afirmações atuais, sobre o artefato público
  - Evidência: `test_public_claims.py` falhou sobre o artefato antes da reescrita.
- [x] 2. Páginas de OpenAlex, World Bank e Entity Graph descrevem o comportamento da API
  - Evidência: Três páginas reescritas a partir das fontes em `docs/comercial/evidencias-produtos.md`; o teste recusa as afirmações antigas.
- [x] 3. Páginas de serviço sem promessa de resultado, prazo em dias ou oferta em JSON-LD
  - Evidência: Seis páginas revisadas; expressões, prazos em dias e `offers` recusados pelo teste.
- [x] 4. Home, catálogo, mídia editorial e metadados coerentes
  - Evidência: Catálogo, mídia, home, índice e equipe atualizados; páginas geradas de novo.
- [x] 5. `--check` do catálogo compara destaque, botão e painel
  - Evidência: O gate acusou as páginas antigas antes da regeneração.
- [x] 6. Tabela de evidências dos nove produtos
  - Evidência: `docs/comercial/evidencias-produtos.md`; produto sem linha falha no teste.
