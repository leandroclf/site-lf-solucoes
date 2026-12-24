# Tasks: Tornar as demonstrações de API utilizáveis

- [x] 1. Testes que falham: mensagem de espera, links privados e seção aninhada na chamada de contato
  - Evidência: `test_api_sandbox.mjs` e `test_public_claims.py` falharam antes.
- [x] 2. Aviso, limite de tempo e cancelamento no console
  - Evidência: `sendRequest`: aviso em 5 s, limite de 120 s, cancelamento ao trocar de endpoint.
- [x] 3. Links quebrados removidos e HTML corrigido nas três páginas
  - Evidência: Seis links retirados; nenhuma seção aninhada. A tabela de endpoints ganhou contraste legível.
- [x] 4. Verificação em navegador com resposta lenta simulada
  - Evidência: `browser_check.mjs`: aviso, cancelamento e resposta tardia com `fetch` simulado. As APIs reais não foram chamadas nesta etapa.
- [x] 5. Chamada às APIs reais a partir das páginas
  - Evidência: Após o PR #39, a chamada real mostrou que a API do World Bank não envia cabeçalho de CORS e que a do OpenAlex recusa o preflight. A página do World Bank passou a trazer exemplos de terminal; o console do OpenAlex envia requisições simples. Os endpoints dos dois consoles responderam em navegador.
