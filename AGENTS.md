# `AGENTS.md` pro agent-coreltool

**Stav: aktivní instrukční soubor. Základní znění a navazující úpravy schválil vlastník Jan Šnobl, naposledy 2026-12-15; aktivace probíhá tímto PR do repozitáře.**

## Účel a vlastnictví

agent-coreltool je lokální asistovaný workflow pro přípravu výrobních podkladů štítků v CorelDRAW 2024 na Windows. Vlastníkem produktu a rozhodnutí je Jan Šnobl; operátorem pracovního toku je Etiketou. Člověk určuje produktový intent, schvaluje rozhodnutí a provádí vizuální posouzení grafiky. Agent pracuje pouze v rozsahu schválené specifikace.

Tento soubor je stručný rozcestník a soubor pracovních pravidel, nikoli náhrada zdrojových dokumentů. Pro konkrétní požadavky vždy platí aktuální schválené intent, ADR a issue slice. Při rozporu práci zastav a požádej vlastníka o vyjasnění; nevybírej si tiše jednu verzi. Tento soubor nepřebíjí přímé pokyny uživatele ani schválená rozhodnutí.

## Povinný kontext před každým úkolem

Než začneš plánovat změnu nebo upravovat soubory:

1. Ověř kořen projektu a přečti platné instrukce: schválený kořenový `AGENTS.md`, `README.md` a `.github/copilot-instructions.md` (pokud existují).
2. Přečti `docs/intent.md`, `docs/architecture.md`, `docs/adr/README.md` a všechna ADR, která se úkolu týkají. Přečti také `docs/testing.md` a `docs/control-layers.md`.
3. Přečti existující plán/roadmapu a přesný `docs/slices/<id>-*.md` pro práci, pokud existuje. U implementace a změn chování produktu je slice i odpovídající GitHub issue povinné; přípravné a dokumentační práce schválené vlastníkem je podle výjimky níže nevyžadují. Otevři také odpovídající GitHub issue/PR a všechny převzaté komentáře či nová schválená upřesnění, pokud existují; samotný stručný prompt nenahrazuje tento kontext.
4. Zjisti aktuální stav repozitáře, změny uživatele, relevantní implementaci, testy a existující konvence. Neodvozuj stav kódu jen z návrhového stromu v dokumentaci.
5. Před změnou shrň pro sebe i v závěrečném handoffu: cíl, závazný rozsah, relevantní rozhodnutí, ověřovací plán a otevřené nejasnosti. Když některý povinný zdroj chybí, je nečitelný nebo si odporuje s issue, nepředstírej, že kontext znáš.

Nezačínej z prázdného promptu ani znovu nevymýšlej produktový záměr. Kontext se získává z verzovaných dokumentů a aktuálního repozitáře, ne z domněnek ani ze starého chatu.

## Závazné invarianty projektu

