# agent-coreltool

Lokální asistovaný workflow pro přípravu výrobních podkladů štítků v CorelDRAW 2024 na Windows. Projekt je ve fázi dokumentační přípravy; níže uvedená první slice je návrh, nikoli hotová funkce.

## Kde hledat

- [AGENTS.md](AGENTS.md) – pracovní pravidla a rozhodovací hranice pro agenty; [Copilot instrukce](.github/copilot-instructions.md) je doplňují.
- [Záměr](docs/intent.md) a [architektura](docs/architecture.md) – účel, rozsah a odpovědnosti vrstev.
- [Index ADR](docs/adr/README.md) – schválená rozhodnutí a jejich návaznost.
- [Plán](00-plan-prvni-slice.md) – pořadí práce a její předpoklady; [první slice](docs/slices/001-prvni-stranka.md) – podrobná specifikace a akceptace.
- [Testovací strategie](docs/testing.md) a [kontrolní vrstvy](docs/control-layers.md) – ověření, prostředí a nezávislé review.

Před založením prvního implementačního issue je nutné schválit celý slice vlastníkem a začlenit dokumentační základnu do výchozí větve po lidském review. Historické kontroly a srovnání v `docs/` zůstávají záznamy, nikoli náhradou aktuálních ADR.