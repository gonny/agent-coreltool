# Nezávislá kontrola dokumentační sady

Datum: 13. 12. 2026

**Historický záznam před rozhodnutími vlastníka:** nálezy a verdikt níže popisují stav při tehdejší kontrole, nikoli současný stav. Nová rozhodnutí a jejich nezávislé post-fix posouzení viz [kontrola-post-fix.md](kontrola-post-fix.md), ADR-0006 a ADR-0009. Následné rozhodnutí [ADR-0014](adr/0014-rozmery-z-konverzace.md) ruší tehdejší požadavek na výslovný předdefinovaný profil a jeho jediný rozměr. Původní nálezy se pro dohledatelnost nepřepisují.

## Rozsah a metoda

Dva delegovaní kontrolní agenti, kteří dokumenty nepsali, samostatně prošli celou sadu: `00-plan-prvni-slice.md`, `.github/copilot-instructions.md`, intent, architekturu, testovací strategii, kontrolní vrstvy, index ADR a ADR 0001–0008, slice 001, návrh `AGENTS.navrh.md` a srovnání s internetovými zdroji. Kontroly porovnávaly s původním uživatelským zadáním i vnitřními rozhodnutími. Webové zdroje k AGENTS.md, agentnímu SDLC, Copilot review/merge, SWE-agent/SWE-bench a struktuře Python projektu byly otevřeny a ověřeny.

Kontrolní agenti nic neupravovali. Následující nápravné změny provedl autor dokumentační sady; druhý kontrolní běh proběhl před zapracováním jeho nálezů, proto tento dokument netvrdí, že opravy schválil nový nezávislý post-fix reviewer. Po úpravách byla autorem znovu zkontrolována dotčená místa, odkazy a stav repozitáře.

## Nálezy, které zůstávají blokující

### BLOCKING — schválení `AGENTS.md` čeká na vlastníka

**Důkaz:** ADR-0001 a plán vyžadují schválenou/verzovanou dokumentační základnu před prvním issue. V této sadě je jen `AGENTS.navrh.md`; zápis `AGENTS.md` byl uživatelem označen jako blokovaný ochranou vyžadující interaktivní schválení.

**Stav/náprava:** Záměrně nevyřešeno. Návrh zůstává pod názvem `AGENTS.navrh.md`; nebyl přejmenován, kopírován ani zapsán do repozitáře. Před issue je nutné výslovné schválení a oprávněný interaktivní postup. Ochrana nebyla obcházena.

### BLOCKING — identita a zdroj prvního výrobního profilu

**Důkaz:** `docs/slices/001-prvni-stranka.md`, část „Závislosti a otázky k potvrzení“, výslovně uvádí chybějící stabilní identifikátor/verzi, schválený zdroj a orientaci šířka/výška. Údaj 30 × 40 mm sám tyto informace neurčuje.

**Stav/náprava:** Zapsáno jako rozhodnutí vlastníka blokující založení issue i závislou implementaci. Hodnoty se nesmějí domýšlet. Přibližné maximum 150 × 150 mm, linie 1,5 mm a orientační 2 mm byly navíc ověřeny v původním uživatelském zadání z předchozí fáze; nejde o vymyšlené hodnoty. Maximum zůstává výslovně nevalidovaným limitem.

### BLOCKING — zda první slice ukládá soubor

**Důkaz:** Původní plan/slice mísily vytvoření dokumentu v CorelDRAW s vytvořením cílového souboru, ale zdrojová rozhodnutí neurčují, zda má první slice ukládat, kdo volí cestu ani kdy se testuje kolize.

**Stav/náprava:** Rozpor v dokumentaci je opraven: plán i testovací strategie nyní podmiňují testy souborového cíle schválením ukládání; bez něj se ověřuje, že se žádný souborový cíl nevytváří ani nemění. `docs/slices/001-prvni-stranka.md` však správně ponechává samotnou volbu ukládání/cesty jako otázku vlastníka. Issue nelze schválit, dokud ji vlastník nerozhodne.

## Blokující nálezy opravené v dokumentaci

- Zpřesněno, že zákaznický originál se nikdy nepřepisuje, zatímco existující výstup lze přepsat pouze s výslovným souhlasem (`docs/intent.md`, ADR index, plán).
- Výslovně vyžadováno finální lidské review a souhlas před merge. Možnost, že `@copilot` merge technicky provede, je podmíněna schopnostmi aktuálního režimu, oprávněním a pravidly repozitáře. Oficiální GitHub dokumentace potvrzuje, že Copilot cloud agent sám PR neschválí ani nesloučí: https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/risks-and-mitigations.
- Kritéria `hotovo` již neumožňují označit za hotovou práci s neprovedenou povinnou branou nebo otevřeným blokujícím nálezem; taková práce je `BLOCKED / NEDOKONČENO`.
- Doplněn test veřejného vstupního kontraktu pro explicitně zvolený profil a bezpečné odmítnutí chybějícího/nejasného profilu, bez výběru konkrétního AI transportu.
- Výchozí kolizní a souborové scénáře jsou podmíněny schválením ukládání; požadavky na běh v CorelDRAW zůstávají povinné.
- ADR-0003 a architektura nyní rozlišují historický Reitzův kořenový příklad od současného Hitchhiker’s Guide, který upřednostňuje `src/` pro instalovatelné balíčky, ale flat layout připouští. Je zachována dříve zvolená projektová struktura; zdrojová volba již není prezentována jako obecné aktuální doporučení. Zdroje: https://kennethreitz.org/essays/2013-01-repository_structure_and_python a https://docs.python-guide.org/writing/structure/.
- Opraven překlep „josk selhání“ v `docs/architecture.md` a tvrzení, že alternativní jméno `AGENTS.navrh.md` harness určitě nenačítá; jeho načítání nebylo ověřeno.

## Kontrola zdrojů a omezení

Srovnání `docs/srovnani-autonomni-kodovani.md` uvádí konkrétní URL, shrnuje převzaté i odmítnuté postupy a rozlišuje vendor doporučení od výzkumných výsledků. Byly ověřeny mimo jiné OpenAI Codex/AGENTS dokumentace, Anthropic Claude Code best practices a AI-native SDLC, GitHub Copilot task/review/responsible-use dokumentace, SWE-agent a SWE-bench. Výsledky SWE benchmarků nejsou vydávány za důkaz kompatibility s CorelDRAW. Internet byl dostupný.

## Závěrečný verdikt

Opravitelné textové rozpory z obou kontrolních běhů byly zapracovány. Dokumentační sada není připravena k založení prvního issue, dokud vlastník (1) neschválí a oprávněně neaktivuje `AGENTS.md`, (2) neurčí stabilní identitu/verzi/zdroj/orientaci profilu a (3) nerozhodne, zda a jak první slice ukládá výstup. Tyto body nelze bezpečně uzavřít odhadem.

Ověřeno: repozitář `/opt/data/workspaces/agent-coreltool` hlásil čistý stav `master...origin/master`; nedošlo k jeho zápisu, commitu ani pushi. Dokumentační výstupy jsou pouze pod `/workspace/scratch/agent-coreltool-docs/`. Nebyly použity tokeny ani hesla.
