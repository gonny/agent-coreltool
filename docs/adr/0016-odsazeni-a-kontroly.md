# ADR-0016 – Odsazení linie a kontroly vytvoření stránky

**Přijato.** Jan Šnobl při schválení nezávislé revize po PR #22 výslovně potvrdil výchozí odsazení 1,5 mm pro oba tvary. Nahrazuje se pouze boční výchozí hodnota 2 mm ze [slice 002](../slices/002-vyrobni-prvky.md) (#14), která vedla k rozdílu mezi přímým voláním a CLI. Výchozí obdélník podle ADR-0014 zůstává.

Výslovná změna odsazení má přednost. U bočních linií mění vzdálenost od levé a pravé hrany. Konce zůstávají nezávisle 1,5 mm od horní a dolní hrany.

## Důsledky schválené revize

- Podle ADR-0015 se před voláním portu odmítají opakované klíče JSON, opakované volby s hodnotou a kombinace zdrojů. Tiché přepsání by mohlo změnit výrobní rozměr.
- Přesnou validaci doplňuje kontrola převodu na čísla s plovoucí řádovou čárkou. Nesmí zaniknout kladný rozměr, rozestup protilehlých linií ani orientace dírek. Nezavádí se nový výrobní limit.
- Neviditelnost pomocného objektu kót je povinná. Selhání po vytvoření dokumentu znamená podle ADR-0010 částečný výsledek bez úklidu či opakování.
- Rychlé testy se spouštějí pro PR. Licencovaný běh na Windows, nezávislé kontroly a lidské rozhodnutí podle ADR-0013 zůstávají samostatné.
