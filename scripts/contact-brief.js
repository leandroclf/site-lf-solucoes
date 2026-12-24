const LABELS = {
  assunto: "Assunto",
  hoje: "O que acontece hoje",
  sistemas: "Sistemas envolvidos",
  volume: "Volume ou frequência",
  momento: "Momento",
};
const REQUIRED = ["assunto", "hoje"];
const LIMITS = { hoje: 1000, sistemas: 200, volume: 200 };

export function buildBrief(answers) {
  const values = Object.fromEntries(Object.keys(LABELS).map((name) => [name, String(answers[name] ?? "").trim()]));
  const invalid = Object.keys(LABELS).filter((name) =>
    (REQUIRED.includes(name) && !values[name]) || values[name].length > (LIMITS[name] ?? Infinity));
  const lines = Object.entries(LABELS).filter(([name]) => values[name]).map(([name, label]) => `${label}: ${values[name]}`);
  return { invalid, text: ["Olá! Vim pelo site da LF Soluções.", "", ...lines].join("\n") };
}

export function contactLinks(text, subject) {
  const body = text.replace(/\r?\n/g, "\r\n");
  return {
    whatsapp: `https://wa.me/5561992491132?text=${encodeURIComponent(text)}`,
    email: `mailto:leandroclf@hotmail.com?subject=${encodeURIComponent(`Contato pelo site: ${subject}`)}&body=${encodeURIComponent(body)}`,
  };
}

function start(form) {
  const error = document.getElementById("brief-error");
  const result = document.getElementById("brief-result");
  const message = document.getElementById("brief-message");
  const copied = document.getElementById("brief-copied");
  const topic = form.elements.namedItem("assunto");
  const topicLabel = () => topic.selectedOptions[0].textContent;
  const updateLinks = () => {
    const links = contactLinks(message.value, topicLabel());
    document.getElementById("brief-whatsapp").href = links.whatsapp;
    document.getElementById("brief-email").href = links.email;
    copied.textContent = "";
  };

  const origin = new URLSearchParams(location.search).get("assunto");
  if ([...topic.options].some((option) => option.value === origin)) topic.value = origin;
  result.tabIndex = -1;
  form.hidden = false;

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const answers = Object.fromEntries(new FormData(form));
    const { invalid, text } = buildBrief({ ...answers, assunto: topic.value && topicLabel() });
    for (const field of form.querySelectorAll("select, input, textarea")) {
      field.setAttribute("aria-invalid", String(invalid.includes(field.name)));
    }
    error.hidden = invalid.length === 0;
    result.hidden = invalid.length > 0;
    if (invalid.length) {
      const field = form.elements.namedItem(invalid[0]);
      error.textContent = `Confira o campo "${field.labels[0].textContent}".`;
      field.focus();
      return;
    }
    message.value = text;
    updateLinks();
    result.focus();
  });

  // Uma resposta alterada deixaria a mensagem e os links desatualizados.
  form.addEventListener("input", () => { result.hidden = true; });
  message.addEventListener("input", updateLinks);
  document.getElementById("brief-copy").addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(message.value);
      copied.textContent = "Mensagem copiada.";
    } catch {
      message.select();
      copied.textContent = "Não foi possível copiar. O texto está selecionado para você copiar.";
    }
  });
}

const form = globalThis.document?.getElementById("brief-form");
if (form) start(form);
