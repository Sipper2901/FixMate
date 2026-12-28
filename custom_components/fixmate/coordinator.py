"""FixMate i Home Assistant: gemmer servicebogen, holder øje med følere og sender beskeder."""

from __future__ import annotations

import logging
import tempfile
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_change
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import backup
from .book import Book, BookError
from .const import DONE, EVENT_DONE, FILES, LATER, SIGNAL, STORAGE_KEY, STORAGE_VERSION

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

    @property
    def today(self):
        return dt_util.now().date()

    def say(self, key: str, **values: Any) -> str:
        danish = (self.hass.config.language or "en").startswith("da")
        return SAY[key][0 if danish else 1].format(**values)

    async def changed(self) -> None:
        """Gem, og fortæl det til skærme og enheder."""
        self.watch()
        await self.store.async_save(self.book.dump())
        self.tell()

    @callback
    def tell(self) -> None:
        async_dispatcher_send(self.hass, SIGNAL)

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
        if gone := self.book.drop_loose(self.today):
            await self.changed()
            await self.drop_files(gone)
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

    async def shop(self, text: str) -> None:
        """Sæt varen på den valgte liste."""
        await self.hass.services.async_call(
            "todo",
            "add_item",
            {"entity_id": self.book.settings["list"], "item": text},
            blocking=True,
        )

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
