# ADR-0013: Povinný pull request a odpovědnost vlastníka za merge

- Stav: **Přijato.** Rozhodl vlastník Jan Šnobl dne 2026-12-15.
- Kontext: pro změny ve výchozí větvi je potřeba srozumitelná cesta přes PR a jednoznačná odpovědnost za její sloučení. Původní ADR-0008 po lidském schválení připouštělo technický merge agentem podle jeho možností, ale nestanovilo vlastníka jako výchozí odpovědnou osobu.
- Vztah k dřívějším ADR: toto ADR upřesňuje ADR-0008 v části o technickém provedení merge. Požadavky ADR-0008 na nezávislé kontrolní role, doložené finální lidské review a výslovné lidské schválení před merge zůstávají zachovány. Měkké limity a odpovědnost orchestrátora jsou nadále v ADR-0012.

## Rozhodnutí

- Změny do výchozí větve procházejí pull requestem; přímý push do výchozí větve nenahrazuje PR.
- Merge PR je ve výslovné odpovědnosti vlastníka Jana Šnobla. Pokud vlastník výslovně neurčí jinak, provádí merge sám. Jiné osobě nebo agentovi může technické provedení výslovně svěřit; tím se neruší nezávislé kontroly ani doložené lidské review a výslovné schválení před merge.
- Agent nesmí merge provést jen na základě úspěšných kontrol, existence PR nebo svého úsudku. Při výslovném pověření je technické provedení navíc závislé na možnostech daného režimu, oprávněních a pravidlech repozitáře.

## Důsledky

PR, nezávislé kontroly a lidské review jsou procesní požadavky. Jejich technické vynucení na GitHubu vyžaduje samostatné nastavení ochrany větve; bez ověření skutečného nastavení a jeho výjimek se nesmí tvrdit, že je GitHub vynucuje. Změna nevytváří souhlas s konkrétním commitem, pushem nebo merge.
