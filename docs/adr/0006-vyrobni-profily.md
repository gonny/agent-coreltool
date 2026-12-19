# ADR-0006: Výrobní profily a první stránka

- Stav: Přijato jako projektový základ dodaný vlastníkem.
- Kontext: výrobní výrazy popisují odlišné geometrie a hodnoty se mohou lišit podle výrobního profilu.
- Aktualizace rozhodnutí vlastníka: identita a orientace prvního profilu jsou určeny níže; zařazení linie do první slice nově stanovuje [ADR-0009](0009-prvni-slice-linie-a-ukladani.md).
- Pozdější změna: povinnost pevného pojmenovaného profilu a jeho jediného rozměru i obecné podmiňování budoucích výrobních prvků výběrem profilu nahrazuje [ADR-0014](0014-rozmery-z-konverzace.md). Níže zachované původní znění dokumentuje důvod a tehdejší rozhodnutí; výchozí pravidlo linie a její úpravu operátorem stanovuje ADR-0014.

## Rozhodnutí

- Finální formát štítku, spadávka, bezpečná zóna a linie našití jsou oddělené výrobní pojmy. Hodnoty dodává konkrétní schválený výrobní profil; AI je nesmí odhadovat ani zaměňovat.
- Typický štítek je přibližně 30 × 40 mm a známé maximum přibližně 150 × 150 mm. Toto maximum není schváleným limitem validace.
- První profil schválený vlastníkem Janem Šnoblem: ID `etiketou-30x40`, verze 1, šířka 30 mm, výška 40 mm, orientace na výšku. Stránka je zároveň finální velikost štítku. Zdrojem těchto hodnot je toto rozhodnutí vlastníka zaznamenané v ADR-0006; konkrétní formát či úložiště profilu zatím není určeno.
- Pravidla linie našití prvního profilu: vnitřní obdélník 1,5 mm od okraje stránky, přerušovaná čára, bez radiusu, tloušťka hairline. Původně nebyla součástí prvního slice; toto vyloučení bylo nahrazeno v ADR-0009.
- Design je zhruba 2 mm dovnitř od linie našití jako orientační pocitové vodítko podle konkrétního designu a rozměru. O jeho umístění a schválení rozhoduje operátor. Původní omezení první verze jen na tvorbu stránky bylo rozšířeno o linii v ADR-0009.
- Žádné budoucí výrobní prvky se nezapnou bez explicitního zvoleného profilu a jeho hodnot.

## Důsledky

Profil je zdrojem pravdy pro automatizované výrobní hodnoty. Chybějící/nejednoznačný profil nebo nesoulad požadavku znamená zastavení a dotaz, ne odhad. Implementace musí zachovat rozdílnost pojmů i tehdy, když se jejich číselné hodnoty někdy shodují.
