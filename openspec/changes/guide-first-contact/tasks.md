# Tasks: Orientar o primeiro contato

- [x] 1. Testes que falham: montagem, limites, links codificados e assuntos existentes
  - Evidência: `test_contact_brief.mjs` e `test_commercial_offer.py` falharam antes.
- [x] 2. Módulo com funções puras e inicialização dependente do DOM
  - Evidência: `scripts/contact-brief.js`: `buildBrief` e `contactLinks`.
- [x] 3. Página `/contato/` com CSP sem conexão de rede
  - Evidência: `contato/index.html` com `connect-src 'none'`; links diretos fora do formulário.
- [x] 4. Botões da home, das soluções e dos produtos com o assunto correspondente
  - Evidência: Todo assunto emitido existe no formulário, conferido por teste.
- [x] 5. Registro em build, validadores, testes de texto e mídia editorial
  - Evidência: Mesmos registros de `/como-contratar/`.
- [x] 6. Verificação em navegador: teclado, foco, prévia e ausência de requisições
  - Evidência: `browser_check.mjs`: foco, prévia editável, links atualizados, nenhuma requisição e nada gravado.
