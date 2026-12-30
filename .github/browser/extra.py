"""Udlån, håndværkere og brevet til butikken, som man selv ville. Med SHOTS=mappe gemmes skærme."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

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

    await page.goto(f"{base}/fixmate?thing={thing}", timeout=90000)
    await box.locator("[data-act=new-task]").click(timeout=60000)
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
    assert not bad, bad
    await page.close()
    print("Udlån, håndværkere og brevet virker", flush=True)
