# site-lf-solucoes

Site institucional da **LF Soluções**, publicado no Cloudflare a partir do
artefato gerado em `dist/` (ver `wrangler.jsonc`).

## Estrutura principal

- `index.html` - home institucional
- `styles.css` / `script.js` - base visual e comportamento global
- `sobre/` - página institucional da equipe
- `solucoes/` - páginas de ofertas
- `dashboards/` - painel operacional
- `ferramentas/` - diagnóstico e calculadora de esforço
- `como-contratar/` - etapas, entregáveis e o que altera o valor
- `contato/` - preparo da mensagem no navegador, sem envio nem gravação
- `docs/comercial/` - evidências das descrições dos produtos
- `.privado/` - material interno de venda, fora do Git
- `openspec/` - roadmap, especificações e mudanças
- `docs/` - runbooks e checklists de qualidade
- `scripts/` - validadores e utilitários locais

## Rodar em Docker local

Requer Docker com Compose, Git e Python 3.12 ou superior.

```bash
npm run docker:deploy
```

O comando exige uma árvore sem alterações pendentes. Ele constrói a imagem do
commit atual, sobe o contêiner e compara cada rota com o build desse commit. O
site fica em `http://127.0.0.1:8088/`; use `SITE_PORT` para trocar a porta. Se a
verificação falhar, a última versão aprovada volta; sem ela, o site é parado.

| Comando | Uso |
|---|---|
| `python3 scripts/local_runtime.py status` | Mostra o commit em execução |
| `python3 scripts/local_runtime.py verify` | Repete a verificação |
| `python3 scripts/local_runtime.py rollback <sha>` | Volta a uma imagem já construída |
| `python3 scripts/local_runtime.py down` | Remove o contêiner e a rede; as imagens ficam |

O contêiner reinicia com o Docker até o `down`. Depois de um deploy com
`SITE_PORT`, os demais comandos usam a porta em execução.

Para conferir teclado, celular, console de API e ferramentas em um Chrome
headless, com Node 22 ou superior:

```bash
node scripts/browser_check.mjs http://127.0.0.1:8088
```

Essa verificação bloqueia serviços externos. Depois de publicar uma mudança nas
demonstrações, envie também cada endpoint dos consoles nas páginas publicadas.

Para editar HTML e CSS sem Docker, use
`python3 -m http.server 8080 --bind 127.0.0.1`. Esse servidor não reproduz as
rotas da publicação.

## Build público

```bash
npm run build
```

O build (`scripts/build_cloudflare_pages.py`) gera `dist/`, que é o único
diretório publicado. Ele também gera o sitemap e as URLs canônicas a partir
das páginas públicas reais.

## Validações locais

```bash
npm run check
```

Executa estrutura, catálogo, SEO e acessibilidade básica, segurança, budgets,
testes e build. A lista está em `scripts/check.py`.

## Qualidade automatizada (CI)

- Workflows: `quality-smoke.yml` (gates), `container-smoke.yml` (contêiner) e
  `lighthouse-observe.yml` (Lighthouse), em `.github/workflows/`
- Dependabot semanal para GitHub Actions e imagens Docker
  (`.github/dependabot.yml`).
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
