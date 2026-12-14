# Intent projektu agent-coreltool

## Účel

agent-coreltool je lokální asistovaný workflow pro přípravu grafických podkladů k výrobě štítků v CorelDRAW 2024 na Windows. Agent připraví výrobní dokument, člověk – operátor Etiketou – vloží a upraví grafiku a vizuálně ji potvrdí. Teprve poté agent provede finální technickou kontrolu, přidá výrobní prvky a exportuje výrobní PDF.

Vlastník produktu a rozhodnutí: Jan Šnobl. Operátor pracovního postupu: Etiketou.

## Principy

- Člověk určuje intent, architekturu a důležitá rozhodnutí; agent implementuje v jejich mezích.
- Grafiku hodnotí a potvrzuje člověk. Agent nesmí jeho vizuální schválení předstírat ani nahradit.
- Rozhraní pro AI je v přirozené řeči. AI má mít nástroj, který provede požadovanou operaci, nikoli pokaždé znovu generovat COM skript.
- Hodnoty výrobních parametrů pocházejí z pojmenovaného výrobního profilu. AI je neodhaduje.
- Původní zákaznický soubor se nikdy nepřepisuje. Existující výstup se bez výslovného povolení nepřepisuje.
- Rozhodnutí, která určují chování projektu, musí být zaznamenána v gitu v dokumentaci/ADR.
- Vývoj, doménové a falešné testy musí fungovat bez lokální instalace CorelDRAW; skutečná COM integrace se ověřuje na licencovaném Windows počítači.

## Zamýšlený pracovní tok

1. Agent vytvoří nový výrobní dokument podle výslovně zvoleného profilu.
2. Operátor vloží a upraví zákaznickou grafiku a vizuálně ji potvrdí.
3. Agent provede finální technické kontroly podle profilu, přidá předepsané výrobní prvky a vytvoří výrobní PDF.
4. Operátor ověří výsledek před výrobou.

Předání hotového souboru do výrobního programu je odložená pozdější fáze, nikoli součást první verze.

## První verze a první slice

První slice vytvoří nový otevřený dokument s jedinou stránkou a linií našití podle profilu `etiketou-30x40` v1: šířka 30 mm, výška 40 mm, orientace na výšku; zdrojem je rozhodnutí vlastníka v [ADR-0006](adr/0006-vyrobni-profily.md). Dokument neukládá; operátor si jej případně uloží sám, vloží a upraví grafiku a vizuálně ji schválí. Automatické ukládání s volbou cesty a řešením kolizí je samostatný pozdější slice dle [ADR-0009](adr/0009-prvni-slice-linie-a-ukladani.md).

Mimo první verzi jsou bezpečná zóna, spadávka, automatické umístění grafiky, technická kontrola grafiky, další výrobní prvky, export výrobního PDF a předání do výrobního programu. Budoucí slice je může přidat pouze na základě schválených rozhodnutí a profilu.

## Výrobní pojmy a první profil

- Typický štítek má přibližně 30 × 40 mm; známé maximum přibližně 150 × 150 mm není samo o sobě validovaným limitem.
- První výrobní profil `etiketou-30x40` verze 1 má šířku 30 mm, výšku 40 mm a orientaci na výšku; stránka je finální velikost štítku. Zdroj hodnot: rozhodnutí vlastníka v ADR-0006.
- Linie našití je samostatný výrobní pojem: vnitřní obdélník 1,5 mm od okraje stránky, přerušovaná čára, bez radiusu, tloušťka hairline. Od ADR-0009 je součástí první slice.
- Bezpečná zóna, finální formát, spadávka a linie našití jsou různé pojmy a jejich hodnoty pocházejí z výrobního profilu. Nepřevádějí se jeden na druhý ani se neodvozují odhadem.
- Design se obvykle drží přibližně 2 mm dovnitř od linie našití, ale posuzuje jej operátor podle konkrétního návrhu a rozměru. První verze design neumísťuje ani neposuzuje.

## Platforma a provozní hranice

- Cílová platforma: Windows a CorelDRAW 2024.
- Primární orchestrační vrstva: 64bit CPython s COM integrací.
- Python 3.13, pokud to závislosti dovolí; jinak Python 3.12.
- První verze je lokální.
- Vývoj nevyžaduje místní CorelDRAW; integrační ověření vyžaduje licencovaný počítač s CorelDRAW 2024.

## Mimo záměr

- Automatické rozhodování o vzhledu nebo schválení zákaznické grafiky.
- Odhadování výrobních hodnot z obrázku, rozměru nebo promptu.
- Přepisování zákaznického originálu za jakýchkoli okolností; přepis existujícího výstupu bez výslovného svolení.
- Automatické odeslání výrobního souboru do výrobního programu v první verzi.
- Plně autonomní schválení nebo merge bez předepsané nezávislé kontroly.

## Kritéria úspěchu

- Operátor dostane opakovatelný dokument ve správném formátu a nemusí ručně generovat COM skripty.
- Výrobní volby jsou dohledatelné přes profil a verzi profilu.
- Grafiku potvrzuje operátor; automatizace na toto potvrzení navazuje, nenahrazuje je.
- Rizikové operace jsou bezpečné při chybě nebo kolizi souboru.
- Výstupy lze ověřovat automaticky tam, kde to dává smysl, a skutečnou CorelDRAW kompatibilitu na licencovaném Windows počítači.
- Každá implementační změna má přiměřeně úzký issue slice, testy a dokumentaci; přípravné a dokumentační práce schválené vlastníkem issue ani slice nevyžadují.
