"""Servicebogen uden Home Assistant."""

from datetime import date, timedelta

import pytest

from custom_components.fixmate.book import Book, BookError, add

DAY = date(2026, 1, 31)


def test_datoer() -> None:
    assert add(DAY, 1, "months") == date(2026, 2, 28)
    assert add(date(2024, 2, 29), 1, "years") == date(2025, 2, 28)
    assert add(DAY, 14, "months") == date(2027, 3, 31)
    assert add(DAY, 2, "weeks") == date(2026, 2, 14)


def test_lavet_regner_fra_dagen_og_kan_fortrydes() -> None:
    book = Book()
    key = book.save_task({"name": "Rens filter", "every": 2}, DAY)
    assert book.due(key) == date(2026, 3, 31)
    late = date(2026, 4, 10)
    assert book.waiting(late) == [key]
    book.done(key, late, "125,50", "mig", "2026-04-08")
    assert book.due(key) == date(2026, 6, 8) and book.spent(2026) == 125.5
    with pytest.raises(BookError, match="date"):
        book.done(key, late, day="2026-04-11")
    book.undo(key)
    assert book.due(key) == date(2026, 3, 31) and book.spent(2026) == 0
    with pytest.raises(BookError, match="history"):
        book.undo(key)


def test_en_gang_er_faerdig_bagefter() -> None:
    book = Book()
    key = book.save_task({"name": "Mal hegn", "next": "2026-02-01"}, DAY)
    book.done(key, DAY)
    assert book.due(key) is None and book.tasks[key]["closed"]
    with pytest.raises(BookError, match="closed"):
        book.done(key, DAY)
    book.undo(key)
    assert book.due(key) == date(2026, 2, 1)
    book.done(key, DAY)
    # En ny dato åbner den igen
    book.save_task({"id": key, "name": "Mal hegn", "next": "2027-02-01"}, DAY)
    assert book.due(key) == date(2027, 2, 1)


def test_foeler_siger_til_en_gang_og_skal_ned_igen() -> None:
    book = Book()
    key = book.save_task({"name": "Filter", "entity": "sensor.f", "limit": 10}, DAY)
    assert book.due(key) is None and not book.feel(key, 50, DAY)
    assert book.feel(key, 10, DAY) and book.due(key) == DAY
    assert not book.feel(key, None, DAY)
    book.done(key, DAY)
    assert not book.feel(key, 9, DAY) and book.due(key) is None  # måleren er ikke nulstillet endnu
    assert book.feel(key, 100, DAY) and book.feel(key, 5, DAY) and book.due(key) == DAY


def test_udsat_foeler_der_loeser_sig_selv() -> None:
    book = Book()
    raw = {"name": "Filter", "entity": "sensor.f", "limit": 80, "above": True, "every": 6}
    key = book.save_task(raw, DAY)
    usual = book.due(key)
    book.feel(key, 90, DAY)
    book.later(key, DAY)
    assert book.due(key) == DAY + timedelta(days=7) and not book.feel(key, 90, DAY)
    assert book.feel(key, 20, DAY) and book.due(key) == usual


def test_beskeder_kommer_igen_efter_en_uge() -> None:
    book = Book()
    thing = book.save_thing({"name": "Ovn", "bought": "2024-02-20", "warranty": "24"})
    key = book.save_task({"name": "Rens", "every": 1, "thing": thing, "next": "2026-01-31"}, DAY)
    assert book.news(DAY) == ([key], [thing])
    assert book.news(DAY + timedelta(days=6)) == ([], [])
    assert book.news(DAY + timedelta(days=7)) == ([key], [])
    # En ny garanti giver en ny besked, men en rettet note gør ikke
    book.save_thing({**book.things[thing], "id": thing, "note": "x"})
    assert book.things[thing]["warned"]
    book.save_thing({**book.things[thing], "id": thing, "warranty": 60})
    assert not book.things[thing]["warned"]


@pytest.mark.parametrize(
    ("raw", "code"),
    [
        ({"name": " "}, "when"),
        ({"name": "", "every": 1}, "name"),
        ({"name": "x"}, "when"),
        ({"name": "x", "every": "1.5"}, "number"),
        ({"name": "x", "every": "nan"}, "number"),
        ({"name": "x", "every": 1, "thing": "nej"}, "gone"),
        ({"name": "x", "next": "i morgen"}, "date"),
        ({"name": "x", "entity": "sensor.x"}, "limit"),
        ({"name": "x", "every": 9999, "unit": "years"}, "number"),
    ],
)
def test_forkert_opgave(raw, code) -> None:
    book = Book()
    with pytest.raises(BookError, match=code):
        book.save_task(raw, DAY)
    assert not book.tasks


def test_ting_tager_opgaver_og_filer_med() -> None:
    book = Book()
    thing = book.save_thing({"name": "Ovn"})
    book.save_task({"name": "Rens", "every": 1, "thing": thing}, DAY)
    keep = book.save_task({"name": "Andet", "every": 1}, DAY)
    file = book.add_file(thing, "bon.jpg", "image/jpeg")
    copy = Book(book.dump())
    assert copy.remove_thing(thing) == [file] and list(copy.tasks) == [keep]
    assert book.file(file) and len(book.tasks) == 2  # kopien deler ikke data
    for n in range(9):
        book.add_file(thing, str(n), "image/png")
    with pytest.raises(BookError, match="files"):
        book.add_file(thing, "for mange", "image/png")
