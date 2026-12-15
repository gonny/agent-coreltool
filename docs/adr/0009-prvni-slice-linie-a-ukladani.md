# ADR-0009: První slice – linie našití a ruční uložení

- Stav: rozhodnutí schválené vlastníkem Janem Šnoblem.
- Kontext: vlastník upřesnil rozsah prvního slice, identitu prvního výrobního profilu a stav návrhu instrukcí. Dřívější rozsah v ADR-0004 a ADR-0006 vylučoval linii našití a dokumentace ponechávala ukládání nerozhodnuté.
- Pozdější změna: vazbu prvního slice na výslovně zvolený první profil a pevný rozměr nahrazuje [ADR-0014](0014-rozmery-z-konverzace.md); zahrnutí linie do slice, zákaz automatického ukládání a ostatní hranice zůstávají. Níže uvedené původní znění je zachováno jako historie.

## Rozhodnutí

1. První slice vytvoří nový otevřený dokument s jedinou stránkou a linií našití podle výslovně zvoleného prvního profilu. Zdrojem hodnot je rozhodnutí vlastníka v [ADR-0006](0006-vyrobni-profily.md): `etiketou-30x40`, verze 1, šířka 30 mm, výška 40 mm, na výšku; linie je vnitřní obdélník 1,5 mm od okraje stránky, přerušovaná hairline bez radiusu. Nahrazuje se pouze dřívější vyloučení linie z první verze/slice v ADR-0004 a ADR-0006; ostatní omezení a lidské schvalování grafiky zůstávají.
2. První slice výstupní dokument nijak neukládá: nevolí cestu a nevolá ukládání. Dokument zůstává otevřený v CorelDRAW a případné uložení provádí samostatně operátor. Výběr cesty a řešení kolizí při automatizovaném ukládání patří do samostatného pozdějšího slice, který musí určit podrobnosti a respektovat ADR-0007. Zákaz přepsání originálu zůstává invariantem.
3. Vlastník schválil obsah původního `AGENTS.navrh.md` a následně jeho aktivaci v dokumentačním PR. Lenivka jako operátor podle tohoto schválení vložila aktivní `AGENTS.md` do pracovní větve. Začlenění do výchozí větve podléhá lidskému review a merge.

## Důsledky a historie

V první slice se ověřuje geometrie a styl linie i nepřítomnost volání uložení; netestuje se kolize neexistujícího souborového cíle. Operátor sám rozhoduje, zda a kam dokument uloží. Výrobní prvky kromě uvedené linie, grafika, bezpečná zóna, spadávka, preflight a PDF export nejsou součástí tohoto slice. Požadavek na dokumentační základnu a její verzování před prvním issue z ADR-0001 zůstává; rozhodnutí o profilu a ukládání již nejsou otevřenými otázkami. Původní znění dřívějších ADR je zachováno jako historie a toto ADR vyznačuje částečnou náhradu.
