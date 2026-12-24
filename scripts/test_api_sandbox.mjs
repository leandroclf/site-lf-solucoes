import assert from "node:assert/strict";
import { test } from "node:test";
import { readResponseText } from "./api-sandbox.js";

test("formata resposta JSON", async () => {
  assert.equal(await readResponseText(new Response('{"ok":true}')), '{\n  "ok": true\n}');
});

test("preserva resposta que não é JSON", async () => {
  assert.equal(await readResponseText(new Response("<h1>502 Bad Gateway</h1>", { status: 502 })), "<h1>502 Bad Gateway</h1>");
});

test("aceita corpo vazio", async () => {
  assert.equal(await readResponseText(new Response("")), "");
});
