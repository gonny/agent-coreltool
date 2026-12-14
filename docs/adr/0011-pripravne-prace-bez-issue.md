# ADR-0011: Přípravné práce bez issue a slice

- Stav: **Přijato.** Schválil vlastník Jan Šnobl dne 2026-12-13.
- Kontext: ADR-0001 požaduje dokumentační základ před prvním GitHub issue a každému issue vlastní slice. Bez upřesnění by obecný požadavek issue a slice pro každou práci znemožnil vznik samotného dokumentačního základu, ADR a instrukcí pro agenty.
- Vztah k dřívějším ADR: toto ADR upřesňuje ADR-0001 a ADR-0008; nenahrazuje jejich ostatní rozhodnutí. Formulace v ADR-0001 a ADR-0008 o přípravných pracích jsou záznamem tohoto upřesnění.

## Rozhodnutí

- Přípravné a dokumentační práce schválené vlastníkem, zejména dokumentační základ, ADR, instrukce pro agenty a kontrolní vrstvy, vznikají před prvním issue a issue ani slice nevyžadují. Řídí se vlastníkem schváleným rozsahem práce.
- Issue a vlastní slice dokumentace jsou povinné pro implementaci a změny chování produktu.
- Příprava návrhu chybějícího ADR je přípravná práce; implementace závislá na jeho schválení se do schválení vlastníkem zastaví.
- Kdekoli dokumentace uvádí issue či slice jako povinný vstup, podmínku nebo kritérium, u přípravných a dokumentačních prací schválených vlastníkem se místo nich použije vlastníkem schválený rozsah práce.

## Důsledky

Dokumentační základ může vzniknout a být zkontrolován před prvním issue, aniž by se obcházela pravidla pro implementaci. Limity 5 issues na cyklus a 20 úkolů GitHub coding agenta se vztahují na implementační práci podle ADR-0008. (Toto tvrzení o rozsahu limitů nahrazuje ADR-0012 ze 2026-12-14: limit 20 úkolů platí pro GitHub coding agenta bez ohledu na druh práce.)
