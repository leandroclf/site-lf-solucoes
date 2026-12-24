# Design: Executar o site em Docker local

Build multi-stage: Python 3.12 gera `dist/`; nginx sem root serve somente o resultado. A configuração nginx é gerada de `_redirects` e `_headers`. O redirecionamento usa `$request_uri`, que não muda em resoluções internas. Caminhos como `/solucoes/index` respondem 307, como descreve a documentação de `auto-trailing-slash` do Workers. A imagem aprovada recebe a tag `verified`, único alvo de restauração. Imagens base fixadas por digest. Emular o Worker com Wrangler foi rejeitado por exigir dependência npm.
