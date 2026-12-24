# Design: Publicar os módulos usados pelas páginas

Allowlist `PUBLIC_SCRIPTS` no build. Copiar o diretório `scripts/` inteiro foi rejeitado, porque publicaria validadores e testes. O corpo da resposta passa a ser lido uma vez como texto e formatado quando for JSON.
