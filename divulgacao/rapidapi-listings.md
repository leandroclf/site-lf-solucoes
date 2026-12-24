# APIs em marketplaces

**Situação: não publicar.** As APIs são demonstrações. Antes de cadastrá-las em um marketplace, conclua `openspec/changes/complete-data-products`.

O que falta:

- serviço que não hiberne, com tempo de resposta medido;
- limite de uso por cliente e autenticação;
- metodologia documentada e consulta real à fonte, quando o nome sugerir uma;
- planos e condições de suporte aprovados pelo mantenedor.

## Endpoints existentes

| API | Endpoints |
|---|---|
| World Bank Risk Pricing | `GET /health`, `GET /v1/risk-score?country_code=BR`, `POST /v1/risk-score/batch`, `POST /v1/pricing/quote`, `POST /v1/pricing/bands` |
| OpenAlex Enrichment | `GET /health`, `GET /sample`, `POST /enrich`, `POST /v1/value-score`, `POST /v1/leads/prioritize` |
| Entity Graph | Lista na página `/solucoes/wikidata-entity-graph` |

## Descrições

- **World Bank Risk Pricing:** consulta o prêmio de risco sobre empréstimos por país e mostra um ajuste de preço por faixa.
- **OpenAlex Enrichment:** mede campos preenchidos, classifica contas por uma nota informada e ordena registros por lacuna. Não consulta o OpenAlex.
- **Entity Graph:** normaliza nomes e compara os candidatos enviados. Não consulta o Wikidata.
