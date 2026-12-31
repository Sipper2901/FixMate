"""Udlån, håndværkere og brevet til butikken, som man selv ville. Med SHOTS=mappe gemmes skærme."""

from __future__ import annotations

import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import __main__ as main

# I stedet for at printe huskes det, der står på papiret. Vinduet er her i siden selv
PAPER = """() => { window.open = () => {
  const frame = document.body.appendChild(document.createElement("iframe"));
  const page = frame.contentWindow;
  page.print = () => { window.printed = page.document.body.innerText; };
  return page; }; }"""


async def run(first: Any, house: Any, base: str) -> None:
    bad: list[str] = []
    page = await main.new_page(first.context.browser, house, 390, "udlån", bad, [])
    box = page.locator("dialog[open]")

    async def do(action: str, **data: Any) -> Any:
        return await house.ask({"type": "fixmate/do", "action": action, "data": data})

    async def shot(name: str) -> None:
        if folder := os.environ.get("SHOTS"):
            await page.wait_for_timeout(400)
            await page.screenshot(path=f"{folder}/fix-{name}.png")

    drill = {"name": "Boremaskine", "kind": "tool", "brand": "Bosch", "model": "GSR 18",
             "serial": "FD12", "shop": "Bauhaus", "bought": "2026-01-10"}  # fmt: skip
    thing = (await do("thing", thing=drill))["id"]

    await page.goto(f"{base}/fixmate?crafts=1", timeout=90000)
    await box.locator("[data-act=craft]").first.click(timeout=60000)
    await box.locator("[name=name]").fill("Bo Hansen")
    await box.locator("[name=trade]").fill("VVS")
    await box.locator("[name=phone]").fill("ring")
    await box.locator(".btn.go").click()
    await (
        box.locator(".err", has_text="nummer")
        .or_(box.locator(".err", has_text="number"))
        .wait_for()
    )
    await box.locator("[name=phone]").fill("+45 12 34 56 78")
    await box.locator(".btn.go").click()
    call = box.locator("a[href='tel:+4512345678']")
    await call.wait_for()
    await shot("haandvaerkere")

    # Et abonnement, der snart skal siges op, og et gavekort, der bliver brugt af
    soon = (datetime.now(ZoneInfo("Europe/Copenhagen")).date() + timedelta(days=20)).isoformat()
    await page.goto(f"{base}/fixmate?contracts=1", timeout=90000)
    await box.locator("[data-act=contract]").first.click(timeout=60000)
    await box.locator("[name=name]").fill("Mobil <b>")
    await box.locator("[name=price]").fill("199")
    await box.locator("[name=renew]").select_option("year")
    await box.locator(".btn.go").click()
    await (
        box.locator(".err", has_text="perioden")
        .or_(box.locator(".err", has_text="period"))
        .wait_for()
    )
    await box.locator("[name=until]").fill(soon)
    await box.locator("[name=notice]").fill("14")
    await shot("abonnement")
    await box.locator(".btn.go").click()
    keep = box.locator("[data-act=keep]")
    await keep.wait_for()
    await shot("abonnementer")
    await keep.click()
    await keep.wait_for(state="detached")
    await page.goto(f"{base}/fixmate?cards=1", timeout=90000)
    await box.locator("[data-act=card]").first.click(timeout=60000)
    await box.locator("[name=name]").fill("Imerco")
    await box.locator("[name=left]").fill("500")
    await box.locator("[name=until]").fill(soon)
    await box.locator("[name=code]").fill("1234-5678")
    await box.locator(".btn.go").click()
    await box.locator("[data-act=use-card]").click()
    await box.locator("summary").click()
    await box.get_by_text("1234-5678").wait_for()
    await box.locator("[name=cost]").fill("120,50")
    await box.locator(".btn.go").click()
    await box.get_by_text("379,50").first.wait_for()
    await shot("gavekort")
    await box.locator("[data-act=close]").click()
    await page.locator("#main [data-act=use-card]").wait_for()
    await shot("husk-ogsaa")

    # Bilen: synet, to tankninger og prisen pr. kilometer. Og malingen i stuen
    await page.goto(f"{base}/fixmate?cars=1", timeout=90000)
    await box.locator("[data-act=edit-car]").click(timeout=60000)
    await box.locator("[name=name]").fill("Skoda <b>")
    await box.locator("[name=plate]").fill("ab 12 345")
    await box.locator("[name=check]").fill(soon)
    await box.locator("[name=tyres]").select_option("summer")
    await box.locator("[name=store]").fill("Kælderen <b>")
    await box.locator(".btn.go").click()
    for km, cost in (("10000", "600"), ("10.500", "x"), ("10500", "750")):
        if not await box.locator("[name=km]").count():
            await box.locator("[data-act=fuel]").click()
        await box.locator("[name=km]").fill(km)
        await box.locator("[name=amount]").fill("30")
        await box.locator("[name=cost]").fill(cost)
        await box.locator(".btn.go").click()
        if cost == "x":
            await box.locator(".err:not(:empty)").wait_for()
        else:
            await box.locator("[data-act=remove_fuel]").first.wait_for()
    await box.locator(".facts", has_text="1,50").wait_for()
    await box.locator("[data-act=swap]").click()
    await box.get_by_text("De ligger her: Kælderen <b>").wait_for()
    await box.locator("[name=tread]").fill("2,5")
    await shot("skift-hjul")
    await box.locator(".btn.go").click()
    await box.get_by_text("2,5 mm · snart slidt").wait_for()
    await shot("bil")
    await page.goto(f"{base}/fixmate?paints=1", timeout=90000)
    await box.locator("[data-act=paint]").click(timeout=60000)
    await box.locator("[name=room]").fill("Stue <b>")
    await box.locator("[name=code]").fill("S 0502-Y")
    await box.locator("[name=color]").evaluate(
        "(el) => { el.value = '#ddeecc'; el.dispatchEvent(new Event('input')); }"
    )
    await box.locator(".btn.go").click()
    await box.get_by_text("S 0502-Y").wait_for()
    await shot("maling")
    await box.locator("[data-act=close]").click()
    await page.locator("#main [data-act=checked]").wait_for()

    await page.goto(f"{base}/fixmate?thing={thing}", timeout=90000)
    await box.locator("[data-act=pay-off]").click(timeout=60000)
    await box.get_by_text("Den er stadig dækket").wait_for()  # reklamationsretten løber endnu
    await box.locator("[name=repair]").fill("x")
    await box.locator("[name=fresh]").fill("5.000")
    await box.locator(".btn.go").click()
    await box.locator(".err:not(:empty)").wait_for()
    await box.locator("[name=repair]").fill("500")
    await box.locator(".btn.go").click()
    await box.locator("#answer", has_text="Reparation:").wait_for()
    await shot("reparere")
    await box.locator("form [data-act=thing]").click()
    await box.locator("[data-act=new-task]").click()
    await box.locator("[name=name]").fill("Ny patron")
    await box.locator("[name=next]").fill("2026-02-01")
    await box.locator("[name=craft]").select_option(index=1)
    await box.locator(".btn.go").click()
    await call.wait_for()
    await box.locator("[data-act=lend]").click()
    await box.locator("[name=to]").fill("Ida <b>")
    await box.locator(".btn.go").click()
    home = box.locator("[data-act=home]")
    await home.wait_for()
    await shot("udlaant")
    await home.click()
    await home.wait_for(state="detached")

    await box.locator("[data-act=complain]").click()
    letter = box.locator("#letter")
    await box.locator("[name=fault]").fill("Den starter ikke")
    text = await letter.input_value()
    assert "Den starter ikke" in text and "FD12" in text and "Bauhaus" in text, text
    await box.locator("[name=lang]").select_option("1")
    assert "The serial number is FD12" in await letter.input_value()
    await box.locator("[name=lang]").select_option("0")
    await box.locator("#follow").click()
    await page.locator("#toast:popover-open").wait_for()  # over vinduet, ikke bag det
    await shot("brev")

    # Hvad huset koster, også et år tilbage
    await page.goto(f"{base}/fixmate", timeout=90000)
    await page.locator("[data-act=done]").first.click(timeout=60000)
    await box.locator("[name=cost]").fill("250")
    await box.locator(".btn.go").click()
    await box.wait_for(state="hidden")
    await page.goto(f"{base}/fixmate?costs=1", timeout=90000)
    bars = box.locator(".months i")
    await bars.first.wait_for(state="attached", timeout=60000)
    high = await bars.evaluate_all("rows => Math.max(...rows.map((x) => x.offsetHeight))")
    assert high > 60, high
    await shot("koster")
    back = box.locator("[data-act=costs]").first
    if await back.is_enabled():
        previous = datetime.now(ZoneInfo("Europe/Copenhagen")).year - 1
        await back.click()
        await box.locator("h3", has_text=str(previous)).wait_for()

    # Listen til forsikringen: som fil og på papir
    await page.goto(f"{base}/fixmate", timeout=90000)
    await page.locator("[data-act=tab][data-id=things]").click(timeout=60000)
    await page.locator("[data-act=insure]").click()
    assert "4.999" in await box.locator("#sum").inner_text()
    await shot("forsikring")
    async with page.expect_download() as wait:
        await box.locator("#csv").click()
    text = Path(await (await wait.value).path()).read_text(encoding="utf-8-sig")
    assert '"Boremaskine";"Bosch";"GSR 18";"FD12"' in text and ";4999;" in text, text
    await page.evaluate(PAPER)
    await box.locator("button.go").click()
    await page.wait_for_function("window.printed")
    paper = await page.evaluate("window.printed")
    assert "Boremaskine" in paper and "FD12" in paper and "4.999" in paper, paper
    # Servicehæftet til den, der køber den
    await page.goto(f"{base}/fixmate", timeout=90000)
    await page.locator("[data-act=tab][data-id=things]").click(timeout=60000)
    drill = page.locator("[data-act=thing]", has_text="Boremaskine").first
    await drill.click()
    await box.locator("[data-act=done]").first.click()
    await box.locator("[name=note]").fill("Skiftet selv")
    await box.locator(".btn.go").click()
    await box.wait_for(state="hidden")
    await drill.click()
    await box.locator("[data-act=service]").click()
    await box.locator("[name=words]").fill("Passet godt <b>")
    await shot("servicehaefte")
    await page.evaluate(PAPER)
    await box.locator("button.go").click()
    await page.wait_for_function("window.printed")
    paper = await page.evaluate("window.printed")
    assert (
        "Boremaskine" in paper
        and "FD12" in paper
        and "Passet godt <b>" in paper
        and "Skiftet selv" in paper
    ), paper
    # Er siden forladt, når svaret kommer, må en besked eller et vindue ikke give en fejl
    await page.evaluate("""() => {
        const el = document.createElement("fixmate-card");
        const find = (root) => [...root.querySelectorAll("*")].flatMap((x) =>
            [x, ...(x.shadowRoot ? find(x.shadowRoot) : [])]);
        el._hass = find(document).find((x) => x.localName === "fixmate-panel")._hass;
        el.toast("x"); el.open("<p>x</p>");
    }""")
    assert not bad, bad
    await page.close()
    print("Udlån, håndværkere og brevet virker", flush=True)
