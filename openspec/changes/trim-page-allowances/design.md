# Design: Reduzir permissões sem uso e identificar a empresa em todas as páginas

Cada página de API libera somente o próprio host. As demais perdem `onrender.com` e `formspree.io`. A mudança só remove permissões; se algo dependesse delas, a verificação em navegador registraria a violação.
