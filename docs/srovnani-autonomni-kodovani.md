# Srovnání: autonomní kódování a agentní SDLC

**Rozsah:** porovnání dokumentačního základu agent-coreltool (intent, architektura, ADR 0001–0008, testovací strategie, kontrolní vrstvy, Copilot instrukce, plán a slice 001) s vybranými aktuálními dokumenty a výzkumem o agentním kódování a SDLC. Zdroje byly otevřeny 13. 12. 2026. Aktuální produktový rozsah po pozdějším rozhodnutí určuje ADR-0009. Jde o návrhové doporučení pro tento projekt, ne o tvrzení, že vendor playbook je neutrální standard nebo záruka výsledku.

## Shrnutí

Dosavadní návrh přebírá správný směr: trvalý kontext v repozitáři, malá a ověřitelná issue slice, písemná kritéria hotovo, testy a nezávislou kontrolu. To se shoduje s pokyny OpenAI a GitHubu pro používání instrukčních souborů a dobře vymezených úloh i s doporučením Anthropic začínat od verzovaného intentu a předávat další fázi konkrétní artefakty.

Nebereme „agentní SDLC“ jako povolení k plně autonomnímu schválení či výrobě. Tento projekt pracuje s grafickými podklady a CorelDRAW: člověk zůstává odpovědný za vizuální potvrzení a výrobní rozhodnutí, originál se nesmí přepsat a reálná COM kompatibilita vyžaduje cílové licencované prostředí. Návodní soubor sám tyto bezpečnostní vlastnosti technicky nevynucuje; pro vynutitelné brány jsou třeba testy, oprávnění, ochrana větve a lidský review.

## Porovnávané zdroje

1. **OpenAI, „Custom instructions with AGENTS.md“** – oficiální dokumentace Codexu. Popisuje načítání AGENTS.md před prací, řetězení instrukcí od kořene k pracovnímu adresáři, přednost bližších pravidel a limit velikosti instrukcí. URL: https://learn.chatgpt.com/docs/agent-configuration/agents-md.md
2. **OpenAI, „Iterating Development Workflows with Codex“ (3. 8. 2026)** – výslovně označuje AGENTS.md i další harnessové soubory jako volitelné konvence, nikoli povinný formát produktu; doporučuje přetrvávající institucionální znalosti, menší soubory fází, lidské brány a záznam ověřovacích důkazů. URL: https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex
3. **Anthropic, „Best practices for Claude Code“** – rozlišuje instrukce, které model pouze čte, od deterministického vynucení harnessu, testů, hooků, sandboxu a lidských schválení; doporučuje ukládat jen informace, které nelze spolehlivě zjistit z kódu nebo které se jinak opakovaně znovu hledají. URL: https://code.claude.com/docs/en/best-practices
4. **GitHub, „Best practices for using GitHub Copilot to work on tasks“** – požaduje jasně vymezený úkol, kompletní kritéria přijetí a užitečné vodítko k souborům; popisuje průzkum a plán před PR, iteraci a instrukce pro build/test/validaci. URL: https://docs.github.com/en/copilot/tutorials/cloud-agent/get-the-best-results
5. **GitHub, „Application card: GitHub Copilot Agents“** – upozorňuje, že výstup může být chybový či nebezpečný, a doporučuje kontrolovat a testovat agentní změny, používat secure coding a zachovat lidský review; review agenta doplňuje, nenahrazuje lidskou kontrolu. URL: https://docs.github.com/en/copilot/responsible-use/agents
6. **Anthropic, „The AI-native SDLC playbook“** – rámuje šest etap (plan, design, build, test, deploy, maintain) jako navazující artefakty a smyčky; popisuje `intent.md`, schválené specifikace/plány a průběžné ověřování. Je to praktický vendor playbook, nikoli empirický důkaz, že každé etapové automatizování je vhodné. URL: https://claude.com/resources/articles/the-ai-native-sdlc-playbook
7. **Yang et al., „SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering“ (NeurIPS 2024)** – výzkumná práce ukazuje, že rozhraní určené agentovi, malé srozumitelné akce, guardrails a konkrétní zpětná vazba mohou ovlivnit úspěšnost řešení úloh. Studie je o SWE-agentu a benchmarkových úlohách, nikoli o CorelDRAW, výrobním provozu nebo úplném SDLC. URL: https://arxiv.org/html/2405.15793
8. **Jimenez et al., „SWE-bench: Can Language Models Resolve Real-World GitHub Issues?“ (ICLR 2024)** – benchmark staví na skutečných issues a odpovídajících PR; autoři upozorňují, že samotné spuštění testů nedokazuje kvalitu, úplnost ani čitelnost generovaných změn. URL: https://arxiv.org/html/2310.06770
9. **GitHub, „Risks and mitigations for GitHub Copilot cloud agent“** – pro cloud agenta výslovně vyžaduje lidské review před merge a uvádí, že cloud agent sám PR neschválí ani nesloučí. Jiné Copilot režimy mohou mít jiné schopnosti; konkrétní oprávnění a pravidla je nutné ověřit. URL: https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/risks-and-mitigations

