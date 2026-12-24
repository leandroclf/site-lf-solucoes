import assert from "node:assert/strict";
import { test } from "node:test";
import { readResponseText, sendRequest } from "./api-sandbox.js";

test("formata resposta JSON", async () => {
  assert.equal(await readResponseText(new Response('{"ok":true}')), '{\n  "ok": true\n}');
});

test("preserva resposta que não é JSON", async () => {
  assert.equal(await readResponseText(new Response("<h1>502 Bad Gateway</h1>", { status: 502 })), "<h1>502 Bad Gateway</h1>");
});

test("aceita corpo vazio", async () => {
  assert.equal(await readResponseText(new Response("")), "");
});

const never = (_, { signal }) => new Promise((_, reject) => signal.addEventListener("abort", () => reject(signal.reason)));

test("resposta rápida não mostra aviso de espera", async () => {
  let slow = 0;
  const result = await sendRequest("https://exemplo.invalid", {}, {
    controller: new AbortController(), onSlow: () => { slow += 1; }, slowAfter: 20, fetchImpl: async () => new Response('{"ok":1}') });
  await new Promise((resolve) => setTimeout(resolve, 40));
  assert.deepEqual([result.status, result.ok, slow], [200, true, 0]);
});

test("resposta lenta avisa e ainda é entregue", async () => {
  let slow = 0;
  const fetchImpl = () => new Promise((resolve) => setTimeout(() => resolve(new Response("ok")), 40));
  const result = await sendRequest("https://exemplo.invalid", {}, { controller: new AbortController(), onSlow: () => { slow += 1; }, slowAfter: 5, fetchImpl });
  assert.deepEqual([result.text, slow], ["ok", 1]);
});

test("limite de tempo cancela a requisição", async () => {
  await assert.rejects(sendRequest("https://exemplo.invalid", {}, { controller: new AbortController(), onSlow() {}, slowAfter: 1, limit: 10, fetchImpl: never }),
    { name: "TimeoutError" });
});

test("trocar de endpoint cancela sem virar limite de tempo", async () => {
  const controller = new AbortController();
  const request = sendRequest("https://exemplo.invalid", {}, { controller, onSlow() {}, fetchImpl: never });
  controller.abort();
  await assert.rejects(request, { name: "AbortError" });
});
