# Issue slice 001: Vytvoření první výrobní stránky

- Stav: návrh slice; před vytvořením issue schválit celý slice vlastníkem a začlenit dokumentační základnu včetně aktivního AGENTS.md do výchozí větve po lidském review. Samostatná rozhodnutí níže vlastník schválil; nejde o tvrzení, že schválil celý slice.
- Základ: [intent](../intent.md), [architektura](../architecture.md), ADR-0004/0005/[0006](../adr/0006-vyrobni-profily.md)/0007/[0009](../adr/0009-prvni-slice-linie-a-ukladani.md), [ADR-0010](../adr/0010-chybove-stavy-prvni-slice.md) a [strategie testování](../testing.md).
- Odpovědný vlastník produktu: Jan Šnobl. Operátor pro vizuální práci: Etiketou.

## Cíl

Přirozenojazyčným AI nástrojem požádat o založení nového otevřeného dokumentu v CorelDRAW 2024 s jedinou stránkou a linií našití podle profilu `etiketou-30x40` v1: šířka 30 mm, výška 40 mm, orientace na výšku; zdroj hodnot je rozhodnutí vlastníka v ADR-0006. Slice nic neukládá. Výsledek poskytne srozumitelné potvrzení nebo vysvětlené bezpečné selhání.

## Specifikace a akceptace

1. Vstup výslovně určuje profil `etiketou-30x40` verze 1 podle ADR-0006; nástroj nežádá AI o ruční COM skript.
2. Výsledný nový dokument má jednu stránku, šířku 30 mm, výšku 40 mm a orientaci na výšku. Obsahuje linii našití jako vnitřní obdélník 1,5 mm od každého okraje stránky, přerušovanou hairline bez radiusu podle ADR-0006.
3. Slice dokument vůbec neukládá: nevolí cílovou cestu, nevolá Save/SaveAs a nevytváří ani nemění výstupní soubor; zákaznický originál se nikdy nemění. Dokument zůstává otevřený v CorelDRAW; případné uložení provádí samostatně operátor. Výběr cesty a řešení kolizí automatizace jsou samostatný pozdější slice dle ADR-0009 a ADR-0007.
4. Při chybě/nejistém výsledku se nástroj nepřepne na skrytý overwrite ani neohlásí falešný úspěch.
5. Operátor po vytvoření vloží/upraví grafiku a vizuálně ji potvrdí; slice automaticky grafiku nemění ani neschvaluje.
6. Doménové, kontraktové a falešné-adaptérové testy běží v kontejneru bez CorelDRAW. Skutečný COM test projde na licencovaném Windows/CorelDRAW 2024.
7. Test veřejného vstupního kontraktu ověří, že požadavek s výslovně zvoleným schváleným profilem vyvolá správný případ použití a že chybějící či nejednoznačný profil skončí strukturovaným bezpečným odmítnutím; test nepředepisuje konkrétní AI transport.
8. Při chybě se nevykoná skryté opakování, uzavírání ani mazání dokumentů; výsledek odliší potvrzené nevytvoření od částečného výsledku a neznámého stavu. Je-li jednoznačně známa identita nově vytvořeného dokumentu, výsledek ji operátorovi sdělí; jinak výslovně sdělí nejistotu a požádá o kontrolu. Nelze-li prokázat, že dokument patří operaci, nepovažuje se za vlastní. Případný částečný dokument zůstává otevřený k ručnímu posouzení; cizí otevřené dokumenty operace nemění ani neuzavírá.

### Příklady veřejného kontraktu bez určení transportu

- „Vytvoř stránku podle `etiketou-30x40`, verze 1“: po skutečném dokončení vrátit úspěch a identifikaci vytvořeného dokumentu; bez tvrzení, že byl uložen.
- Chybějící profil nebo nejednoznačná identita/verze: vrátit strukturované odmítnutí s důvodem, bez volání portu vytvářejícího dokument.
- Selhání před potvrzeným vytvořením: vrátit chybu a stav `nevytvořen`, jen pokud je to ověřeno; jinak `neznámý`. Selhání po potvrzeném vytvoření: vrátit chybu, stav `částečný` a bezpečně zjištěnou identitu; při ztrátě identity stav výslovně označit jako nejistý. Jde o významy stavů, ne o povinný drátový formát.

