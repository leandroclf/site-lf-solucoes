# Design: Orientar o primeiro contato

O formulário monta a mensagem no navegador e a mostra antes do envio. A pessoa escolhe WhatsApp, e-mail ou copiar. Nada é enviado nem guardado pelo site; por isso a mudança não depende de `capture-qualified-leads`.

`?assunto=<id>` pré-seleciona o tema. Valor desconhecido é ignorado. O texto entra na página por `textContent`.

Sem JavaScript, o formulário fica oculto e os links diretos continuam disponíveis. A página não pede nome, telefone nem e-mail, e orienta a não incluir dados de clientes ou senhas.
