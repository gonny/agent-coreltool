---

# Issue slice 002: Výrobní prvky

- Stav: schválený; implementační issue: `gonny/agent-coreltool#14`
- Rozhodnutí vlastníka: Jan Šnobl, 2026-12-20
- Základ: slice 001, issue `gonny/agent-coreltool#11`, ADR-0007/0009/0010/0012/0013/0014/0015

## Rozhodnutí

Kóty jsou povinné a viditelné. Šířka a výška se kreslí mimo stránku; velikost stránky se o kóty nezvětšuje. Číselné texty mají formát `30,00 mm` a velikost písma `6 pt`.

Dírky a center line jsou volitelné a výchozí vypnuté. Dírky mají průměr `2,5 mm` a střed `3,25 mm od okraje` kratší strany. Když je kratší výška, vytvoří se levá a pravá dírka; při kratší šířce horní a dolní. Dírky jsou černé, hairline, bez výplně a pojmenované `HOLE_LEFT`/`HOLE_RIGHT` nebo `HOLE_BOTTOM`/`HOLE_TOP`.

Center line je černá dashed hairline přes celou šířku stránky v polovině výšky. Vzor je přibližně `11 : 11`.

Sewing line může být obdélník (`rectangle`, dosavadní výchozí) nebo dvě svislé linie (`sides`). Podle [ADR-0016](../adr/0016-odsazeni-a-kontroly.md) je výchozí odsazení obou tvarů `1,5 mm`. U bočních linií lze změnit vodorovné odsazení. Jejich délka je výška stránky minus `3 mm`, centrovaná, takže končí `1,5 mm` od horní i dolní hrany. Výška musí být větší než `3 mm`; offset musí být geometricky proveditelný.

Sewing linie je černá hairline dashed, custom vzor `11 : 11` dílků. Outline se nastaví na miter corner join, miter limit `5,0`, butt line caps a středovanou pozici. Vzhled ověřuje vlastník vizuálně; automatické vizuální potvrzení se neprovádí.

## CLI a JSON kontrakt

Nové argumenty:

```text
--sewing-shape rectangle|sides
--holes
--hole-diameter 2.5
--hole-offset 3.25
--center-line
```

JSON ekvivalenty jsou `sewing_shape`, `holes`, `hole_diameter`, `hole_offset` a `center_line`. Neplatná kombinace se odmítne před vytvořením dokumentu a port se nevolá.

Boční sewing linie nepřijímá `line_radius`; čtvercová stránka se s dírkami odmítne, protože slice nedefinuje, na které straně mají dvě dírky být.

## COM omezení a náhradní postup kót

Oficiální CorelDRAW 2024 API dokumentuje `Layer.CreateLinearDimension` s typy `cdrDimensionHorizontal`/`cdrDimensionVertical`, `cdrDimensionStyleDecimal`, `cdrDimensionUnitMM`, precision a text size [1][2][3]. Implementace proto používá skutečné parallel linear dimension objekty: pomocný pravoúhlý anchor pokrývá bounding box stránky, dvě vlastní uživatelské snap pointy vymezují šířku a výšku a kóty se vytvoří mimo stránku na ose 5 mm od okraje. Anchor je pojmenovaný `DIMENSION_ANCHOR`, bez výplně a obrysu. Kótové objekty se pojmenují `DIMENSION_WIDTH` a `DIMENSION_HEIGHT`; precision je 2, units `cdrDimensionUnitMM = 15`, style decimal `= 0`, text size `6 pt`. Tento postup nenarozměruje stránku a nesází kóty dovnitř. Ručně kreslený textový fallback se nepoužívá.

Ověřené COM hodnoty:

- `cdrOutlineButtLineCaps = 0`
- `cdrOutlineMiterLineJoin = 0`
- `cdrOutlineJustificationUndefined = -1` znamená centrování podél hrany objektu
- `Outline.MiterLimit = 5.0`
- `CreateOutlineStyle(1, 11.0, 11.0)` je aproximace vzoru 11:11: jeden pár čárka+mezera

Tyto hodnoty jsou ověřeny oficiálními stránkami `Outline.SetPropertiesEx`, `cdrOutlineLineCaps`, `cdrOutlineLineJoin`, `Outline.MiterLimit` a `cdrOutlineJustification` [4][5][6][7][8]. Výrobní přesnost custom dashes i vizuální vzhled se ověřuje licencovaným CorelDRAW vlastníkem.

Přesné zakončení čárkovaných linií se nastavuje vlastností `Outline.AdjustDashes` [12]. Oficiální enum `cdrOutlineDashAdjust` má hodnoty `Undefined = -1`, `None = 0`, `FullLineScale = 1` a `EvenCorner = 2` [13]. UI odpovídá `None` režimu Default dashes, `FullLineScale` režimu Align dashes a `EvenCorner` režimu Fixed dashes. Pro všechny nástrojem vytvořené dashed linie — obdélníkovou sewing linii, boční sewing linie i center line — implementace proto nastavuje `Outline.AdjustDashes = 2` (`cdrOutlineDashAdjustEvenCorner`). Solid linie (cut line a dírky) se nemění. Integrační test čte tuto vlastnost na tvaru a ověřuje hodnotu 2, pokud ji CorelDRAW 2024 API na Windows vrací.

## Testy a hranice

Unit, contract, CLI a fake-COM testy běží bez CorelDRAW. Integrační testy jsou pouze zapsané a při Linux běhu označené skip. Vzorce geometrie mají toleranci `0,01 mm`.

Slice neukládá, neexportuje PDF, nemění cizí dokumenty, neuzavírá a nemaže dokumenty. Cut line zůstává nezměněná; částečné či neznámé výsledky řídí ADR-0010.

## Oficiální zdroje

1. https://community.coreldraw.com/sdk/api/draw/25/m/layer.createlineardimension
2. https://community.coreldraw.com/sdk/api/draw/25/e/cdrlineardimensiontype
3. https://community.coreldraw.com/sdk/api/draw/25/c/dimension
4. https://community.coreldraw.com/sdk/api/draw/25/m/outline.setpropertiesex
5. https://community.coreldraw.com/sdk/api/draw/25/e/cdroutlinelinecaps
6. https://community.coreldraw.com/sdk/api/draw/25/p/outline.miterlimit
7. https://community.coreldraw.com/sdk/api/draw/25/p/outline.linejoin
8. https://community.coreldraw.com/sdk/api/draw/25/e/cdroutlinejustification
9. https://community.coreldraw.com/sdk/api/draw/25/p/outlinestyle.dashcount
10. https://community.coreldraw.com/sdk/api/draw/22/m/application.createoutlinestyle
11. https://community.coreldraw.com/sdk/api/draw/25/p/dimension.textshape
12. https://community.coreldraw.com/sdk/api/draw/25/p/outline.adjustdashes
13. https://community.coreldraw.com/sdk/api/draw/25/e/cdroutlinedashadjust
