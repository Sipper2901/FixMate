// FixMates side og kort. Al data kommer fra Home Assistant; her bliver det kun vist.
import { KINDS, say, TEXT, UNITS, every, when } from "./text.js";

const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const CSS = `
:host { display: block; color: var(--primary-text-color); font-family: var(--paper-font-body1_-_font-family, Roboto, sans-serif); --fm: #2f7d6d; --fm-soft: color-mix(in srgb, var(--fm) 14%, transparent); --line: var(--divider-color, #ddd); --card: var(--ha-card-background, var(--card-background-color, #fff)); }
* { box-sizing: border-box; }
button, input, select, textarea { font: inherit; color: inherit; }
button { cursor: pointer; }
:focus-visible { outline: 2px solid var(--fm); outline-offset: 2px; }
.page { min-height: 100vh; background: var(--primary-background-color, #f4f4f4); padding-bottom: 40px; }
header { position: sticky; top: 0; z-index: 2; display: flex; align-items: center; gap: 8px; padding: 10px 12px; padding-top: max(10px, env(safe-area-inset-top)); background: var(--fm); color: #fff; }
header h1 { margin: 0; font-size: 1.2rem; flex: 1; }
header button { width: 44px; height: 44px; border: 0; border-radius: 12px; background: transparent; font-size: 1.3rem; }
nav { display: flex; gap: 8px; padding: 12px; max-width: 900px; margin: 0 auto; }
nav button { flex: 1; min-height: 44px; border: 1px solid var(--line); border-radius: 14px; background: var(--card); }
nav button.on { background: var(--fm); border-color: var(--fm); color: #fff; font-weight: 600; }
main { max-width: 900px; margin: 0 auto; padding: 0 12px; }
h2 { font-size: 1rem; margin: 22px 2px 8px; }
h3 { font-size: .95rem; margin: 18px 0 6px; }
.stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
.stat, .row, .tile, .empty { background: var(--card); border: 1px solid var(--line); border-radius: 16px; }
.stat { padding: 12px; text-align: center; }
.stat b { display: block; font-size: 1.4rem; }
small, .sub { color: var(--secondary-text-color); font-size: .85rem; }
.row { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; padding: 12px; margin-bottom: 8px; }
.row.late { border-color: #d9822b; }
.row .t { flex: 1 1 60%; min-width: 0; overflow-wrap: anywhere; }
.row .t b { display: block; }
.link { border: 0; background: none; padding: 0; text-align: left; }
.ico { font-size: 1.6rem; }
.btn { min-height: 44px; padding: 8px 14px; border-radius: 12px; border: 1px solid var(--line); background: var(--card); }
.btn.go { background: var(--fm); border-color: var(--fm); color: #fff; font-weight: 600; }
.btn.bad { color: #b3261e; }
.btn:disabled { opacity: .5; }
.acts { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
.tiles { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 8px; }
.tile { padding: 12px; text-align: left; overflow-wrap: anywhere; }
.tile b, .tile small { display: block; }
.tile .late { color: #b35c00; font-weight: 600; }
.empty { padding: 24px 16px; text-align: center; }
dialog { width: min(560px, 100vw); max-width: 100vw; max-height: 92vh; border: 0; border-radius: 20px; padding: 0; background: var(--card); color: inherit; }
dialog::backdrop { background: #0008; }
.box { padding: 18px 16px; }
.head { display: flex; align-items: center; gap: 10px; }
.head h2 { flex: 1; margin: 0; font-size: 1.15rem; overflow-wrap: anywhere; }
.x { width: 44px; height: 44px; border: 0; background: none; font-size: 1.3rem; }
label { display: block; margin-top: 10px; font-size: .85rem; color: var(--secondary-text-color); }
label > input, label > select, label > textarea, .search { display: block; width: 100%; min-height: 44px; margin-top: 4px; padding: 8px 12px; border: 1px solid var(--line); border-radius: 12px; background: var(--primary-background-color, #fff); color: var(--primary-text-color); font-size: 16px; }
label.check { display: flex; gap: 10px; align-items: center; min-height: 44px; margin: 0; color: inherit; font-size: 1rem; }
label.check input { width: 22px; min-height: 22px; margin: 0; flex: none; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.facts { margin: 10px 0; line-height: 1.6; overflow-wrap: anywhere; }
.err { min-height: 1.4em; margin: 8px 0 0; color: #b3261e; }
summary { min-height: 44px; display: flex; align-items: center; cursor: pointer; margin-top: 8px; }
summary::before { content: "▸"; margin-right: 8px; }
details[open] > summary::before { content: "▾"; }
.toast { position: fixed; left: 50%; bottom: 24px; transform: translateX(-50%); padding: 12px 18px; border-radius: 12px; background: #222; color: #fff; z-index: 9; max-width: 90vw; }
ha-card { padding: 14px; }
ha-card .row { border: 0; padding: 8px 0; margin: 0; border-radius: 0; }
`;

