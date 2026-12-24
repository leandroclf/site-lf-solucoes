# Proposal: Ativar o mini-relatório por endpoint

## Change ID

`publish-report-endpoint`

## Status

Bloqueada por decisão ou acesso externo. Não implementada.

## Problem

`serverless/cloudflare-worker-template.js` devolve texto fixo e não aplica o limite de requisições descrito em `docs/serverless-mini-report.md`.

## Unblock condition

Escolher provedor de IA, orçamento e política de retenção, e definir onde o limite distribuído será mantido.

## Acceptance

- Limite por IP entre instâncias.
- Nenhum dado pessoal no payload.
- Aviso ao visitante antes do envio.
- Resultado local quando o endpoint falha.
