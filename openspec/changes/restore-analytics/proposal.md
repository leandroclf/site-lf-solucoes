# Proposal: Voltar a medir as visitas

## Change ID

`restore-analytics`

## Status

Bloqueada por decisão do mantenedor. Não implementada.

## Problem

O endereço do script do Plausible usado pelas dez páginas respondeu 404 em 2026-12-25, a mesma resposta dada a um ID inexistente. O script genérico do Plausible respondeu 200 no mesmo momento. Nenhuma visita, clique em WhatsApp ou clique em botão principal é registrado. A data de início da falha é desconhecida.

A home também não chamava `plausible.init()`; `harden-content-security-policy` corrige esse ponto.

## Unblock condition

Mantenedor escolhe:

- manter o Plausible: conferir a conta e informar o novo ID do site;
- retirar: remover o script, `analytics.js` e a permissão a `plausible.io`.

## Acceptance

- Mantendo: visita à home e a uma página de solução visíveis no painel do Plausible.
- Retirando: nenhuma página libera `plausible.io`.
