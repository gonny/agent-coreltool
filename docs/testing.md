# Strategie testování

## Cíl a prostředí

Testy oddělují pravidla, která lze spolehlivě ověřit v kontejneru bez CorelDRAW, od skutečné kompatibility s COM a CorelDRAW 2024. Cílový runtime je 64bit CPython na Windows; Python 3.13, pokud to závislosti dovolí, jinak 3.12. Kontejner není důkazem funkčnosti COM adaptéru.

Testovací sada následuje kořenovou strukturu `tests/` podle Hitchhiker’s Guide, s oddělením jednotek, portových kontraktů, falešných adaptérů a cílových integračních testů. Testy se importují z balíčku v kořeni repozitáře; nevytvářejte pro ně náhodný import path workaround.

## Vrstvy

### 1. Jednotkové testy domény

Umístění: `tests/unit/domain/`.

Testovat bez COM/CorelDRAW:

- typy rozměrů a převody jednotek (jednoznačně v mm na doménovém rozhraní); chybné, nulové, záporné nebo neúplné rozměry odmítnout podle doménové specifikace;
- zadané rozměry včetně prvního ověřovacího příkladu šířky 30 mm a výšky 40 mm a alespoň jednoho dalšího platného rozměru, kde šířka přesahuje výšku; ověřit správné přiřazení šířky a výšky bez automatického prohození či vnucení orientace. Příklad není povinným profilem ani výchozí hodnotou;
- výpočet a validaci výchozí linie našití: vnitřní obdélník 1,5 mm od každého okraje, přerušovaná hairline bez radiusu podle ADR-0014; jednotlivě ověřit výslovnou úpravu odstupu, stylu čáry, tloušťky a radiusu operátorem v podporované podobě a u každé změny zachování ostatních výchozích parametrů;
- oddělení pojmů stránka/finální formát, linie našití, bezpečná zóna a spadávka;
- vysvětlené odmítnutí či vyjasnění chybějících/nejasných rozměrů a geometricky neproveditelných parametrů, nikoli automatický odhad; chybějící profil není chyba;
- invariantu, že první use case vytváří stránku a linii ve výchozí nebo operátorem změněné podobě, nikoli další výrobní prvky, a neukládá výstup.

Hodnotu cca 150 × 150 mm nebrat jako validovaný hard limit bez nového rozhodnutí. Tolerance, zaokrouhlování, interní jednotka a zacházení s nevalidními číselnými hodnotami budou výslovně specifikovány před implementací doménového kontraktu.

### 2. Testy aplikačních případů použití a portových kontraktů

Umístění: `tests/contract/`.

Každá implementace výstupního portu musí splnit stejnou sadu kontraktových testů. Kontrakt ověřuje význam operace, parametry stránky, očekávaný výsledek a definované selhání bez závislosti na technologii. Falešný Corel adapter má být implementací stejného portu, nikoli jiným API pro pohodlí testu.

Ověřit, že aplikace:

- předává do portu pouze validovaný požadavek s jednoznačnými rozměry a výslednými parametry linie;
- veřejný vstupní kontrakt přijme přirozenojazyčný požadavek s rozměry bez uvedení profilu, uplatní výchozí linii nebo výslovné změny jednotlivých parametrů operátora a předá jej správnému případu použití; ověřit i zadání navazující na jednoznačný kontext konverzace. Chybějící či nejednoznačné rozměry, jednotky nebo pořadí šířky a výšky bez jednoznačného kontextu vedou k vyjasnění, neplatná nebo neproveditelná geometrie k bezpečnému odmítnutí, vždy bez vytvoření dokumentu (test nepředepisuje konkrétní transport);
- hlásí srozumitelný úspěch nebo strukturované selhání;
- v první slice předává požadavek na stránku i linii a nevolá žádné uložení ani nevytváří či nemění výstupní soubor; cíl a kolize jsou až v samostatné pozdější slice ukládání;
- při selhání před i po vytvoření dokumentu rozlišuje potvrzené nevytvoření, částečný výsledek a neznámý stav podle slice 001, identitu uvádí jen když je bezpečně známa, nepředstírá úspěch a nevytváří duplicitní práci skrytým opakováním;
- neuzavírá, nemaže ani nemění cizí otevřené dokumenty a při chybě automaticky neuklízí ani vlastní částečný dokument; simulovat i nemožnost potvrdit identitu.

