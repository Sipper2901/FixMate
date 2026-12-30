"""Bilen og malingen."""

import json
from datetime import date, timedelta

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.fixmate.book import Book, BookError
from custom_components.fixmate.const import DOMAIN
from custom_components.fixmate.fields import add

DAY = date(2026, 12, 30)


def _fill(book: Book, car: str, day: str, km: float, amount=None, cost=None) -> str:
    return book.add_fuel(car, {"day": day, "km": km, "amount": amount, "cost": cost}, DAY)


def test_prisen_pr_kilometer() -> None:
    book = Book()
    thing = book.save_thing({"name": "Skoda", "kind": "car"})
    task = book.save_task({"name": "Service", "thing": thing, "next": "2026-06-01"}, DAY)
    car = book.save_car({"name": "Skoda", "plate": "ab 12 345", "thing": thing})
    assert book.cars[car]["plate"] == "AB 12 345" and book.drive(car)["km"] is None
    _fill(book, car, "2026-05-01", 10_000, 50, 700)  # kun begyndelsen
    assert book.drive(car)["per_km"] is None
    last = _fill(book, car, "2026-07-01", 11_000, "45,0", 600)
    _fill(book, car, "2026-06-01", "10500", 20, 250)
    book.done(task, date(2026, 6, 1), cost=150)
    seen = book.drive(car)
    assert (seen["driven"], seen["per_km"], seen["per_100"]) == (1000, 1.0, 6.5)
    for bad in (("2026-06-15", 12_000), ("2027-01-01", 12_000), ("2026-08-01", 9), ("", 1)):
        with pytest.raises(BookError):
            _fill(book, car, *bad)
    with pytest.raises(BookError, match="km"):
        _fill(book, car, "2026-08-01", "")
    book.remove_fuel(car, last)
    assert book.drive(car)["km"] == 10_500
    book.remove_thing(thing)
    assert book.cars[car]["thing"] == ""
    assert Book.restore(json.loads(json.dumps(book.dump())), "DK", DAY).cars == book.cars


def test_synet_siges_to_gange() -> None:
    book = Book()
    car = book.save_car({"name": "Skoda", "check": (DAY + timedelta(days=31)).isoformat()})
    told = [n for n in range(40) if book.car_news(DAY + timedelta(days=n))]
    assert told == [1, 24]
    book.checked(car, date(2028, 2, 29))
    assert book.cars[car]["check"] == "2030-02-28" and book.cars[car]["told"] is None


def test_kun_det_rigtige_og_backup() -> None:
    book = Book()
    book.save_paint({"room": "Stue", "code": "S 0502-Y", "color": "#FFEEDD", "left": "1,5"})
    book.save_car({"name": "Skoda", "fuel": "damp"})
    assert next(iter(book.cars.values()))["fuel"] == "petrol"
    for call, bad in (
        (book.save_paint, {}),
        (book.save_paint, {"room": "x", "id": "y"}),
        (book.save_car, {"name": "x", "every": 0}),
        (book.save_car, {"name": "x", "check": "snart"}),
    ):
        with pytest.raises(BookError):
            call(bad)
    other = Book()
    other.add_missing(book)
    assert other.paints == book.paints and other.cars == book.cars
    data = json.loads(json.dumps(book.dump()))
    data["cars"][next(iter(data["cars"]))]["fuels"] = [{"id": "x", "day": "2026-01-01", "km": 1}]
    with pytest.raises(BookError, match="backup"):
        Book.restore(data, "DK", DAY)


async def test_besked_kalender_og_knap(hass, hass_storage, hass_ws_client) -> None:
    entry = MockConfigEntry(domain=DOMAIN, title="FixMate")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    mate, sent = entry.runtime_data, async_mock_service(hass, "notify", "mobile_app_a")
    mate.book.set_settings({"phones": ["mobile_app_a"]})
    client = await hass_ws_client()
    soon = (mate.today + timedelta(days=5)).isoformat()

    async def do(action, **data):
        await client.send_json_auto_id({"type": "fixmate/do", "action": action, "data": data})
        return (await client.receive_json())["result"]

    key = (await do("car", car={"name": "Skoda", "check": soon}))["id"]
    await do("paint", paint={"room": "Stue", "brand": "Dekso"})
    await mate.remind()
    await hass.async_block_till_done()
    assert "Skoda" in sent[0].data["title"]
    assert [r["icon"] for r in mate.for_today()] == ["🚗"] and mate.week()[0]["day"] == soon
    assert {"🚗", "🎨"} <= {r["icon"] for r in mate.find()}
    action = sent[0].data["data"]["actions"][0]["action"]
    for _ in range(2):  # det andet tryk er på en gammel besked
        hass.bus.async_fire("mobile_app_notification_action", {"action": action})
        await hass.async_block_till_done()
    assert mate.book.cars[key]["check"] == add(mate.today, 2, "years").isoformat()
    fuel = await do("fuel", car=key, fuel={"day": mate.today.isoformat(), "km": 5})
    undo = await do("remove_fuel", car=key, id=fuel["id"])
    assert not mate.book.cars[key]["fuels"]
    assert await mate.undo(undo["undo"]) and mate.book.cars[key]["fuels"]
