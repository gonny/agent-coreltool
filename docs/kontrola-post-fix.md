# Nezávislá post-fix kontrola dokumentační sady

Datum: 13. 12. 2026

Kontrolovaná sada: `/workspace/scratch/agent-coreltool-docs/`

**Historický záznam:** níže uvedené stavy a verdikty platily při tehdejší kontrole scratch sady. Následně vlastník schválil ADR-0010 a aktivaci `AGENTS.md` v dokumentačním PR; [ADR-0014](adr/0014-rozmery-z-konverzace.md) následně změnilo tehdejší požadavek na předdefinovaný profil a pevný rozměr. Aktuální rozhodnutí a předpoklady prvního issue uvádí [index ADR](adr/README.md) a [slice 001](slices/001-prvni-stranka.md).

## Rozsah a nezávislost

Nezávislý delegovaný kontrolní agent `sa-0-28308dc9` nebyl autorem dokumentace ani jejích oprav. Prošel všech 20 tehdy existujících souborů včetně skryté `.github`, všech ADR 0001–0009, návrhu instrukcí, slice 001 a historické kontroly; srovnal nové pokyny vlastníka i všechna tvrzení o opravách z předchozí kontroly. Prověřil odkazy, obsah a vnitřní soulad, cílový repozitář pouze pro čtení a vybrané externí primární zdroje. Agent nic neupravoval. Níže je věrné shrnutí jeho vrácených nálezů; nápravné změny provedl autor sady až po kontrole, nikoli kontrolor. Tehdejší cesty a umístění řádků nemusí odpovídat současné verzi.

## Nálezy nezávislého kontrolora

### B1 — BLOCKING před finální podobou PR: stavové texty při aktivaci AGENTS

- Důkaz: `AGENTS.navrh.md:1–3,15` správně označuje soubor za neaktivní scratch návrh. `.github/copilot-instructions.md:3`, `docs/adr/README.md:17`, ADR-0006/0009 a `docs/srovnani-autonomni-kodovani.md:45–47` obsahují texty popisující aktivaci či verzování jako budoucí. Při doslovném převodu do aktivního `AGENTS.md` a následném merge by tyto údaje nebyly aktuální.
- Dopad: aktivní instrukce by zároveň tvrdily, že nejsou aktivní. Kontrolor doporučil při oprávněné přípravě PR upravit stavové texty na reálný stav či časově ukotvenou historii a zachovat schválená pravidla; ve scratch soubor nepřejmenovávat ani nekopírovat.
- Verdikt kontrolora: nebrání zahájení přípravy návrhu PR, ale blokuje finální převzetí doslovného znění bez úpravy kontextu a následné kontroly.
- Reakce autora: v `00-plan-prvni-slice.md`, části „Převod scratch návrhu do PR“, je konkrétní kontrolní seznam pro oprávněný převod nadpisu, stavového textu a bodu o návrhu v `AGENTS.navrh.md`, kontrolu ostatních stavových údajů, zachování historie a nezávislé ověření skutečného PR diffu. Aktivace a skutečná kontrola PR záměrně zůstávají budoucí bránou. Nezávislé ověření nápravy scratch plánu viz níže; převod PR dosud neproběhl.

### B2 — BLOCKING pro připravenost issue: neúplný kontrakt nejistého výsledku a úklidu

- Důkaz: `docs/architecture.md:87–93` požadovala pravidla opakovatelnosti a úklidu ve slice; původní `docs/slices/001-prvni-stranka.md:13–19,34–50` zakazoval falešný úspěch a skrytý overwrite, ale neurčoval hlášení a identifikaci částečného výsledku, opakování ani zacházení s otevřenými cizími dokumenty. `docs/testing.md:37–44` test cleanupu podmiňoval existencí definice.
- Dopad: po COM chybě není jasné, zda a který dokument vznikl, co může operace zavřít nebo změnit a zda je opakování bezpečné. Kontrolor doporučil testovatelný kontrakt pro selhání před i po vytvoření dokumentu, bezpečnou identifikaci, ochranu cizích dokumentů, způsob zacházení s vlastním částečným výsledkem a související testy. Bezpečnostně či produktově významné chování má schválit vlastník.
- Verdikt kontrolora: nebrání zahájení přípravy PR, ale před schválením slice a založením issue je třeba kontrakt doplnit, znovu posoudit a předložit vlastníkovi.
- Reakce autora: slice nyní navrhuje žádné skryté opakování, uzavírání ani mazání, rozlišení potvrzeného nevytvoření, částečného výsledku a nejistoty, sdělení identity jen při její bezpečné znalosti, ponechání částečného dokumentu a ochranu cizích dokumentů. Jde výslovně o konzervativní návrh podléhající schválení celého slice vlastníkem, nikoli o vymyšlené již schválené rozhodnutí. `docs/testing.md` doplňuje odpovídající falešné a cílové testy. Nezávislé ověření nápravy viz níže; schválení slice vlastníkem zůstává nutné.

