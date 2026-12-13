# Strategie testování

## Cíl a prostředí

Testy oddělují pravidla, která lze spolehlivě ověřit v kontejneru bez CorelDRAW, od skutečné kompatibility s COM a CorelDRAW 2024. Cílový runtime je 64bit CPython na Windows; Python 3.13, pokud to závislosti dovolí, jinak 3.12. Kontejner není důkazem funkčnosti COM adaptéru.

Testovací sada následuje kořenovou strukturu `tests/` podle Hitchhiker’s Guide, s oddělením jednotek, portových kontraktů, falešných adaptérů a cílových integračních testů. Testy se importují z balíčku v kořeni repozitáře; nevytvářejte pro ně náhodný import path workaround.

## Vrstvy

### 1. Jednotkové testy domény

Umístění: `tests/unit/domain/`.

Testovat bez COM/CorelDRAW:

- typy rozměrů a převody jednotek (jednoznačně v mm na rozhraní profilu); chybné, nulové, záporné nebo neúplné rozměry odmítnout podle doménové specifikace;
- načtení/validaci profilu `etiketou-30x40` v1, šířky 30 mm, výšky 40 mm a orientace na výšku podle rozhodnutí vlastníka v ADR-0006;
- výpočet a validaci linie našití: vnitřní obdélník 1,5 mm od každého okraje, přerušovaná hairline bez radiusu podle ADR-0006;
- oddělení pojmů stránka/finální formát, linie našití, bezpečná zóna a spadávka;
- odmítnutí chybějícího/nejednoznačného profilu, nikoli automatický odhad;
- invariantu, že první use case vytváří stránku a tuto linii, nikoli další výrobní prvky, a neukládá výstup.

Hodnotu cca 150 × 150 mm nebrat jako validovaný hard limit bez nového rozhodnutí. Tolerance, zaokrouhlování, interní jednotka a zacházení s nevalidními číselnými hodnotami budou výslovně specifikovány před implementací doménového kontraktu.

### 2. Testy aplikačních případů použití a portových kontraktů

Umístění: `tests/contract/`.

Každá implementace výstupního portu musí splnit stejnou sadu kontraktových testů. Kontrakt ověřuje význam operace, parametry stránky, očekávaný výsledek a definované selhání bez závislosti na technologii. Falešný Corel adapter má být implementací stejného portu, nikoli jiným API pro pohodlí testu.

Ověřit, že aplikace:

- předává do portu pouze validovaný požadavek a zvolený profil;
- veřejný vstupní kontrakt přijme požadavek s výslovně zvoleným profilem a předá jej správnému případu použití; chybějící nebo nejednoznačný profil vrátí strukturované bezpečné odmítnutí bez odhadu (test nepředepisuje konkrétní transport);
- hlásí srozumitelný úspěch nebo strukturované selhání;
- v první slice předává požadavek na stránku i linii a nevolá žádné uložení ani nevytváří či nemění výstupní soubor; cíl a kolize jsou až v samostatné pozdější slice ukládání;
- při selhání před i po vytvoření dokumentu rozlišuje potvrzené nevytvoření, částečný výsledek a neznámý stav podle slice 001, identitu uvádí jen když je bezpečně známa, nepředstírá úspěch a nevytváří duplicitní práci skrytým opakováním;
- neuzavírá, nemaže ani nemění cizí otevřené dokumenty a při chybě automaticky neuklízí ani vlastní částečný dokument; simulovat i nemožnost potvrdit identitu.

### 3. Testy adaptérů s falešným COM backendem

Umístění: `tests/adapters/`.

Falešný backend simuluje potřebné chování na hranici portu a zaznamenává volání bez Windows/COM. V první slice testovat mapování jednotek, rozměrů a předepsaných vlastností linie, stavy úspěch/chyba, nepřítomnost uzavírání/mazání cizích i vlastních částečných dokumentů po chybě a absenci všech relevantních operací pro uložení nebo kopii výstupu včetně `Save`, `SaveAs`, `SaveAsCopy` a chybových cest. Konkrétní vzorek čárek a barva nejsou ADR předepsány. Testy volby cíle a kolize patří až do slice automatického ukládání. Falešný backend nenahrazuje integrační test skutečného CorelDRAW.

### 4. Integrační testy CorelDRAW na licencovaném Windows

Umístění: `tests/integration/corel/`, značka `corel_integration`.

Povinné ověření cílového adaptéru před přijetím/uvedením funkce, která se CorelDRAW dotýká. Spouští se na licencovaném Windows počítači s CorelDRAW 2024 (API verze 25), 64bit Pythonem odpovídající verze a dostupnou COM integrací. V první slice ověřit vytvoření nového otevřeného dokumentu, jedinou stránku profilu `etiketou-30x40` v1 (šířka 30 mm, výška 40 mm, na výšku; ADR-0006), linii 1,5 mm od každého okraje, její přerušovaný styl, hairline a nulový radius, i bezpečné chybové chování. Ověřit, že slice nevolá ukládání a nevytváří ani nemění výstupní soubor; operátor ukládá sám. Jde o zákaz uložení výstupu slice, nikoli tvrzení, že CorelDRAW či OS nikdy nezapisují své pomocné soubory. Test cíle a kolize patří až do samostatné pozdější slice ukládání. Zákaznický originál se nikdy nepřepisuje. Ověření grafiky/exportu není součástí prvního slice.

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
