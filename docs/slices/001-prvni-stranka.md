# Issue slice 001: Vytvoření první výrobní stránky

- Stav: **schválený / rozpracovaný** — vlastník Jan Šnobl schválil celý slice a číselný kontrakt dne 2026-12-20. Implementační issue: gonny/agent-coreltool#2.
- Číselný kontrakt: interní mm a `Decimal`, vstup mm/cm, kladné konečné rozměry bez tvrdého maxima, odstup `>= 0` a `2 × odstup < menší strana`, radius `>= 0` nejvýše polovina kratší strany linie, geometrická tolerance testů 0,01 mm a žádné tiché zaokrouhlování.
- Základ: [intent](../intent.md), [architektura](../architecture.md), ADR-0004/0005/0007/[0009](../adr/0009-prvni-slice-linie-a-ukladani.md), [ADR-0010](../adr/0010-chybove-stavy-prvni-slice.md), [ADR-0014](../adr/0014-rozmery-z-konverzace.md) a [strategie testování](../testing.md). ADR-0014 částečně nahrazuje starší vazbu na profil v ADR-0006/0009.
- Odpovědný vlastník produktu: Jan Šnobl. Operátor pro vizuální práci: Etiketou.

## Cíl

Přirozenojazyčným AI nástrojem požádat o založení nového otevřeného dokumentu v CorelDRAW 2024 s jedinou stránkou podle rozměrů zadaných operátorem a s linií našití. Prvním ověřovacím příkladem je šířka 30 mm a výška 40 mm; jiné platné rozměry jsou zamýšlené a předdefinovaný profil není vyžadován. Výchozí linii lze v konverzaci změnit podle ADR-0014. Slice nic neukládá. Výsledek poskytne srozumitelné potvrzení nebo vysvětlené bezpečné selhání.

## Specifikace a akceptace

1. Operátor uvede rozměry přirozeným jazykem; šířka, výška a jednotky musí být z požadavku či kontextu jednoznačné. Předdefinovaný profil, jeho ID ani verze se nevyžadují; nástroj nežádá AI o ruční COM skript.
2. Výsledný nový dokument má jednu stránku podle zadaných platných rozměrů a linii našití. Výchozí linie je vnitřní obdélník 1,5 mm od každého okraje stránky, přerušovaná hairline bez radiusu; operátor může výslovně měnit její odstup, styl čáry, tloušťku a radius podle ADR-0014. Neupřesněné parametry zůstávají výchozí. Testy jednotlivě ověří každou takovou změnu v technicky podporované podobě i zachování ostatních výchozích parametrů; nepodporovaná nebo neproveditelná změna nesmí být potichu nahrazena. První příklad je šířka 30 mm a výška 40 mm; akceptace zahrnuje i jiný platný rozměr, kde šířka přesahuje výšku, aby se odhalilo případné prohození stran.
3. Slice dokument vůbec neukládá: nevolí cílovou cestu, nevolá Save/SaveAs a nevytváří ani nemění výstupní soubor; zákaznický originál se nikdy nemění. Dokument zůstává otevřený v CorelDRAW; případné uložení provádí samostatně operátor. Výběr cesty a řešení kolizí automatizace jsou samostatný pozdější slice dle ADR-0009 a ADR-0007.
4. Při chybě/nejistém výsledku se nástroj nepřepne na skrytý overwrite ani neohlásí falešný úspěch.
5. Operátor po vytvoření vloží/upraví grafiku a vizuálně ji potvrdí; slice automaticky grafiku nemění ani neschvaluje.
6. Doménové, kontraktové a falešné-adaptérové testy běží v kontejneru bez CorelDRAW. Skutečný COM test projde na licencovaném Windows/CorelDRAW 2024.
7. Test veřejného vstupního kontraktu ověří, že jednoznačně zadané platné rozměry bez profilu vyvolají správný případ použití s výchozími nebo operátorem upravenými parametry linie. Chybějící či nejednoznačný rozměr, jednotka nebo význam pořadí rozměrů vede k vysvětlenému zastavení a případnému dotazu, pokud nejsou jednoznačné z kontextu; neplatná nebo geometricky neproveditelná kombinace k vysvětlenému odmítnutí. V žádném z těchto případů se nevolá port vytvářející dokument. Test nepředepisuje konkrétní AI transport.
8. Při chybě se nevykoná skryté opakování, uzavírání ani mazání dokumentů; výsledek odliší potvrzené nevytvoření od částečného výsledku a neznámého stavu. Je-li jednoznačně známa identita nově vytvořeného dokumentu, výsledek ji operátorovi sdělí; jinak výslovně sdělí nejistotu a požádá o kontrolu. Nelze-li prokázat, že dokument patří operaci, nepovažuje se za vlastní. Případný částečný dokument zůstává otevřený k ručnímu posouzení; cizí otevřené dokumenty operace nemění ani neuzavírá.

### Příklady veřejného kontraktu bez určení transportu

- „Vytvoř stránku širokou 30 mm a vysokou 40 mm“: po validaci použít výchozí parametry linie a po skutečném dokončení vrátit úspěch a identifikaci vytvořeného dokumentu; bez tvrzení, že byl uložen. Žádné ID profilu není potřeba.
- „Vytvoř stránku širokou 30 mm a vysokou 40 mm s linií 2 mm od okraje“: jde o příklad výslovné úpravy odstupu operátorem; po validaci použít zadaný odstup a ostatní výchozí parametry, nikoli pevně vynutit 1,5 mm. Hodnota 2 mm zde není novým výchozím výrobním pravidlem.
- Chybějící nebo nejednoznačný rozměr či jednotka, případně nejednoznačné pořadí šířky a výšky bez potřebného kontextu: vysvětlit, co je třeba upřesnit, bez volání portu vytvářejícího dokument; neplatné či geometricky neproveditelné zadání bezpečně odmítnout.
- Selhání před potvrzeným vytvořením: vrátit chybu a stav `nevytvořen`, jen pokud je to ověřeno; jinak `neznámý`. Selhání po potvrzeném vytvoření: vrátit chybu, stav `částečný` a bezpečně zjištěnou identitu; při ztrátě identity stav výslovně označit jako nejistý. Jde o významy stavů, ne o povinný drátový formát.

