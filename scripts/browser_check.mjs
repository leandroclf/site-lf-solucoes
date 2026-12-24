// Verifica o site em execução com um Chrome headless próprio e eventos reais de teclado e mouse.
// Uso: node scripts/browser_check.mjs [url] [pasta-para-capturas]
import { spawn } from "node:child_process";
import { mkdtemp, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";

const base = (process.argv[2] ?? "http://127.0.0.1:8088").replace(/\/$/, "");
const shots = process.argv[3];
const chrome = process.env.CHROME_PATH
  ?? (process.platform === "darwin" ? "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" : "google-chrome");
const flags = (process.env.CHROME_FLAGS ?? "").split(" ").filter(Boolean);
const profile = await mkdtemp(join(tmpdir(), "lf-browser-"));
const browser = spawn(chrome, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${profile}`,
  "--no-first-run", "--no-default-browser-check", "--disable-background-networking", ...flags, "about:blank"],
  { stdio: ["ignore", "ignore", "pipe"] });

const exited = new Promise((resolve) => {
  browser.once("exit", (code) => resolve(`Chrome encerrou com código ${code}`));
  browser.once("error", (error) => resolve(`Chrome não iniciou: ${error.message}`));
});

const failures = [];
let passed = 0;
const check = (ok, name, detail = "") => {
  if (ok) passed += 1;
  else failures.push(detail ? `${name}: ${detail}` : name);
};

try {
  const endpoint = await new Promise((resolve, reject) => {
    let log = "";
    const timer = setTimeout(() => reject(new Error("Chrome não iniciou")), 20_000);
    browser.stderr.on("data", (chunk) => {
      log += chunk;
      const match = log.match(/DevTools listening on (ws:\S+)/);
      if (match) { clearTimeout(timer); resolve(match[1]); }
    });
    exited.then((reason) => { clearTimeout(timer); reject(new Error(reason)); });
  });
  const socket = new WebSocket(endpoint);
  await new Promise((resolve, reject) => { socket.onopen = resolve; socket.onerror = reject; });
  let nextId = 0;
  let session;
  const pending = new Map();
  let errors = [];
  let requests = [];
  let loaded = () => {};
  socket.onmessage = ({ data }) => {
    const { id, result, error, method, params } = JSON.parse(data);
    if (id) {
      const { resolve, reject } = pending.get(id);
      pending.delete(id);
      if (error) reject(new Error(error.message)); else resolve(result);
    }
    if (method === "Page.loadEventFired") loaded();
    if (method === "Runtime.exceptionThrown") errors.push(params.exceptionDetails.exception?.description ?? params.exceptionDetails.text);
    if (method === "Log.entryAdded" && params.entry.level === "error" && !params.entry.text.includes("ERR_BLOCKED_BY_CLIENT")) errors.push(params.entry.text);
    if (method === "Network.requestWillBeSent") requests.push(params.request.url);
  };
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const id = ++nextId;
    pending.set(id, { resolve, reject });
    socket.send(JSON.stringify({ id, method, params, sessionId: session }));
  });
  const { targetId } = await send("Target.createTarget", { url: "about:blank" });
  session = (await send("Target.attachToTarget", { targetId, flatten: true })).sessionId;
  for (const domain of ["Page", "Runtime", "Network", "Log"]) await send(`${domain}.enable`);
  // Fontes, analytics e APIs externas ficam fora: a verificação não envia eventos a terceiros.
  await send("Network.setBlockedURLs", { urls: ["https://*"] });

  const evaluate = async (expression) => {
    const { result, exceptionDetails } = await send("Runtime.evaluate", { expression, returnByValue: true, awaitPromise: true });
    if (exceptionDetails) throw new Error(exceptionDetails.exception?.description ?? exceptionDetails.text);
    return result.value;
  };
  const viewport = (width, height) => send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile: width < 700 });
  const open = async (path) => {
    errors = [];
    requests = [];
    const done = new Promise((resolve) => { loaded = resolve; });
    await send("Page.navigate", { url: base + path });
    await done;
    await evaluate("new Promise((r) => setTimeout(r, 120))");
  };
  const key = async (name, code) => {
    const text = name === "Enter" ? "\r" : undefined;
    await send("Input.dispatchKeyEvent", { type: "keyDown", key: name, code: name, windowsVirtualKeyCode: code, text });
    await send("Input.dispatchKeyEvent", { type: "keyUp", key: name, code: name, windowsVirtualKeyCode: code });
  };
  const click = async (selector) => {
    const { x, y } = await evaluate(`(() => { const e = document.querySelector(${JSON.stringify(selector)});
      e.scrollIntoView({ block: "center", behavior: "instant" }); const r = e.getBoundingClientRect();
      return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; })()`);
    for (const type of ["mousePressed", "mouseReleased"]) await send("Input.dispatchMouseEvent", { type, x, y, button: "left", clickCount: 1 });
  };
  const capture = async (name, fullPage = false) => {
    if (!shots) return;
    const { data } = await send("Page.captureScreenshot", { format: "png", captureBeyondViewport: fullPage,
      ...(fullPage ? { clip: { x: 0, y: 0, scale: 1, ...(await evaluate("({ width: innerWidth, height: document.documentElement.scrollHeight })")) } } : {}) });
    await writeFile(join(shots, `${name}.png`), data, "base64");
  };

  const sitemap = await (await fetch(`${base}/sitemap.xml`)).text();
  const routes = [...sitemap.matchAll(/<loc>(.*?)<\/loc>/g)].map((match) => new URL(match[1]).pathname);
  check(routes.length > 0, "sitemap com rotas");
  for (const [width, height] of [[360, 800], [1280, 900]]) {
    await viewport(width, height);
    for (const route of routes) {
      await open(route);
      const label = `${route} em ${width}px`;
      const overflow = await evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth");
      check(overflow <= 0, `${label} sem rolagem horizontal`, `${overflow}px`);
      check(errors.length === 0, `${label} sem erros`, errors.join(" | "));
      await key("Tab", 9);
      const first = await evaluate("document.activeElement.classList.contains('skip-link')");
      if (first) {
        await key("Enter", 13);
        check(await evaluate("document.activeElement.tagName === 'MAIN'"), `${label} skip link leva ao conteúdo`);
      } else check(false, `${label} skip link é o primeiro foco`);
    }
  }

  for (const route of ["/solucoes/openalex-enrichment", "/solucoes/wikidata-entity-graph", "/solucoes/worldbank-risk-pricing"]) {
    await open(route);
    check(await evaluate("document.querySelectorAll('.sb-nav-btn').length") > 1, `${route} exibe o console de API`);
    check(await evaluate("[...document.querySelectorAll('.sandbox textarea, .sandbox input')].every((e) => e.labels.length === 1)"), `${route} console com rótulos`);
    const contrast = await evaluate(`(() => {
      const rgb = (value) => value.match(/[\\d.]+/g).map(Number);
      const over = ([r, g, b, a = 1], under) => [r, g, b].map((c, i) => c * a + under[i] * (1 - a));
      const light = (color) => color.map((c) => c / 255).map((c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4))
        .reduce((sum, c, i) => sum + c * [0.2126, 0.7152, 0.0722][i], 0);
      return Math.min(...[...document.querySelectorAll(".sb-badge, .sb-method, .sb-nav-label, .sb-url")].map((element) => {
        const layers = [];
        for (let node = element; node; node = node.parentElement) layers.unshift(rgb(getComputedStyle(node).backgroundColor));
        const back = layers.reduce((under, layer) => over(layer, under), [255, 255, 255]);
        const [a, b] = [light(over(rgb(getComputedStyle(element).color), back)), light(back)].sort((x, y) => y - x);
        return (a + 0.05) / (b + 0.05);
      }));
    })()`);
    check(contrast >= 4.5, `${route} console com contraste legível`, contrast.toFixed(2));
    await click(".sb-send");
    await evaluate("new Promise((r) => setTimeout(r, 300))");
    check(await evaluate("!document.getElementById('sb-error').hidden && !document.getElementById('sb-send').disabled"), `${route} console informa API indisponível`);
  }

  await open("/ferramentas/");
  requests = [];
  await click("#diagnostic-form [type=submit]");
  check(await evaluate("document.getElementById('diagnostic-result').hidden"), "diagnóstico exige respostas");
  await evaluate(`for (const [name, value] of Object.entries({ setor: "saude", objetivo: "reduzir-custos", canal: "whatsapp", maturidade: "baixa", dados: "baixa" }))
    document.querySelector(\`#diagnostic-form [name=\${name}]\`).value = value`);
  await evaluate("document.querySelector('#diagnostic-form [type=submit]').focus({ preventScroll: true })");
  await key("Enter", 13);
  check(await evaluate("document.activeElement.id === 'diagnostic-result'"), "diagnóstico move o foco ao resultado");
  check(await evaluate("document.querySelectorAll('#diagnostic-actions li').length") === 4, "diagnóstico lista recomendações");
  check(await evaluate("new URL(document.getElementById('diagnostic-whatsapp').href).searchParams.get('text').includes('Setor: Saúde')"), "WhatsApp leva as respostas");
  const type = async (selector, text) => { await click(selector); await send("Input.insertText", { text }); };
  await type("#roi-horas", "90");
  await type("#roi-custo-hora", "80");
  await type("#roi-reducao", "150");
  await click("#roi-form [type=submit]");
  check(await evaluate("document.activeElement.id === 'roi-reducao' && !document.getElementById('roi-error').hidden"), "calculadora aponta valor inválido");
  check(await evaluate("getComputedStyle(document.getElementById('roi-error')).color === 'rgb(163, 38, 27)'"), "erro da calculadora em vermelho");
  await evaluate("document.getElementById('roi-reducao').value = ''");
  await type("#roi-reducao", "50");
  await type("#roi-investimento", "1-");
  await key("Enter", 13);
  check(await evaluate("document.activeElement.id === 'roi-investimento' && !document.getElementById('roi-error').hidden"), "calculadora aponta investimento que não é número");
  await evaluate("document.getElementById('roi-investimento').value = ''");
  await type("#roi-investimento", "10800");
  await key("Enter", 13);
  const totals = await evaluate("['roi-current', 'roi-saving', 'roi-payback'].map((id) => document.getElementById(id).textContent.replace(/\\s/g, ' '))");
  check(JSON.stringify(totals) === JSON.stringify(["R$ 7.200,00", "R$ 3.600,00 e 45 h por mês", "3 meses"]), "calculadora mostra o resultado", JSON.stringify(totals));
  check(await evaluate("document.activeElement.id === 'roi-result'"), "calculadora move o foco ao resultado");
  check(requests.length === 0, "ferramentas não fazem requisições", requests.join(" "));
  check(await evaluate("localStorage.length === 0"), "ferramentas não gravam dados");
  await capture("ferramentas-desktop", true);
  await click("#roi-form [type=reset]");
  check(await evaluate("document.getElementById('roi-result').hidden"), "limpar remove o resultado");

  await viewport(390, 844);
  await open("/ferramentas/");
  await click(".menu-toggle");
  check(await evaluate("document.querySelector('.menu-toggle').getAttribute('aria-expanded') === 'true' && document.getElementById('main-menu').getClientRects().length > 0"), "menu abre no celular");
  await open("/ferramentas/");
  await capture("ferramentas-celular", true);
  await viewport(1280, 900);
  await open("/solucoes/openalex-enrichment");
  await evaluate("document.querySelector('.sandbox').scrollIntoView({ block: 'center', behavior: 'instant' })");
  await capture("console-api");
  await open("/#contato");
  await capture("contato");
  socket.close();
} finally {
  browser.kill();
  await exited;
  await rm(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
}

for (const failure of failures) console.error("-", failure);
console.log(`verificações=${passed + failures.length} falhas=${failures.length}`);
process.exitCode = failures.length ? 1 : 0;
