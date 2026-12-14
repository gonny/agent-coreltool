# Plán první dokumentační a implementační slice

## Cíl

První funkční slice založí nový dokument v CorelDRAW 2024 na licencovaném Windows počítači, vytvoří jedinou stránku s linií našití podle profilu `etiketou-30x40` v1 (šířka 30 mm, výška 40 mm, na výšku; zdroj [ADR-0006](docs/adr/0006-vyrobni-profily.md)) a vrátí srozumitelný výsledek AI nástroji. Slice dokument neukládá; operátor si jej případně uloží sám a následně ručně vloží, upraví a vizuálně potvrdí grafiku. Původní zákaznický soubor ani existující výstup se nesmí změnit.

## Rozsah

- Návrh minimálního doménového požadavku pro rozměr stránky, linii našití a validaci vstupů.
- Veřejné rozhraní pro AI v přirozeném jazyce; AI nemá pokaždé psát COM skript.
- Port pro práci s dokumentem a Windows/CorelDRAW 2024 adaptér přes 64bit CPython COM.
- Vytvoření nového dokumentu a linie našití (obdélník 1,5 mm od okraje, přerušovaná hairline bez radiusu); bez ukládání a bez volby cílové cesty podle ADR-0009.
- Jednotkové testy domény, testy kontraktu portu, falešný COM adaptér a Windows integrační test.
- Issue slice dokumentace se specifikací, plánem, úkoly a definicí hotovo; měkké limity orchestrátora 5 implementačních issues na cyklus a 20 úkolů GitHub coding agenta bez ohledu na druh práce včetně převzatých komentářů; lokální práce Hermese se nepočítá, při dosažení limitu orchestrátor informuje vlastníka a pokračuje jen s jeho schválením.

## Mimo rozsah / ne-cíle

- Bezpečná zóna, spadávka, design a odhadování jejich hodnot.
- Vkládání nebo úprava grafiky, její vizuální schválení za člověka, finální technická kontrola, další výrobní prvky a export výrobního PDF.
- Automatizované ukládání výstupu, volba cesty a řešení kolizí: samostatný pozdější slice.
- Předání do výrobního programu; jde o pozdější fázi.
- Přepis zákaznického originálu za jakýchkoli okolností; existující výstup se nepřepisuje bez výslovného souhlasu.
- Vývoj vyžadující lokálně instalovaný CorelDRAW; vývojové a falešné testy musí běžet i bez něj.

## Kroky

1. Před založením issue získat schválení celého slice vlastníkem a začlenit dokumentační základnu včetně `AGENTS.md` do výchozí větve po lidském review: intent, architekturu, ADR, testovací strategii a Copilot instructions. ADR-0010 vlastník schválil 2026-12-13; rozhodnutí o profilu a neukládání jsou přijata v ADR-0006/0009. Schválení těchto rozhodnutí samo neznamená schválení celého slice.
2. Dokončit a nechat schválit existující návrh slice s kontextem, přesnou specifikací, plánem, úkoly a kritérii hotovo; vydělit práci tak, aby byly dodrženy limity issues a úkolů.
3. Implementovat doménový požadavek na rozměr stránky, linii našití a přirozenojazyčný vstupní kontrakt; neumisťovat doménové rozhodování do COM adaptéru.
4. Implementovat port a CorelDRAW 2024 adaptér pro 64bit CPython na Windows; rozhraní má vracet výsledek/selhání čitelně pro AI, nikoli vyžadovat od AI generování skriptu.
5. Ověřit vytvoření otevřeného dokumentu, stránku i geometrii a styl linie; ověřit, že slice nevolá uložení a nevytváří ani nemění výstupní soubor. Kolize a cesta se řeší až v pozdějším slice ukládání.
6. Spustit doménové a falešné testy bez CorelDRAW v kontejneru; spustit integrační test na licencovaném Windows počítači s CorelDRAW 2024.
7. Nezávislé kontrolní role zkontrolují testy, soulad kódu/výstupů s architekturou, ADR a invarianty a aktualizaci dokumentace/slice. Před merge je povinné doložené finální lidské review a výslovné schválení. Merge smí technicky provést @copilot jen tehdy, pokud to podporuje jeho právě používaný režim, oprávnění a pravidla repozitáře; jinak jej provede oprávněný člověk. Merge až po vyřešení blokujících nálezů.

## Převod návrhu do PR

- Vlastník schválil aktivaci instrukcí a Lenivka jako operátor vložila `AGENTS.md` do pracovní větve. Původní kontroly scratch sady zůstávají zachovány jako historické záznamy.
- Při přípravě PR ověřit skutečný diff, soulad aktuálních stavů a odkazy nezávislou kontrolou; před merge vyřešit blokující nálezy a doložit lidské review. Samostatně zůstává nutné schválení celého slice vlastníkem před prvním issue.

## Rizika a ošetření

- Rozdíly COM API, bitness nebo verze CorelDRAW: skrýt za port, testovat falešnou implementaci v CI a ověřit konkrétní adaptér na licencovaném CorelDRAW 2024.
- Přepsání zákaznického souboru či výstupu: první slice neukládá. V pozdějším slice ukládání platí ADR-0007: zákaznický originál nikdy nepřepisovat, kolizi bezpečně zastavit; výslovné povolení je nutné pro přepsání existujícího výstupu.
- Nejednoznačné jednotky/rozměry: interně používat jednoznačný typ a převody, odmítnout neúplné nebo neplatné rozměry; rozměry výrobního profilu nikdy nenechávat odhadovat AI.
- Přetečení rozsahu na další výrobní prvky: kromě schválené linie je držet mimo rozsah; vyžadují vlastní slice.
- Vývojové testy nedokážou prokázat skutečnou kompatibilitu s CorelDRAW: označit Windows integrační test jako povinnou uvolňovací bránu, ne jako lokální předpoklad.
- Příliš mnoho práce pro coding agenta: měkké limity orchestrátora 5 implementačních issues na cyklus a 20 úkolů GitHub coding agenta bez ohledu na druh práce včetně převzatých komentářů; lokální práce Hermese se nepočítá, při dosažení limitu orchestrátor informuje vlastníka a pokračuje jen s jeho schválením, případně práci rozdělit a znovu naplánovat.

## Kritéria hotovo

- Dokumentační předpoklady jsou verzované a vzájemně konzistentní; každé issue odkazuje na schválený slice dokument.
- Přirozenojazyčné rozhraní umožňuje požádat o vytvoření výrobní stránky bez psaní COM skriptu.
- Na licencovaném Windows/CorelDRAW 2024 vznikne nový otevřený dokument s jedinou stránkou a linií našití podle profilu `etiketou-30x40` v1 (šířka 30 mm, výška 40 mm, na výšku; ADR-0006); výsledek je strojově i lidsky srozumitelný.
- Neplatný požadavek skončí bezpečnou, vysvětlenou chybou. Slice neukládá a nevytváří ani nemění výstupní soubor; operátor jej případně ukládá sám. Kolize cílového souboru se ověřuje až v pozdějším slice ukládání.
- Doménové, kontraktové a falešné COM testy projdou v kontejneru bez CorelDRAW; Windows integrační test projde na licencovaném počítači.
- Kontrolní vrstvy nemají otevřený blokující nález a dokumentace/slice přesně popisuje změněné chování.
- Žádné rozhodnutí o dalších výrobních prvcích, hodnotách profilu, automatickém schválení grafiky ani pozdějším předání do výroby nebylo domyšleno.