/** Fælles for siden og kortet: forbindelsen, teksterne og knapperne. */
class Base extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this.shadowRoot.innerHTML = `<style>${CSS}</style><div id="main"></div><dialog></dialog><div id="toast" role="status"></div>`;
    this.main = this.shadowRoot.getElementById("main");
    this.dialog = this.shadowRoot.querySelector("dialog");
    this.shadowRoot.addEventListener("click", (e) => {
      const el = e.target.closest("[data-act]");
      if (el) this.act(el.dataset.act, el.dataset, el);
    });
    this.shadowRoot.addEventListener("submit", (e) => {
      e.preventDefault();
      if (this.onSave) this.onSave(new FormData(e.target), e.target);
    });
    this.dialog.addEventListener("close", () => {
      this.view = null;
      this.onSave = null;
    });
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) this.connect();
  }

  get hass() {
    return this._hass;
  }

  connectedCallback() {
    this.connect();
  }

  disconnectedCallback() {
    clearTimeout(this.retry);
    if (this.stop) this.stop.then((stop) => stop()).catch(() => {});
    this.stop = null;
  }

  connect() {
    if (!this._hass || !this.isConnected || this.stop) return;
    this.draw();
    this.stop = this._hass.connection.subscribeMessage((data) => {
      this.data = data;
      this.draw();
      if (this.view) this.view();
    }, { type: "fixmate/subscribe" });
    this.stop.catch(() => {
      // Home Assistant er måske ved at starte
      this.stop = null;
      this.failed = true;
      this.draw();
      this.retry = setTimeout(() => this.connect(), 5000);
    });
  }

  get lang() {
    return (this._hass.language || "en").startsWith("da") ? 0 : 1;
  }

  t(key, values) {
    return esc(say(this.lang, key, values));
  }

  day(iso) {
    return new Date(`${iso}T12:00`).toLocaleDateString(this._hass.language || "en", { day: "numeric", month: "short", year: "numeric" });
  }

  money(n) {
    const currency = (this._hass.config && this._hass.config.currency) || "DKK";
    return n.toLocaleString(this._hass.language || "en", { style: "currency", currency, maximumFractionDigits: n % 1 ? 2 : 0 });
  }

  toast(text) {
    const el = this.shadowRoot.getElementById("toast");
    el.className = "toast";
    el.textContent = text;
    clearTimeout(this.toasting);
    this.toasting = setTimeout(() => {
      el.className = "";
      el.textContent = "";
    }, 3500);
  }

  problem(err) {
    const code = `e_${(err && err.code) || "failed"}`;
    return say(this.lang, TEXT[code] ? code : "e_failed");
  }

  async do(action, data = {}) {
    try {
      return (await this._hass.connection.sendMessagePromise({ type: "fixmate/do", action, data })) || {};
    } catch (err) {
      const text = this.problem(err);
      const place = this.dialog.open && this.dialog.querySelector(".err");
      if (place) place.textContent = text;
      else this.toast(text);
      return null;
    }
  }

  open(html, view = null) {
    this.dialog.innerHTML = `<div class="box">${html}</div>`;
    this.view = view;
    this.onSave = null;
    if (!this.dialog.open) this.dialog.showModal();
  }

  head(title) {
    return `<div class="head"><h2>${title}</h2><button class="x" type="button" data-act="close" aria-label="${this.t("close")}">✕</button></div>`;
  }

  /** Slet kræver to tryk på den samme knap. */
  armed(el) {
    if (el.dataset.armed) return true;
    el.dataset.armed = "1";
    const text = el.textContent;
    el.textContent = say(this.lang, "sure");
    setTimeout(() => {
      delete el.dataset.armed;
      el.textContent = text;
    }, 4000);
    return false;
  }

  task(id) {
    return this.data.tasks.find((t) => t.id === id);
  }

  thing(id) {
    return this.data.things.find((t) => t.id === id);
  }

  icon(task) {
    const thing = this.thing(task.thing);
    return KINDS[thing ? thing.kind : "other"][0];
  }

  row(task) {
    const late = task.days !== null && task.days < 0;
    const sub = task.days === null ? this.t("bySensor") : `${esc(when(this.lang, task.days))} · ${esc(this.day(task.due))}`;
    return `<div class="row ${late ? "late" : ""}"><span class="ico" aria-hidden="true">${this.icon(task)}</span>
      <button class="link t" data-act="${task.thing ? "thing" : "edit-task"}" data-id="${esc(task.thing || task.id)}"><b>${esc(task.title)}</b><small>${sub}</small></button>
      ${task.days !== null && task.days <= 0 ? `<button class="btn" data-act="later" data-id="${esc(task.id)}">${this.t("later")}</button>` : ""}
      <button class="btn go" data-act="done" data-id="${esc(task.id)}">${this.t("done")}</button></div>`;
  }

  act(act, { id }, el) {
    if (act === "close") this.dialog.close();
    else if (act === "done") this.doneForm(id);
    else if (act === "later") this.do("later", { id });
    else return false;
    return el !== null;
  }

  doneForm(id) {
    const task = this.task(id);
    if (!task) return;
    const today = this.data.today;
    this.open(`${this.head(esc(task.title))}<form>
      <label>${this.t("doneTitle")}<input type="date" name="day" value="${today}" max="${today}" required></label>
      <label>${this.t("cost")}<input name="cost" inputmode="decimal"></label>
      <label>${this.t("who")}<input name="note" maxlength="300"></label>
      <p class="err" role="alert"></p><div class="acts"><button class="btn go">${this.t("done")}</button></div></form>`);
    this.onSave = async (form) => {
      if (await this.do("done", { id, ...Object.fromEntries(form) })) this.dialog.close();
    };
  }
}

