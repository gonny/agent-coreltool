# ADR-0014: Rozměry z konverzace místo povinného profilu

- Stav: **Přijato.** Rozhodl vlastník Jan Šnobl dne 2026-12-15.
- Kontext: označení prvního profilu `etiketou-30x40` v ADR-0006 a návazné texty vytvářely dojem, že operátor musí vybírat pevný výrobní profil a první slice umí pouze jeden rozměr. Vlastník upřesnil, že operátor zadává rozměry přirozeným jazykem a 30 × 40 mm je první ověřovací příklad, nikoli pevně daná velikost nebo povinný profil.
- Vztah k dřívějším ADR: toto rozhodnutí částečně nahrazuje [ADR-0006](0006-vyrobni-profily.md) v požadavku na pojmenovaný, předem schválený profil, jeho ID/verzi jako podmínku a jediný pevný rozměr, včetně obecného podmiňování všech budoucích výrobních prvků výběrem profilu. Budoucí prvky nadále vyžadují vlastní schválená rozhodnutí a slice, nikoli automaticky profil; jejich konkrétní pravidla se nyní neurčují. Toto ADR částečně nahrazuje [ADR-0009](0009-prvni-slice-linie-a-ukladani.md) ve vazbě prvního slice na výslovně zvolený první profil. Původní důvody a znění zůstávají dohledatelné. Oddělení výrobních pojmů, zákaz odhadování výrobních hodnot, zahrnutí linie do první slice a neukládání dokumentu zůstávají zachovány.

## Rozhodnutí

- Operátor zadává požadované rozměry štítku přirozeným jazykem v konverzaci. První slice má umožnit různé platné rozměry, nikoli pouze 30 × 40 mm. Šířka, výška a jednotky musí být z požadavku či kontextu jednoznačné; při nejasnosti se agent doptá, hodnoty nehádá.
- Aktuálně plánovaná implementace nezavádí výrobní profily ani jejich správu a nevyžaduje jejich výběr, identifikátor, verzi, uložení či existenci. Chybějící profil není chyba ani překážka. Rozměry a případné operátorovy úpravy parametrů zakázky pocházejí z konverzace, ostatní parametry linie z níže uvedeného výchozího pravidla; žádná profilová entita při tom nevzniká. Případná budoucí možnost vzniku profilu z konverzace vyžaduje samostatné rozhodnutí a není součástí tohoto slice.
- Výchozí linie našití je vnitřní obdélník 1,5 mm od každého okraje stránky, přerušovaná hairline bez radiusu. Vlastník toto pravidlo určil jako výchozí pro různé rozměry. Operátor může jednotlivé parametry linie v konverzaci výslovně změnit; neupřesněné parametry zůstávají výchozí. Není dovoleno měnit je odhadem nebo nerespektovat pokyn operátora.
- Rozměry a výsledné parametry linie se před voláním adaptéru validují podle číselného kontraktu schváleného vlastníkem 2026-12-20 níže. Je-li zadání neúplné, nejednoznačné, neplatné nebo geometricky neproveditelné, operace bezpečně skončí vysvětlením a případným dotazem bez vytváření dokumentu.
- 30 × 40 mm, šířka 30 mm a výška 40 mm, je první ověřovací příklad pro obecnou tvorbu štítků, nikoli povinný profil, výchozí rozměr ani limit. Ověření musí zahrnovat i jiné platné rozměry a operátorovu změnu výchozích parametrů linie.
- První slice nadále vytváří nový otevřený dokument s jedinou stránkou a linií našití; dokument neukládá, operátor si jej případně uloží sám. Grafiku nevkládá, neupravuje ani neschvaluje; další výrobní prvky, export a předání nejsou součástí tohoto slice.

## Důsledky a otevřené otázky

Zadání stránky a linie se předává jako jednoznačný validovaný požadavek; konkrétní transport přirozenojazyčného nástroje ani forma uložení konverzačního kontextu se tímto ADR nevolí. Ověřovací příklady nevymezují produkční rozsah ani neudělují povolení k práci s produkčními daty. Orientační hodnota 150 × 150 mm z ADR-0006 zůstává nevalidovaná, nikoli schváleným maximem. Přípustné rozsahy, tolerance a číselné chování jsou stanoveny schváleným kontraktem z 2026-12-20 níže. Zůstává určit pravidla přesného mapování výchozího či operátorem zvoleného stylu na CorelDRAW; konkrétní vzorek přerušení a barva nejsou tímto rozhodnutím stanoveny. Nejasný výrobní parametr se neodhaduje. ADR-0010 o chybových stavech a ochraně otevřených dokumentů, ADR-0007 o ochraně souborů a lidské posouzení grafiky zůstávají v platnosti.

## Číselný kontrakt schválený 2026-12-20

- Interní jednotka je mm a číselné hodnoty jsou `Decimal`.
- Podporované vstupní jednotky jsou mm a cm; převod cm na mm je přesný, bez zaokrouhlování.
- Šířka i výška musí být konečné a větší než nula; není zde žádný tvrdý limit 150 × 150 mm.
- Odstup linie musí být konečný a větší nebo rovný nule. Musí platit `2 × odstup < menší strana stránky`.
- Radius musí být konečný a větší nebo rovný nule a nesmí být větší než polovina kratší strany linie.
- Tolerance geometrických porovnání testů je 0,01 mm. Vstup se tichým zaokrouhlením neupravuje.
- Neplatné, chybějící, nejednoznačné nebo neproveditelné zadání vede k vysvětlenému odmítnutí bez volání portu vytvářejícího dokument.

Celý slice 001 i tento číselný kontrakt vlastník Jan Šnobl schválil dne 2026-12-20. Schválení nenahrazuje nezávislé kontroly, lidské review a výslovné schválení před merge podle ADR-0013.
