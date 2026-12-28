# FixMate

🇩🇰 [Læs på dansk](README.md)

[![Release](https://img.shields.io/github/v/release/Sipper2901/FixMate)](https://github.com/Sipper2901/FixMate/releases)

**Your home's service log in Home Assistant.** FixMate remembers filter changes, service, warranties and receipts, and tells you when something is due.

<img src="docs/overblik.png" width="260" alt="Overview of tasks"> <img src="docs/ting.png" width="260" alt="A cooker hood with tasks and a receipt"> <img src="docs/ny.png" width="260" alt="A new thing with suggested tasks">

## Features

- 🧰 **Everything in your home in one place.** Add it yourself, or pick from the devices Home Assistant already knows.
- 💡 **Suggested tasks** for 19 kinds of things, such as cooker hoods, smoke alarms, washing machines, heat pumps, cars and 3D printers.
- 🔔 **A message on your phone** when a task is due, and again after a week. Tap *Done* or *In a week* in the message.
- 📟 **Sensors can speak up.** Get a task when e.g. the filter is below 10%.
- 🛡️ **Warranties.** You are told 30 days before they end.
- 🧾 **Receipts and manuals** as a picture or PDF on each thing.
- 📖 **History and cost**, so you can see what service has cost this year.
- 🛒 **Needs.** Put the filter on your shopping list with one tap.
- 📅 The tasks are also a **calendar**, a **to-do list** and a **card** in Home Assistant.

## Installation

1. Open Marketplace (formerly HACS) in Home Assistant, tap the three dots and choose **Custom repositories**.
2. Add `https://github.com/Sipper2901/FixMate` as an **Integration**, download FixMate and restart. Requires Home Assistant 2026.2 or later.
3. Go to **Settings → Devices & services → Add integration** and choose **FixMate**.
4. Open **FixMate** in the menu and choose phones under the cog. Tap *Send a test*.

## Actions

| Action | What it does |
|---|---|
| `fixmate.mark_done` | The task is done. `task` is the name, e.g. *Hood: Wash the grease filter*. Optional `cost` and `note` |
| `fixmate.postpone` | Postpones the task by `days` days |
| `fixmate.get_tasks` | Answers with the tasks that are due. `days` is how far ahead to look |

The event `fixmate_task_done` is sent every time a task is done.

## Good to know

- **The suggestions are rules of thumb.** Always follow the manual, especially for smoke alarms, heating and cars.
- **Everything stays in your home.** FixMate uses no cloud and no account. Receipts are kept in the folder `fixmate` next to your configuration and are part of Home Assistant's backup.
- Anyone who can sign in to Home Assistant can see and edit the service log, including the receipts.
- If you remove the integration, the service log and files stay, so they are there again if you set it up anew.
- A file can be 10 MB, and there is room for 10 files per thing.
- FixMate tells you what you have written. It doesn't know whether a filter is dirty unless a sensor measures it.
