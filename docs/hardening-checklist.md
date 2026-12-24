# Hardening Checklist de Release

## Performance

- [ ] `python3 scripts/collect_perf_baseline.py` atualizado
- [ ] JS total sem crescimento fora do budget
- [ ] CSS total sem crescimento fora do budget
- [ ] Maior pagina HTML dentro do budget por navegacao
- [ ] Lighthouse CI aprovado
- [ ] Dashboard com meta final aplicada (Performance >= 90 e A11y >= 95)

## Acessibilidade

- [ ] Contraste minimo validado nos componentes novos
- [ ] Focus visivel em botoes, links e inputs
- [ ] Labels associados aos formularios
- [ ] `prefers-reduced-motion` respeitado

## SEO

- [ ] Titles e descriptions consistentes por pagina
- [ ] Headings sem quebra de hierarquia principal
- [ ] `robots.txt` e `sitemap.xml` atualizados
- [ ] URLs canonicas preservadas

## Operacao

- [ ] Site verificado em Docker local (`npm run docker:deploy`)
- [ ] Publicação no Cloudflare concluída no commit integrado
- [ ] Validacao estrutural (`validate_site_structure.py`) em OK
- [ ] Rollback simples: reverter ultimo commit em `main` se necessario

## Comandos de validacao final

```bash
npm run check
python3 scripts/collect_perf_baseline.py
npm run docker:deploy
node scripts/browser_check.mjs
```
