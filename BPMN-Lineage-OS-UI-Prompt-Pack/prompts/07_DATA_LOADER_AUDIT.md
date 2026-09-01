# 07 — Data Loader Audit

Használd a master promptot és az `images/07-data-loader-audit.png` képet. A képernyő a bemenetek, parserlépések, kizárások, frissesség és auditnyom ellenőrzésére szolgál; nem egyszerű import progress oldal.

## Kötelező régiók

- Read-only státusz, új betöltés, audit export, overflow action.
- Bal run history: timestamp, source count, included/excluded, validity, success/warning, load more.
- Betöltési útvonal: Repository → BPMN parse → OpenAPI parse → Konfiguráció → Payload ingest → Evidence facts. Minden stage dinamikus count, status, exclusion és freshness értékkel.
- Források áttekintése és Érvényesítési összegzés tab.
- Kereshető/rendezhető/exportálható source table: source, type, repository/path, imported, excluded, last modified/commit, why.
- Jobb Source Evidence: checksum, commit, branch/tag, repository, parser/rule, freshness, included/excluded/validity, records/exclusions, reason breakdown.
- Alsó totals.

## Adatbiztonság és honesty

Ne jeleníts meg secretet, tokent, nyers személyes payloadot vagy lokális credentialt. SHA/URL rövidíthető, teljes érték másolható megfelelő jogosultsággal. Exclusion reason legyen konkrét: invalid reference, unsupported type, duplicate, malformed schema, policy. Sikertelen parserstage után downstream stage ne tűnjön sikeresnek.

## Interakciók

Run választás frissíti az egész oldalt; stage választás szűri a táblát; source row frissíti a Lens-t; exclusions tab reason szerint csoportosít; audit export a kiválasztott run snapshotját használja; refresh nem veszti el a row-selectiont, ha az identity megmaradt.

## Tilos

Kizárások elrejtése; validity kerekítése 100%-ra; statikus mintaszám hardcode; importot runtime lineage-ként nevezni; táblázat megszüntetése journey kedvéért; raw sensitive value megjelenítése.

## Elfogadás

Ellenőrizd success/warning/fail runokat, parserstage hibát, empty source-t, stale run-t, exportot, deep linket, row/Lens szinkront, virtualizált táblát és 1280 px responsive elrendezést.
