# Proposal: Oferecer diagnóstico e calculadora em página própria

## Change ID

`restore-decision-tools`

## Status

Implementada e verificada em Docker local; integração e publicação pendentes. O pedido de 2026-12-24 autorizou planejar e implementar neste ciclo, com deploy em Docker local.

## Problem

`scripts/diagnostic.js` e `scripts/roi-simulator.js` constam como concluídos em `docs/tickets-backlog-status.md`, mas a home foi refeita e nenhuma página os carrega. O simulador antigo aplicava ganhos presumidos de 8%, 14% e 21%, sem fonte.

## Specification

`openspec/specs/decision-tools/spec.md`

## Impact

Nova rota pública e um link na home e em `/solucoes/`. A home mantém a composição editorial.