class FixMatePanel extends Base {
  tab = "overview";

  set narrow(value) {
    this._narrow = value;
    if (this._hass) this.draw();
  }

  draw() {
    if (!this._hass) return;
    // Bliver der skrevet i søgefeltet, må det ikke forsvinde under fingrene
    const search = this.shadowRoot.activeElement && this.shadowRoot.activeElement.classList.contains("search");
    const body = !this.data ? `<div class="empty">${this.t(this.failed ? "off" : "loading")}</div>` : this.tab === "overview" ? this.overview() : this.list();
    this.main.innerHTML = `<div class="page"><header>
        <button data-act="menu" aria-label="${this.t("menu")}">☰</button><h1>🔧 FixMate</h1>
        ${this.data ? `<button data-act="settings" aria-label="${this.t("settings")}">⚙️</button>` : ""}</header>
      <nav>${["overview", "things"].map((k) => `<button class="${this.tab === k ? "on" : ""}" data-act="tab" data-id="${k}" aria-pressed="${this.tab === k}">${this.t(k)}</button>`).join("")}</nav>
      <main>${body}</main></div>`;
    if (search) {
      const field = this.main.querySelector(".search");
      if (field) {
        field.focus();
        field.setSelectionRange(field.value.length, field.value.length);
      }
    }
    const field = this.main.querySelector(".search");
    if (field) field.addEventListener("input", () => {
      this.query = field.value;
      this.main.querySelector("#list").innerHTML = this.tiles();
    });
  }

