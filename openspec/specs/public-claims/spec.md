# Specification: Afirmações públicas

## Purpose

Define o que o site e o material de divulgação podem afirmar sobre serviços e produtos.

## Requirements

### Requirement: Capacidade verificável

Uma página SHALL descrever somente o que o produto faz na versão disponível. Capacidade planejada SHALL ser identificada como tal.

#### Scenario: Produto de dados

- GIVEN a API não consulta uma fonte externa
- WHEN a página do produto é publicada
- THEN o texto, os metadados e o JSON-LD não afirmam a consulta

### Requirement: Evidência por produto

Cada produto do catálogo SHALL ter a fonte da descrição e a data da consulta em `docs/comercial/evidencias-produtos.md`.

#### Scenario: Produto novo

- GIVEN um produto entra no catálogo
- WHEN os testes executam
- THEN falham se ele não estiver na tabela de evidências

### Requirement: Resultado com origem

Percentual, tempo de resposta, disponibilidade ou ganho SHALL ter medição identificada. Sem medição, o texto SHALL dizer o que medir.

#### Scenario: Expressão proibida volta

- GIVEN uma página pública volta a conter uma expressão da lista verificada
- WHEN os testes executam
- THEN a página e a expressão são informadas

### Requirement: Links úteis ao visitante

Uma página pública SHALL NOT apontar para recurso que exige acesso privado.

#### Scenario: Repositório privado

- GIVEN a documentação de um produto está em repositório privado
- WHEN a página é publicada
- THEN ela oferece o contato em vez do link
