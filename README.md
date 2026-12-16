# site-lf-solucoes

Site institucional da **LF Soluções**, publicado no Cloudflare a partir do
artefato gerado em `dist/` (ver `wrangler.jsonc`).

## Estrutura principal

- `index.html` - home institucional
- `styles.css` / `script.js` - base visual e comportamento global
- `sobre/` - página institucional da equipe
- `solucoes/` - páginas de ofertas
- `dashboards/` - painel operacional
- `docs/` - runbooks e checklists de qualidade
- `scripts/` - validadores e utilitários locais

## Rodar localmente

```bash
python3 -m http.server 8080
```

Abrir:

- `http://localhost:8080/`
- `http://localhost:8080/dashboards/`
- `http://localhost:8080/solucoes/automacao-processos.html`

## Build público

```bash
npm run build
```

O build (`scripts/build_cloudflare_pages.py`) gera `dist/`, que é o único
diretório publicado. Ele também gera o sitemap e as URLs canônicas a partir
das páginas públicas reais.

## Validações locais

Validação estrutural de navegação e links:

```bash
python3 scripts/validate_site_structure.py
```

Smoke de qualidade (SEO/A11y básico):

```bash
python3 scripts/quality_smoke.py
```

Smoke de segurança (DOM sinks e payloads serverless):

```bash
python3 scripts/security_smoke.py
```

Budgets estáticos:

```bash
python3 scripts/budget_check.py
```

Baseline de ativos estáticos:

```bash
python3 scripts/collect_perf_baseline.py
```

## Qualidade automatizada (CI)

- Workflows: `.github/workflows/quality-smoke.yml` e
  `.github/workflows/lighthouse-observe.yml`
- Dependabot semanal para GitHub Actions (`.github/dependabot.yml`), com no
  máximo 3 PRs abertos.
- Configs:
  - `.lighthouserc.collect.json`
  - `.lighthouserc.observe.json`
  - `.lighthouserc.json`

O CI executa:

1. coleta de Lighthouse em URLs chave
2. assert em modo observação
3. quality gate bloqueante (Performance, SEO, A11y e budgets)

Thresholds atuais:

- Home e Sobre: Performance >= 90, SEO >= 95, A11y >= 95, Best Practices >= 90
- Dashboard operacional: Performance >= 90, SEO >= 95, A11y >= 95, Best Practices >= 90

## Deploy

- Publicação no Cloudflare a partir de `dist/` (configuração em
  `wrangler.jsonc`: `assets.directory = ./dist`, HTML com
  `auto-trailing-slash` e página 404 própria).
- Branch de origem: `main`. Não use o diretório do repositório como origem
  de uma publicação.

### Limite de publicação e rotas

Em `/dashboards/`, a versão pública contém o planejamento da Product
Platform e o exemplo visual. Os dados, registros históricos e script de
operação do painel continuam no checkout local e não fazem parte do
artefato público.

O Cloudflare serve os detalhes sem `.html` e mantém os endereços antigos
como redirecionamentos. Rotas inexistentes usam `404.html` sem entrar no
sitemap.