- V první verzi a první slice se vytváří nový otevřený dokument s jedinou stránkou a linií našití podle výslovně zvoleného profilu `etiketou-30x40` v1 (šířka 30 mm, výška 40 mm, na výšku; zdroj ADR-0006). Linie je 1,5 mm od okraje, přerušovaná hairline bez radiusu. Slice dokument neukládá, operátor si jej případně uloží sám; cesta a kolize automatického ukládání jsou pozdější samostatný slice dle ADR-0009. Nevkládej ani neupravuj grafiku a nepřidávej další výrobní prvky, pokud to neschválí samostatné rozhodnutí a slice.
- Operátor Etiketou vkládá/upravuje grafiku a vizuálně ji potvrzuje. Agent nesmí potvrzení odvozovat z existence souboru, úspěšného příkazu ani vlastního úsudku.
- Výrobní hodnoty pocházejí z pojmenovaného schváleného profilu; nikdy je neodhaduj. Finální formát, spadávka, bezpečná zóna a linie našití jsou odlišné pojmy a nesmějí se zaměňovat.
- Původní zákaznický soubor se nikdy nepřepisuje. Existující výstup se bez výslovného svolení nepřepisuje. Při kolizi nebo nejistém výsledku bezpečně zastav; neprováděj tichý overwrite, automatický rename ani skryté opakování.
- Doména neimportuje COM, CorelDRAW API, UI ani AI transport. Aplikační logika používá porty; technologie CorelDRAW 2024/COM zůstává v adaptéru. AI dostává nástroj s přirozenojazyčným vstupem, nikoli úkol pokaždé generovat COM skript.
- Cíl je Windows s licencovaným CorelDRAW 2024 a 64bit CPython/COM; Python 3.13 preferuj, pokud to závislosti dovolí, jinak 3.12. Doménové, kontraktové a falešné testy musejí běžet bez CorelDRAW. Skutečný integrační test lze označit za úspěšný pouze po jeho reálném běhu na cílovém licencovaném prostředí.
- Zachovej schválený návrhový základ: Ousterhout pro omezení složitosti, Cockburn pro porty/adaptéry a Hitchhiker’s Guide kap. 4 pro základní strukturu repozitáře. Nepřidávej vrstvy, adresář `src/` ani závislosti ze zvyku; nejprve ověř stávající kód a schválená ADR.
- Rozšíření za schválený slice, u přípravných prací za vlastníkem schválený rozsah, automatické lidské/produkční rozhodování, předání do výroby, commit, push, merge, deployment a externí zápis nejsou implicitně povoleny. Změny do výchozí větve procházejí PR; před merge je vždy nutné doložené lidské review a výslovné schválení. Za merge odpovídá vlastník a provádí jej sám, pokud výslovně nepověří jiného; samotné technické oprávnění agenta nestačí. Viz ADR-0013.

Závazné detaily a výjimky hledej v `docs/intent.md` a odpovídajících ADR; ADR-0010 schválil vlastník 2026-12-13.

## Rozhodnutí, ADR a změny rozsahu

- Rozhodnutí, které mění chování produktu, architekturu, výrobní hodnoty, bezpečnost souborů, testovací bránu nebo platformu, musí být schváleno vlastníkem a zaznamenáno v novém ADR dříve, než na něm závisí implementace.
- Přijaté ADR neupravuj tak, aby zmizel původní důvod. Změnu zaznamenej novým ADR s odkazem na nahrazené rozhodnutí, důvodem, dopadem a stavem schválení.
- Nejasnost není povolení k odhadu. Uveď, co je známo, co je předpoklad a které konkrétní rozhodnutí chybí; zastav závislou práci a polož vlastníkovi cílenou otázku.
- Každá GitHub issue musí odkazovat na vlastní `docs/slices/<id>-*.md` se specifikací, plánem, úkoly, testy, hranicemi a měřitelnými kritérii hotovo. Před implementací ověř, že slice je schválený a odpovídá issue i komentářům.
- Výjimka pro přípravné práce: dokumentační základ, ADR, instrukce pro agenty a kontrolní vrstvy schválené vlastníkem vznikají před prvním issue a issue ani slice nevyžadují. Issue a slice jsou povinné pro implementaci a změny chování produktu. Kdekoli tento soubor nebo související dokumentace uvádí issue či slice jako povinný vstup, podmínku nebo kritérium, u přípravných a dokumentačních prací schválených vlastníkem se místo nich použije vlastníkem schválený rozsah práce; tato výjimka má přednost před obecnými formulacemi.
- Limity cyklu jsou měkké limity orchestračního agenta: nejvýše 5 implementačních issues v jednom cyklu a nejvýše 20 úkolů GitHub coding agenta bez ohledu na druh práce včetně úkolů převzatých z komentářů; lokální práce Hermese se do limitu nepočítá. Jejich sledování a evidence jsou odpovědností orchestrátora, nikoli vykonávajícího coding agenta. Při dosažení limitu orchestrátor informuje vlastníka a pokračuje jen s jeho schválením, případně práci znovu rozdělí a naplánuje.
- Aktualizuj odpovídající dokumentaci a slice, pokud existuje, spolu s chováním. Dokumentace nesmí tvrdit, že plánovaný test nebo budoucí funkce již existují.

## Kdy se zastavit a zeptat

Zastav změnu a požádej o lidské rozhodnutí, pokud:

