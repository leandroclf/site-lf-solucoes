const LIMITS = {
  horas: { min: 0.1, max: 100_000 },
  custoHora: { min: 0.01, max: 100_000 },
  reducao: { min: 0, max: 100 },
  investimento: { min: 0, max: 1_000_000_000, optional: true },
};

export function parseEffort(raw) {
  const values = {};
  const invalid = [];
  for (const [name, { min, max, optional }] of Object.entries(LIMITS)) {
    const text = String(raw[name] ?? "").trim();
    const value = text === "" ? (optional ? 0 : NaN) : Number(text);
    if (value >= min && value <= max) values[name] = value;
    else invalid.push(name);
  }
  return { values, invalid };
}

export function computeEffort({ horas, custoHora, reducao, investimento }) {
  const custoMensal = horas * custoHora;
  const economiaMensal = (custoMensal * reducao) / 100;
  return {
    custoMensal,
    economiaMensal,
    horasLiberadas: (horas * reducao) / 100,
    mesesRetorno: economiaMensal > 0 && investimento > 0 ? investimento / economiaMensal : null,
  };
}

const currency = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
const decimal = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 1 });

export function formatMonths(value) {
  const months = Math.round(value * 10) / 10;
  return `${decimal.format(months)} ${months < 2 ? "mês" : "meses"}`;
}

function start(form) {
  const result = document.getElementById("roi-result");
  const error = document.getElementById("roi-error");
  result.tabIndex = -1;

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const inputs = [...form.querySelectorAll("input")];
    // Texto que o navegador não converte em número chega vazio; badInput distingue os dois casos.
    const raw = inputs.map((input) => [input.name, input.validity.badInput ? "inválido" : input.value]);
    const { values, invalid } = parseEffort(Object.fromEntries(raw));
    for (const input of inputs) {
      input.setAttribute("aria-invalid", String(invalid.includes(input.name)));
    }
    error.hidden = invalid.length === 0;
    if (invalid.length) {
      result.hidden = true;
      const field = form.elements.namedItem(invalid[0]);
      error.textContent = `Confira o campo "${field.labels[0].textContent}".`;
      field.focus();
      return;
    }

    const output = computeEffort(values);
    document.getElementById("roi-current").textContent = currency.format(output.custoMensal);
    document.getElementById("roi-saving").textContent =
      `${currency.format(output.economiaMensal)} e ${decimal.format(output.horasLiberadas)} h por mês`;
    document.getElementById("roi-payback").textContent =
      output.mesesRetorno === null
        ? "Informe uma redução e um investimento maiores que zero para calcular."
        : formatMonths(output.mesesRetorno);
    result.hidden = false;
    result.focus();
  });

  form.addEventListener("reset", () => {
    result.hidden = true;
    error.hidden = true;
    for (const input of form.querySelectorAll("input")) input.removeAttribute("aria-invalid");
  });
}

const form = globalThis.document?.getElementById("roi-form");
if (form) start(form);
