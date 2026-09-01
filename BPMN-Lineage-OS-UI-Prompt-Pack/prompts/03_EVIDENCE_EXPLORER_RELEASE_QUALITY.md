# 03 — Evidence Explorer / Release Quality

Használd a master promptot és az `images/03-evidence-explorer-release-quality.png` képet. A képernyő egyszerre legyen látványos evidence-hálózat és teljes audit/hiba-feloldási munkapad.

## Igazság- és release-szabály

A képernyő őszintén különítse el a feature-slice PASS és a teljes termék release-döntését. A v1.30.0 ismert állapotában a source coverage 98,7075% a kötelező 99% alatt; owner/type/length gap maradt. Ezeket a runtime/adatmodell aktuális állapotából töltsd. A static snapshotot ne nevezd runtime trace-nek.

## Kötelező tartalom

- Release snapshot/version selector.
- Calm NO-GO strip: aktuális coverage, szükséges threshold, blocking reason.
- Scope, claim namespace, category, source type, status és confidence filterek.
- Bal összefoglaló: evidence fact, claim namespace, typed graph edge, gate state, nyitott gap-akciósor.
- Középső evidence network: kiválasztott identity; repository, commit, file:line, OpenAPI, Java mapping, BPMN step, system és claim node-ok; irányított typed relationök.
- Alsó teljes evidence table: fact ID, claim type, full identity, relation, provenance, system context, confidence, publishability, rejection reason, status.
- Jobb Resolution Lens: accepted/rejected/candidate evidence, abstention reason, érintett identityk/rendszerek, owner assignment, határidő, deep link, audit export.

## Vizuális mechanika

A dark focus canvas megengedett, mert a felhasználó gráfot vizsgál. A glow csak selected/focused entityn és verified pathon jelenjen meg. Solid = verified; cyan dashed = candidate; red/amber = rejected/blocking; legend mindig látható. A network közvetlen címkéket használjon, ne dekoratív starburst legyen.

## Kötelező állapotok

Verified claim; candidate; rejected short-name-only; conditional fallback not primary; abstained conflict; unresolved evidence gap; stale snapshot; no exact binding; release PASS/NO-GO; permission/read-only.

## Tilos

NO-GO elrejtése vagy zöld összesítővé mosása; gap „0”-ként ábrázolása; evidence fact és published claim összemosása; piros domináns alarm UI; hamis owner/forrás generálása; táblázat elhagyása a látványos gráf kedvéért.

## Elfogadás

A gate strip, bal gap-számok, táblázat és Resolution Lens ugyanabból a QA/adatcsomagból számoljon. Egy kiválasztott fact deep linkje visszaállítsa a gráf-, sor- és panelkontekstust.
