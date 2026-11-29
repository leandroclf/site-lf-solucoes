# Publicação do site no Cloudflare Workers

O Worker `site-lf-solucoes` é o destino da publicação de `main`.
Em **Settings → Builds**, na aba Production, use
`python3 scripts/build_cloudflare_pages.py` como **Build command** e mantenha
`npx wrangler deploy`. Em **Previews Base**, deixe **Build command** vazio
e configure o **Preview command** como
`python3 scripts/build_cloudflare_pages.py && npx wrangler preview`.
Assim o preview não depende de a etapa de build ser herdada. O Wrangler publica somente `dist/`, incluindo a nova
folha da home. Não aponte a publicação para a raiz do repositório.

Antes de integrar, confirme os checks do GitHub e abra no preview a home
e `/produtos/`. Depois da publicação, confirme que a versão ativa está
associada ao commit integrado e repita o teste no endereço público.
A associação do domínio e o DNS são geridos nos respectivos painéis,
não no arquivo Wrangler.