  overview() {
    const { tasks, things, spent } = this.data;
    const add = `<div class="acts" style="justify-content:center"><button class="btn go" data-act="new-thing">＋ ${this.t("addThing")}</button><button class="btn" data-act="devices">${this.t("fromHa")}</button></div>`;
    if (!things.length && !tasks.length) return `<div class="empty"><div class="ico">🧰</div><p>${this.t("empty")}</p>${add}</div>`;
    const open = tasks.filter((t) => t.days !== null);
    const now = open.filter((t) => t.days <= 0);
    const soon = open.filter((t) => t.days > 0 && t.days <= 30);
    const ending = things.filter((t) => t.left !== null && t.left >= 0 && t.left <= 90).sort((a, b) => a.left - b.left);
    return `<div class="stats"><div class="stat"><b>${things.length}</b><small>${this.t("count")}</small></div><div class="stat"><b>${now.length}</b><small>${this.t("waiting")}</small></div><div class="stat"><b>${esc(this.money(spent))}</b><small>${this.t("spent")}</small></div></div>
      <h2>${this.t("now")}</h2>${now.map((t) => this.row(t)).join("") || `<div class="empty">✅ ${this.t("allGood")}</div>`}
      ${soon.length ? `<h2>${this.t("soon")}</h2>${soon.map((t) => this.row(t)).join("")}` : ""}
      ${ending.length ? `<h2>${this.t("warranties")}</h2>${ending.map((t) => `<div class="row"><span class="ico">🛡️</span><button class="link t" data-act="thing" data-id="${esc(t.id)}"><b>${esc(t.name)}</b><small>${esc(when(this.lang, t.left))} · ${esc(this.day(t.ends))}</small></button></div>`).join("")}` : ""}
      <div class="acts"><button class="btn go" data-act="new-thing">＋ ${this.t("addThing")}</button><button class="btn" data-act="new-task">＋ ${this.t("addTask")}</button></div>`;
  }

  area(id) {
    const area = (this._hass.areas || {})[id];
    return area ? area.name : "";
  }

  list() {
    return `<input class="search" type="search" placeholder="${this.t("search")}" aria-label="${this.t("search")}" value="${esc(this.query || "")}">
      <div id="list">${this.tiles()}</div>
      <div class="acts"><button class="btn go" data-act="new-thing">＋ ${this.t("addThing")}</button><button class="btn" data-act="devices">${this.t("fromHa")}</button></div>`;
  }

  tiles() {
    const words = (this.query || "").toLowerCase().split(/\s+/).filter(Boolean);
    const rows = this.data.things.filter((t) => {
      const text = [t.name, t.brand, t.model, t.serial, t.shop, t.note, this.area(t.area), KINDS[t.kind][1 + this.lang]].join(" ").toLowerCase();
      return words.every((w) => text.includes(w));
    });
    if (!rows.length) return `<p class="sub">${this.t("nothing")}</p>`;
    const rooms = new Map();
    for (const t of rows) {
      const room = this.area(t.area) || say(this.lang, "noRoom");
      rooms.set(room, [...(rooms.get(room) || []), t]);
    }
    return [...rooms].sort(([a], [b]) => a.localeCompare(b)).map(([room, list]) => `<h2>${esc(room)}</h2><div class="tiles">${list.map((t) => {
      const next = this.data.tasks.find((x) => x.thing === t.id && x.days !== null);
      return `<button class="tile" data-act="thing" data-id="${esc(t.id)}"><span class="ico">${KINDS[t.kind][0]}</span><b>${esc(t.name)}</b><small>${esc([t.brand, t.model].filter(Boolean).join(" "))}</small>${next ? `<small class="${next.days <= 0 ? "late" : ""}">${esc(next.name)}: ${esc(when(this.lang, next.days))}</small>` : ""}</button>`;
    }).join("")}</div>`).join("");
  }

  act(act, data, el) {
    if (super.act(act, data, el)) return true;
    const { id } = data;
    if (act === "menu") this.dispatchEvent(new Event("hass-toggle-menu", { bubbles: true, composed: true }));
    else if (act === "tab") {
      this.tab = id;
      this.draw();
    } else if (act === "settings") this.settings();
    else if (act === "new-thing") this.thingForm({});
    else if (act === "edit-thing") this.thingForm(this.thing(id));
    else if (act === "thing") this.sheet(id);
    else if (act === "devices") this.devices();
    else if (act === "device") this.fromDevice(id);
    else if (act === "new-task") this.taskForm({ thing: id || "" });
    else if (act === "edit-task") this.taskForm(this.task(id));
    else if (act === "undo") this.do("undo", { id });
    else if (act === "file") this.showFile(id);
    else if (act === "shop") this.do("shop", { id }).then((ok) => ok && this.toast(say(this.lang, "shopped")));
    else if (act === "test") this.test(el);
    else if (["remove_thing", "remove_task", "remove_file"].includes(act) && this.armed(el)) {
      this.do(act, { id }).then((ok) => ok && act !== "remove_file" && this.dialog.close());
    }
    return true;
  }

  // --- en ting ---

