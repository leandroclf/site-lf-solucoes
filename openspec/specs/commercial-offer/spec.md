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

### Requirement: Entregável com origem

Cada entregável SHALL corresponder a uma frase já publicada em outra página. Um entregável novo SHALL esperar aprovação do mantenedor.

#### Scenario: Conferência

- GIVEN a tabela de origem em `define-engagement-model/design.md`
- WHEN um entregável é incluído na página
- THEN a tabela indica a página de onde ele veio

### Requirement: Condições não definidas

Preço, prazo padrão, garantia e suporte contínuo SHALL NOT ser publicados antes de aprovação do mantenedor. A página SHALL dizer que constam na proposta.

A regra vale para todas as páginas, o JSON-LD e o material em `divulgacao/`.

#### Scenario: Condição não aprovada

- GIVEN nenhuma faixa, prazo ou SLA foi aprovado
- WHEN os testes examinam o artefato público e o material de divulgação
- THEN não encontram valor, prazo em dias, oferta em JSON-LD nem SLA

### Requirement: Material de venda coerente

O modelo de proposta SHALL usar as mesmas etapas da página e marcar entre colchetes o que falta decidir. Roteiros e modelos SHALL NOT entrar neste repositório, que é público.

#### Scenario: Proposta em branco

- GIVEN o modelo é aberto
- WHEN alguém o preenche
- THEN valor, prazo, responsáveis e condições estão sinalizados
