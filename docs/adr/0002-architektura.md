# ADR-0002: Návrhový základ a hranice architektury

- Stav: Přijato jako projektový základ dodaný vlastníkem.
- Kontext: aplikace kombinuje pravidla pro výrobu štítků, AI-orientovaný vstup a závislost na proprietární Windows/COM aplikaci.

## Rozhodnutí

1. První návrhová volba je John Ousterhout, *A Philosophy of Software Design*: řídit složitost, skrývat informace, volit hluboké moduly s hodnotným rozhraním a vyhnout se zbytečné abstrakci.
2. Systémové hranice se vyjádří jako Hexagonal Architecture Alistaira Cockburna: doména/aplikace na vnitřní straně, porty pro záměrné operace a technologie-specifické adaptéry na okraji.
3. Doména nezná CorelDRAW/COM, UI ani AI transport. COM detaily zůstávají v adaptéru. Portové kontrakty budou testovatelné falešnou implementací.
4. Rozhraní pro AI vyjadřuje záměr přirozenou řečí a poskytuje nástroj; model nemá pokaždé generovat COM skript.

## Důsledky

Doménu a aplikační pravidla lze ověřovat bez licence/CorelDRAW. Skutečná kompatibilita COM zůstává nutně předmětem integračního ověření na cílovém prostředí. Počet portů a modulů se odvodí od potřeb, nikoli z mechanického vrstvení. Konkrétní AI transport není tímto ADR zvolen.

## Odkazy

- John Ousterhout, *A Philosophy of Software Design*.
- Alistair Cockburn, [Hexagonal Architecture (Ports and Adapters)](https://alistair.cockburn.us/hexagonal-architecture/).