  sheet(id) {
    const thing = this.thing(id);
    if (!thing) return this.dialog.close();
    const top = this.dialog.scrollTop;
    const tasks = this.data.tasks.filter((t) => t.thing === id);
    const facts = [
      [thing.brand, thing.model].filter(Boolean).join(" "), thing.serial && `${say(this.lang, "serial")}: ${thing.serial}`, this.area(thing.area),
      [thing.bought && `${say(this.lang, "bought")} ${this.day(thing.bought)}`, thing.shop, thing.price && this.money(thing.price)].filter(Boolean).join(" · "),
      thing.ends && (thing.left < 0 ? say(this.lang, "ended") : `🛡️ ${say(this.lang, "under", { day: this.day(thing.ends) })}`), thing.note,
    ].filter(Boolean);
    const past = tasks.flatMap((t) => t.history.map((h) => ({ ...h, name: t.name }))).sort((a, b) => b.day.localeCompare(a.day));
    this.open(`${this.head(`${KINDS[thing.kind][0]} ${esc(thing.name)}`)}
      <div class="facts">${facts.map((f) => `<div>${esc(f)}</div>`).join("")}</div>
      <h3>${this.t("tasks")}</h3>${tasks.map((t) => this.taskRow(t)).join("")}
      <div class="acts"><button class="btn" data-act="new-task" data-id="${esc(id)}">＋ ${this.t("addTask")}</button></div>
      <h3>${this.t("files")}</h3>${thing.files.map((f) => `<div class="row"><button class="link t" data-act="file" data-id="${esc(f.id)}">${f.type === "application/pdf" ? "📄" : "🖼️"} ${esc(f.name)}</button><button class="btn bad" data-act="remove_file" data-id="${esc(f.id)}">${this.t("remove")}</button></div>`).join("")}
      <label class="btn" style="display:inline-flex;align-items:center;color:inherit">${this.t("addFile")}<input type="file" accept="image/jpeg,image/png,image/webp,application/pdf" style="position:absolute;width:1px;min-height:0;height:1px;padding:0;opacity:0"></label>
      ${past.length ? `<h3>${this.t("history")}</h3>${past.slice(0, 30).map((h) => `<div class="facts" style="margin:4px 0">${esc(this.day(h.day))} · ${esc(h.name)}${h.cost ? ` · ${esc(this.money(h.cost))}` : ""}${h.note ? `<br><small>${esc(h.note)}</small>` : ""}</div>`).join("")}` : ""}
      <p class="err" role="alert"></p>
      <div class="acts"><button class="btn" data-act="edit-thing" data-id="${esc(id)}">${this.t("editThing")}</button><button class="btn bad" data-act="remove_thing" data-id="${esc(id)}">${this.t("remove")}</button></div>`, () => this.sheet(id));
    this.dialog.scrollTop = top;
    this.dialog.querySelector("input[type=file]").addEventListener("change", (e) => this.upload(id, e.target.files[0]));
    return undefined;
  }

  taskRow(t) {
    const status = t.closed ? say(this.lang, "finished") : t.days === null ? say(this.lang, "bySensor") : when(this.lang, t.days);
    const how = t.every ? `${say(this.lang, "every")} ${every(this.lang, t.every, t.unit)}` : "";
    return `<div class="row ${t.days !== null && t.days < 0 ? "late" : ""}"><button class="link t" data-act="edit-task" data-id="${esc(t.id)}"><b>${esc(t.name)}</b><small>${esc([status, how].filter(Boolean).join(" · "))}</small>${t.note ? `<br><small>${esc(t.note)}</small>` : ""}</button>
      ${t.needs && this.data.settings.list ? `<button class="btn" data-act="shop" data-id="${esc(t.id)}" aria-label="${this.t("shopAdd")}: ${esc(t.needs)}">🛒 ${esc(t.needs)}</button>` : t.needs ? `<small>🛒 ${esc(t.needs)}</small>` : ""}
      ${t.history.length ? `<button class="btn" data-act="undo" data-id="${esc(t.id)}">${this.t("undo")}</button>` : ""}
      ${t.closed ? "" : `<button class="btn go" data-act="done" data-id="${esc(t.id)}">${this.t("done")}</button>`}</div>`;
  }

