# Proposal: Restringir a CSP das páginas

## Change ID

`harden-content-security-policy`

## Status

Implementada na branch `fix/csp-sem-scripts-inline`. A integração depende de pedido do mantenedor, porque cada merge publica em produção.

## Problem

Doze páginas permitem `script-src 'unsafe-inline'`, e nove delas têm código no HTML: a inicialização do Plausible e a configuração dos dois consoles de API. Com essa permissão, a CSP não barra um script injetado na página. O painel e a página da equipe também liberam `plausible.io` sem usá-lo.

## Specification

`openspec/specs/public-artifact/spec.md`

## Impact

CSP das doze páginas e três arquivos novos em `scripts/`. A home passa a chamar `plausible.init()`, como as páginas de solução. `style-src` mantém `'unsafe-inline'`: o painel local e a página da equipe usam atributos `style`.

A conta do Plausible é tratada em `restore-analytics`.