## Co přebíráme

- **Verzovaný kontext jako start každé práce.** Z OpenAI a Anthropic přebíráme trvalé instrukce a odkazování na zdroje záměru/rozhodnutí. V našem případě má agent před prací číst intent, architekturu, relevantní ADR, testovací a kontrolní pravidla, u implementace konkrétní slice a aktuální issue včetně komentářů; přípravné a dokumentační práce schválené vlastníkem se řídí schváleným rozsahem bez issue. Cílem je přenos rozhodnutí mezi relacemi, ne opisování celé historie do každého promptu.
- **Oddělení krátkých instrukcí od detailních specifikací.** `AGENTS.md` má být navigace, invarianty a pracovní pravidla; detailní zdůvodnění zůstává v intentu/ADR a požadavky konkrétního úkolu v jeho slice. To respektuje doporučení držet vždy načítaný kontext přiměřeně stručný a zároveň zachovává požadavek projektu nikdy nezačínat od nuly.
- **Úzký task contract.** Z GitHubu a OpenAI přebíráme issue s jasným cílem, přesnou akceptací, relevantními soubory/testy, ne-cíli a evidencí. Stávající měkký limit orchestrátora agent-coreltool (5 implementačních issues na cyklus a 20 úkolů GitHub coding agenta bez ohledu na druh práce včetně převzatých komentářů, při dosažení informovat vlastníka) je vlastní schválené projektové rozhodnutí; žádný z citovaných zdrojů jej nevyžaduje.
- **Plán a ověřování před dokončením.** Z přístupů „research/plan/iterate“ a etapového SDLC přebíráme read-only orientaci, schválený plán slice, malé změny a ověřitelné předání. Uvádíme skutečné příkazy/výsledky a pravdivě označujeme testy, které nebyly provedeny.
- **Samostatnost kontrolní role a člověk jako schvalovatel.** Doporučení GitHubu o testování a lidském review podporují naše tři nezávislé kontrolní vrstvy i oddělené finální lidské schválení. Autor změny není nezávislým schvalovatelem; agentní review lidské schválení nenahrazuje a výrobní rozhodnutí zůstávají člověku.
- **Účelové rozhraní pro agenta.** Z práce SWE-agentu přebíráme obecný princip, že srozumitelné, vymezené operace a jasná zpětná vazba jsou lepší než křehká improvizace nad nízkoúrovňovým API. V našem projektu tomu odpovídá nástroj přirozeného jazyka přes port/aplikaci; paper však nevaliduje konkrétní API ani COM návrh.
- **Vlastní konkrétní invarianty zůstávají dominantní.** Nezávisle na vendor postupech zachováváme: člověk schvaluje grafiku; profily jsou zdrojem výrobních hodnot; první slice vytváří stránku a linii našití podle `etiketou-30x40` v1 (šířka 30 mm, výška 40 mm, na výšku; zdroj ADR-0006), bez uložení; zákaznický originál se nikdy nepřepisuje; kolize se bezpečně zastaví v pozdějším slice ukládání; Corel integrační test se provádí jen na licencovaném Windows/CorelDRAW 2024.