Způsob mapování přerušované čáry na dostupný CorelDRAW styl je technická volba v rámci schváleného požadavku. ADR-0006 nepředepisuje barvu ani konkrétní vzorek/délky čárek; netvrdit opak. Pokud mají být výrobně závazné, vyžadují rozhodnutí vlastníka. Tolerance a způsob měření geometrie se musí před implementací výslovně určit, viz testovací strategie.

## Rozsah

- Doménový vstup stránky, linie/profilu a validace.
- Aplikační případ použití a port pro vytvoření stránky.
- Minimální AI nástroj v přirozeném jazyce bez závazku k dosud nevybranému transportu.
- CorelDRAW 2024 COM adaptér pro 64bit CPython/Windows.
- Falešná implementace portu, doménové/kontraktové/testy adaptéru a Windows integrační test.
- Bez volání uložení či cílového souboru; ověření linie a absence ukládání.

## Ne-cíle

Bezpečná zóna, spadávka, design a jeho umístění; vložení grafiky; lidské vizuální potvrzení prováděné softwarem; finální technická kontrola; další výrobní prvky; PDF export; předání do výrobního programu; automatizované ukládání, volba cesty a řešení kolizí.

## Plán / úkoly

1. Převzít schválený profil z ADR-0006 a rozhodnutí o linii a neukládání z ADR-0009; vstupní kontrakt navrhnout bez neodsouhlaseného výběru transportu či produktových hodnot.
2. Zapsat doménovou specifikaci rozměrů, linie a profilový kontrakt, včetně hraničních případů a jednotek.
3. Napsat jednotkové testy domény a testy profilu; ověřit očekávané chování před implementací.
4. Definovat aplikační port a kontraktový test; přidat falešný adapter.
5. Implementovat minimální přirozenojazyčný vstupní nástroj a případ použití.
6. Implementovat CorelDRAW 2024 COM adapter a explicitní mapování chyb; nepropouštět COM do domény.
7. Spustit container suite a následně licencovaný Windows/Corel integrační test; doložit prostředí a výstup.
8. Nezávisle provést tři kontrolní vrstvy; opravit blokující nálezy a aktualizovat dokumentaci/slice.

## Závislosti a otázky k potvrzení

- Rozhodnuto vlastníkem: profil `etiketou-30x40` v1, šířka 30 mm, výška 40 mm, na výšku; zdroj ADR-0006. Konkrétní formát či správa profilového souboru zůstává otevřená, nesmí se zaměnit se zdrojem schválených hodnot.
- Rozhodnuto vlastníkem v ADR-0009: první slice neukládá; operátor ukládá sám. Cesta a kolize automatického ukládání patří až do samostatného pozdějšího slice.
- Kontrakt chyb a ponechání částečného dokumentu vlastník schválil v ADR-0010 dne 2026-12-13. Schválení celého slice je samostatný předpoklad prvního issue. Pokud se kontrakt ukáže jako neproveditelný nebo jej chce vlastník změnit, zastavit závislou práci a vyjasnit rozhodnutí.
- Před implementací ověřit existující COM/API postupy proti oficiální dokumentaci CorelDRAW 2024-v25.
- Konkrétní AI transport a obsluha více otevřených instancí CorelDRAW jsou otevřené; pokud ovlivní bezpečnost nebo chování, vyžadují rozhodnutí, ne odhad.

## Limit a hotovo

Jeden issue slice. Platí měkké limity orchestrátora 5 implementačních issues na cyklus a 20 úkolů GitHub coding agenta bez ohledu na druh práce včetně komentářů, které převezme; lokální práce Hermese se nepočítá, při dosažení limitu orchestrátor informuje vlastníka a pokračuje jen s jeho schválením, případně práci přeplánuje. Issue nelze založit před schválením celého slice vlastníkem a začleněním dokumentační základny včetně aktivního AGENTS.md do výchozí větve po lidském review. ADR-0010 již schváleno je; schválení samotného ADR nenahrazuje schválení celého slice. Hotovo = všechny akceptační body doložené, všechny povinné testy včetně licencovaného integračního testu skutečně prošly, dokumentace aktualizovaná, nezávislé kontroly uzavřené a lidské review před merge doložené. Neprovedená brána nebo otevřený blokující nález znamená `BLOCKED / NEDOKONČENO`.
