# 08 — Rendszerkatalógus / System Landscape

Használd a master promptot és az `images/08-rendszerkatalogus.png` referenciát. A képernyő az összes ismert rendszer, domain, szerep, kapcsolat, endpoint és evidence áttekintése; nem pusztán architektúra-ábra.

## Bal rendszerleltár

Keresés, teljes rendszerszám, domain filterek, rendezhető lista, system role, health/coverage, kiválasztás és last refresh. A 27 rendszer dinamikusan az aktuális katalógusból jöjjön. A lista ne tűnjön el akkor sem, ha a központi gráf fókuszmódban van.

## Központi landscape

Domain-területek: Customer, Order, Agreement, Product, Resource, Billing, Integration, Audit. A rendszerkártyák role-t és állapotot mutatnak. A kiválasztott Agreement Orchestrator kapjon fókuszt; a kapcsolatok iránya, típusa és protokollja közvetlen címkével jelenjen meg. Solid/dashed és legend különítse el szinkron/aszinkron, verified/candidate kapcsolatot. Zoom, fit, lock, mini-map és teljes ökoszisztémához visszatérés kötelező.

## Jobb System Lens

System name, role, technical owner/team ha bizonyított, endpoint/operation summary, connected processes és step counts, health/coverage, last observed, kapcsolatok és evidence műveletek. Ha owner vagy health nem igazolt, explicit gap/unknown legyen.

## Engedélyezett additív nézetek

- selected neighborhood focus mode;
- endpoint-level expansion;
- protocol/relationship filter;
- process overlay;
- evidence strength overlay;
- impact diff két snapshot között.

Ezek ugyanabból a katalógus- és evidence-adatból épülhetnek; külön truth heuristic tilos.

## Tilos

Ismeretlen kapcsolat kitalálása; egészségből availability runtime telemetriát következtetni; 27 rendszert néhány dekoratív buborékra redukálni; domain-eket összevonni; owner gapet névvel kitölteni; a listát vagy Lens-t eltávolítani a gráf kedvéért.

## Elfogadás

A bal kiválasztás, központi node, kapcsolati edge-ek, Lens és deep link ugyanazt a system identityt használja. Domain filter, search, focus/overview, mini-map, keyboard activation, endpoint drill-down, evidence-link és 1280 px drawer működjön.
