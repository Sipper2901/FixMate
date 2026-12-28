"""FixMate i Home Assistant: gemmer servicebogen, holder øje med følere og sender beskeder."""

from __future__ import annotations

import logging
import tempfile
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_connect, async_dispatcher_send
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_change
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import backup, mates
from .book import COUNTER, Book, BookError
from .const import (
    DOMAIN,
    DONE,
    EVENT_DONE,
    FILES,
    LATER,
    PANEL_URL,
    SIGNAL,
    STORAGE_KEY,
    STORAGE_VERSION,
)

_LOGGER = logging.getLogger(__name__)
MAX_FILE = backup.MAX_FILE
MAGIC = {
    b"\xff\xd8\xff": "image/jpeg",
    b"\x89PNG\r\n\x1a\n": "image/png",
    b"%PDF-": "application/pdf",
}
SINGLE = 3  # flere opgaver end det samles i én besked
SAY = {
    "due": ("Tid til: {title}", "Time for: {title}"),
    "done": ("Lavet", "Done"),
    "later": ("Om en uge", "In a week"),
    "many": ("{n} opgaver venter", "{n} tasks are waiting"),
    "warranty": ("Garantien på {thing} udløber {day}", "The warranty on {thing} ends {day}"),
    "claims": (
        "Du kan reklamere over fejl på {thing} indtil {day}",
        "You can claim faults on {thing} until {day}",
    ),
    "guess": (" (skøn)", " (estimate)"),
    "covered": (
        "Du kan stadig reklamere indtil {day}. Find kvitteringen frem.",
        "You can still make a claim until {day}. Find the receipt.",
    ),
    "covered_warranty": (
        "Der er garanti indtil {day}. Find kvitteringen frem.",
        "It is under warranty until {day}. Find the receipt.",
    ),
}

type FixMateEntry = ConfigEntry[FixMate]


def file_type(data: bytes) -> str | None:
    """Slå typen op i selve filen. Det, browseren siger, bliver ikke brugt."""
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return next((mime for start, mime in MAGIC.items() if data.startswith(start)), None)


