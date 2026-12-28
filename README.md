# FixMate

🇬🇧 [Read this in English](README.en.md)

[![Release](https://img.shields.io/github/v/release/Sipper2901/FixMate)](https://github.com/Sipper2901/FixMate/releases)

**Husets servicebog i Home Assistant.** FixMate husker filterskift, service, garantier og kvitteringer og siger til, når noget skal laves.

<img src="docs/overblik.png" width="260" alt="Overblik over opgaver"> <img src="docs/ting.png" width="260" alt="En emhætte med opgaver og kvittering"> <img src="docs/ny.png" width="260" alt="En ny ting med forslag til opgaver">

## Hvad den kan

- 🧰 **Alt i hjemmet ét sted.** Tilføj selv, eller vælg blandt de enheder, Home Assistant allerede kender.
- 💡 **Forslag til opgaver** til 19 slags ting, fx emhætte, røgalarm, vaskemaskine, varmepumpe, bil og 3D-printer.
- 🔔 **Besked på telefonen**, når en opgave skal laves, og igen efter en uge. Tryk *Lavet* eller *Om en uge* i beskeden.
- 📟 **Følere kan sige til.** Få en opgave, når fx filteret er under 10 %.
- 🛡️ **Garantier.** Du får besked 30 dage før, de udløber.
- 🧾 **Kvitteringer og manualer** som billede eller PDF på hver ting.
- 📖 **Historik og pris**, så du kan se, hvad service har kostet i år.
- 🛒 **Skal bruge.** Sæt filteret på din indkøbsliste med ét tryk.
- 📅 Opgaverne er også en **kalender**, en **huskeliste** og et **kort** i Home Assistant.

## Installation

1. Åbn Marketplace (tidligere HACS) i Home Assistant, tryk på de tre prikker, og vælg **Brugerdefinerede repositories**.
2. Tilføj `https://github.com/Sipper2901/FixMate` som **Integration**, hent FixMate, og genstart. Kræver Home Assistant 2026.2 eller nyere.
3. Gå til **Indstillinger → Enheder og tjenester → Tilføj integration**, og vælg **FixMate**.
4. Åbn **FixMate** i menuen, og vælg telefoner under tandhjulet. Tryk *Send en test*.

## Handlinger

| Handling | Hvad den gør |
|---|---|
| `fixmate.mark_done` | Opgaven er lavet. `task` er navnet, fx *Emhætte: Vask fedtfilter*. Valgfrit `cost` og `note` |
| `fixmate.postpone` | Udsætter opgaven i `days` dage |
| `fixmate.get_tasks` | Svarer med de opgaver, der skal laves. `days` er, hvor langt frem der kigges |

Hændelsen `fixmate_task_done` sendes, hver gang en opgave er lavet.

## Godt at vide

- **Forslagene er tommelfingerregler.** Følg altid manualen, især til røgalarmer, varmeanlæg og biler.
- **Alt bliver i dit hjem.** FixMate bruger ingen sky og ingen konto. Kvitteringerne ligger i mappen `fixmate` ved siden af din opsætning og er med i Home Assistants sikkerhedskopi.
- Alle, der kan logge ind i Home Assistant, kan se og rette servicebogen, også kvitteringerne.
- Fjerner du integrationen, bliver servicebogen og filerne liggende, så de er der igen, hvis du sætter den op på ny.
- En fil må fylde 10 MB, og der er plads til 10 filer pr. ting.
- FixMate siger det, du har skrevet. Den ved ikke selv, om et filter er beskidt, medmindre en føler måler det.