  async upload(id, file) {
    if (!file) return;
    const say_ = (key) => {
      const place = this.dialog.querySelector(".err");
      if (place) place.textContent = key ? say(this.lang, key) : "";
    };
    if (file.size > 10 * 1024 * 1024) return say_("e_size");
    say_("uploading");
    try {
      const answer = await this._hass.fetchWithAuth(`/api/fixmate/upload/${id}?name=${encodeURIComponent(file.name)}`, { method: "POST", body: file });
      if (answer.ok) return undefined; // siden bliver tegnet igen med filen
      const code = (await answer.json().catch(() => ({}))).message;
      say_(TEXT[`e_${code}`] ? `e_${code}` : "e_failed");
    } catch {
      say_("e_failed");
    }
    return undefined;
  }

  async showFile(id) {
    // Vinduet åbnes med det samme, ellers stopper telefonen det som en reklame
    const page = window.open("", "_blank");
    try {
      const { path } = await this._hass.callWS({ type: "auth/sign_path", path: `/api/fixmate/file/${id}`, expires: 60 });
      const url = this._hass.hassUrl ? this._hass.hassUrl(path) : path;
      if (page) {
        page.opener = null;
        page.location = url;
      } else window.location.assign(url);
    } catch (err) {
      if (page) page.close();
      this.toast(this.problem(err));
    }
  }

  options(rows, chosen) {
    return rows.map(([v, name]) => `<option value="${esc(v)}" ${v === chosen ? "selected" : ""}>${esc(name)}</option>`).join("");
  }

  rooms(chosen) {
    const areas = Object.values(this._hass.areas || {}).map((a) => [a.area_id, a.name]).sort((a, b) => a[1].localeCompare(b[1]));
    return this.options([["", say(this.lang, "noRoom")], ...areas], chosen || "");
  }

  field(name, value, extra = "") {
    return `<label>${this.t(name)}<input name="${name}" value="${esc(value)}" ${extra}></label>`;
  }

  thingForm(thing) {
    if (!thing) return;
    const kinds = Object.entries(KINDS).map(([k, v]) => [k, `${v[0]} ${v[1 + this.lang]}`]);
    const isNew = !thing.id;
    this.open(`${this.head(this.t(isNew ? "addThing" : "editThing"))}<form>
      <label>${this.t("kind")}<select name="kind">${this.options(kinds, thing.kind || "other")}</select></label>
      ${this.field("name", thing.name, 'maxlength="80" required')}
      <label>${this.t("room")}<select name="area">${this.rooms(thing.area)}</select></label>
      ${isNew ? `<div id="ideas"></div>` : ""}
      <details ${thing.bought || thing.brand ? "open" : ""}><summary>${this.t("more")}</summary>
        <div class="two">${this.field("brand", thing.brand, 'maxlength="80"')}${this.field("model", thing.model, 'maxlength="80"')}${this.field("bought", thing.bought, 'type="date"')}${this.field("warranty", thing.warranty ?? 24, 'inputmode="numeric"')}${this.field("price", thing.price, 'inputmode="decimal"')}${this.field("shop", thing.shop, 'maxlength="80"')}</div>
        ${this.field("serial", thing.serial, 'maxlength="80"')}
        <label>${this.t("note")}<textarea name="note" rows="2" maxlength="1000">${esc(thing.note)}</textarea></label></details>
      <p class="err" role="alert"></p><div class="acts"><button class="btn go">${this.t("save")}</button><button class="btn" type="button" data-act="close">${this.t("cancel")}</button></div></form>`);
    const form = this.dialog.querySelector("form");
    if (isNew) {
      let written = !!thing.name;
      form.elements.name.addEventListener("input", () => (written = !!form.elements.name.value));
      const ideas = () => {
        const [, da, en, tasks] = KINDS[form.elements.kind.value];
        if (!written && form.elements.kind.value !== "other") form.elements.name.value = this.lang ? en : da;
        this.dialog.querySelector("#ideas").innerHTML = tasks.length ? `<h3>${this.t("suggested")}</h3>${tasks.map((x, i) => `<label class="check"><input type="checkbox" name="idea" value="${i}" checked>${esc(x[this.lang])} <small>${this.t("every").toLowerCase()} ${esc(every(this.lang, x[2], x[3]))}</small></label>`).join("")}<small>${this.t("hint")}</small>` : "";
      };
      form.elements.kind.addEventListener("change", ideas);
      ideas();
    }
    this.onSave = async (data) => {
      const row = Object.fromEntries(data);
      const tasks = data.getAll("idea").map((i) => KINDS[row.kind][3][i]).map((x) => ({ name: x[this.lang], every: x[2], unit: x[3], needs: x[4 + this.lang] || "" }));
      const saved = await this.do("thing", { thing: { ...row, id: thing.id || "", device: thing.device || "" }, tasks });
      if (saved) this.sheetSoon(saved.id);
    };
  }

