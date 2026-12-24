# Proposal: Declarar cabeçalhos de segurança no artefato

## Change ID

`add-response-headers`

## Status

Implementada e verificada em Docker local; integração e publicação pendentes. O pedido de 2026-12-24 autorizou planejar e implementar neste ciclo, com deploy em Docker local.

## Problem

A proteção atual depende de `<meta>`. `frame-ancestors`, `nosniff` e `Permissions-Policy` só têm efeito como cabeçalho HTTP.

## Specification

`openspec/specs/public-artifact/spec.md`

## Impact

Afeta a próxima publicação. Sites de terceiros deixam de poder incorporar as páginas em iframe.
