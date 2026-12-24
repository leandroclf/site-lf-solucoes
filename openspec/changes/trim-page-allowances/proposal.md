# Proposal: Reduzir permissões sem uso e identificar a empresa em todas as páginas

## Change ID

`trim-page-allowances`

## Status

Implementada na branch `feat/oferta-comercial`; aguarda revisão independente e integração. O pedido de 2026-12-24 autorizou planejar, implementar, integrar e publicar este ciclo.

## Problem

A home libera `formspree.io` sem formulário, e dez páginas sem console liberam `*.onrender.com`. O CNPJ aparece em onze páginas, mas falta na home, no catálogo, em `/solucoes/` e em `/ferramentas/`.

## Specification

`openspec/specs/public-artifact/spec.md`

## Impact

CSP e rodapé. `unsafe-inline` e Plausible seguem em `harden-content-security-policy`.
