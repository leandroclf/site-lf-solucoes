# Design: Tornar as demonstrações de API utilizáveis

Depois de 5 s, o console avisa que o serviço pode estar iniciando e mostra o tempo decorrido. Depois de 120 s, cancela e orienta a tentar de novo. O aviso fica em uma região `role="status"`; o contador não é anunciado a cada segundo.

Trocar de endpoint cancela a requisição em andamento.

Os links quebrados saem. A documentação passa a ser oferecida pelo contato, porque publicar arquivos de um repositório privado é decisão do mantenedor.

O console só aparece onde a API aceita chamadas do navegador. Um proxy no Cloudflare foi descartado: criaria um serviço para contornar um cabeçalho que a própria API deve enviar.
