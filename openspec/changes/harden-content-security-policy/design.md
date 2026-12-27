# Design: Restringir a CSP das páginas

O código do HTML vai para arquivos: `analytics.js`, `console-openalex.js` e `console-wikidata.js`. Hash ou nonce na política foram descartados: o hash muda a cada edição, e o nonce exige servidor.

`analytics.js` funciona antes ou depois do script do Plausible, que é `async`: só cria as funções que ainda não existem e então chama `init()`.

A página libera `plausible.io` apenas se carrega o script de lá.

O snippet que o Plausible fornece é inline e seria recusado por esta política. Para trocar de site no Plausible, altera-se somente o endereço `pa-….js` nas dez páginas.
