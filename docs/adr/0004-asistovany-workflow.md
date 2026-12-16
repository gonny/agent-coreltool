# ADR-0004: Asistovaný workflow a lidské rozhodnutí o grafice

- Stav: Přijato jako projektový základ dodaný vlastníkem.
- Kontext: software připravuje tiskové/produkční podklady, kde vzhled grafiky a technická výroba mají rozdílné vlastníky a rizika.
- Aktualizace: vyloučení linie našití z první slice uvedené níže je částečně nahrazeno [ADR-0009](0009-prvni-slice-linie-a-ukladani.md); ostatní hranice zůstávají.

## Rozhodnutí

- Agent založí výrobní dokument. Operátor Etiketou vloží a upraví grafiku a vizuálně ji potvrdí.
- Agent může pokračovat k finální technické kontrole, přidání výrobních prvků a exportu až po potvrzení operátorem.
- Vizuální rozhodnutí ani potvrzení grafiky se neautomatizuje nebo nepředstírá.
- První verze zůstává u tvorby stránky. Linie našití, grafika, technická kontrola, výrobní prvky a export jsou mimo první slice.
- Předání do výrobního programu je pozdější fáze.
- Vlastník rozhodnutí: Jan Šnobl; operátor: Etiketou.

## Důsledky

Pracovní tok je asistovaný, nikoli end-to-end autonomní. Stav potvrzení člověka musí být explicitní, nikoli odvozený z existence souboru nebo z úspěšného COM příkazu. Rozšíření přes hranici fáze vyžaduje nové schválení/slice.
