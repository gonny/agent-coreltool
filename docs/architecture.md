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
          CorelDRAW COM adaptér       profil / souborový adaptér
```

Jde o logické hranice, nikoli závazek k počtu tříd nebo procesů. Konkrétní transport přirozenojazyčného nástroje (CLI, MCP nebo jiné rozhraní) není tímto dokumentem rozhodnut; musí být zvolen samostatně, pokud bude mít důsledky pro uživatele nebo architekturu.

### Doména

- Obsahuje význam výrobního požadavku, jednoznačné rozměry a pravidla profilů.
- Neimportuje COM, CorelDRAW API, souborový dialog ani transport AI.
- Neodhaduje výrobní hodnoty.
- Udržuje pojmy finální rozměr, linie našití, bezpečná zóna a spadávka oddělené.

### Aplikační vrstva

- Orchestrace případů použití a kontrola vstupních předpokladů.
- Převádí validovaný požadavek na volání portu; drží pravidla pro bezpečné vytvoření nového dokumentu.
- Poskytuje jasný výsledek operace a chybové stavy pro AI nástroj i operátora.
- Neobsahuje technologické detaily COM.

### Porty a adaptéry

- Port popisuje záměrnou konverzaci, například vytvoření dokumentu/page nebo načtení schváleného profilu; nevystavuje surové Corel API.
- CorelDRAW 2024 adaptér realizuje port přes COM na Windows v 64bit CPythonu.
- Testovací falešný adaptér realizuje stejný kontrakt bez CorelDRAW a zaznamená volání/výsledky.
- Profilový a souborový adaptér nesmí potichu měnit původní dokument nebo existující cíl.
- Směr závislostí je dovnitř: adaptéry závisí na portech a doménových typech, nikoli naopak.

## První slice

První slice vytvoří nový otevřený dokument s jedinou stránkou a linií našití podle profilu `etiketou-30x40` v1: šířka 30 mm, výška 40 mm, na výšku; zdroj hodnot [ADR-0006](adr/0006-vyrobni-profily.md). Linie je vnitřní obdélník 1,5 mm od okraje, přerušovaná hairline bez radiusu. Slice dokument neukládá, operátor si jej případně uloží sám; volba cesty a kolize automatického ukládání jsou samostatná pozdější slice ([ADR-0009](adr/0009-prvni-slice-linie-a-ukladani.md)). Port a výstup musí dát AI čitelný stav úspěchu nebo bezpečné selhání. Nesmí přidat safe area, spadávku, grafiku, preflight, další výrobní prvky ani export.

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
        profiles/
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
- Neznámá volba nebo chybějící profil vede k vysvětlenému zastavení, nikoli k domýšlení.

## Otevřené otázky – bez tichého rozhodnutí

- Přesná technologie/transport AI nástroje.
- Správa, formát a verzování souborů výrobních profilů.
- Konkrétní COM volání a pravidla připojení/odpojení CorelDRAW.
- Konkrétní balíčkovací backend a přesná sada závislostí.

Každá z těchto voleb musí být před implementací, která na ní závisí, doplněna schváleným ADR. Issue slice smí obsahovat pouze návrh takové volby; nenahrazuje schválení ADR vlastníkem.