class FixMate:
    def __init__(self, hass: HomeAssistant, entry: FixMateEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.book = Book()
        self.store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self.folder = Path(hass.config.path(FILES))
        self._import: tuple[Path, datetime] | None = None  # en backup, der er set, men ikke valgt
        self._watched: set[str] = set()
        self._stop_watch: CALLBACK_TYPE | None = None
        self._shopping = False
        self._shop_again = dt_util.utcnow()

    async def load(self) -> None:
        self.book = Book(await self.store.async_load(), self.hass.config.country or "DK")
        self.watch()
        self.entry.async_on_unload(self._unwatch)
        self.entry.async_on_unload(self.forget_import)
        self.entry.async_on_unload(
            async_track_time_change(self.hass, self._hourly, minute=0, second=0)
        )
        self.entry.async_on_unload(
            self.hass.bus.async_listen("mobile_app_notification_action", self._pressed)
        )
        for signal in (mates.APPS, mates.NEWS):
            self.entry.async_on_unload(async_dispatcher_connect(self.hass, signal, self._mates))

    @property
    def today(self):
        return dt_util.now().date()

    def say(self, key: str, **values: Any) -> str:
        danish = (self.hass.config.language or "en").startswith("da")
        return SAY[key][0 if danish else 1].format(**values)

    async def changed(self) -> None:
        """Gem, og fortæl det til skærme og enheder."""
        self.watch()
        self.count()
        await self.store.async_save(self.book.dump())
        self.tell()
        self.buy()

    @callback
    def tell(self) -> None:
        async_dispatcher_send(self.hass, SIGNAL)
        mates.news(self.hass, DOMAIN)

    # --- de andre Mate-apps ----------------------------------------------------------------

    @callback
    def join(self) -> None:
        self.entry.async_on_unload(
            mates.join(
                self.hass,
                DOMAIN,
                "FixMate",
                f"/{PANEL_URL}",
                today=self.for_today,
                task=self.mate_task,
                thing=self.mate_thing,
            )
        )

    def for_today(self) -> list[dict[str, Any]]:
        rows = []
        for key in self.book.waiting(self.today):
            task = self.book.tasks[key]
            thing = self.book.things.get(task["thing"]) or {}
            rows.append(
                {
                    "id": key,
                    "icon": "🔧",
                    "text": self.book.title(key),
                    "note": task["needs"] or task["note"],
                    "level": "now",
                    "url": f"/{PANEL_URL}" + (f"?thing={task['thing']}" if thing else ""),
                    "devices": [thing["device"]] if thing.get("device") else [],
                }
            )
        return rows

    async def mate_task(self, data: dict[str, Any]) -> dict[str, Any]:
        """En anden app har set en fejl. Opgaven kommer på tingen, og garantien står med."""
        registry = er.async_get(self.hass)
        entities = [registry.async_get(e) for e in data.get("entities") or []]
        devices = [e.device_id for e in entities if e and e.device_id]
        thing = self.book.match(str(data.get("thing") or ""), devices)
        note = str(data.get("note") or "")
        ends = self.book.ends(thing) if thing else {}
        for what, text in (("claims", "covered"), ("warranty", "covered_warranty")):
            if (day := ends.get(what)) and day >= self.today:
                note = f"{note} {self.say(text, day=f'{day:%d.%m.%Y}')}".strip()
                break
        name = str(data["name"])
        if not thing and data.get("thing"):  # tingen er her ikke, så navnet skal stå på opgaven
            name = f"{data['thing']}: {name}"
        key, new = self.book.ask_for(
            str(data.get("ref") or ""), name[:80], note[:1000], thing, self.today
        )
        if new:
            await self.changed()
        return {"id": key, "new": new, "thing": thing}

    async def mate_thing(self, data: dict[str, Any], file: bytes | None = None) -> dict[str, Any]:
        """Noget købt i en anden app. Kvitteringen kommer med, når den kan læses."""
        fields = ("name", "price", "shop", "bought", "kind")
        thing = self.book.save_thing({k: data[k] for k in fields if data.get(k) is not None})
        await self.changed()
        if file and len(file) <= MAX_FILE and (mime := file_type(file)):
            try:
                await self.add_file(thing, str(data.get("file_name") or ""), file, mime)
            except (BookError, OSError) as err:
                _LOGGER.warning("Kvitteringen kunne ikke gemmes: %s", err)
        return {"id": thing, "url": f"/{PANEL_URL}?thing={thing}"}

    @callback
    def _mates(self, domain: str = "") -> None:
        """En app er kommet, gået eller har nyt. Kun tællerne er vigtige her."""
        if domain == DOMAIN:
            return
        if self.count():
            self.hass.async_create_task(self.changed(), eager_start=False)
        elif not domain:
            async_dispatcher_send(self.hass, SIGNAL)
            self.buy()

    def counters(self) -> dict[str, dict[str, Any]]:
        """Alt, de andre apps tæller: "wattmate:<maskine>:runs" -> navn og stand."""
        found = {}
        for domain, rows in mates.ask(self.hass, "counts", DOMAIN).items():
            for row in rows:
                key = f"{domain}:{row.get('id')}:{row.get('unit')}"
                value = row.get("value")
                if COUNTER.match(key) and isinstance(value, int | float) and value >= 0:
                    found[key] = {**row, "id": key, "app": domain}
        return found

    @callback
    def count(self) -> bool:
        if not any(t["count"] for t in self.book.tasks.values()):
            return False
        now = self.counters()
        return any(
            [
                self.book.counted(k, now[t["count"]]["value"], self.today)
                for k, t in list(self.book.tasks.items())
                if t["count"] in now
            ]
        )

    def public(self) -> dict[str, Any]:
        return {
            **self.book.public(self.today),
            "mates": mates.apps(self.hass, DOMAIN),
            "counters": list(self.counters().values()),
            "can_shop": self.can_shop,
        }

    # --- indkøb ----------------------------------------------------------------------------

    @property
    def can_shop(self) -> bool:
        """Den liste, man selv har valgt, eller MenuMates fælles."""
        return bool(self.book.settings["list"]) or mates.has(self.hass, "menumate", "shop")

    @callback
    def buy(self) -> None:
        """Det, de næste opgaver skal bruge, kommer selv på listen."""
        ready = self.book.settings["auto_shop"] and self.can_shop and not self._shopping
        if not ready or dt_util.utcnow() < self._shop_again:
            return
        if keys := self.book.buy(self.today):
            self._shopping = True
            self.entry.async_create_background_task(self.hass, self._buy(keys), "fixmate shop")

    async def _buy(self, keys: list[str]) -> None:
        bought = False
        try:
            there = await self._on_list()
            for key in keys:
                task = self.book.tasks.get(key)
                if task is None:
                    continue
                text = task["needs"]
                if text.casefold() in there or await self.shop(text, quiet=True):
                    there.add(text.casefold())
                    task["shopped"] = bought = True
                else:  # listen svarer ikke, så vent lidt med at prøve igen
                    self._shop_again = dt_util.utcnow() + timedelta(hours=1)
                    break
        finally:
            self._shopping = False
        if bought:
            await self.store.async_save(self.book.dump())
            self.tell()

    async def _on_list(self) -> set[str]:
        """Det, der allerede står på den valgte liste. MenuMate holder selv øje med sin."""
        if not (entity := self.book.settings["list"]):
            return set()
        try:
            answer = await self.hass.services.async_call(
                "todo",
                "get_items",
                {"entity_id": entity, "status": "needs_action"},
                blocking=True,
                return_response=True,
            )
        except (HomeAssistantError, vol.Invalid):
            return set()
        rows = ((answer or {}).get(entity) or {}).get("items") or []
        return {str(r.get("summary") or "").casefold() for r in rows}

    # --- følere ----------------------------------------------------------------------------

    @callback
    def watch(self) -> None:
        """Følg de følere, opgaverne bruger, og læs dem med det samme."""
        wanted = {t["entity"] for t in self.book.tasks.values() if t["entity"]}
        if wanted != self._watched:
            self._unwatch()
            self._watched = wanted
            if wanted:
                self._stop_watch = async_track_state_change_event(self.hass, wanted, self._moved)
        for entity in wanted:
            self._read(entity)

    @callback
    def _unwatch(self) -> None:
        if self._stop_watch:
            self._stop_watch()
        self._stop_watch = None
        self._watched = set()

    def _read(self, entity: str) -> bool:
        state = self.hass.states.get(entity)
        try:
            value = float(state.state) if state else None
        except ValueError:  # "unavailable" og "unknown" er ikke en måling
            value = None
        if value is not None and value != value:  # nan
            value = None
        tasks = [k for k, t in self.book.tasks.items() if t["entity"] == entity]
        return any([self.book.feel(k, value, self.today) for k in tasks])

    async def _moved(self, event: Event[EventStateChangedData]) -> None:
        if self._read(event.data["entity_id"]):
            await self.changed()

    # --- beskeder --------------------------------------------------------------------------

    async def _hourly(self, now: datetime) -> None:
        if dt_util.as_local(now).hour == self.book.settings["hour"]:
            await self.remind()
        if self._import and now - self._import[1] > timedelta(hours=1):
            await self.forget_import()
        gone = self.book.drop_loose(self.today)
        if gone or self.count():
            await self.changed()
            await self.drop_files(gone)
        self.buy()
        self.tell()  # efter midnat er der en dag mindre til alt

    async def remind(self) -> None:
        """Dagens besked. Uden en telefon huskes intet, så den første telefon får det hele."""
        has = self.hass.services.has_service
        if not any(has("notify", phone) for phone in self.book.settings["phones"]):
            return
        tasks, ending = self.book.news(self.today)
        if len(tasks) > SINGLE:
            names = "\n".join(f"• {self.book.title(k)}" for k in tasks[:10])
            await self._push(self.say("many", n=len(tasks)), names, "fixmate")
        else:
            # Alle tekster laves først, for en opgave kan blive fjernet, mens der sendes
            rows = []
            for key in tasks:
                actions = [
                    {"action": DONE + key, "title": self.say("done")},
                    {"action": LATER + key, "title": self.say("later")},
                ]
                title = self.say("due", title=self.book.title(key))
                note = self.book.tasks[key]["note"] or self.book.tasks[key]["needs"] or "FixMate"
                rows.append((title, note, f"fixmate-{key}", actions))
            for row in rows:
                await self._push(*row)
        for key, what in ending:
            if key not in self.book.things:
                continue
            day = self.book.ends(key)[what]
            text = self.say(what, thing=self.book.things[key]["name"], day=f"{day:%d.%m.%Y}")
            if self.book.things[key][what] is None:
                text += self.say("guess")
            await self._push("FixMate", text, f"fixmate-{what}-{key}")
        if tasks or ending:
            await self.changed()

    async def test(self) -> int:
        return await self._push("FixMate", "🔧 ✓", "fixmate-test")

    async def _push(
        self, title: str, message: str, tag: str, actions: list[dict[str, str]] | None = None
    ) -> int:
        """Send til de valgte telefoner. Svarer med, hvor mange der fik den."""
        data: dict[str, Any] = {"tag": tag, "url": "/fixmate", "clickAction": "/fixmate"}
        if actions:
            data["actions"] = actions
        sent = 0
        for phone in self.book.settings["phones"]:
            if not self.hass.services.has_service("notify", phone):
                continue
            try:
                await self.hass.services.async_call(
                    "notify", phone, {"title": title, "message": message, "data": data}, True
                )
                sent += 1
            except HomeAssistantError as err:
                _LOGGER.warning("Beskeden til %s kunne ikke sendes: %s", phone, err)
        return sent

    async def _clear(self, key: str) -> None:
        for phone in self.book.settings["phones"]:
            if self.hass.services.has_service("notify", phone):
                await self.hass.services.async_call(
                    "notify",
                    phone,
                    {"message": "clear_notification", "data": {"tag": f"fixmate-{key}"}},
                    False,
                )

    async def _pressed(self, event: Event) -> None:
        action = str(event.data.get("action") or "")
        for start, act in ((DONE, self.done), (LATER, self.later)):
            key = action.removeprefix(start)
            # Trykket kan komme fra en gammel besked, så opgaven skal stadig vente
            if key != action and key in self.book.waiting(self.today):
                await act(key)

    # --- det, man kan gøre -----------------------------------------------------------------

    async def done(self, key: str, cost: Any = None, note: Any = "", day: Any = None) -> None:
        told = self.book.tasks.get(key, {}).get("told")
        self.book.done(key, self.today, cost, note, day)
        self.hass.bus.async_fire(EVENT_DONE, {"task": key, "name": self.book.title(key)})
        await self.changed()
        if told:
            await self._clear(key)

    async def later(self, key: str, days: int = 7) -> None:
        told = self.book.tasks.get(key, {}).get("told")
        self.book.later(key, self.today, days)
        await self.changed()
        if told:
            await self._clear(key)

    async def shop(self, text: str, quiet: bool = False) -> bool:
        """Sæt varen på den valgte liste eller på MenuMates."""
        if not self.book.settings["list"]:
            done = await mates.call(self.hass, "menumate", "shop", "FixMate", text)
            if not done and not quiet:
                raise BookError("failed")
            return bool(done)
        try:
            await self.hass.services.async_call(
                "todo",
                "add_item",
                {"entity_id": self.book.settings["list"], "item": text},
                blocking=True,
            )
        except (HomeAssistantError, vol.Invalid) as err:
            if not quiet:
                raise
            _LOGGER.warning("%s kunne ikke komme på listen: %s", text, err)
            return False
        return True

    # --- filer -----------------------------------------------------------------------------

    async def add_file(self, thing: str, name: str, data: bytes, mime: str) -> str:
        """Til en ting, eller uden en ting som en kvittering, der skal læses først."""
        if thing:
            file_id = self.book.add_file(thing, name, mime)
        else:
            file_id = self.book.add_loose(name, mime, self.today)
        try:
            await self.hass.async_add_executor_job(self._write, file_id, data)
        except OSError:
            if thing:
                self.book.remove_file(file_id, thing)
            else:
                self.book.drop_loose(file_id=file_id)
            raise
        await self.changed()
        return file_id

    def _write(self, file_id: str, data: bytes) -> None:
        self.folder.mkdir(exist_ok=True)
        (self.folder / file_id).write_bytes(data)

    # --- backup ----------------------------------------------------------------------------

    async def export(self) -> Path:
        """Lav en backup i en midlertidig mappe. Den, der kalder, sletter mappen bagefter."""
        data = self.book.dump()
        text = Book(data).dump()  # en kopi, så intet ændrer sig, mens der skrives

        def make() -> Path:
            path = Path(tempfile.mkdtemp(prefix="fixmate-")) / "backup.zip"
            try:
                backup.write(path, text, self.folder, dt_util.now())
            except OSError:
                backup.clean(path.parent)
                raise
            return path

        return await self.hass.async_add_executor_job(make)

    async def look(self, path: Path) -> dict[str, Any]:
        """Se, hvad der er i en backup. Filen huskes, til man har valgt."""
        found = await self.hass.async_add_executor_job(
            backup.look, path, self.book.home, self.today
        )
        await self.forget_import()
        self._import = (path, dt_util.utcnow())
        return found[1]

    async def forget_import(self) -> None:
        if self._import:
            path, self._import = self._import[0], None
            await self.hass.async_add_executor_job(backup.clean, path.parent)

    async def use_import(self, replace: bool) -> None:
        """Hent den backup, der lige er set. Går noget galt, er alt, som det var."""
        if self._import is None:
            raise BookError("gone")
        path = self._import[0]
        run = self.hass.async_add_executor_job
        new, _ = await run(backup.look, path, self.book.home, self.today)
        wanted = new.files()
        done = await run(backup.unpack, path, self.folder, wanted, file_type)
        there = await run(lambda: {f for f in wanted if (self.folder / f).is_file()})
        before = self.book.files()
        for thing in new.things.values():  # en fil, der mangler i backuppen, skal ikke stå der
            thing["files"] = [f for f in thing["files"] if f["id"] in there]
        try:
            if replace:
                new.loose = self.book.loose
                self.book = new
            else:
                self.book.add_missing(new)
        except BookError:
            await self.drop_files(sorted(done - before))
            raise
        await self.changed()
        await self.drop_files(sorted((before | done) - self.book.files()))
        await self.forget_import()

    async def drop_files(self, ids: list[str]) -> None:
        def remove() -> None:
            for file_id in ids:
                (self.folder / file_id).unlink(missing_ok=True)

        await self.hass.async_add_executor_job(remove)
