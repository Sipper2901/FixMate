"""Husets servicebog: ting, opgaver, garantier og historik. Kender ikke til Home Assistant."""

from __future__ import annotations

import calendar
import math
import uuid
from collections.abc import Iterable, Mapping
from copy import deepcopy
from datetime import date, timedelta
from typing import Any

MAX_THINGS, MAX_TASKS, MAX_HISTORY, MAX_FILES = 500, 1000, 100, 10
REMIND_EVERY = 7  # dage mellem beskeder om den samme opgave
WARRANTY_NOTICE = 30  # dage før garantien udløber
UNITS = ("days", "weeks", "months", "years")
KINDS = (
    "other", "washer", "dryer", "dishwasher", "fridge", "oven", "hood", "coffee", "vacuum",
    "ventilation", "heatpump", "heating", "smoke", "bathroom", "roof", "garden", "car", "bike",
    "computer", "printer3d",
)  # fmt: skip
SETTINGS: dict[str, Any] = {"phones": [], "hour": 17, "list": ""}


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


class Book:
    """Al data som almindelige ordbøger, så den kan gemmes direkte."""

    def __init__(self, data: Mapping[str, Any] | None = None) -> None:
        data = deepcopy(dict(data or {}))
        self.things: dict[str, dict[str, Any]] = data.get("things") or {}
        self.tasks: dict[str, dict[str, Any]] = data.get("tasks") or {}
        self.settings: dict[str, Any] = {**SETTINGS, **(data.get("settings") or {})}

    def dump(self) -> dict[str, Any]:
        return {"things": self.things, "tasks": self.tasks, "settings": self.settings}

    # --- ting ------------------------------------------------------------------------------

    def save_thing(self, raw: Mapping[str, Any]) -> str:
        key = str(raw.get("id") or "")
        if key and key not in self.things:
            raise BookError("gone")
        if not key and len(self.things) >= MAX_THINGS:
            raise BookError("full")
        old = self.things.get(key, {})
        warranty = _number(raw.get("warranty"), 600)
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
            "warranty": int(warranty) if warranty else None,  # måneder
            "note": str(raw.get("note") or "").strip()[:1000],
            "device": _text(raw.get("device"), 100) or old.get("device", ""),
            "files": old.get("files", []),
        }
        # En ny dato for garantien giver en ny besked
        same = all(row[k] == old.get(k) for k in ("bought", "warranty"))
        row["warned"] = bool(old.get("warned")) and same
        key = key or new_id()
        self.things[key] = row
        return key

    def remove_thing(self, key: str) -> list[str]:
        """Fjern tingen og dens opgaver. Svarer med de filer, der skal slettes."""
        thing = self.things.pop(key, None)
        if thing is None:
            raise BookError("gone")
        self.tasks = {k: t for k, t in self.tasks.items() if t["thing"] != key}
        return [f["id"] for f in thing["files"]]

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
        return next(
            (f for t in self.things.values() for f in t["files"] if f["id"] == file_id), None
        )

    def remove_file(self, file_id: str) -> None:
        for thing in self.things.values():
            thing["files"] = [f for f in thing["files"] if f["id"] != file_id]

    def warranty_ends(self, key: str) -> date | None:
        thing = self.things[key]
        if not thing["bought"] or not thing["warranty"]:
            return None
        return add(date.fromisoformat(thing["bought"]), thing["warranty"], "months")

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

    def news(self, today: date) -> tuple[list[str], list[str]]:
        """Opgaver og garantier, der skal sendes besked om nu. De huskes som sendt."""
        tasks = []
        for key in self.waiting(today):
            told = self.tasks[key]["told"]
            if not told or (today - date.fromisoformat(told)).days >= REMIND_EVERY:
                self.tasks[key]["told"] = today.isoformat()
                tasks.append(key)
        ending = []
        for key, thing in self.things.items():
            ends = self.warranty_ends(key)
            if ends and not thing["warned"] and 0 <= (ends - today).days <= WARRANTY_NOTICE:
                thing["warned"] = True
                ending.append(key)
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
        self.settings = new

    def spent(self, year: int) -> float:
        """Det, service og reparationer har kostet i år."""
        rows: Iterable[dict[str, Any]] = (h for t in self.tasks.values() for h in t["history"])
        return round(sum(h["cost"] or 0 for h in rows if h["day"].startswith(f"{year}-")), 2)

    def public(self, today: date) -> dict[str, Any]:
        """Til skærmen, med alt det regnet ud, som den skal vise."""
        things = []
        for key, thing in self.things.items():
            ends = self.warranty_ends(key)
            things.append(
                {
                    **thing,
                    "id": key,
                    "ends": ends.isoformat() if ends else None,
                    "left": (ends - today).days if ends else None,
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