## Co nepřebíráme a proč

- **Plně automatický tok od intentu až po deploy/monitoring.** Anthropic playbook popisuje navazování etap a provozní automatizace jako jednu možnou organizační praxi. Pro lokální nástroj pro výrobu štítků nemáme schválený požadavek, integrace ani dostatečné guardrails. Nasazení, monitoring produkce, automatické rollbacky nebo generování dalšího intentu z provozních metrik zůstávají mimo rozsah.
- **Agentní schválení nebo automatický merge jako náhrada vlastníka.** Vendor dokumentace připouští různé úrovně autonomie, ale odpovědnost za výsledek ponechává uživateli/organizaci. Naše ADR 0004/0008 výslovně ponechávají vizuální a výrobní rozhodnutí lidem; automatické schválení ani autonomní merge se z těchto zdrojů neodvozuje.
- **Předpoklad, že `AGENTS.md` je samo vynucovací bezpečnostní kontrola.** Podle dokumentace Anthropic jde o pokyn modelu, zatímco deterministické chování vyžaduje harness, testy, oprávnění či lidskou bránu. Instrukce proto obsahují pravidla, ale důsledky jako zákaz overwrite musí být navíc zakódované v aplikaci a testech. Vlastník schválil obsah i aktivaci instrukcí v dokumentačním PR.
- **Vendor-specific names, tooling ani prompty jako projektový standard.** `CLAUDE.md`, Codex příkazy, skills, hooks či GitHub cloud agent jsou konkrétní mechanismy jednotlivých produktů. Přebíráme přenositelné principy, ne povinné nasazení konkrétního harnessu.
- **Dlouhé soubory nebo duplikování celé specifikace do instrukcí.** To by zvyšovalo šum a riziko driftu. Root instrukce odkazují na kanonické dokumenty; slice nese jen kontext nutný pro danou práci.
- **Autonomní práce na nejasných, citlivých či širokých úkolech bez upřesnění.** GitHub výslovně upozorňuje na úlohy, které jsou příliš široké, kritické nebo nejednoznačné. Proto je pravidlem zastavit se a zeptat, nikoli neznámou nahradit plausibilním předpokladem.
- **Přímé přenesení benchmarkového skóre jako důkazu připravenosti CorelDRAW.** SWE-agent/SWE-bench měří konkrétní úlohy a prostředí. Výsledky nepředpovídají COM kompatibilitu, bezpečnost souborových operací ani lidské posouzení grafiky; tyto věci vyžadují vlastní kontraktové a cílové integrační testy.

## Dopad na aktuální dokumentační sadu

Dokumentační sada obsahuje většinu přenositelných praktik: intent a ADR, návrh issue slice 001, testovací vrstvy, samostatné kontroly a Copilot instructions. Aktivní `AGENTS.md` stanoví povinný kontextový start, rozhodovací protokol, pravidla zastavení a evidenci ověření.

Instrukční soubor vložila do pracovní větve Lenivka jako operátor podle schválení vlastníka. Jeho začlenění do výchozí větve vyžaduje lidské review a merge dokumentačního PR; před založením prvního issue musí vlastník schválit také celý slice. Konkrétní načítání instrukcí jednotlivými harnessy není tímto dokumentem ověřeno.

## Omezení srovnání

- Dokumentace OpenAI, Anthropic a GitHubu je primární zdroj toho, co dané produkty doporučují, ale je částečně produktová a není nezávislou evaluací jejich účinnosti.
- Výzkumné práce SWE-agent a SWE-bench jsou relevantní pro práci agentů nad repozitářem a testovací zpětnou vazbu; nejsou přímým důkazem pro workflow CorelDRAW ani pro agentní SDLC jako celek.
- Odkazy a obsah online dokumentace se mohou změnit. Při schválení či budoucí revizi ověřte, že odpovídají aktuální verzi použitého coding agenta.
