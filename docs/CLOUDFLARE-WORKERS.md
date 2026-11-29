# Publicação do site no Cloudflare Workers

O Worker `site-lf-solucoes` é o destino da publicação de `main`.
Em **Settings → Builds**, use `python3 scripts/build_cloudflare_pages.py`
como **Build command** tanto em Production quanto em Previews Base.
Preserve `npx wrangler deploy` em Production e `npx wrangler preview`
em Previews Base. O Wrangler publica somente `dist/`, incluindo a nova
folha da home. Não aponte a publicação para a raiz do repositório.

Antes de integrar, confirme os checks do GitHub e abra no preview a home
e `/produtos/`. Depois da publicação, confirme que a versão ativa está
associada ao commit integrado e repita o teste no endereço público.
A associação do domínio e o DNS são geridos nos respectivos painéis,
não no arquivo Wrangler.
