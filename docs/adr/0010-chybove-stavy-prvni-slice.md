# ADR-0010: Chybové stavy a částečný dokument v první slice

- Stav: **Přijato; vlastník Jan Šnobl schválil ADR-0010 v navržené podobě dne 2026-12-13.**
- Kontext: COM operace může selhat před vytvořením dokumentu nebo po něm a výsledek nemusí být jistý. Je třeba chránit otevřené dokumenty operátora, zabránit duplicitní práci a nepředstírat úspěch.

## Schválené rozhodnutí

- Při selhání se operace skrytě neopakuje; chyba nezpůsobí automatické uzavření ani mazání dokumentu. Existující cizí dokumenty se nemění ani neuzavírají.
- Výsledek odliší prokazatelně nevytvořený dokument, částečný výsledek a neznámý stav. Identita nového dokumentu se operátorovi sdělí pouze tehdy, je-li jednoznačně známa; jinak se výslovně sdělí nejistota a požádá o kontrolu. Nelze-li prokázat příslušnost dokumentu k operaci, nepovažuje se za vlastní.
- Částečně vytvořený dokument zůstane otevřený k ručnímu posouzení. První slice jej neukládá; postup neuděluje oprávnění k přepsání originálu ani k nakládání s jinými dokumenty.
- Kontrakt je rozepsán ve slice 001 a jeho ověření v testovací strategii. Není zde zvolen konkrétní COM mechanismus, transport ani zaručena dostupnost identifikace za všech okolností.

## Schválení a dopady

Schválení ze dne 2026-12-13 pokrývá výše uvedený kontrakt chybových stavů, identifikace a ochrany otevřených dokumentů, bez skrytého opakování, automatického zavírání, mazání či ukládání částečného výsledku. Vlastník zároveň schválil pokračování k dokumentačnímu PR a aktivaci schválených instrukcí `AGENTS.md` v tomto PR. Schválení ADR-0010 samo nedokládá schválení celého slice 001 ani lidské review či merge PR. Před prvním issue zůstává nutné výslovné schválení celého slice vlastníkem a začlenění dokumentační základny do výchozí větve po lidském review. Technická proveditelnost musí být ověřena na cílovém licencovaném Windows/CorelDRAW 2024; neprovedený test není úspěch.
