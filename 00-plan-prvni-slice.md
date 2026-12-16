# Plán první dokumentační a implementační slice

Tento soubor určuje pořadí práce a předpoklady. Závazné produktové rozhodnutí je v ADR, podrobná specifikace a akceptace v [slice 001](docs/slices/001-prvni-stranka.md); tento plán je nenahrazuje.

## Cíl a hranice

První slice založí nový otevřený dokument s jednou stránkou podle rozměrů zadaných operátorem a s linií našití. Prvním ověřovacím příkladem je 30 × 40 mm, nikoli pevný rozměr nebo povinný profil. Výchozí linii a její změny určuje [ADR-0014](docs/adr/0014-rozmery-z-konverzace.md). Slice neukládá; operátor si dokument případně uloží sám a vloží, upraví i vizuálně potvrdí grafiku ([ADR-0009](docs/adr/0009-prvni-slice-linie-a-ukladani.md)).

Mimo rozsah jsou profily a jejich správa, bezpečná zóna, spadávka, automatická práce s grafikou, finální technická kontrola, další výrobní prvky, PDF export, předání do výroby a automatické ukládání včetně volby cesty a řešení kolizí. Zákaznický originál se nikdy nepřepisuje a existující výstup pouze s výslovným souhlasem.

## Postup

1. Připravit návrh specifikace [slice 001](docs/slices/001-prvni-stranka.md) ke schválení včetně výslovně označených otevřených otázek. Rozsahy, tolerance, číselný kontrakt a mapování stylu určit před implementací podle ADR-0014; nejasná výrobní a bezpečnostní rozhodnutí předložit vlastníkovi.
2. **Před prvním implementačním issue:** získat schválení celého slice vlastníkem a začlenit dokumentační základnu včetně `AGENTS.md` do výchozí větve po lidském review. Samostatná schválení ADR-0010, 0009 a 0014 nejsou schválením celého slice. Při podstatné změně specifikace ji znovu předložit ke schválení; orchestrátor rozdělí práci a sleduje měkké limity podle [ADR-0012](docs/adr/0012-mekke-limity-orchestratora.md).
3. Implementovat doménový požadavek a validaci, aplikační port, přirozenojazyčný vstupní kontrakt a CorelDRAW 2024 COM adaptér. Doménová pravidla nepatří do adaptéru; AI nemá pokaždé generovat COM skript.
4. Podle [testovací strategie](docs/testing.md) ověřit doménu, kontrakty a falešný adaptér bez CorelDRAW, skutečný adaptér na licencovaném Windows/CorelDRAW 2024 a doložit výsledky včetně chybových cest. Slice nesmí volat ukládání ani vytvářet či měnit výstupní soubor.
5. Zajistit [nezávislé kontrolní vrstvy](docs/control-layers.md), vyřešit blokující nálezy a aktualizovat dokumentaci. Změny do výchozí větve procházejí PR s doloženým lidským review a výslovným schválením; merge provádí vlastník, pokud výslovně nepověří jiného ([ADR-0013](docs/adr/0013-pr-a-odpovednost-vlastnika.md)).

## Hlavní rizika a dokončení

- Nejasné rozměry, jednotky nebo výrobní hodnoty vyjasnit, neodhadovat. Rozšíření o další výrobní prvky vyžaduje samostatná schválená rozhodnutí a slice.
- COM API, verzi a bitness ověřit na cílovém prostředí; kontejner ani falešný adaptér neprokazují skutečnou kompatibilitu. Ochranu souborů a chování při chybě posuzovat podle dotčených ADR a slice.
- Kritéria hotovo a hranice selhání jsou ve [slice 001](docs/slices/001-prvni-stranka.md). Neprovedená povinná brána, chybějící schválení nebo otevřený blokující nález znamenají `BLOCKED / NEDOKONČENO`.