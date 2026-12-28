"""Husets servicebog: ting, opgaver, garantier og historik. Kender ikke til Home Assistant."""

from __future__ import annotations

import calendar
import math
import uuid
from collections.abc import Iterable, Mapping
from copy import deepcopy
from datetime import date, timedelta
from typing import Any

from .cover import CLAIMS, PRIVATE, estimate

MAX_LOOSE = 20  # kvitteringer, der er sendt, men endnu ikke sat på en ting
MAX_THINGS, MAX_TASKS, MAX_HISTORY, MAX_FILES = 1000, 2000, 100, 10
REMIND_EVERY = 7  # dage mellem beskeder om den samme opgave
WARRANTY_NOTICE = 30  # dage før garantien udløber
UNITS = ("days", "weeks", "months", "years")
KINDS = (
    "other", "washer", "dryer", "dishwasher", "fridge", "oven", "hood", "coffee", "vacuum",
    "ventilation", "heatpump", "heating", "smoke", "bathroom", "roof", "garden", "car", "bike",
    "computer", "printer3d", "tool", "tv", "light", "sensor", "phone", "furniture",
)  # fmt: skip
SETTINGS: dict[str, Any] = {"phones": [], "hour": 17, "list": "", "ai": ""}


class BookError(ValueError):
    """Noget er ikke skrevet rigtigt. Teksten er en nøgle, skærmen oversætter."""


def new_id() -> str:
    return uuid.uuid4().hex[:12]


def add(day: date, n: int, unit: str) -> date:
    """Dagen n enheder senere. 31. januar plus en måned er den sidste dag i februar."""
    if unit in ("days", "weeks"):
        return day + timedelta(days=n * (7 if unit == "weeks" else 1))
    months = day.month - 1 + n * (12 if unit == "years" else 1)
    year, month = day.year + months // 12, months % 12 + 1
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


def _text(value: Any, size: int = 80, need: bool = False) -> str:
    text = " ".join(str(value or "").split())[:size]
    if need and not text:
        raise BookError("name")
    return text


def _day(value: Any) -> str | None:
    if value in (None, ""):
        return None
    try:
        day = date.fromisoformat(str(value))
    except ValueError as err:
        raise BookError("date") from err
    if not 1950 <= day.year <= 2200:
        raise BookError("date")
    return day.isoformat()


def _number(value: Any, top: float, low: float = 0) -> float | None:
    if value in (None, ""):
        return None
    try:
        number = float(str(value).replace(",", "."))
    except ValueError as err:
        raise BookError("number") from err
    if not math.isfinite(number) or not low <= number <= top:
        raise BookError("number")
    return round(number, 2)


def _months(value: Any) -> int | None:
    number = _number(value, 600)
    return None if number is None else int(number)


