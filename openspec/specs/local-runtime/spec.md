# Specification: Runtime Docker local

## Purpose

Define a execução local do artefato público com as mesmas rotas da publicação.

## Requirements

### Requirement: Paridade de rotas

O contêiner SHALL derivar redirecionamentos e cabeçalhos de `_redirects` e `_headers`, sem lista paralela.

#### Scenario: Rotas do sitemap

- GIVEN o contêiner está saudável
- WHEN cada URL do sitemap é requisitada
- THEN a resposta é 200 e o corpo é idêntico ao arquivo gerado pelo build

#### Scenario: Aliases

- GIVEN uma regra existe em `_redirects`
- WHEN o endereço antigo é requisitado com query string
- THEN a resposta é 301 para o destino declarado, preservando a query string

#### Scenario: Rota inexistente

- GIVEN o caminho não existe
- WHEN ele é requisitado
- THEN a resposta é 404 com o conteúdo de `404.html`

### Requirement: Isolamento

O serviço SHALL escutar somente em `127.0.0.1`, executar sem root, com sistema de arquivos somente leitura e sem capabilities.

#### Scenario: Inspeção do contêiner

- GIVEN o serviço está em execução
- WHEN sua configuração é inspecionada
- THEN usuário, montagem, capabilities e bind atendem ao requisito

### Requirement: Versão identificável

O deploy SHALL recusar árvore com alterações e identificar imagem e resposta de saúde pelo SHA completo do commit.

#### Scenario: Árvore suja

- GIVEN existem alterações não commitadas
- WHEN o deploy é solicitado
- THEN o comando falha antes de construir a imagem

#### Scenario: Versão em execução

- GIVEN o deploy terminou
- WHEN `/healthz` é consultado
- THEN `revision` é igual ao SHA implantado

### Requirement: Retorno à versão anterior

O operador SHALL conseguir voltar a uma imagem já construída sem novo build. Falha na verificação SHALL restaurar a última versão verificada ou, se não houver, parar o site.

#### Scenario: Rollback

- GIVEN duas versões foram implantadas
- WHEN `rollback <sha>` é executado
- THEN `/healthz` informa o SHA solicitado
- AND a verificação completa passa

#### Scenario: Primeira versão reprovada

- GIVEN nenhuma versão foi verificada
- WHEN o deploy não passa na verificação
- THEN o contêiner é removido e o comando termina com erro