  /** Data kommer lige efter svaret, så arket venter på den nye ting. */
  sheetSoon(id, tries = 20) {
    if (this.thing(id)) this.sheet(id);
    else if (tries) setTimeout(() => this.sheetSoon(id, tries - 1), 100);
    else this.dialog.close();
  }

  devices() {
    const taken = new Set(this.data.things.map((t) => t.device).filter(Boolean));
    const rows = Object.values(this._hass.devices || {})
      .filter((d) => d.manufacturer && d.entry_type !== "service" && !d.disabled_by && !taken.has(d.id))
      .sort((a, b) => String(a.name_by_user || a.name).localeCompare(String(b.name_by_user || b.name)));
    this.open(`${this.head(this.t("fromHa"))}<div style="margin-top:12px">${rows.map((d) => `<div class="row"><button class="link t" data-act="device" data-id="${esc(d.id)}"><b>${esc(d.name_by_user || d.name)}</b><small>${esc([d.manufacturer, d.model, this.area(d.area_id)].filter(Boolean).join(" · "))}</small></button></div>`).join("") || `<p>${this.t("noDevices")}</p>`}</div>`);
  }

  fromDevice(id) {
    const d = (this._hass.devices || {})[id];
    if (d) this.thingForm({ device: id, name: d.name_by_user || d.name, brand: d.manufacturer, model: d.model, serial: d.serial_number, area: d.area_id });
  }

  // --- en opgave ---

  taskForm(task) {
    if (!task) return;
    const back = task.thing;
    const things = [["", say(this.lang, "noThing")], ...this.data.things.map((t) => [t.id, t.name])];
    const sensors = Object.values(this._hass.states).filter((s) => /^(sensor|number|input_number|counter)\./.test(s.entity_id) && (s.entity_id === task.entity || (s.state !== "" && Number.isFinite(Number(s.state)))))
      .map((s) => [s.entity_id, `${s.attributes.friendly_name || s.entity_id} (${s.state}${s.attributes.unit_of_measurement ? ` ${s.attributes.unit_of_measurement}` : ""})`]).sort((a, b) => a[1].localeCompare(b[1]));
    if (task.entity && !sensors.some(([id]) => id === task.entity)) sensors.unshift([task.entity, task.entity]);
    const units = Object.entries(UNITS).map(([k, v]) => [k, v[this.lang]]);
    this.open(`${this.head(this.t(task.id ? "editTask" : "addTask"))}<form>
      ${this.field("name", task.name, 'maxlength="80" required')}
      <label>${this.t("thing")}<select name="thing">${this.options(things, task.thing || "")}</select></label>
      <div class="two"><label>${this.t("every")}<input name="every" inputmode="numeric" value="${esc(task.every)}" placeholder="${this.t("once")}"></label><label>${this.t("repeat")}<select name="unit">${this.options(units, task.unit || "months")}</select></label></div>
      ${this.field("next", task.next, 'type="date"')}
      ${this.field("needs", task.needs, 'maxlength="120"')}
      <label>${this.t("note")}<textarea name="note" rows="2" maxlength="1000">${esc(task.note)}</textarea></label>
      <details ${task.entity ? "open" : ""}><summary>${this.t("sensor")}</summary>
        <label>${this.t("sensor")}<select name="entity">${this.options([["", say(this.lang, "noSensor")], ...sensors], task.entity || "")}</select></label>
        <div class="two"><label>&nbsp;<select name="above">${this.options([["", say(this.lang, "below")], ["1", say(this.lang, "above")]], task.above ? "1" : "")}</select></label>${this.field("limit", task.limit, 'inputmode="decimal"')}</div></details>
      <p class="err" role="alert"></p><div class="acts"><button class="btn go">${this.t("save")}</button><button class="btn" type="button" data-act="close">${this.t("cancel")}</button>${task.id ? `<button class="btn bad" type="button" data-act="remove_task" data-id="${esc(task.id)}">${this.t("remove")}</button>` : ""}</div></form>`);
    this.onSave = async (data) => {
      const row = Object.fromEntries(data);
      const saved = await this.do("task", { task: { ...row, above: !!row.above, id: task.id || "" } });
      if (saved && back && row.thing === back) this.sheetSoon(back);
      else if (saved) this.dialog.close();
    };
  }

