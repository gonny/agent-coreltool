# Nezávislé kontrolní vrstvy

Kontrolní role vykonává agent/subagent, který není autorem implementace kontrolované změny. Každá role vrací konkrétní důkazy a blokující nálezy; žádná role sama nemění rozhodnutí vlastníka. Autor implementace nesmí svůj výsledek označit za nezávisle schválený.

## 1. Kontrola testů (Test Reviewer)

**Účel:** Ověřit, že testy skutečně měří chování definované specifikací a že jsou spuštěné ve správném prostředí.

**Vstupy:** issue slice a kritéria hotovo, u přípravných a dokumentačních prací schválených vlastníkem místo nich vlastníkem schválený rozsah a kritéria hotovo; `docs/testing.md`; diff testů a aplikace; testovací příkazy, surový výstup/CI výsledek; případně důkazy Windows/Corel integračního běhu.

**Kontroluje:**
- pokrytí kritérií a významných hranic podle [slice 001](slices/001-prvni-stranka.md) a [testovací strategie](testing.md), včetně orientace rozměrů, jednotlivých úprav linie a zachování ostatních parametrů, nejednoznačného či neproveditelného zadání a bezpečného selhání bez ukládání; chybějící profil není chyba a kolize se testuje až u pozdějšího slice ukládání;
- zda falešný adaptér dodržuje portový kontrakt a testy nejsou navázány na interní implementační detail;
- zda testy běží bez CorelDRAW v kontejneru a Windows integrační test není omylem vynechán nebo prezentován jako úspěšný;
- zda test nespoléhá na data z produkce a nepoškozuje zákaznický originál/výstup.

**Výstup:** seznam nálezů se závažností, odkazem na soubor/test, chybějícím kritériem a důkazem; kontrola příkazů a prostředí; doporučení pass/fail. Nesmí upravit testy a pak vlastní úpravy schválit.

**Blokující nález:** chybějící test kritického invariantu; test falešně zelený nebo přeskočený bez přiznání; neověřená Corel integrace tvrzená jako prošlá; test může přepsat zákaznický/již existující soubor.

## 2. Kontrola architektury, ADR a invariantů (Architecture & Invariant Reviewer)

**Účel:** Nezávisle posoudit, zda změněný kód i výstupy odpovídají schválenému záměru a hranicím.

**Vstupy:** `docs/intent.md`, `docs/architecture.md`, index a dotčená ADR, issue slice, u přípravných prací vlastníkem schválený rozsah, diff kódu/konfigurace, výstupní artefakty a integrační evidence.

**Kontroluje:**
- směr závislostí (doména neimportuje COM/transport/UI; COM je adaptér za portem);
- že AI volá srozumitelný nástroj místo pokaždé generovaného COM skriptu;
- první slice vytvoří jen stránku s linií našití dle ADR-0009/0014 a neukládá ji; výstup si případně ukládá operátor. Rozměry a změny parametrů pocházejí ze zadání, nikoli odhadem, výchozí linie z ADR-0014 a pojmy se nezaměňují;
- operátor je stále odpovědný za vložení, úpravu a vizuální potvrzení grafiky;
- soubory a cíle respektují ADR ochrany; nejsou zde nepovolené vedlejší účinky;
- změna nepřijímá nové rozhodnutí bez ADR ani nepřekračuje schválený scope.

**Výstup:** nálezy s cestou a řádkem/krokem, citovaným ADR/invariantem, důkazem a doporučenou nápravou; jednoznačný verdikt pro blocking/non-blocking.

**Blokující nález:** porušení libovolného invariantního rozhodnutí, nezdokumentovaná změna chování, doménové rozhodování v COM adaptéru, odhad výrobních hodnot, automatické schválení grafiky, přepis/poškození souboru, nebo přidání práce mimo scope bez schválení.

## 3. Kontrola dokumentace a issue slice (Documentation & Slice Reviewer)

**Účel:** Zajistit, že plán, issue, implementace a dokumentace zůstávají synchronizované a agent dostává rozhodnutí do kontextu.

**Vstupy:** povinné předpracovní dokumenty, ADR, slice dokument a GitHub issue/komentáře, u přípravných prací vlastníkem schválený rozsah, diff kódu a docs; je-li pro kontrolovanou změnu relevantní, také podklady orchestrátora k měkkým limitům aktuálního cyklu.

**Kontroluje:**
- každé issue odkazuje na vlastní slice s cílem, specifikací, plánem, úkoly, testy a kritérii hotovo;
- dokumentace ukládá sledování měkkých limitů orchestračnímu agentovi, nikoli vykonávajícímu coding agentovi: 5 implementačních issues a 20 úkolů GitHub coding agenta bez ohledu na druh práce včetně převzatých komentářů; lokální práce Hermese se nepočítá. Pokud je pro kontrolovanou změnu relevantní dosažení limitu, posoudit dostupné podklady o informování vlastníka a jeho schválení pokračování nebo přeplánování;
- README/AGENTS/Copilot instructions/intent/architektura/ADR/testovací strategie popisují aktuální pravdu a nejsou vzájemně rozporné;
- nová rozhodnutí jsou zaznamenaná jako ADR před závislou implementací a změněné scope má schválení;
- dokumentace nezaměňuje pozdější fázi za součást první verze.

**Výstup:** checklist požadavků, seznam chybějících/rozporných dokumentů, případné nálezy k podkladům orchestrátora a verdikt. Limity průběžně sleduje a eviduje orchestrátor v rámci plánování cyklu; nejsou samostatným úkolem vykonávajícího coding agenta ani povinným přepočtem při každém dokumentačním PR. Neznámý historický počet přiznat, nevydávat jej za ověřený ani z něj bez důkazu neodvozovat překročení limitu. Doložené pokračování po dosažení limitu bez informování a schválení vlastníka zůstává blokujícím nálezem podle ADR-0012.

**Blokující nález:** chybí slice pro implementační issue; pokračování po dosažení měkkého limitu bez informování a schválení vlastníka; nezdokumentované rozhodnutí; instrukce nutí agenta začít od nuly nebo ignorovat intent; nepopsaná změna produktu či testovacích bran.

## Protokol nálezů a rozhodnutí

Každý nález uvádí kategorii `BLOCKING` nebo `NON-BLOCKING`, přesný odkaz, očekávání, důkaz a doporučenou akci. Blokující nález zastaví merge, dokud není opraven a nezávisle znovu ověřen nebo explicitně vyřešen vlastníkem prostřednictvím nového rozhodnutí. Autor změny může na nález reagovat, ale nesmí změnit verdikt kontrolora bez zdokumentovaného důvodu.

Změny do výchozí větve vyžadují PR. Po nezávislých kontrolách musí člověk, který není autorem změny (Lenivka nebo jiný člověk výslovně pověřený vlastníkem), provést a doložit finální review a výslovně schválit merge. Za merge odpovídá vlastník a provádí jej sám, pokud výslovně nepověří jiného; případné pověření agenta nenahrazuje kontrolní vrstvy ani lidské schválení a závisí na schopnostech režimu, oprávněních a pravidlech repozitáře. Viz ADR-0013. Agent není náhradou lidského review. Kontrola nenahrazuje lidské rozhodnutí o výrobních změnách ani CorelDRAW ověření.