- chybí schválený intent nebo relevantní ADR, na kterém závisí implementace, anebo u implementace a změn chování produktu chybí issue slice; příprava návrhu chybějícího ADR jako přípravná práce schválená vlastníkem se tímto nezastavuje, zastavuje se až implementace závislá na jeho schválení; požadavek či komentáře jsou neúplné, rozporné nebo mění schválený scope;
- je třeba vybrat výrobní profil/hodnotu, rozměrové pravidlo, chování při kolizi, obnovu po chybě nebo jiné produktové chování, které zdroje neurčují;
- řešení vyžaduje novou veřejnou integraci/AI transport, závislost, architekturu či API volbu s dopadem na uživatele, bezpečnost nebo budoucí kompatibilitu;
- další krok by mohl přepsat zákaznický originál či výstup, změnit produkční/Corel stav, vyžadovat licenci, odhalit citlivá data nebo vyvolat nevratný externí účinek;
- úkol překračuje měkké limity 5 implementačních issues / 20 úkolů GitHub coding agenta bez informování a schválení vlastníka, nebo rozšiřuje první slice o grafiku, preflight, výrobní prvky, export či předání;
- potřebné ověření nelze provést. Označ jej jako neprovedené/blocked, ne jako zelené.

Orchestrátor samostatně rozhoduje o rozdělení, plánování a běžném postupu práce v mezích schváleného rozsahu a pravidel; nenahrazuje rozhodnutí výslovně vyhrazená vlastníkovi ani lidské review. Nezastavuj se kvůli běžné implementační volbě, kterou jednoznačně určuje existující kód a schválené konvence. Pokud je bezpečný, úzce vymezený postup zřejmý, pokračuj v rozsahu a zaznamenej důkaz.

## Pracovní postup a ověření

1. Proveď read-only orientaci a porovnej issue a slice, pokud pro práci existují, jinak vlastníkem schválený rozsah přípravné práce, dále ADR, implementaci a stav změn.
2. Ověř cíle, soubory, testy, závislosti, výslovné ne-cíle a případné rozhodnutí čekající na vlastníka. Pokud se týká úkolu otevřená otázka v architektuře, vyřeš ji schváleným ADR; návrh nového ADR smí vzniknout jako přípravná práce, ale implementace závislá na jeho schválení se do schválení vlastníkem zastaví.
3. Navrhni co nejmenší změnu v dohodnutém rozsahu. Zachovej existující styl a strukturu; nerefaktoruj nesouvisející části. U chování nejprve napiš/přizpůsob testy, pokud to dává smysl.
4. Spusť relevantní ověřovací příkazy z repozitáře. Zaznamenej přesné příkazy a skutečné výsledky. Rozliš doménové/falešné testy od Windows/Corel integrační brány; neprovedený test není úspěšný test.
5. Aktualizuj slice, pokud existuje, a dokumentaci a připrav handoff: změny, důkazy, neprovedené kontroly, rizika, otevřené otázky a stav nezávislé kontroly.
6. Vyžaduj nezávislé posouzení podle `docs/control-layers.md` (testy; architektura/ADR/invarianty; dokumentace/slice). Autor změny může provést vlastní kontrolu, ale nesmí ji vydávat za nezávislé schválení ani sám uzavřít vlastní blokující nález.

Necommituj, nepushuj, nemerguj ani nenasazuj bez samostatného výslovného pokynu. Vlastník povolil globální Git credential helper pro svůj osobní GitHub účet; může se uplatnit i pro jiné repozitáře. Před externím zápisem ověř účet a oprávnění. Přístupové údaje nečti, nevypisuj ani nevkládej do repozitáře a neměň firemní AI přihlášení.

## Dokončení práce

Úkol je hotov pouze pokud jsou splněna všechna kritéria schváleného slice, u přípravných a dokumentačních prací schváleného rozsahu vlastníka, povinná ověření skutečně prošla, dokumentace odpovídá změněnému chování a nezůstává žádný blokující nález ani domyšlené rozhodnutí. Neprovedená povinná brána nebo nález předaný vlastníkovi znamená stav `BLOCKED / NEDOKONČENO`, nikoli hotovo; připrav handoff s přesným důvodem a otázkou pro vlastníka. Závěrečný report stručně uvádí změny, přesné ověření, zbývající blokátory a kdo musí udělat další schvalovací krok.
