# Intent projektu agent-coreltool

## Účel

agent-coreltool je lokální asistovaný workflow pro přípravu grafických podkladů k výrobě štítků v CorelDRAW 2024 na Windows. Agent připraví výrobní dokument, člověk – operátor Etiketou – vloží a upraví grafiku a vizuálně ji potvrdí. Teprve poté agent provede finální technickou kontrolu, přidá výrobní prvky a exportuje výrobní PDF.

Vlastník produktu a rozhodnutí: Jan Šnobl. Operátor pracovního postupu: Etiketou.

## Principy

- Člověk určuje intent, architekturu a důležitá rozhodnutí; agent implementuje v jejich mezích.
- Grafiku hodnotí a potvrzuje člověk. Agent nesmí jeho vizuální schválení předstírat ani nahradit.
- Rozhraní pro AI je v přirozené řeči. AI má mít nástroj, který provede požadovanou operaci, nikoli pokaždé znovu generovat COM skript.
- Rozměry a operátorovy úpravy výrobních parametrů pocházejí z jednoznačného zadání nebo kontextu konverzace; výchozí linii stanovuje ADR-0014. AI nejasné hodnoty neodhaduje a doptá se. Předdefinovaný výrobní profil není podmínkou.
- Původní zákaznický soubor se nikdy nepřepisuje. Existující výstup se bez výslovného povolení nepřepisuje.
- Rozhodnutí, která určují chování projektu, musí být zaznamenána v gitu v dokumentaci/ADR.
- Vývoj, doménové a falešné testy musí fungovat bez lokální instalace CorelDRAW; skutečná COM integrace se ověřuje na licencovaném Windows počítači.

## Zamýšlený pracovní tok

1. Agent vytvoří nový výrobní dokument podle rozměrů a případných upřesnění zadaných operátorem v konverzaci.
2. Operátor vloží a upraví zákaznickou grafiku a vizuálně ji potvrdí.
3. V pozdější fázi agent provede finální technické kontroly podle schválených pravidel zakázky, přidá předepsané výrobní prvky a vytvoří výrobní PDF.
4. Operátor ověří výsledek před výrobou.

Předání hotového souboru do výrobního programu je odložená pozdější fáze, nikoli součást první verze.

## První verze a první slice

První slice vytvoří nový otevřený dokument s jedinou stránkou podle rozměrů zadaných operátorem v konverzaci a s linií našití. Výchozí linie je obdélník 1,5 mm od každého okraje, přerušovaná hairline bez radiusu; operátor může její parametry výslovně změnit. Prvním ověřovacím příkladem je šířka 30 mm a výška 40 mm, nikoli pevně daný rozměr či povinný profil ([ADR-0014](adr/0014-rozmery-z-konverzace.md)). Dokument se neukládá; operátor si jej případně uloží sám, vloží a upraví grafiku a vizuálně ji schválí. Automatické ukládání s volbou cesty a řešením kolizí je samostatný pozdější slice dle [ADR-0009](adr/0009-prvni-slice-linie-a-ukladani.md).

Mimo první verzi jsou bezpečná zóna, spadávka, automatické umístění grafiky, technická kontrola grafiky, další výrobní prvky, export výrobního PDF a předání do výrobního programu. Budoucí slice je může přidat pouze na základě schválených rozhodnutí a pravidel; předdefinovaný profil není implicitní podmínkou.

## Výrobní pojmy a první ověřovací příklad

- Typický štítek má přibližně 30 × 40 mm; známé maximum přibližně 150 × 150 mm není samo o sobě validovaným limitem.
- Příkladem pro první ověření je stránka šířky 30 mm a výšky 40 mm; stránka je zároveň finální velikost štítku. Jiné platné rozměry jsou součástí zamýšleného obecného chování. Neexistence profilu nebrání vytvoření stránky (ADR-0014).
- Linie našití je samostatný výrobní pojem: výchozí vnitřní obdélník 1,5 mm od každého okraje, přerušovaná hairline bez radiusu. Operátor může parametry v konverzaci změnit. Linie zůstává součástí první slice podle ADR-0009, její aktuální pravidla určuje ADR-0014.
- Bezpečná zóna, finální formát, spadávka a linie našití jsou různé pojmy. Nepřevádějí se jeden na druhý ani se neodvozují odhadem; relevantní hodnoty vycházejí ze schválených pravidel a jednoznačného zadání operátora.
- Design se obvykle drží přibližně 2 mm dovnitř od linie našití, ale posuzuje jej operátor podle konkrétního návrhu a rozměru. První verze design neumísťuje ani neposuzuje.

## Platforma a provozní hranice

- Cílová platforma: Windows a CorelDRAW 2024.
- Primární orchestrační vrstva: 64bit CPython s COM integrací.
- Python 3.13, pokud to závislosti dovolí; jinak Python 3.12.
- První verze je lokální.
- Vývoj nevyžaduje místní CorelDRAW; integrační ověření vyžaduje licencovaný počítač s CorelDRAW 2024.

## Mimo záměr

- Automatické rozhodování o vzhledu nebo schválení zákaznické grafiky.
- Odhadování chybějících nebo nejednoznačných výrobních hodnot z obrázku, rozměru či neúplného zadání; nejde o zákaz převzít hodnoty výslovně sdělené operátorem.
- Přepisování zákaznického originálu za jakýchkoli okolností; přepis existujícího výstupu bez výslovného svolení.
- Automatické odeslání výrobního souboru do výrobního programu v první verzi.
- Plně autonomní schválení nebo merge bez předepsané nezávislé kontroly.

## Kritéria úspěchu

- Operátor dostane opakovatelný dokument ve správném formátu a nemusí ručně generovat COM skripty.
- Použité rozměry a parametry mají jednoznačný původ v zadání operátora nebo ve schváleném výchozím pravidle; není vyžadováno ID ani verze profilu.
- Grafiku potvrzuje operátor; automatizace na toto potvrzení navazuje, nenahrazuje je.
- Rizikové operace jsou bezpečné při chybě nebo kolizi souboru.
- Výstupy lze ověřovat automaticky tam, kde to dává smysl, a skutečnou CorelDRAW kompatibilitu na licencovaném Windows počítači.
- Každá implementační změna má přiměřeně úzký issue slice, testy a dokumentaci; přípravné a dokumentační práce schválené vlastníkem issue ani slice nevyžadují.
