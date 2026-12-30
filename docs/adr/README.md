# ADR – index rozhodnutí

ADR zaznamenávají důvody a neměnné hranice projektu. Změnu přijatého rozhodnutí proveďte novým ADR, které uvede původní ID, důvod, dopad a supersedanci; nepřepisujte historii tak, aby původní důvod zmizel.

| ID | Rozhodnutí |
|---|---|
| [0001](0001-zaznamenavani-rozhodnuti.md) | Rozhodnutí jsou verzována v repozitáři; před prvním issue vznikne dokumentační základ a každé issue má vlastní slice dokumentaci. |
| [0002](0002-architektura.md) | Ousterhout je první návrhová volba, Cockburn určuje porty/adaptéry; moduly skrývají složitost. |
| [0003](0003-struktura-repozitare.md) | Python rozložení sleduje kapitolu 4 Hitchhiker’s Guide. |
| [0004](0004-asistovany-workflow.md) | Grafiku vizuálně potvrzuje člověk; první verze končí před předáním výrobnímu programu. |
| [0005](0005-platforma-a-integrace.md) | Windows, CorelDRAW 2024, 64bit CPython/COM; Python 3.13 nebo 3.12 podle závislostí; vývoj bez CorelDRAW. |
| [0006](0006-vyrobni-profily.md) | Historické rozhodnutí o prvním profilu; povinný profil a jediný rozměr včetně obecné podmínky profilu pro budoucí prvky částečně nahrazuje ADR-0014, výrobní hodnoty se nadále neodhadují. |
| [0007](0007-ochrana-souboru.md) | Zákaznický originál se nikdy nepřepisuje; existující výstup pouze s výslovným povolením. |
| [0008](0008-agentni-sdlc.md) | Implementační agentní práce má dokumentované issue slice, limity, testy a nezávislou lidskou kontrolu; přípravné práce schválené vlastníkem issue nevyžadují. |
| [0009](0009-prvni-slice-linie-a-ukladani.md) | První slice zahrnuje linii našití a neukládá; částečně nahrazuje 0004/0006. Schválené instrukce AGENTS byly aktivovány v dokumentační větvi. |
| [0010](0010-chybove-stavy-prvni-slice.md) | **Přijato:** chybové stavy a ochranu otevřených dokumentů schválil vlastník Jan Šnobl dne 2026-12-13. |
| [0011](0011-pripravne-prace-bez-issue.md) | **Přijato:** přípravné a dokumentační práce schválené vlastníkem nevyžadují issue ani slice; upřesňuje 0001 a 0008. Schválil vlastník Jan Šnobl dne 2026-12-13. |
| [0012](0012-mekke-limity-orchestratora.md) | **Přijato:** limity 5 implementačních issues a 20 úkolů GitHub coding agenta jsou měkké limity orchestrátora; nahrazuje část ADR-0008 o limitech. Schválil vlastník Jan Šnobl dne 2026-12-14. |
| [0013](0013-pr-a-odpovednost-vlastnika.md) | **Přijato:** změny do výchozí větve procházejí PR; za merge odpovídá vlastník, který jej provádí, pokud výslovně nepověří jiného. Nezávislé kontroly a lidské review zůstávají. |
| [0014](0014-rozmery-z-konverzace.md) | **Přijato:** rozměry určuje operátor v konverzaci, profil není podmínkou; 30 × 40 mm je ověřovací příklad a výchozí linii lze operátorem změnit. Částečně nahrazuje ADR-0006/0009. |
| [0015](0015-cli-json-ai-transport.md) | **Přijato:** CLI s JSON je první AI transport; MCP může být později tenká vrstva nad stejným případem použití. |
| [0016](0016-odsazeni-a-kontroly.md) | **Přijato:** jednotné odsazení 1,5 mm a kontroly vytvoření stránky po PR #22. |

ADR 0001–0016 zaznamenávají rozhodnutí dodaná či schválená vlastníkem. Schválení jednotlivých ADR samo neznamená schválení celého slice 001 ani lidské review nebo merge; tyto kroky zůstávají předpokladem implementačního issue.
