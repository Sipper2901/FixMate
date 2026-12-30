import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import { COUNTRIES, KINDS, TEXT, UNITS, complaint, every, guessKind, tel, when } from "../custom_components/fixmate/frontend/text.js";
import { byRoom, csv } from "../custom_components/fixmate/frontend/insure.js";

const root = new URL("../custom_components/fixmate/", import.meta.url);
const read = (name) => fs.readFileSync(new URL(name, root), "utf8");

test("alle tekster findes på begge sprog og bliver brugt", () => {
  const code = read("frontend/fixmate.js") + read("frontend/papers.js") + read("frontend/text.js").split("export const say")[1];
  for (const [key, pair] of Object.entries(TEXT)) {
    assert.equal(pair.length, 2, key);
    assert.ok(pair.every(Boolean), key);
    if (/^(why|gives|f|w|per|paid)_/.test(key) || key === "claimsTo" || key === "warrantyTo") continue; // sat sammen af to dele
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
  for (const [, key] of (read("book.py") + read("fields.py") + read("papers.py") + read("scan.py") + read("backup.py") + read("coordinator.py")).matchAll(/BookError\("(\w+)"\)/g)) if (!["phones", "history"].includes(key)) assert.ok(TEXT[`e_${key}`], key);
});
test("alt fra skønnet har en tekst, og landene er de samme", () => {
  const cover = read("cover.py");
  for (const [, why] of cover.split("PRIVATE =")[0].matchAll(/, "([a-z]+)"\)[,\n]/g)) assert.ok(TEXT[`why_${why}`], why);
  assert.ok(TEXT.why_private && TEXT.why_outside);
  for (const [, key] of cover.matchAll(/gives = (?:60, |36, )?"(\w+)"/g)) assert.ok(TEXT[`gives_${key}`], key);
  const known = [...cover.split("PRIVATE =")[0].matchAll(/"([A-Z]{2})"/g)].map((m) => m[1]).filter((c) => c !== "XX");
  assert.deepEqual([...new Set(known)].sort(), [...COUNTRIES].sort());
});
test("slags bliver gættet ud fra navnet", () => {
  const rows = { "Roborock S7": "vacuum", "Hue motion sensor": "sensor", "Hue white bulb": "light", "Bambu Lab P1S": "printer3d", "Tørretumbler": "dryer", "Bosch Vaskemaskine": "washer", "Samsung TV": "tv", "iPhone 17": "phone", "UniFi Switch": "computer", "Alarm clock": "other", "Danfoss Ally": "heating", "Noget andet": "other", "Parkside bore": "tool" };
  for (const [name, kind] of Object.entries(rows)) assert.equal(guessKind(name), kind, name);
  assert.equal(guessKind(null, undefined), "other");
});
test("dage i ord", () => {
  assert.deepEqual([-3, -1, 0, 1, 5].map((n) => when(0, n)), ["3 dage for sent", "1 dag for sent", "i dag", "i morgen", "om 5 dage"]);
  assert.equal(every(0, 1, "months"), "måned");
  assert.equal(every(1, 2, "weeks"), "2 weeks");
});
test("brevet til butikken", () => {
  const thing = { name: "Ovn", brand: "Bosch", model: "HBA", serial: "FD1", shop: "Power $& Co", left: { claims: 30, warranty: null } };
  const da = complaint(0, thing, { fault: "Den bliver ikke varm", found: "2. januar 2027", day: "1. maj 2026", want: "repair", user: "Ida" });
  assert.equal(da.subject, "Fejl på Ovn (Bosch HBA)");
  assert.match(da.body, /^Hej Power \$& Co\n\nJeg har købt Ovn \(Bosch HBA\) hos jer den 1\. maj 2026\. Serienummeret er FD1\./);
  assert.match(da.body, /Jeg reklamerer derfor over fejlen og vil gerne have den repareret\./);
  const en = complaint(1, { ...thing, shop: "", left: { claims: -1, warranty: 5 } }, { fault: "", found: "", day: "", want: "ask", user: "" });
  assert.match(en.body, /^Hello\n\nI bought Ovn \(Bosch HBA\) from you\./);
  assert.match(en.body, /still under warranty and would like to hear what you suggest\./);
  assert.ok(!/undefined|null|\{/.test(da.body + en.body));
});
test("listen til forsikringen", () => {
  const things = [{ name: "b", price: 0.1, area: "stue" }, { name: "a", price: 0.2, area: "stue" }, { name: "c", price: null, area: "" }];
  assert.deepEqual(byRoom(things, (t) => t.area, "Uden rum").map(([n, rows, sum]) => [n, rows.map((x) => x.name).join(""), sum]), [["stue", "ab", 0.3], ["Uden rum", "c", 0]]);
  assert.equal(csv([["=1+1", 12.5, 'a "b"\nc', null]], true), `\ufeff"'=1+1";12,5;"a ""b"" c";""\r\n`);
  assert.equal(csv([[1.5, "x"]], false), '\ufeff1.5,"x"\r\n');
});
test("telefonnumre kan ringes op", () => {
  assert.equal(tel("+45 12-34 (56)"), "tel:+45123456");
  assert.equal(tel("12 34 56 78"), "tel:12345678");
});
