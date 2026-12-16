# ADR-0008: Řízený SDLC s coding agenty

- Stav: Přijato jako projektový základ dodaný vlastníkem.
- Kontext: projekt volí referenční rámec pro rozhodnutí, ADR, plánování a orchestraci v Kaggle whitepaperu *The New SDLC with Vibe Coding*.

## Rozhodnutí

- Před prvním issue vznikne a zkontroluje společná dokumentační základna uvedená v ADR-0001.
- Implementační práce a změny chování produktu se dělí na úzká, specifikovaná issue slice, každé s vlastními dokumenty a testy. Přípravné a dokumentační práce schválené vlastníkem issue ani slice nevyžadují; řídí se vlastníkem schváleným rozsahem.
- Nejvýše 5 issues v jednom cyklu a nejvýše 20 úkolů pro GitHub coding agenta včetně komentářů, které může převzít. Překročení znamená rozdělit/plánovat znovu, nikoli limit ignorovat. (Tuto část nahrazuje ADR-0012 ze 2026-12-14: limity jsou měkké limity orchestrátora.)
- Implementační agent není jediná kontrolní autorita. Oddělené kontrolní role zkontrolují testy, soulad kódu a výstupů s architekturou/ADR/invarianty a dokumentaci/slice.
- Po nezávislých kontrolách je povinné doložené lidské review a výslovné schválení před merge. @copilot může pomoci s review; merge smí technicky provést jen tehdy, pokud to podporuje právě používaný režim, oprávnění a pravidla repozitáře, a až po lidském schválení. Jinak merge provede oprávněný člověk. Agent nemůže lidské schválení nahradit. Automatické obcházení lidské kontroly není součástí politiky. (Technické provedení merge upřesňuje ADR-0013: za merge odpovídá vlastník a provádí jej sám, pokud výslovně nepověří jiného; změny do výchozí větve procházejí PR.)
- Uživatel spouští pouze integrační testy, případně ani ty; rutinní doménové/falešné testy má vykonávat automatizované prostředí.
- AI operátor používá přirozenojazyčný nástroj aplikace, ne ručně generované COM skripty.

## Důsledky

Specifikace, testy, guardrails, feedback a review jsou součástí workflow. Agenti mohou připravit návrh/implementaci, ale výrobní a architektonický úsudek zůstává u člověka. Přesná automatizace issue/PR orchestrace a počet subagentů se nevolí tímto ADR.

## Odkazy

- Addy Osmani, Shubham Saboo, Sokratis Kartakis, [The New SDLC With Vibe Coding](https://www.kaggle.com/whitepaper-the-new-SDLC-with-vibe-coding), whitepaper hostovaný na Kaggle.
