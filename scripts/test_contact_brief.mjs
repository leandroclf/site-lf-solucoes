import assert from "node:assert/strict";
import { test } from "node:test";
import { buildBrief, contactLinks } from "./contact-brief.js";

const answers = { assunto: "Integrações e APIs", hoje: "Copiamos pedidos da loja para o ERP.", sistemas: "Loja e ERP", volume: "40 por dia", momento: "Quero resolver neste trimestre" };

test("monta a mensagem na ordem das perguntas", () => {
  assert.deepEqual(buildBrief(answers), { invalid: [], text: [
    "Olá! Vim pelo site da LF Soluções.", "", "Assunto: Integrações e APIs", "O que acontece hoje: Copiamos pedidos da loja para o ERP.",
    "Sistemas envolvidos: Loja e ERP", "Volume ou frequência: 40 por dia", "Momento: Quero resolver neste trimestre"].join("\n") });
});

test("omite respostas opcionais vazias", () => {
  const { text } = buildBrief({ ...answers, sistemas: " ", volume: "", momento: "" });
  assert.equal(text.includes("Sistemas"), false);
  assert.equal(text.includes("Momento"), false);
});

test("exige assunto e descrição e recusa texto acima do limite", () => {
  assert.deepEqual(buildBrief({}).invalid, ["assunto", "hoje"]);
  assert.deepEqual(buildBrief({ ...answers, hoje: "a".repeat(1001) }).invalid, ["hoje"]);
  assert.deepEqual(buildBrief({ ...answers, sistemas: "a".repeat(201) }).invalid, ["sistemas"]);
});

test("os links preservam acentos, quebras de linha e caracteres especiais", () => {
  const text = "Olá & até logo\n#1 + 2?";
  const { whatsapp, email } = contactLinks(text, "Dados & BI");
  assert.equal(new URL(whatsapp).searchParams.get("text"), text);
  const params = new URLSearchParams(email.split("?")[1].replaceAll("+", "%2B"));
  assert.equal(params.get("body"), text.replaceAll("\n", "\r\n"));
  assert.equal(params.get("subject"), "Contato pelo site: Dados & BI");
});
