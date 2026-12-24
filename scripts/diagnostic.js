const GAPS = {
  maturidade: {
    baixa: "Processos críticos ainda dependem de execução manual.",
    media: "Há automações isoladas, sem uma visão única entre os canais.",
    alta: "O próximo limite tende a ser o acompanhamento de falhas e custos por fluxo.",
  },
  dados: {
    baixa: "Os dados ainda não dão segurança para definir prioridades.",
    media: "Os indicadores da operação e do comercial estão só parcialmente reunidos.",
  },
};

const ACTIONS = {
  maturidade: {
    baixa: "Liste os três fluxos de maior volume e comece pelo que oferece menor risco.",
    media: "Padronize as regras de dados e registre os eventos de ponta a ponta.",
    alta: "Acompanhe prazo, falhas e custo de cada fluxo, com alertas para quem responde por ele.",
  },
  dados: {
    baixa: "Valide a qualidade dos dados antes de automatizar decisões.",
    media: "Reúna volume, conversão e retrabalho em um único painel.",
  },
  objetivo: {
    "acelerar-vendas": "Defina quando retomar cada contato e quem faz o acompanhamento.",
    "melhorar-atendimento": "Crie respostas por contexto e uma fila para os casos que precisam de uma pessoa.",
    "governanca-dados": "Combine o significado de cada dado e a área responsável por ele.",
    "reduzir-custos": "Compare o custo atual de cada tarefa com o esforço para automatizá-la.",
  },
  canal: {
    whatsapp: "No WhatsApp, colete as informações iniciais e transfira a conversa com contexto.",
  },
};

export function getDiagnostic(answers) {
  const pick = (table) =>
    Object.entries(table)
      .map(([field, options]) => options[answers[field]])
      .filter(Boolean);
  return { gaps: pick(GAPS), actions: pick(ACTIONS) };
}

export function whatsappLink(tags) {
  const text = `Olá! Fiz o diagnóstico no site da LF Soluções. ${tags.join(", ")}. Gostaria de conversar sobre as recomendações.`;
  return `https://wa.me/5561992491132?${new URLSearchParams({ text })}`;
}

function listItems(items) {
  return items.map((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    return li;
  });
}

function start(form) {
  const result = document.getElementById("diagnostic-result");
  const tagsBox = document.getElementById("diagnostic-tags");
  result.tabIndex = -1;

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const fields = [...form.querySelectorAll("select")];
    const output = getDiagnostic(Object.fromEntries(fields.map((field) => [field.name, field.value])));
    const tags = fields.map((field) => `${field.labels[0].textContent}: ${field.selectedOptions[0].textContent}`);

    tagsBox.replaceChildren(
      ...tags.map((label) => {
        const chip = document.createElement("span");
        chip.className = "result-chip";
        chip.textContent = label;
        return chip;
      }),
    );
    document.getElementById("diagnostic-gaps").replaceChildren(...listItems(output.gaps));
    document.getElementById("diagnostic-actions").replaceChildren(...listItems(output.actions));
    document.getElementById("diagnostic-whatsapp").href = whatsappLink(tags);
    result.hidden = false;
    result.focus();
  });

  form.addEventListener("reset", () => {
    result.hidden = true;
  });
}

const form = globalThis.document?.getElementById("diagnostic-form");
if (form) start(form);
