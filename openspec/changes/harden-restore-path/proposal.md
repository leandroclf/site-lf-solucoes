# Proposal: Fechar as pendências da revisão do ciclo 1

## Change ID

`harden-restore-path`

## Status

Implementada na branch `feat/oferta-comercial`; aguarda revisão independente e integração. O pedido de 2026-12-24 autorizou planejar, implementar, integrar e publicar este ciclo.

## Problem

A revisão do PR #37 deixou três achados leves: um segundo Ctrl+C durante a restauração derruba a versão saudável, duas comparações do verificador não têm teste e a calculadora mostra "1 meses".

## Specification

`openspec/specs/local-runtime/spec.md`

## Impact

`scripts/local_runtime.py`, seus testes e `scripts/roi-simulator.js`.
