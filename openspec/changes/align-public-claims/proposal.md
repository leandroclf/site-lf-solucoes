# Proposal: Alinhar o que o site afirma ao que existe

## Change ID

`align-public-claims`

## Status

Implementada na branch `feat/oferta-comercial`; aguarda revisão independente e integração. O pedido de 2026-12-24 autorizou planejar, implementar, integrar e publicar este ciclo.

## Problem

Quem compra confere as afirmações na primeira demonstração. Em 2026-12-24, o site publicado afirmava coisas que o código das APIs não faz:

- **OpenAlex Enrichment:** a página dizia acrescentar metadados acadêmicos. A API mede quais campos enviados estão preenchidos, classifica uma nota recebida e ordena registros por lacuna. Não consulta o OpenAlex.
- **World Bank Risk Pricing:** a página citava PIB, inflação, estabilidade política, IDH, alertas e previsão. A API usa um indicador, o prêmio de risco sobre empréstimos (`FR.INR.RISK`), e responde "Data not available" quando o país não tem valor, como a Argentina na consulta feita.
- **Páginas de serviço:** havia promessas de resultado sem medição ("24/7", "drasticamente", "nenhum dado seja perdido", "+20%").

## Specification

`openspec/specs/public-claims/spec.md`

## Impact

Textos das nove páginas de soluções, da home e da equipe, três fichas do catálogo, metadados, JSON-LD e mídia editorial. As fichas das APIs passam a apontar para a demonstração. Rotas, nomes de produtos e layout não mudam. `divulgacao/` fica em `prepare-sales-kit`.
