# agent-coreltool

Lokální asistovaný workflow pro přípravu výrobních podkladů štítků v CorelDRAW 2024 na Windows. Slice 001 obsahuje doménu, aplikační případ, port, falešný adaptér a CorelDRAW 2024 COM adaptér. Licencovaný Windows/CorelDRAW integrační test je přidán jako přeskočený test; jeho skutečný průběh neprokázaný mimo cílové prostředí.

## Kde hledat

- [AGENTS.md](AGENTS.md) – pracovní pravidla a rozhodovací hranice pro agenty; [Copilot instrukce](.github/copilot-instructions.md) je doplňují.
- [Záměr](docs/intent.md) a [architektura](docs/architecture.md) – účel, rozsah a odpovědnosti vrstev.
- [Index ADR](docs/adr/README.md) – schválená rozhodnutí a jejich návaznost.
- [Plán](00-plan-prvni-slice.md) – pořadí práce a její předpoklady; [první slice](docs/slices/001-prvni-stranka.md) – podrobná specifikace a akceptace.
- [Testovací strategie](docs/testing.md) a [kontrolní vrstvy](docs/control-layers.md) – ověření, prostředí a nezávislé review.

Slice 001 schválil vlastník Jan Šnobl dne 2026-12-20. Historické kontroly a srovnání v `docs/` zůstávají záznamy, nikoli náhradou aktuálních ADR.

Slice 002 přidává povinné kóty mimo stránku, volitelné dírky a center line a volbu bočních sewing linií. Rozhodnutí a COM omezení jsou v [slice 002](docs/slices/002-vyrobni-prvky.md).

## CLI s JSON

První AI transport je příkazový řádek; AI negeneruje COM skript a volá tento nástroj. Příklady:

```text
Požadavek: „Vytvoř novou stránku 30 × 40 mm.“
python -m agent_coreltool create-page --width 30 --height 40 --width-unit mm --height-unit mm --fake

Požadavek: „Vytvoř novou stránku širokou 50 mm a vysokou 20 mm.“
python -m agent_coreltool create-page --width 50 --height 20 --width-unit mm --height-unit mm --fake

Požadavek: „Vytvoř 30 × 40 mm a nastav linii 2 mm od okraje, plnou a tlustou 0,25 mm.“
python -m agent_coreltool create-page --width 30 --height 40 --line-offset 2 --line-style solid --line-thickness 0.25 --fake

Přidejte volitelnou červenou cut line na okraji stránky:

```text
python -m agent_coreltool create-page --width 30 --height 40 --cut-line --cut-line-radius 2 --fake
```

Přidejte volitelné výrobní prvky slice 002:

```text
python -m agent_coreltool create-page --width 20 --height 50 --sewing-shape sides --holes --center-line --fake
```

JSON ekvivalenty jsou `sewing_shape`, `holes`, `hole_diameter`, `hole_offset` a `center_line`.

U bočních linií mění `--line-offset` pouze vodorovné odsazení. Konce zůstávají 1,5 mm od horní a dolní hrany. Použijte jediný zdroj vstupu. Neopakujte klíče JSON ani volby s hodnotou.

Stejné zadání lze předat jako JSON objekt pomocí `--json` nebo stdin:

```text
python -m agent_coreltool create-page --fake --json '{"width":30,"height":40,"width_unit":"mm","height_unit":"mm"}'
echo '{"width":30,"height":40,"line_offset":2,"line_style":"solid","cut_line":true,"cut_line_radius":2}' | python -m agent_coreltool create-page --fake
```

Výchozí hodnoty jsou `width-unit=mm`, `height-unit=mm`, `line-offset=1.5 mm` pro oba tvary, `line-style=dashed`, `line-thickness=hairline`, `line-radius=0` a cut line vypnutá. Cut line zapne `--cut-line`; její radius nastavuje `--cut-line-radius` (výchozí `0` mm). JSON ekvivalenty jsou `cut_line` a `cut_line_radius`.

Hairline se nastavení pomocí speciální konstanty CorelDRAW `cdrHairline`; číselná hodnota CorelDRAW 2024 je `0.0762` mm (762 desetin mikrometru). Zdrojem je oficiální API vlastnost [Outline.Width](https://community.coreldraw.com/sdk/api/draw/25/p/outline.width) a člen objektového modelu [Outline.SetPropertiesEx](https://community.coreldraw.com/sdk/api/draw/25/m/outline.setpropertiesex).

Každé spuštění vypíše na stdout jeden JSON objekt se stavem `success`, `not_created`, `partial` nebo `unknown`, zprávou `message` a identitou `document_id` nebo `null`. Přepínač `--fake` přidá `adapter="fake"`.

Exit kódy:

- `0` — `success`
- `2` — odmítnuté zadání nebo `not_created`
- `3` — `partial` nebo `unknown`

CLI dokument neukládá, nevybírá cestu a nemění cizí otevřené dokumenty.