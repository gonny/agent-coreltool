# ADR-0012: Měkké limity orchestrátora

- Stav: **Přijato.** Schválil vlastník Jan Šnobl dne 2026-12-14.
- Kontext: ADR-0008 stanovilo limity 5 issues v cyklu a 20 úkolů GitHub coding agenta jako tvrdé maximum. Issues i úkoly ale zakládá orchestrátor, ne coding agent sám, a limit má sloužit jako kontrolní bod vlastníka, ne jako automatická brzda.
- Vztah k dřívějším ADR: toto ADR nahrazuje část ADR-0008 týkající se limitů a tvrzení ADR-0011, že se limity vztahují pouze na implementační práci; ostatní rozhodnutí ADR-0008 i ADR-0011 zůstávají v platnosti. Formulace o limitech v ADR-0008, ADR-0011 a související dokumentaci jsou záznamem tohoto rozhodnutí.

## Rozhodnutí

- Limity jsou měkké limity orchestrátora: nejvýše 5 implementačních issues v jednom cyklu a nejvýše 20 úkolů GitHub coding agenta bez ohledu na druh práce včetně úkolů převzatých z komentářů.
- Lokální práce Hermese se do limitu nepočítá; čerpá jinou kvótu než GitHub coding agent.
- Při dosažení limitu orchestrátor informuje vlastníka a pokračuje jen s jeho schválením, případně práci znovu rozdělí a naplánuje.

## Důsledky

Orchestrátor hlídá počty issues a úkolů a vlastníkovi je hlásí při dosažení limitu. Překročení bez informování a schválení vlastníka je blokující nález kontrolních vrstev.
