# ADR-0001: Verzování lidských rozhodnutí

- Stav: Přijato jako projektový základ dodaný vlastníkem.
- Kontext: agent-coreltool bude vyvíjen s asistencí coding agentů; rozhodnutí o účelu, rozsahu a výrobních pravidlech nesmí být ztracena v chatu.

## Rozhodnutí

- Lidská rozhodnutí a jejich důvody se zaznamenávají v gitu jako dokumentace a ADR.
- Před prvním GitHub issue musí být připraveny a zkontrolovány: intent, architektura, ADR, strategie testování, `.github/copilot-instructions.md` a `AGENTS.md`.
- Přípravné a dokumentační práce schválené vlastníkem (dokumentační základ, ADR, instrukce pro agenty, kontrolní vrstvy) proto issue ani slice nevyžadují; issue a slice jsou povinné pro implementaci a změny chování produktu. Upřesnění schválil vlastník 2026-12-13.
- Každé issue má vlastní dokumentační slice obsahující specifikaci, plán, úkoly, kritéria hotovo, testy a odkazy na rozhodnutí.
- Nové nebo změněné produktové/architektonické rozhodnutí se zaznamená ADR; nevyřešená klíčová nejasnost znamená zastavit závislou práci a zeptat se vlastníka.

## Důsledky

Agenti začínají z trvalého kontextu, ne z prázdného promptu. Udržování dokumentace je součástí dokončení práce. Nový agent dostane stejné úmysly i omezení. Náklady jsou malá režie na údržbu a review dokumentů.

## Postup změny

Přijaté rozhodnutí se zpětně nepřepisuje bez stopy. Při změně vznikne nové ADR, které uvede supersedované ID, nový stav a důvod. Vlastník produktu schválí změnu; ADR samo o sobě neopravňuje agenta rozhodnout výrobní parametry.
