# Proposal: Unificar gates e corrigir documentação defasada

## Change ID

`consolidate-quality-gates`

## Status

Integrada e publicada em 2026-12-24 (PR #37, `0a97efd`). O pedido de 2026-12-24 autorizou planejar e implementar neste ciclo, com deploy em Docker local.

## Problem

Os gates são executados um a um. Checklists ainda citam GitHub Pages, e arquivos gerados sujam o `git status`.

## Specification

`openspec/specs/quality-governance/spec.md`

## Impact

Muda o CI. `package.json` continua sem dependências, requisito do fluxo descrito em `docs/CLOUDFLARE-WORKERS.md`.
