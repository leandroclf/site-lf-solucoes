# Specification: Qualidade e governança

## Purpose

Define as verificações que protegem conteúdo, código e documentação.

## Requirements

### Requirement: Comando único

`npm run check` SHALL executar todos os gates que não exigem Docker nem navegador, sem dependências npm.

#### Scenario: Falha em um gate

- GIVEN um gate falha
- WHEN `npm run check` executa
- THEN o comando termina com código diferente de zero e nomeia o gate

### Requirement: Ortografia do conteúdo público

O texto visível, os metadados e os textos alternativos SHALL usar a acentuação do português brasileiro.

#### Scenario: Regressão conhecida

- GIVEN uma página volta a conter uma forma sem acento da lista verificada
- WHEN os testes executam
- THEN a página e a palavra são informadas

### Requirement: Runtime verificado no CI

O CI SHALL construir a imagem e executar a mesma verificação usada no deploy local.

#### Scenario: Pull request

- GIVEN um PR é aberto
- WHEN o workflow executa
- THEN rotas, redirecionamentos, cabeçalhos e fronteiras são verificados no contêiner