### 3. Testy adaptérů s falešným COM backendem

Umístění: `tests/adapters/`.

`CorelDrawDocumentCreation` realizuje port bez importu COM při běhu bez CorelDRAW; falešný `com_client` nahrazuje Dispatch, Application, Document, Page, Layer, Shape a Outline. Testy ověřují pořadí `CreateDocument`, nastavení jednotek, `SetSize`, vytvoření obdélníku, styl a tloušťku, chybové stavy a absenci Save/close/delete metod. Windows závislost `pywin32` je pouze volitelné extra `corel`.

Falešný backend simuluje potřebné chování na hranici portu a zaznamenává volání bez Windows/COM. V první slice testovat mapování jednotek, více platných rozměrů včetně případu se šířkou větší než výška a výchozích i jednotlivě operátorem změněných vlastností linie (odstup, styl, tloušťka, radius), stavy úspěch/chyba, nepřítomnost uzavírání/mazání cizích i vlastních částečných dokumentů po chybě a absenci všech relevantních operací pro uložení nebo kopii výstupu včetně `Save`, `SaveAs`, `SaveAsCopy` a chybových cest. Nepodporovanou nebo nejednoznačnou změnu parametru nelze potichu nahradit jinou. Konkrétní vzorek čárek a barva nejsou ADR předepsány. Testy volby cíle a kolize patří až do slice automatického ukládání. Falešný backend nenahrazuje integrační test skutečného CorelDRAW.

### 4. Integrační testy CorelDRAW na licencovaném Windows

Umístění: `tests/integration/corel/`, značka `corel_integration`.

Slice 002 integrace ověřuje povinné kóty mimo dokument, text 6 pt a formát `xx,xx mm`, dvě dírky o průměru 2,5 mm, center line, boční sewing linie o délce výška minus 3 mm a pojmenované objekty s tolerancí 0,01 mm. Tyto integrační testy se v tomto Linuxovém prostředí nespouštějí.

Povinné ověření cílového adaptéru před přijetím/uvedením funkce, která se CorelDRAW dotýká. Spouští se na licencovaném Windows počítači s CorelDRAW 2024 (API verze 25), 64bit Pythonem odpovídající verze a dostupnou COM integrací. V první slice ověřit nový otevřený dokument a jedinou stránku pro první příklad šířky 30 mm a výšky 40 mm i další platný rozměr se šířkou větší než výška; výchozí linii 1,5 mm od každého okraje, přerušovaný styl, hairline a nulový radius, dále jednotlivé podporované úpravy odstupu, stylu, tloušťky a radiusu operátorem a bezpečné chybové chování. U každé úpravy ověřit zachování ostatních výchozích parametrů. Hodnoty a příklady vycházejí z ADR-0014, nikoli z povinného profilu. Ověřit, že slice nevolá ukládání a nevytváří ani nemění výstupní soubor; operátor ukládá sám. Jde o zákaz uložení výstupu slice, nikoli tvrzení, že CorelDRAW či OS nikdy nezapisují své pomocné soubory. Test cíle a kolize patří až do samostatné pozdější slice ukládání. Zákaznický originál se nikdy nepřepisuje. Ověření grafiky/exportu není součástí prvního slice.

Před testem zvolit vyhrazený dočasný pracovní adresář; nepoužívat zákaznické soubory ani reálný výstup. Test nesmí vyžadovat ani zapisovat hesla či tokeny. Pokud test vyžaduje interakci/licenci, operátor ji zajišťuje mimo testovací kód a CI tajemství.