Způsob mapování přerušované čáry a operátorem změněného stylu na dostupný CorelDRAW styl je technická volba v rámci schváleného požadavku. ADR-0014 nepředepisuje barvu ani konkrétní vzorek/délky čárek; netvrdit opak. Pokud mají být výrobně závazné, vyžadují rozhodnutí vlastníka. Číselný kontrakt a tolerance jsou schváleny v ADR-0014 dne 2026-12-20; testovací strategie popisuje jejich ověření.

## Rozsah celé slice 001

- Doménový vstup rozměrů stránky a parametrů linie a jejich validace; bez povinného profilu.
- Aplikační případ použití a port pro vytvoření stránky.
- Minimální přirozenojazyčný AI nástroj bez závazku k dosud nevybranému transportu.
- CorelDRAW 2024 COM adaptér pro 64bit CPython/Windows.
- Falešná implementace portu, doménové a kontraktové testy.
- Licencovaný Windows/CorelDRAW integrační test.
- Bez volání uložení či cílového souboru.

## Rozsah části 1 / issue #2

- Doména, aplikace, výstupní port, falešný adaptér a testy bez CorelDRAW.
- Schválený číselný kontrakt a aktualizovaná dokumentace.

## Mimo část 1

- CorelDRAW 2024 COM adaptér a licencovaný Windows integrační test.
- Konkrétní AI transport a obsluha více instancí CorelDRAW.

## Ne-cíle

Výrobní profily a jejich správa; bezpečná zóna, spadávka, design a jeho umístění; vložení grafiky; lidské vizuální potvrzení prováděné softwarem; finální technická kontrola; další výrobní prvky; PDF export; předání do výrobního programu; automatizované ukládání, volba cesty a řešení kolizí.

## Plán / úkoly

1. Převzít rozhodnutí o rozměrech, výchozí a operátorem změněné linii z ADR-0014 a o neukládání z ADR-0009; vstupní kontrakt navrhnout bez neodsouhlaseného výběru transportu či dalších produktových hodnot.
2. Použít doménovou specifikaci rozměrů a parametrů linie, včetně hraničních případů, jednotek, tolerancí a číselného kontraktu schváleného vlastníkem dne 2026-12-20 v ADR-0014.
3. Napsat jednotkové testy domény, výchozí linie, její úpravy operátorem a různých rozměrů; ověřit očekávané chování před implementací.
4. Definovat aplikační port a kontraktový test; přidat falešný adapter.
5. Implementovat minimální přirozenojazyčný vstupní nástroj a případ použití.
6. Implementovat CorelDRAW 2024 COM adapter a explicitní mapování chyb; nepropouštět COM do domény.
7. Spustit container suite a následně licencovaný Windows/Corel integrační test; doložit prostředí a výstup.
8. Nezávisle provést tři kontrolní vrstvy; opravit blokující nálezy a aktualizovat dokumentaci/slice.

## Závislosti a otázky k potvrzení

- Rozhodnuto vlastníkem v ADR-0014: operátor určuje rozměry v konverzaci; 30 × 40 mm je ověřovací příklad, nikoli povinný profil či pevný rozměr. Výchozí linie je 1,5 mm od okraje, přerušovaná hairline bez radiusu; operátor smí parametry změnit. Přípustné rozsahy, tolerance a číselný kontrakt vlastník schválil dne 2026-12-20. Přesné mapování stylu na CorelDRAW zůstává otevřené.
- Rozhodnuto vlastníkem v ADR-0009: první slice neukládá; operátor ukládá sám. Cesta a kolize automatického ukládání patří až do samostatného pozdějšího slice.
- Kontrakt chyb a ponechání částečného dokumentu vlastník schválil v ADR-0010 dne 2026-12-13. Celý slice 001 vlastník schválil dne 2026-12-20 a issue #2 je založené. Pokud se kontrakt ukáže jako neproveditelný nebo jej chce vlastník změnit, zastavit závislou práci a vyjasnit rozhodnutí.
- Před implementací ověřit existující COM/API postupy proti oficiální dokumentaci CorelDRAW 2024-v25.
- Konkrétní AI transport a obsluha více otevřených instancí CorelDRAW jsou otevřené; pokud ovlivní bezpečnost nebo chování, vyžadují rozhodnutí, ne odhad.

## Limit a hotovo

Jeden issue slice. Platí měkké limity orchestrátora 5 implementačních issues na cyklus a 20 úkolů GitHub coding agenta bez ohledu na druh práce včetně komentářů, které převezme; lokální práce Hermese se nepočítá, při dosažení limitu orchestrátor informuje vlastníka a pokračuje jen s jeho schválením, případně práci přeplánuje. Celý slice vlastník schválil dne 2026-12-20, dokumentační základna je v `master` a implementační issue #2 bylo založeno. ADR-0010 již schváleno je; issue #2 závisí na schválení celého slice, nikoli jen tohoto ADR. Hotovo = všechny akceptační body doložené, všechny povinné testy včetně licencovaného integračního testu skutečně prošly, dokumentace aktualizovaná, nezávislé kontroly uzavřené a lidské review před merge doložené. Neprovedená brána nebo otevřený blokující nález znamená `BLOCKED / NEDOKONČENO`.
