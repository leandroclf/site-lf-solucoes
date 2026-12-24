# Proposal: Sincronizar o catálogo com a Product Platform

## Change ID

`automate-portfolio-sync`

## Status

Bloqueada por decisão ou acesso externo. Não implementada.

## Problem

`data/platform-portfolio.snapshot.json` é uma fotografia manual. Mudanças na plataforma não são detectadas pelo portal.

## Unblock condition

Criar e autorizar um GitHub App com acesso aos dois repositórios (issue product-platform#60).

## Acceptance

- Mudança no registro abre um PR no portal com snapshot e catálogo.
- Nenhum merge automático.
- Credencial restrita aos dois repositórios.
