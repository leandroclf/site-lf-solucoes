# Proposal: Tornar as demonstrações de API utilizáveis

## Change ID

`repair-api-demos`

## Status

Entregue em duas partes, ambas com revisão independente: o PR #39 (`a4b0499`) publicou as tarefas 1 a 4, e a branch `fix/demonstracoes-no-navegador` traz a tarefa 5. O pedido de 2026-12-24 autorizou planejar, implementar, integrar e publicar este ciclo.

## Problem

Os seis links de documentação (OpenAPI e Postman) respondem 404 ao visitante, porque os repositórios são privados. A primeira chamada às APIs levou 60 s, 86 s e 24 s em 2026-12-24, e o console só mostrava "Enviando…". Uma resposta lenta também podia aparecer sob outro endpoint selecionado depois.

## Specification

`openspec/specs/api-demos/spec.md`

## Impact

`scripts/api-sandbox.js` e as duas páginas com console e a página do World Bank. As APIs e a hospedagem não mudam.
