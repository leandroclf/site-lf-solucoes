# Specification: Primeiro contato

## Purpose

Define como o visitante apresenta o problema à LF Soluções.

## Requirements

### Requirement: Mensagem montada no navegador

`/contato/` SHALL montar a mensagem localmente e mostrá-la antes do envio. A página SHALL NOT enviar, gravar nem pedir dados de identificação.

#### Scenario: Briefing preenchido

- GIVEN o visitante descreveu o que acontece hoje
- WHEN monta a mensagem
- THEN vê o texto completo e pode abrir o WhatsApp, o e-mail ou copiar
- AND nenhuma requisição de rede é feita

### Requirement: Assunto pela origem

Um link com `?assunto=<id>` SHALL pré-selecionar o tema. Um valor desconhecido SHALL ser ignorado. Todo assunto usado em um link do site SHALL existir no formulário.

#### Scenario: Vindo de uma solução

- GIVEN o visitante está em uma página de solução ou produto
- WHEN aciona o botão principal
- THEN `/contato/` abre com aquele tema selecionado

### Requirement: Funciona sem JavaScript

Os links diretos para WhatsApp e e-mail SHALL estar disponíveis sem JavaScript.

#### Scenario: Script indisponível

- GIVEN o módulo não carregou
- WHEN a página é exibida
- THEN o formulário fica oculto e os links diretos aparecem
