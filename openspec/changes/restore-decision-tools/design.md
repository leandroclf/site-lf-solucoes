# Design: Oferecer diagnóstico e calculadora em página própria

Página `/ferramentas/`, com CSP sem script inline e sem conexão de rede. A calculadora usa apenas premissas do visitante. O mini-relatório remoto sai do cliente até existir um endpoint aprovado (ver `publish-report-endpoint`).
