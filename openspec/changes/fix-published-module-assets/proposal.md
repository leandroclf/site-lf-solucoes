# Proposal: Publicar os módulos usados pelas páginas

## Change ID

`fix-published-module-assets`

## Status

Implementada e verificada em Docker local; integração e publicação pendentes. O pedido de 2026-12-24 autorizou planejar e implementar neste ciclo, com deploy em Docker local.

## Problem

Três páginas de soluções importam `scripts/api-sandbox.js`, que não existe em `dist/`. O console de API não aparece no site publicado. Além disso, uma resposta que não é JSON é lida duas vezes e vira erro genérico.

## Specification

`openspec/specs/public-artifact/spec.md`

## Impact

O build é consumido pela publicação no Cloudflare: o próximo deploy passa a incluir os módulos listados.
