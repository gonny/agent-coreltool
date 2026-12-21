# Architektura

## Rozhodovací základ

Primární návrhový rámec je John Ousterhout, *A Philosophy of Software Design*: omezovat složitost, jasně skrývat informace a upřednostnit malé množství hlubokých modulů s užitečným rozhraním před množstvím mělkých vrstev. Strukturální vzor je Alistair Cockburn, Hexagonal Architecture (Ports and Adapters): aplikační logika má být testovatelná bez UI a bez konkrétní vnější technologie. Rozložení Python repozitáře vychází z Kenneth Reitz, *The Hitchhiker’s Guide to Python*, kapitola 4, „Writing Great Code / Structuring Your Project“.

## Hranice

Zamýšlený tok závislostí:

```text
AI přirozenojazyčný nástroj / případně operátorský vstup
                         │ vstupní adaptér
                         ▼
                aplikační případ použití
                  ┌──────┴──────┐
                  ▼             ▼
                doména       výstupní porty
                                │
                   ┌────────────┴────────────┐
                   ▼                         ▼
          CorelDRAW COM adaptér       jiné adaptéry dle potřeby
```

Jde o logické hranice, nikoli závazek k počtu tříd nebo procesů. První transport přirozenojazyčného nástroje je CLI s JSON výstupem podle [ADR-0015](adr/0015-cli-json-ai-transport.md). MCP může být později tenká vrstva nad stejným případem použití, nikoli nová doménová nebo COM implementace.

### Doména

- Obsahuje význam výrobního požadavku, jednoznačné rozměry a pravidla parametrů linie, včetně výchozí hodnoty a výslovných úprav operátora.
- Neimportuje COM, CorelDRAW API, souborový dialog ani transport AI.
- Neodhaduje výrobní hodnoty.
- Udržuje pojmy finální rozměr, linie našití, bezpečná zóna a spadávka oddělené.

### Aplikační vrstva

- Orchestrace případů použití a kontrola vstupních předpokladů.
- Převádí validovaný požadavek na volání portu; drží pravidla pro bezpečné vytvoření nového dokumentu.
- Poskytuje jasný výsledek operace a chybové stavy pro AI nástroj i operátora.
- Neobsahuje technologické detaily COM.

### Porty a adaptéry

- Port popisuje záměrnou operaci, například vytvoření dokumentu a stránky podle validovaného zadání; nevystavuje surové Corel API.
- CorelDRAW 2024 adaptér realizuje port přes COM na Windows v 64bit CPythonu.
- Testovací falešný adaptér realizuje stejný kontrakt bez CorelDRAW a zaznamená volání/výsledky.
- Případný souborový adaptér nesmí potichu měnit původní dokument nebo existující cíl; první slice neukládá.
- Směr závislostí je dovnitř: adaptéry závisí na portech a doménových typech, nikoli naopak.

## První slice

První slice vytvoří nový otevřený dokument s jedinou stránkou podle rozměrů zadaných operátorem v konverzaci a linií našití. Výchozí linie je vnitřní obdélník 1,5 mm od každého okraje, přerušovaná hairline bez radiusu; operátor může parametry výslovně změnit. Rozměr 30 × 40 mm je první ověřovací příklad, nikoli pevně daný rozměr či povinný profil ([ADR-0014](adr/0014-rozmery-z-konverzace.md)). Před voláním výstupního portu se ověří úplnost a platnost rozměrů i výsledných parametrů; chybějící profil není chyba. Slice dokument neukládá, operátor si jej případně uloží sám; volba cesty a kolize automatického ukládání jsou samostatná pozdější slice ([ADR-0009](adr/0009-prvni-slice-linie-a-ukladani.md)). Port a výstup musí dát AI čitelný stav úspěchu nebo bezpečné selhání. Nesmí přidat safe area, spadávku, grafiku, preflight, další výrobní prvky ani export.

## Druhý slice

Slice 002 rozšiřuje validovaný požadavek o povinné rozměrové kóty a volitelné dírky, center line a boční sewing tvar. Doména drží výchozí 2,5 mm dírku, 3,25 mm odsazení, custom dash 11:11 a geometrickou validaci bočních linií. COM adaptér zůstává za výstupním portem a nesmí změnit invarianty neukládání, ochrany cizích dokumentů a chybových stavů.

Kóty mimo stránku se vytvářejí skutečnými Corel linear dimension objekty přes `Layer.CreateLinearDimension`. Pomocný bezobrysý anchor vytváří snap pointy mimo měnící stránku; kótové objekty se pojmenují a text/units se nastaví přes oficiální API. Document size se o ně nezvětšuje. Podrobnosti, názvy objektů a ověřené COM enumy jsou v [slice 002](slices/002-vyrobni-prvky.md).

## Navržené Python rozložení

Následující strom je návrh při zahájení implementace, nikoli tvrzení, že soubory v repozitáři již existují. Je zvolen historický přímočarý kořenový balíček, `docs/` a kořenové `tests/` podle původního příkladu kapitoly 4 Hitchhiker’s Guide; současná verze průvodce dnes upřednostňuje `src/` pro instalovatelné balíčky, ale flat layout připouští. Zde jde o výslovně převzaté projektové rozhodnutí, ne o obecné aktuální doporučení; změna vyžaduje nové ADR.

```text
README.md
LICENSE
AGENTS.md
pyproject.toml                 # metadata/test config, až po ověření závislostí
.github/copilot-instructions.md
agent_coreltool/
    __init__.py
    domain/
    application/
    ports/
    adapters/
        coreldraw/
    ai_tool/
docs/
    intent.md
    architecture.md
    testing.md
    adr/
    slices/
tests/
    unit/
    contract/
    adapters/
    integration/
```

`agent_coreltool/` je pracovní návrh importního jména; pokud implementace zvolí jiné, aktualizuje se dokumentace a rozhodnutí se zaznamená. Přesná granularita modulů se určí podle odpovědností a skutečné složitosti, ne vytvořením každého adresáře preventivně.

## Testovatelnost a selhání

- Doménové testy běží bez Windows a CorelDRAW.
- Portové kontrakty testují falešné adaptéry; COM adaptér ověřuje integrační test na licencovaném stroji.
- COM chyby překládají adaptérem stabilní, srozumitelné selhání; COM výjimky ani surové objekty nepronikají do domény.
- Operace s nejistým výsledkem nesmí být bezdůvodně opakovány, protože selhání může způsobit duplicitní dokument nebo přepsání; opakovatelnost a cleanup pravidla se specifikují v příslušném issue slice.
- Chybějící nebo nejednoznačný rozměr či potřebný parametr vede k vysvětlenému zastavení a případnému dotazu, nikoli k domýšlení. Předdefinovaný profil se nevyžaduje.

## Otevřené otázky – bez tichého rozhodnutí

- Případná budoucí tvorba a správa profilů z konverzace; první implementace výrobní profily nezavádí ani je nevyžaduje.
- Konkrétní balíčkovací backend a přesná sada závislostí.

Každá z těchto voleb musí být před implementací, která na ní závisí, doplněna schváleným ADR. Issue slice smí obsahovat pouze návrh takové volby; nenahrazuje schválení ADR vlastníkem.
