import assert from "node:assert/strict";
import { test } from "node:test";
import { getDiagnostic, whatsappLink } from "./diagnostic.js";
import { computeEffort, formatMonths, parseEffort } from "./roi-simulator.js";

const answers = { setor: "saude", objetivo: "reduzir-custos", canal: "whatsapp", maturidade: "baixa", dados: "baixa" };

test("custo, economia e retorno derivam só dos valores informados", () => {
  assert.deepEqual(computeEffort({ horas: 90, custoHora: 80, reducao: 50, investimento: 10800 }),
    { custoMensal: 7200, economiaMensal: 3600, horasLiberadas: 45, mesesRetorno: 3 });
});

test("sem economia ou investimento não há prazo de retorno", () => {
  assert.equal(computeEffort({ horas: 90, custoHora: 80, reducao: 0, investimento: 1000 }).mesesRetorno, null);
  assert.equal(computeEffort({ horas: 90, custoHora: 80, reducao: 50, investimento: 0 }).mesesRetorno, null);
});

test("prazo usa singular abaixo de dois meses", () => {
  assert.deepEqual([1, 1.5, 2, 3.04].map(formatMonths), ["1 mês", "1,5 mês", "2 meses", "3 meses"]);
});

test("valores inválidos são recusados com o nome do campo", () => {
  const valid = { horas: "90", custoHora: "80", reducao: "50", investimento: "" };
  assert.deepEqual(parseEffort(valid), { values: { horas: 90, custoHora: 80, reducao: 50, investimento: 0 }, invalid: [] });
  assert.deepEqual(parseEffort({ ...valid, horas: "-1" }).invalid, ["horas"]);
  assert.deepEqual(parseEffort({ ...valid, horas: "" }).invalid, ["horas"]);
  assert.deepEqual(parseEffort({ ...valid, reducao: "101" }).invalid, ["reducao"]);
  assert.deepEqual(parseEffort({ ...valid, custoHora: "abc" }).invalid, ["custoHora"]);
  assert.deepEqual(parseEffort({ ...valid, custoHora: "1e999" }).invalid, ["custoHora"]);
});

test("diagnóstico muda conforme maturidade, dados, objetivo e canal", () => {
  const manual = getDiagnostic(answers);
  assert.equal(manual.gaps.length, 2);
  assert.ok(manual.actions.some((item) => item.includes("WhatsApp")));
  const mature = getDiagnostic({ ...answers, maturidade: "alta", dados: "alta", canal: "email" });
  assert.equal(mature.gaps.length, 1);
  assert.notDeepEqual(mature.actions, manual.actions);
  for (const objetivo of ["acelerar-vendas", "melhorar-atendimento", "governanca-dados", "reduzir-custos"]) {
    assert.ok(getDiagnostic({ ...answers, objetivo }).actions.length >= 2);
  }
});

test("link do WhatsApp codifica as respostas", () => {
  const url = new URL(whatsappLink(["Setor: Saúde & bem-estar", "Canal: WhatsApp"]));
  assert.equal(url.origin + url.pathname, "https://wa.me/5561992491132");
  assert.ok(url.searchParams.get("text").includes("Setor: Saúde & bem-estar, Canal: WhatsApp"));
});
