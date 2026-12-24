# Specification: Oferta comercial

## Purpose

Define como o site e o material de venda apresentam a contratação.

## Requirements

### Requirement: Etapas com entregáveis

`/como-contratar/` SHALL descrever cada etapa com o que é feito, o que o cliente recebe e a decisão que ela permite.

#### Scenario: Avaliação sem conversa

- GIVEN um visitante quer saber o que está contratando
- WHEN lê a página
- THEN encontra entregáveis, o que precisa fornecer e os fatores que alteram o valor

### Requirement: Condições não definidas

Preço, prazo padrão, garantia e suporte contínuo SHALL NOT ser publicados antes de aprovação do mantenedor. A página SHALL dizer que constam na proposta.

#### Scenario: Preço ausente

- GIVEN nenhuma faixa foi aprovada
- WHEN a página é publicada
- THEN não contém valor em reais

### Requirement: Material de venda coerente

O modelo de proposta SHALL usar as mesmas etapas da página e marcar entre colchetes o que falta decidir.

#### Scenario: Proposta em branco

- GIVEN o modelo é aberto
- WHEN alguém o preenche
- THEN valor, prazo, responsáveis e condições estão sinalizados
