# ADR-0007: Ochrana zákaznického originálu a existujících výstupů

- Stav: Přijato jako projektový základ dodaný vlastníkem.
- Kontext: automatizace pracuje s cennými zdrojovými grafickými soubory a vytváří výrobní artefakty.
- Upřesnění rozsahu: první slice dokument neukládá; pravidla cílového souboru se uplatní až u pozdější slice ukládání. Viz [ADR-0009](0009-prvni-slice-linie-a-ukladani.md).

## Rozhodnutí

- Původní zákaznický soubor se nikdy nepřepisuje.
- Existující výstup se nepřepisuje bez výslovného povolení uživatele.
- Při automatizovaném ukládání výchozí operace tvoří nový výstup. Při kolizi se operace bezpečně zastaví, oznámí cílovou cestu a požádá o rozhodnutí; nesmí zvolit tichý overwrite, automatický rename ani přepsání originálu.
- Testy ověřují i neúspěšné/nejisté cesty a skutečný stav souborů, nejen návratovou zprávu.

## Důsledky

Bezpečnost souborů je invariant aplikace a adaptéru; UI ani operátor nemusí pamatovat na skryté přepínače. Pokračování po kolizi vyžaduje výslovné oprávnění a jasně určený cíl. Konkrétní UX potvrzovacího kroku se upřesní v slice, které přidá ukládání.