Pro doložení neukládání zaznamenat všechny relevantní výstupní operace na hranici adaptéru v úspěšných i chybových cestách a porovnat souborové efekty ve vymezeném izolovaném testovacím prostředí. Na Windows uvést použitou instrumentaci či jiný ověřitelný postup a její hranice; samotný prázdný pracovní adresář nebo chybějící cesta dokumentu nestačí pro univerzální tvrzení. Zvlášť doložit simulovatelné selhání před a po vytvoření dokumentu, ponechání částečného dokumentu a ochranu cizího dokumentu podle slice 001; co na cílovém prostředí nelze bezpečně vyvolat, uvést jako neprovedenou bránu, nikoli úspěch.

### 5. End-to-end testy

Nejsou branou pro první slice. Pozdější end-to-end ověření musí respektovat lidské potvrzení grafiky a nesmí simulovat potvrzení člověka tím, že jen existuje soubor. Výrobní PDF či předání do výrobního programu vyžaduje vlastní schválené slice a testovací kritéria.

## Navržené rozložení

```text
tests/
    unit/
        domain/
        application/
    contract/
    adapters/
    integration/
        corel/
```

Při implementaci deklarujte pytest značku `corel_integration` v projektové konfiguraci, aby byla cílová integrace explicitní. Testovací závislosti mají být pouze vývojové; COM závislost instalujte/aktivujte jen pro kompatibilní Windows runtime podle ověřené projektové konfigurace.

## Příkazy

Spouštět z kořene repozitáře; příkazy jsou cílové příkazy navržené pro budoucí strukturu, ne tvrzení, že současný repozitář už má implementaci nebo závislosti nainstalované.

```powershell
# Rychlá sada v kontejneru nebo běžném vývojovém prostředí (bez CorelDRAW)
python -m pytest -q tests/unit tests/contract tests/adapters

# Včetně CLI transportu bez CorelDRAW
python -m pytest -q tests/unit tests/contract tests/adapters tests/cli

# Všechny testy kromě označené Windows/Corel integrace
python -m pytest -q -m "not corel_integration"

# Pouze integrační testy – licencovaný Windows/CorelDRAW 2024
python -m pytest -q tests/integration/corel -m corel_integration
```

Pokud budou vybrány vývojové extra v `pyproject.toml`, jejich instalace bude uvedena v projektovém setupu. Nezakládat instalaci ani přesnou verzi závislosti odhadem; nejprve ověřit kompatibilitu s Pythonem 3.13, případně zvolit 3.12 a zapsat zdůvodnění.

## Brány a evidence

- PR/issue výsledek uvádí přesný příkaz, runtime a pass/fail; chybějící Corel prostředí označí integraci jako neprovedenou, ne jako úspěšnou.
- Rychlé testy spouští automatizace; obvyklý uživatelský vstup je jen licencovaný integrační test, případně ruční schválení tohoto kroku.
- Přeskakovaný test není zelený výsledek. Každé vynechání musí mít důvod a vlastníka.
- Pokud pozdější slice vyžaduje integrační soubory, vytvářejí se v dočasném prostoru; test po sobě bezpečně uklidí vlastní artefakty, nikoli cizí soubory. První slice souborový výstup nevytváří.


## Kontroly po revizi PR #22

Rychlá sada pro PR používá Python 3.13 na Linuxu a vynechává značku `corel_integration`. Zahrnuje průchod z CLI přes aplikační vrstvu do skutečného adaptéru s falešným COM. Kontroluje i neúspěšné skrytí kotvy, zachování cizího dokumentu a přesnost vstupů podle [ADR-0016](adr/0016-odsazeni-a-kontroly.md).

Na licencovaném Windows ověřte také skutečný text kót včetně desetinné čárky, jeho umístění mimo stránku a vlastnosti čar. Testy ponechávají nové dokumenty otevřené bez uložení. Vizuální potvrzení je na člověku. Zelená rychlá sada tento běh ani potvrzení nedokládá.

Použité vlastnosti CorelDRAW 2024 popisují [Dimension](https://community.coreldraw.com/sdk/api/draw/25/c/dimension), [DimensionLinear](https://community.coreldraw.com/sdk/api/draw/25/c/dimensionlinear), [Rectangle](https://community.coreldraw.com/sdk/api/draw/25/c/rectangle) a [OutlineStyle](https://community.coreldraw.com/sdk/api/draw/25/c/outlinestyle).
