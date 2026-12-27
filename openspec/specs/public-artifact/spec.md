# Specification: Artefato público

## Purpose

Define o que `dist/` contém, como as rotas respondem e quais cabeçalhos acompanham o site. Consumidores: Cloudflare Workers Static Assets e o runtime Docker local.

## Requirements

### Requirement: Recursos referenciados existem

Todo recurso local referenciado por uma página publicada, inclusive módulos importados por scripts, SHALL existir em `dist/`.

#### Scenario: Página importa um módulo

- GIVEN um script publicado contém `import ... from` com caminho relativo
- WHEN o build termina
- THEN o arquivo importado existe em `dist/`

### Requirement: Publicação por allowlist

O build SHALL publicar scripts por lista explícita de arquivos. Dados internos, documentação, testes e o script de operação do painel SHALL NOT ser publicados.

#### Scenario: Fronteira interna

- GIVEN o build terminou
- WHEN `dist/` é inspecionado
- THEN não existem `data/`, `docs/`, `serverless/`, `openspec/`, `dashboards/data/` nem `dashboards/script.js`
- AND `dist/scripts/` contém somente os módulos da allowlist

### Requirement: Conexões mínimas

Uma página SHALL liberar em `connect-src` somente os hosts que usa.

#### Scenario: Página sem console de API

- GIVEN uma página não tem console de API
- WHEN é publicada
- THEN sua CSP não contém `onrender.com` nem `formspree.io`

### Requirement: Scripts somente de arquivos

Uma página SHALL NOT conter código JavaScript no HTML, e sua CSP SHALL NOT permitir `'unsafe-inline'` em `script-src`. Dados estruturados `application/ld+json` são permitidos. A CSP SHALL liberar `plausible.io` somente nas páginas que carregam o script do Plausible.

#### Scenario: Script injetado no HTML

- GIVEN uma página publicada recebe um `<script>` sem `src`
- WHEN o navegador a abre
- THEN a CSP impede a execução

### Requirement: Cabeçalhos de segurança

O build SHALL gerar `dist/_headers` com `nosniff`, política de referência, política de permissões e proteção contra incorporação por terceiros.

#### Scenario: Resposta pública

- GIVEN o site está servido por um consumidor do artefato
- WHEN qualquer página é requisitada
- THEN a resposta contém os cabeçalhos declarados em `_headers`
