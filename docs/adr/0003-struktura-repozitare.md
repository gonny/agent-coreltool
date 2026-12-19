# ADR-0003: Struktura Python repozitáře

- Stav: Přijato jako projektový základ dodaný vlastníkem.
- Kontext při přijetí rozhodnutí: repozitář obsahoval pouze README, licenci a `.gitignore`; struktura implementace nebyla určena.

## Rozhodnutí

Projekt přebírá konkrétní historický kořenový layout z Kenneth Reitz, *The Hitchhiker’s Guide to Python*, kapitola 4 „Writing Great Code“, část „Structuring Your Project“: přehledný kořenový Python balíček, oddělené `docs/` a kořenové `tests/`, jasné závislosti mezi moduly, bez nadbytečného opakovaného vnoření. Jde o výslovnou volbu tohoto projektu, nikoli tvrzení, že jde o jediné nebo současné obecné doporučení.

Konkrétní importní jméno balíčku a balíčkovací backend mohou být upřesněny před první implementací, ale změna základní struktury vyžaduje aktualizaci ADR. Návrhový strom je v `docs/architecture.md`.

## Důsledky

Kód, dokumentace a testy mají předvídatelná místa. Doména, aplikace a adaptéry jsou oddělené podle odpovědností. Agent nesmí přidávat `src/` nebo další wrapper adresář jako automatický zvyk bez rozhodnutí. Současná verze Hitchhiker’s Guide upřednostňuje pro instalovatelné knihovny layout `src/` a výslovně uvádí, že kořenový/flat layout zůstává použitelný; tato ADR záměrně zachovává dříve zvolený historický vzor. Změna vyžaduje nové rozhodnutí vlastníka.

## Reference

Kenneth Reitz, [původní článek „Repository Structure and Python“ (2013)](https://kennethreitz.org/essays/2013-01-repository_structure_and_python). Srovnejte se současnou verzí kapitoly 4, [„Structuring Your Project“ – The Hitchhiker’s Guide to Python](https://docs.python-guide.org/writing/structure/), která dnes upřednostňuje `src/` pro instalovatelné balíčky, ale flat layout stále připouští.
