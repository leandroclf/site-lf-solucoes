# Proposal: Entregar o que os produtos de dados anunciavam

## Change ID

`complete-data-products`

## Status

Bloqueada por decisão ou acesso externo. Não implementada.

## Problem

OpenAlex Enrichment não consulta o OpenAlex, World Bank Risk Pricing usa um indicador e os serviços hibernam. Com `align-public-claims`, o site deixa de prometer isso; vender como produto exige construir.

## Unblock condition

Mantenedor decide se investe nesses produtos. O trabalho ocorre nos repositórios das APIs, e manter o serviço ativo tem custo de hospedagem.

## Acceptance

- Consulta real à fonte, com teste de contrato.
- Metodologia do score documentada e revisada.
- CORS liberado para o site na API do World Bank e resposta ao preflight na do OpenAlex.
- Primeira resposta em até 2 s, medida por uma semana.
- Só então o texto do site volta a citar a capacidade.
