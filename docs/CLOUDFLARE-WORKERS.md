# Publicação do site no Cloudflare Workers

O Worker `site-lf-solucoes` publica `main`; as outras branches usam
o preview isolado. O fluxo depende da
[instalação automática de dependências do Workers Builds](https://developers.cloudflare.com/workers/ci-cd/builds/build-image/#skip-dependency-install).
O manifesto npm não tem dependências: o ciclo `prepare` chama o script
Python do repositório para gerar `dist/` antes de o Wrangler rodar.
Mantenha a instalação automática habilitada, **Build command** vazio e
os comandos padrão `npx wrangler deploy` e `npx wrangler preview`.
O Wrangler publica somente `dist/`. Não aponte os assets para a raiz.

Para reproduzir a preparação a partir de um clone limpo, execute
`npm ci --offline --no-audit --no-fund` com Python 3 instalado.
Antes de integrar, confira os checks do GitHub e teste o preview em
`/`, `/solucoes/`, `/produtos/` e `/dashboards/#planejamento`.
Depois da publicação, confirme se o endereço de produção serve o commit
integrado. O domínio e o DNS são administrados nos painéis correspondentes.