### N1 — NON-BLOCKING: důkaz neukládání

- Původní `docs/testing.md:37,44,50–52` kladla důraz na Save/SaveAs a pracovní adresář; to samo nedokazuje absenci všech výstupů. Kontrolor uvedl také [Document.SaveAsCopy](https://community.coreldraw.com/sdk/api/draw/25/m/Document.SaveAsCopy) a doporučil zaznamenat relevantní výstupní operace i chybové cesty, porovnat účinky v izolovaném prostředí a u cílového testu výslovně uvést použité metody a hranice pozorování. Odlišit souborový výstup od pomocných zápisů CorelDRAW/OS. Nejde o důkaz, že je neukládání neproveditelné.
- Reakce autora: `docs/testing.md` uvádí SaveAsCopy a požaduje sledování všech relevantních operací, izolované prostředí, hranice pozorování a nepředstírání univerzálního důkazu z jediného adresáře. Skutečná instrumentace a běh na Windows zůstávají budoucí ověřovací bránou.

### N2 — NON-BLOCKING: nezadaný vzorek přerušované čáry

- ADR-0006 stanoví 1,5 mm, přerušovanou čáru, hairline a nulový radius, ale ne délky čárek a mezer, konkrétní preset ani barvu. Původní `docs/control-layers.md:12` používal slova „přesná geometrie a styl“, což mohlo vést k domyšlení přesného vzorku. Kontrolor doporučil testovat jen předepsané vlastnosti, určit toleranci a způsob měření a pro případně výrobně závazný vzorek vyžádat rozhodnutí vlastníka.
- Reakce autora: slice, testing a control-layers rozlišují předepsané vlastnosti od konkrétního vzorku a barvy; případná výrobní závaznost vyžaduje rozhodnutí. Tolerance a měření se musí určit před implementací, nikoli odhadnout jako již rozhodnuté.

### N3 — NON-BLOCKING: příliš obecný veřejný vstup

- Původní `docs/slices/001-prvni-stranka.md:9,13,19,25,36,40,50` a `docs/testing.md:32–38` správně požadovaly výslovný profil a odmítnutí chybějícího/nejasného profilu, avšak neuváděly transportově neutrální příklady volání a minimálních výsledků. Kontrolor nedoporučil libovolně zvolit MCP/CLI či jiný transport.
- Reakce autora: slice nyní uvádí příklad požadavku s přesným ID/verzí, odmítnutí chybějícího nebo nejednoznačného profilu a pozorovatelné významy úspěchu a chyb bez předpisu transportu či drátového formátu.

## Zpětné ověření předchozí kontroly

| Předchozí bod | Zjištění nezávislého kontrolora |
|---|---|
| Schválení AGENTS | Obsah návrhu vlastník dle zadání schválil; aktivace neproběhla. Převod vyžaduje ošetřit B1. |
| Identita profilu | `etiketou-30x40`, verze 1, šířka 30 mm, výška 40 mm a orientace na výšku jsou doplněny; zdrojem je rozhodnutí vlastníka v ADR-0006. Formát/úložiště nejsou tím rozhodnuty. |
| Ukládání první slice | Slice vytváří stránku s linií našití; konzistentně neukládá a nevolí cestu, operátor ukládá sám. Automatické ukládání a kolize jsou pozdější samostatná slice; k důkazům viz N1. |
| Ochrana originálu a výstupu | Absolutní zákaz přepisu zákaznického originálu je oddělen od požadavku výslovného souhlasu s přepisem jiného existujícího výstupu. |
| Lidské review a Copilot merge | Lidské schválení před merge je povinné; technické oprávnění záleží na režimu a pravidlech. [Cloud agent sám PR neschválí ani nesloučí](https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/risks-and-mitigations). |
| Definice hotovo | Neprovedená povinná brána a otevřený blokující nález nemohou být vykázány jako hotová práce. |
| Veřejný vstupní kontrakt | Explicitní profil a odmítnutí chybějícího/nejasného profilu jsou vyžadovány; zpřesnění viz N3. |
| Kolizní scénáře | Po rozhodnutí vlastníka jsou přesunuty do pozdější slice ukládání; v první slice se ověřuje neukládání. |
| Struktura Python projektu | ADR-0003 a architektura odlišují historicky zvolený root layout od současného Python Guide, který upřednostňuje `src/` pro instalovatelný projekt, ale připouští flat layout. Kontrolor ověřil současný obsah přímo v prohlížeči kvůli odlišnému výsledku extrakce. |
| Překlep a alternativní název | Původně hlášený překlep není v aktuální architektuře přítomen; dokumenty netvrdí, že alternativní jméno určitě ignoruje každý harness. Konkrétní načítání nebylo ověřeno. |

## Důkazy a omezení

Kontrolor programově prověřil 24 relativních markdownových odkazů; tehdy jediný chybějící cíl byl předem známý tento report, který v době kontroly teprve vznikal. Historická `docs/kontrola-nezavisla.md` je výslovně označena jako tehdejší stav, ADR-0004 zachovává původní výrok s odkazem na částečnou náhradu ADR-0009 a ADR-0006 popisuje změnu rozsahu. Kontrolor neměl nezávislý předchozí snapshot celé sady, proto nepotvrdil doslovnou shodu každé starší verze.

Kontrolor ověřil lokální repozitář read-only: čistý stav `master...origin/master`. Neověřoval implementaci, CI, Windows/Corel běh či licenci, skutečné načítání návrhu harnessu, ochrany větve, oprávnění konkrétního režimu Copilota, vzdálené PR/issue ani celé původní zadání z předchozí fáze. Vybrané externí zdroje otevřel, všechny citované práce kompletně nerecenzoval. Neprovedené integrační ověření není úspěšný test.

## Nezávislé ověření opravy nálezů

Druhý delegovaný kontrolní agent `sa-0-bee1d40d`, který dokumentaci nepsal ani neopravoval, po opravách znovu přečetl tehdy všech 21 Markdown souborů a ověřil 24 lokálních odkazů bez chyb. Jeho verdikt: B1 je **FIXED ve scratch** díky checklistu, přičemž skutečný oprávněný převod a kontrola PR diffu zůstávají budoucí branou; B2 je **FIXED jako dokumentační návrh**, který není vydáván za schválený vlastníkem. N1–N3 jsou v návrhu ošetřeny. Přípravu PR lze se samostatným oprávněním zahájit, první issue zatím nikoli.

Druhý kontrolor navíc upozornil, že bezpečnostně významné chování po schválení musí být zaznamenáno také v ADR před závislou implementací, a doporučil zahrnout do checklistu všechna stavová ADR včetně ADR-0001. Následná reakce autora: checklist výslovně zahrnuje všechna ADR a byl vytvořen [ADR-0010](adr/0010-chybove-stavy-prvni-slice.md), jasně označený **návrh, neschváleno**; slice a plán obsahují podmínku schválení vlastníkem a zaznamenání přijetí před závislou implementací. Toto poslední doplnění vzniklo až po druhé kontrole a samo není jejím původním výsledkem. Dále bylo výslovně doplněno, že stránka obsahuje linii našití. Druhý kontrolor neověřoval úplný původní text prvního agenta, pouze dostupný report, tehdejší historickou kontrolu a dokumenty; neověřoval ani reálný Windows/Corel běh, vzdálený stav nebo skutečné schválení mimo dodaný kontext.

## Tehdejší verdikt a následné kroky

Podle nezávislých kontrolorů lze zahájit přípravu dokumentačního PR, až k tomu bude oprávnění; finální převod a kontrola aktivních stavových textů a lidské review jsou nutné před jeho sloučením. První issue nyní nezakládat: dokumentační základna a `AGENTS.md` zatím nejsou v repozitáři aktivovány/verzovány a celý slice včetně bezpečnostního rozhodnutí ADR-0010 není schválen vlastníkem. Po schválení je nutné zaznamenat přijetí ADR-0010 ve verzované dokumentační základně před založením issue; neudělené schválení nelze nahradit závěrem kontrolora.

Tento report sám není PR ani issue. Žádné PR, aktivace, commit či push jím nebyly provedeny.