  // --- indstillinger ---

  settings() {
    const s = this.data.settings;
    const phones = Object.keys((this._hass.services || {}).notify || {}).filter((n) => n.startsWith("mobile_app_"));
    for (const p of s.phones) if (!phones.includes(p)) phones.push(p);
    const lists = Object.values(this._hass.states).filter((x) => x.entity_id.startsWith("todo.")).map((x) => [x.entity_id, x.attributes.friendly_name || x.entity_id]);
    if (s.list && !lists.some(([id]) => id === s.list)) lists.unshift([s.list, s.list]);
    this.open(`${this.head(this.t("settings"))}<form><h3>${this.t("phones")}</h3>
      ${phones.map((p) => `<label class="check"><input type="checkbox" name="phone" value="${esc(p)}" ${s.phones.includes(p) ? "checked" : ""}>${esc(p.replace("mobile_app_", "").replaceAll("_", " "))}</label>`).join("") || `<p class="sub">${this.t("noPhones")}</p>`}
      <small>${this.t("remindHint")}</small>
      <label>${this.t("hour")}<select name="hour">${this.options(Array.from({ length: 24 }, (_, h) => [String(h), `${String(h).padStart(2, "0")}:00`]), String(s.hour))}</select></label>
      <label>${this.t("list")}<select name="list">${this.options([["", say(this.lang, "noList")], ...lists], s.list)}</select></label>
      <p class="err" role="alert"></p><div class="acts"><button class="btn go">${this.t("save")}</button><button class="btn" type="button" data-act="test">${this.t("test")}</button></div></form>`);
    this.onSave = async (data) => {
      if (await this.saveSettings(data)) this.dialog.close();
    };
  }

  saveSettings(data) {
    return this.do("settings", { settings: { phones: data.getAll("phone"), hour: data.get("hour"), list: data.get("list") } });
  }

  /** Testen gemmer først, så den går til de telefoner, der er sat hak ved. */
  async test(el) {
    if (!(await this.saveSettings(new FormData(el.closest("form"))))) return;
    const answer = await this.do("test");
    const place = this.dialog.querySelector(".err");
    if (answer && place) place.textContent = say(this.lang, "sent", { n: answer.sent });
  }
}

class FixMateCard extends Base {
  setConfig(config) {
    this.config = config || {};
    if (this._hass) this.draw();
  }

  static getStubConfig() {
    return {};
  }

  static getConfigForm() {
    const lang = ((document.querySelector("home-assistant") || {}).hass || {}).language || "en";
    const n = lang.startsWith("da") ? 0 : 1;
    return {
      schema: [{ name: "title", selector: { text: {} } }, { name: "days", default: 7, selector: { number: { min: 0, max: 90, mode: "box" } } }],
      computeLabel: (field) => TEXT[field.name === "title" ? "cardTitle" : "cardDays"][n],
    };
  }

  getCardSize() {
    return 3;
  }

  draw() {
    if (!this._hass) return;
    const days = Number(this.config && this.config.days) >= 0 ? Number((this.config || {}).days) : 7;
    const rows = this.data ? this.data.tasks.filter((t) => t.days !== null && t.days <= days).slice(0, 8) : [];
    this.main.innerHTML = `<ha-card><h2 style="margin:0 0 6px"><button class="link" data-act="page">🔧 ${esc((this.config || {}).title || "FixMate")}</button></h2>
      ${!this.data ? this.t(this.failed ? "off" : "loading") : rows.map((t) => this.row(t)).join("") || `✅ ${this.t("allGood")}`}</ha-card>`;
  }

  act(act, data, el) {
    if (super.act(act, data, el)) return true;
    history.pushState(null, "", "/fixmate");
    window.dispatchEvent(new Event("location-changed"));
    return true;
  }
}

if (!customElements.get("fixmate-panel")) {
  customElements.define("fixmate-panel", FixMatePanel);
  customElements.define("fixmate-card", FixMateCard);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "fixmate-card", name: "FixMate", description: "Det, der skal laves i hjemmet / Tasks due in your home", preview: true });
}
