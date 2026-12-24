# Design: Executar o site em Docker local

Build multi-stage: Python 3.12 gera `dist/`; nginx sem root serve somente o resultado. A configuração nginx é gerada de `_redirects` e `_headers`. O redirecionamento usa `$request_uri`, que não muda em resoluções internas. Imagens base fixadas por digest. Emular o Worker com Wrangler foi rejeitado por exigir dependência npm.