class Book:
    """Al data som almindelige ordbøger, så den kan gemmes direkte."""

    def __init__(self, data: Mapping[str, Any] | None = None, home: str = "DK") -> None:
        self.home = home  # landet, man bor i
        data = deepcopy(dict(data or {}))
        self.things: dict[str, dict[str, Any]] = data.get("things") or {}
        self.tasks: dict[str, dict[str, Any]] = data.get("tasks") or {}
        self.loose: dict[str, dict[str, Any]] = data.get("loose") or {}
        self.settings: dict[str, Any] = {**SETTINGS, **(data.get("settings") or {})}
        for thing in self.things.values():
            if "claims" not in thing:  # fra 0.1.0, hvor garanti og reklamation var ét felt
                if thing["warranty"] == 24:
                    thing["warranty"] = None
                thing.update(claims=None, country="", warned=[])

    def dump(self) -> dict[str, Any]:
        return {
            "things": self.things,
            "tasks": self.tasks,
            "loose": self.loose,
            "settings": self.settings,
        }

    # --- ting ------------------------------------------------------------------------------

    def save_thing(self, raw: Mapping[str, Any]) -> str:
        key = str(raw.get("id") or "")
        if key and key not in self.things:
            raise BookError("gone")
        if not key and len(self.things) >= MAX_THINGS:
            raise BookError("full")
        old = self.things.get(key, {})
        country = str(raw.get("country") or "")
        row = {
            "name": _text(raw.get("name"), need=True),
            "kind": raw.get("kind") if raw.get("kind") in KINDS else "other",
            "area": _text(raw.get("area"), 100),
            "brand": _text(raw.get("brand")),
            "model": _text(raw.get("model")),
            "serial": _text(raw.get("serial")),
            "shop": _text(raw.get("shop")),
            "bought": _day(raw.get("bought")),
            "price": _number(raw.get("price"), 10_000_000),
            "country": country if country in CLAIMS or country == PRIVATE else "",
            # Måneder. None = brug skønnet, 0 = ingen
            "claims": _months(raw.get("claims")),
            "warranty": _months(raw.get("warranty")),
            "note": str(raw.get("note") or "").strip()[:1000],
            "device": _text(raw.get("device"), 100) or old.get("device", ""),
            "files": old.get("files", []),
        }
        # En ny dato giver en ny besked
        before = self._ends(old) if old else {}
        now = self._ends(row)
        row["warned"] = [w for w in old.get("warned", []) if now[w] == before.get(w)]
        key = key or new_id()
        self.things[key] = row
        return key

    def add_many(self, rows: list[Mapping[str, Any]]) -> list[str]:
        """Mange ting på én gang. Går det galt med én, kommer ingen af dem med."""
        if not rows:
            raise BookError("pick")
        before = dict(self.things)
        try:
            return [self.save_thing({**row, "id": ""}) for row in rows]
        except Exception:
            self.things = before
            raise

    def remove_thing(self, key: str) -> list[str]:
        """Fjern tingen og dens opgaver. Svarer med de filer, der skal slettes."""
        thing = self.things.pop(key, None)
        if thing is None:
            raise BookError("gone")
        self.tasks = {k: t for k, t in self.tasks.items() if t["thing"] != key}
        return [f["id"] for f in thing["files"] if self.file(f["id"]) is None]

    def add_file(self, key: str, name: str, mime: str) -> str:
        self.check_file(key)
        file = {"id": uuid.uuid4().hex, "name": _text(name) or "fil", "type": mime}
        self.things[key]["files"].append(file)
        return file["id"]

    def check_file(self, key: str) -> None:
        if key not in self.things:
            raise BookError("gone")
        if len(self.things[key]["files"]) >= MAX_FILES:
            raise BookError("files")

    def file(self, file_id: str) -> dict[str, Any] | None:
        files = (f for t in self.things.values() for f in t["files"])
        return self.loose.get(file_id) or next((f for f in files if f["id"] == file_id), None)

    def remove_file(self, file_id: str, key: str) -> bool:
        """Tag filen af tingen. Sandt, hvis ingen andre ting bruger den mere."""
        files = self.things[key]["files"] if key in self.things else []
        if not any(f["id"] == file_id for f in files):
            raise BookError("gone")
        self.things[key]["files"] = [f for f in files if f["id"] != file_id]
        return self.file(file_id) is None

    # --- kvitteringer ----------------------------------------------------------------------

    def add_loose(self, name: str, mime: str, today: date) -> str:
        """En kvittering, der skal læses, før den bliver sat på en eller flere ting."""
        if len(self.loose) >= MAX_LOOSE:
            raise BookError("full")
        file = {"id": uuid.uuid4().hex, "name": _text(name) or "fil", "type": mime}
        self.loose[file["id"]] = {**file, "day": today.isoformat()}
        return file["id"]

    def drop_loose(self, today: date | None = None, file_id: str = "") -> list[str]:
        """Den, der blev fortrudt, eller alle fra før i går. Svarer med det, der skal slettes."""
        old = (today - timedelta(days=1)).isoformat() if today else ""
        gone = [k for k, f in self.loose.items() if k == file_id or f["day"] < old]
        for key in gone:
            del self.loose[key]
        return gone

    def use_receipt(self, raw: Mapping[str, Any]) -> list[str]:
        """Sæt kvitteringen på tingene, og giv dem butik og dato. Alt eller intet."""
        file = self.loose.get(str(raw.get("file") or ""))
        if file is None:
            raise BookError("gone")
        old = list(dict.fromkeys(str(k) for k in raw.get("things") or []))
        new = list(raw.get("new") or [])
        if not old and not new:
            raise BookError("pick")
        given = {k: raw[k] for k in ("shop", "bought", "country") if raw.get(k)}
        before = deepcopy(self.things)
        try:
            for key in old:
                self.check_file(key)
                self.save_thing({**self.things[key], **given, "id": key})
            if len(old) == 1 and not new:  # én vare på kvitteringen, så prisen er dens
                own = {k: raw[k] for k in ("price", "warranty") if raw.get(k)}
                self.save_thing({**self.things[old[0]], **own, "id": old[0]})
            keys = old + (self.add_many([{**row, **given} for row in new]) if new else [])
        except Exception:
            self.things = before
            raise
        for key in keys:
            row = {k: file[k] for k in ("id", "name", "type")}
            self.things[key]["files"] = [*self.things[key]["files"], row]
        del self.loose[file["id"]]
        return keys

    # --- garanti og reklamation ------------------------------------------------------------

    def cover(self, thing: Mapping[str, Any]) -> dict[str, Any]:
        """Skønnet, og de måneder, der gælder, når ens egne valg er brugt."""
        guess = estimate(thing["shop"], thing["country"], thing["brand"], thing["kind"], self.home)
        both = ("claims", "warranty")
        return {
            "guess": guess,
            "months": {k: guess[k] if thing[k] is None else thing[k] for k in both},
        }

    def _ends(self, thing: Mapping[str, Any]) -> dict[str, date | None]:
        months = self.cover(thing)["months"]
        bought = date.fromisoformat(thing["bought"]) if thing["bought"] else None
        return {k: add(bought, n, "months") if bought and n else None for k, n in months.items()}

    def ends(self, key: str) -> dict[str, date | None]:
        """{"claims": sidste dag for reklamation, "warranty": sidste dag for garanti}"""
        return self._ends(self.things[key])

    # --- opgaver ---------------------------------------------------------------------------

    def save_task(self, raw: Mapping[str, Any], today: date) -> str:
        key = str(raw.get("id") or "")
        if key and key not in self.tasks:
            raise BookError("gone")
        if not key and len(self.tasks) >= MAX_TASKS:
            raise BookError("full")
        old = self.tasks.get(key, {})
        thing = str(raw.get("thing") or "")
        if thing and thing not in self.things:
            raise BookError("gone")
        every = _number(raw.get("every"), 3650)
        unit = raw.get("unit") if raw.get("unit") in UNITS else "months"
        if every is not None and (every < 1 or every != int(every)):
            raise BookError("number")
        if every and unit == "years" and every > 50:
            raise BookError("number")
        entity = _text(raw.get("entity"), 255)
        limit = _number(raw.get("limit"), 1e9, -1e9) if entity else None
        if entity and limit is None:
            raise BookError("limit")
        due = _day(raw.get("next"))
        if due is None and every:
            due = add(today, int(every), unit).isoformat()
        if due is None and not entity:
            raise BookError("when")
        row = {
            "thing": thing,
            "name": _text(raw.get("name"), need=True),
            "every": int(every) if every else None,
            "unit": unit,
            "next": due,
            "entity": entity,
            "limit": limit,
            "above": bool(raw.get("above")),
            "needs": _text(raw.get("needs"), 120),
            "note": str(raw.get("note") or "").strip()[:1000],
            "closed": bool(old.get("closed")) and due == old.get("next"),
            "history": old.get("history", []),
            "since": old.get("since") if entity == old.get("entity") else None,
            "muted": bool(old.get("muted")) and entity == old.get("entity"),
            "kept": None,
            "told": old.get("told") if due == old.get("next") else None,
        }
        key = key or new_id()
        self.tasks[key] = row
        return key

    def _task(self, key: str) -> dict[str, Any]:
        if key not in self.tasks:
            raise BookError("gone")
        return self.tasks[key]

    def remove_task(self, key: str) -> None:
        self._task(key)
        del self.tasks[key]

    def done(
        self, key: str, today: date, cost: Any = None, note: Any = "", day: Any = None
    ) -> None:
        """Opgaven er lavet. Næste gang regnes fra den dag, den blev lavet."""
        task = self._task(key)
        if task["closed"]:
            raise BookError("closed")
        on = date.fromisoformat(_day(day) or today.isoformat())
        if on > today:
            raise BookError("date")
        price = _number(cost, 10_000_000)
        before = {k: task[k] for k in ("next", "since", "muted", "told", "kept")}
        row = {"day": on.isoformat(), "cost": price, "note": _text(note, 300), "before": before}
        task["history"] = [*task["history"], row][-MAX_HISTORY:]
        if task["every"]:
            task["next"] = add(on, task["every"], task["unit"]).isoformat()
        elif not task["entity"]:
            task["closed"] = True
        else:
            task["next"] = None
        # Føleren skal først tilbage til det normale, før den kan bede om det igen
        over = before["since"] is not None or before["muted"]
        task.update(since=None, told=None, kept=None, muted=bool(task["entity"]) and over)

    def undo(self, key: str) -> None:
        """Den seneste gang var en fejl: alt bliver, som det var."""
        task = self._task(key)
        if not task["history"]:
            raise BookError("history")
        last = task["history"][-1]
        task["history"] = task["history"][:-1]
        task.update(last["before"], closed=False)

    def later(self, key: str, today: date, days: int = 7) -> None:
        task = self._task(key)
        if task["closed"]:
            raise BookError("closed")
        if not 1 <= days <= 365:
            raise BookError("number")
        if task["since"]:  # føleren bad om det, så den rigtige dato skal huskes imens
            task.update(kept={"next": task["next"]}, muted=True, since=None)
        task.update(next=(today + timedelta(days=days)).isoformat(), told=None)

    def feel(self, key: str, value: float | None, today: date) -> bool:
        """Ny måling fra opgavens føler. Sandt, hvis noget blev ændret."""
        task = self.tasks[key]
        if value is None or task["limit"] is None or task["closed"]:
            return False
        over = value >= task["limit"] if task["above"] else value <= task["limit"]
        before = (task["muted"], task["since"])
        if not over:
            if task["kept"]:  # det løste sig, mens opgaven var udsat
                task.update(next=task["kept"]["next"], kept=None)
            task.update(muted=False, since=None)
        elif not task["muted"] and not task["since"]:
            task["since"] = today.isoformat()
        return before != (task["muted"], task["since"])

    def due(self, key: str) -> date | None:
        """Dagen, opgaven skal laves: datoen eller den dag, føleren sagde til."""
        task = self.tasks[key]
        if task["closed"]:
            return None
        days = [d for d in (task["next"], task["since"]) if d]
        return date.fromisoformat(min(days)) if days else None

    def title(self, key: str) -> str:
        task = self.tasks[key]
        thing = self.things.get(task["thing"])
        return f"{thing['name']}: {task['name']}" if thing else task["name"]

    def waiting(self, today: date) -> list[str]:
        """Opgaver, der skal laves nu. Den ældste først."""
        days = {k: d for k in self.tasks if (d := self.due(k)) and d <= today}
        return sorted(days, key=lambda k: (days[k], self.title(k)))

    # --- beskeder --------------------------------------------------------------------------

    def news(self, today: date) -> tuple[list[str], list[tuple[str, str]]]:
        """Opgaver og garantier, der skal sendes besked om nu. De huskes som sendt."""
        tasks = []
        for key in self.waiting(today):
            told = self.tasks[key]["told"]
            if not told or (today - date.fromisoformat(told)).days >= REMIND_EVERY:
                self.tasks[key]["told"] = today.isoformat()
                tasks.append(key)
        ending = []
        for key, thing in self.things.items():
            for what, ends in self.ends(key).items():
                if what in thing["warned"] or not ends:
                    continue
                if 0 <= (ends - today).days <= WARRANTY_NOTICE:
                    thing["warned"] = [*thing["warned"], what]
                    ending.append((key, what))
        return tasks, ending

    def set_settings(self, raw: Mapping[str, Any]) -> None:
        new = dict(self.settings)
        if "phones" in raw:
            if not isinstance(raw["phones"], list):
                raise BookError("phones")
            new["phones"] = [str(p)[:100] for p in raw["phones"]][:20]
        if "hour" in raw:
            hour = _number(raw["hour"], 23)
            if hour is None:
                raise BookError("number")
            new["hour"] = int(hour)
        if "list" in raw:
            new["list"] = _text(raw["list"], 255)
        if "ai" in raw:
            new["ai"] = _text(raw["ai"], 255)
        self.settings = new

    def spent(self, year: int) -> float:
        """Det, service og reparationer har kostet i år."""
        rows: Iterable[dict[str, Any]] = (h for t in self.tasks.values() for h in t["history"])
        return round(sum(h["cost"] or 0 for h in rows if h["day"].startswith(f"{year}-")), 2)

    def public(self, today: date) -> dict[str, Any]:
        """Til skærmen, med alt det regnet ud, som den skal vise."""
        things = []
        for key, thing in self.things.items():
            ends = self.ends(key)
            things.append(
                {
                    **{k: v for k, v in thing.items() if k != "warned"},
                    "id": key,
                    "guess": self.cover(thing)["guess"],
                    "ends": {k: d.isoformat() if d else None for k, d in ends.items()},
                    "left": {k: (d - today).days if d else None for k, d in ends.items()},
                }
            )
        tasks = []
        for key, task in self.tasks.items():
            due = self.due(key)
            tasks.append(
                {
                    **{k: v for k, v in task.items() if k not in ("told", "muted", "kept")},
                    "history": [
                        {k: v for k, v in h.items() if k != "before"} for h in task["history"]
                    ],
                    "id": key,
                    "title": self.title(key),
                    "due": due.isoformat() if due else None,
                    "days": (due - today).days if due else None,
                }
            )
        return {
            "things": sorted(things, key=lambda t: t["name"].casefold()),
            "tasks": sorted(tasks, key=lambda t: (t["due"] or "9999", t["title"].casefold())),
            "settings": self.settings,
            "spent": self.spent(today.year),
            "today": today.isoformat(),
        }
