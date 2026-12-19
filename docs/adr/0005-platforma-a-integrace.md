# ADR-0005: Platforma, Python a CorelDRAW integrace

- Stav: Přijato jako projektový základ dodaný vlastníkem.
- Kontext: cílová automatizace musí spouštět CorelDRAW a zároveň umožnit vývoj/testování v prostředí bez CorelDRAW.

## Rozhodnutí

- Cílové prostředí je Windows s licencovaným CorelDRAW 2024.
- Primární orchestrační runtime je 64bit CPython s COM integrací.
- Preferovaný Python je 3.13, pokud to zvolené závislosti dovolí; jinak 3.12. Závislosti ověřit, ne odhadovat.
- První verze je lokální.
- Vývoj a rychlé testy nevyžadují lokální instalaci/licenci CorelDRAW. Integrační ověření skutečného adaptéru se provádí na licencovaném Windows počítači.

## Důsledky

COM je vnější adaptér za portem; jeho testování není předstíráno běžným linuxovým testem. Balíčky s vazbou na Windows se izolují od doménového importu/testování. Specifické API CorelDRAW 2024 se ověří v dokumentaci verze 25 a na cílovém stroji; toto ADR nepředepisuje konkrétní COM volání.

## Reference

- CorelDRAW Developer Area, [API reference](https://community.coreldraw.com/sdk/api/draw), včetně verze CorelDRAW 2024-v25.
