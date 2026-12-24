# Proposal: Preparar o material de venda

## Change ID

`prepare-sales-kit`

## Status

Implementada na branch `feat/oferta-comercial`; aguarda revisão independente e integração. O pedido de 2026-12-24 autorizou planejar, implementar, integrar e publicar este ciclo.

## Problem

Não há roteiro para qualificar um contato nem modelo de proposta. O material em `divulgacao/` promete resposta em menos de 200 ms e APIs "production-ready". `rapidapi-listings.md` traz endpoints que não existem e planos pagos com SLA de 99,5%, marcados como prontos para publicar.

## Specification

`openspec/specs/commercial-offer/spec.md`

## Impact

Textos em `divulgacao/` corrigidos. Roteiros e modelo de proposta ficam em `.privado/comercial/`, ignorado pelo Git, porque este repositório é público. Eles existem só na máquina do mantenedor e precisam de cópia de segurança.
