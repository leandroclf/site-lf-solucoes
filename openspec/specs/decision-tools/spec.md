# Specification: Ferramentas de decisão

## Purpose

Define o diagnóstico rápido e a calculadora de esforço manual oferecidos a visitantes.

## Requirements

### Requirement: Processamento local

As ferramentas SHALL processar as respostas no navegador, sem persistência, analytics ou envio automático.

#### Scenario: Uso completo

- GIVEN a página está aberta
- WHEN o visitante preenche e calcula
- THEN nenhuma requisição é feita com os dados informados
- AND nada é gravado em `localStorage`

#### Scenario: Contato voluntário

- GIVEN o diagnóstico foi exibido
- WHEN o visitante aciona o link do WhatsApp
- THEN a mensagem contém as respostas do diagnóstico, conforme aviso visível antes do clique

### Requirement: Premissas do visitante

A calculadora SHALL usar somente valores informados pelo visitante e SHALL NOT aplicar percentuais de ganho presumidos pela LF Soluções.

#### Scenario: Cálculo

- GIVEN o visitante informa horas, custo por hora, redução esperada e investimento
- WHEN calcula
- THEN custo atual, economia e prazo de retorno derivam apenas desses valores

#### Scenario: Economia zero

- GIVEN a redução informada é zero
- WHEN calcula
- THEN a página informa que não há prazo de retorno, sem dividir por zero

### Requirement: Acessibilidade

Todos os controles SHALL ter rótulo, e o resultado SHALL ser anunciado e receber foco.

#### Scenario: Teclado

- GIVEN o visitante usa somente teclado
- WHEN envia o formulário
- THEN o foco chega ao resultado
