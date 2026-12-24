# Proposal: Restringir a CSP das páginas

## Change ID

`harden-content-security-policy`

## Status

Bloqueada por decisão ou acesso externo. Não implementada.

## Problem

As páginas permitem `script-src 'unsafe-inline'` e `connect-src https://*.onrender.com`; a home também permite `formspree.io`, sem formulário que o use.

## Unblock condition

Confirmar quais serviços externos seguem em uso e validar o Plausible em produção. É mudança em fronteira de confiança e pede revisão própria.

## Acceptance

- Scripts inline movidos para arquivos.
- `connect-src` limitado aos três hosts dos consoles.
- Nenhum `unsafe-inline` em `script-src`.
- Analytics recebendo eventos em produção.
