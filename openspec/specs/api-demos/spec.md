# Specification: Demonstrações de API

## Purpose

Define o comportamento do console de API nas páginas de produtos de dados.

## Requirements

### Requirement: Espera explicada

Se a resposta não chegar em 5 s, o console SHALL informar que o serviço pode estar iniciando. Em 120 s, SHALL cancelar e orientar uma nova tentativa.

#### Scenario: Serviço hibernado

- GIVEN o serviço demora 60 s para iniciar
- WHEN o visitante envia a requisição
- THEN o aviso aparece após 5 s
- AND a resposta é exibida quando chega

### Requirement: Resposta corresponde à seleção

O console SHALL descartar a resposta de um endpoint que deixou de ser o selecionado.

#### Scenario: Troca durante a espera

- GIVEN uma requisição está em andamento
- WHEN o visitante seleciona outro endpoint
- THEN a requisição é cancelada e o botão de envio volta a funcionar

### Requirement: Console só onde funciona

Uma página SHALL oferecer o console apenas se a API aceitar chamadas vindas do site. Nos demais casos, SHALL trazer um exemplo de terminal com a resposta obtida.

#### Scenario: API sem CORS

- GIVEN a API não envia `Access-Control-Allow-Origin`
- WHEN o visitante abre a página
- THEN encontra o comando e a resposta, sem um console que sempre falha
