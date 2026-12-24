# Proposal: Executar o site em Docker local

## Change ID

`add-local-container-runtime`

## Status

Integrada e publicada em 2026-12-24 (PR #37, `0a97efd`). O pedido de 2026-12-24 autorizou planejar e implementar neste ciclo, com deploy em Docker local.

## Problem

O único modo local era `python3 -m http.server` na raiz, que expõe arquivos internos e não reproduz redirecionamentos, URLs sem `.html` nem a página 404.

## Specification

`openspec/specs/local-runtime/spec.md`

## Impact

Não altera a publicação. Usa projeto Compose, imagem e porta próprios (`127.0.0.1:8088`).
