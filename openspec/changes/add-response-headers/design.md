# Design: Declarar cabeçalhos de segurança no artefato

O build gera `_headers`, formato lido pelo Cloudflare Static Assets e pelo gerador da configuração nginx. A CSP em `<meta>` permanece; o cabeçalho acrescenta somente `frame-ancestors`. HSTS fica fora por ser decisão do domínio.
