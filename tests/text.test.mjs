import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import { KINDS, TEXT, UNITS, every, when } from "../custom_components/fixmate/frontend/text.js";

const root = new URL("../custom_components/fixmate/", import.meta.url);
const read = (name) => fs.readFileSync(new URL(name, root), "utf8");

test("alle tekster findes på begge sprog og bliver brugt", () => {
  const code = read("frontend/fixmate.js") + read("frontend/text.js").split("export const say")[1];
  for (const [key, pair] of Object.entries(TEXT)) {
    assert.equal(pair.length, 2, key);
    assert.ok(pair.every(Boolean), key);
    if (!key.startsWith("e_")) assert.ok(code.includes(`"${key}"`), `${key} bruges ikke`);
  }
  for (const [, key] of code.matchAll(/this\.t\("(\w+)"/g)) assert.ok(TEXT[key], key);
  for (const [, key] of code.matchAll(/say\([\w.]+, "(\w+)"/g)) assert.ok(TEXT[key], key);
});
test("slags og enheder er de samme som i Python", () => {
  const book = read("book.py");
  const list = book.match(/KINDS = \(([^)]*)\)/)[1].match(/"(\w+)"/g).map((x) => x.slice(1, -1));
  assert.deepEqual(list, Object.keys(KINDS));
  for (const [kind, [, , , tasks]] of Object.entries(KINDS)) for (const x of tasks) assert.ok(UNITS[x[3]] && x[2] > 0 && [4, 6].includes(x.length), kind);
});
test("fejlkoder har en tekst", () => {
  for (const [, key] of read("book.py").matchAll(/BookError\("(\w+)"\)/g)) if (!["phones", "history"].includes(key)) assert.ok(TEXT[`e_${key}`], key);
});
test("dage i ord", () => {
  assert.deepEqual([-3, -1, 0, 1, 5].map((n) => when(0, n)), ["3 dage for sent", "1 dag for sent", "i dag", "i morgen", "om 5 dage"]);
  assert.equal(every(0, 1, "months"), "måned");
  assert.equal(every(1, 2, "weeks"), "2 weeks");
});
