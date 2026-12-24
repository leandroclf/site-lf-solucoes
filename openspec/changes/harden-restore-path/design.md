# Design: Fechar as pendências da revisão do ciclo 1

O sinal de interrupção é ignorado somente durante a restauração, que tem limite de 60 s no `docker compose`. Fora dela, Ctrl+C continua rejeitando a versão nova.
