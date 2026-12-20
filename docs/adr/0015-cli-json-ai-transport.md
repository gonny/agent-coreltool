# ADR-0015: CLI s JSON jako první AI transport

- Stav: **Přijato.** Rozhodl vlastník Jan Šnobl dne 2026-12-20.
- Kontext: část 3 slice 001 potřebuje ověřitelný vstupní adaptér nad existujícím případem použití. MCP a jiné veřejné transporty jsou možné, ale nejsou nutné pro první ověřitelné spuštění.

## Rozhodnutí

1. Prvním AI transportem je příkazový řádek Python balíčku s JSON výstupem:
   `python -m agent_coreltool create-page …`.
   Volitelný konzolový entry point může být stejný tenký vstupní adaptér.
2. CLI přijímá argumenty nebo jeden JSON objekt z `--json` nebo stdin. Nejednoznačné, neúplné nebo neplatné zadání se odmítne před voláním portu.
3. CLI pouze zavolá `CreatePageUseCase` a přebírá jeho či adaptéru výsledek. Nikdy neukládá dokument, nevolí cestu, nevytváří cizí výstup ani nemění cizí otevřené dokumenty.
4. Výchozím adaptérem je CorelDRAW COM adaptér z části 2. Explicitní `--fake` použije falešný adaptér. Bez `--fake` se běh mimo Windows nesmí potichu přepnout na fake.
5. MCP je ponecháno jako možný pozdější tenký transport. Pokud bude zaveden, musí volat stejný případ použití a zachovat chybové stavy a ochranu dokumentu; neimplementuje vlastní COM logiku.

## Důsledky

- Transport je spustitelný a ověřitelný bez nové závislosti v Linuxovém kontejneru v fake režimu i mimo CorelDRAW.
- Výstup má jeden JSON objekt a stabilní stavové hodnoty `success`, `not_created`, `partial` a `unknown`; exit kódy nejsou transportním smyslem případu použití, ale programovým výsledkem procesu.
- Vratnost rozhodnutí je zachovaná: MCP může být později přidán nad stejným případem použití bez změny domény nebo portu.
- Chybové stavy a původní ochrana dokumentů z ADR-0010 zůstávají v platnosti; CLI nepřidává ukládání ani obnovovací opakování.
