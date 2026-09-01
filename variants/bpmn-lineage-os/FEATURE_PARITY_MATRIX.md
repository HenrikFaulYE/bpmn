# BPMN Lineage OS — funkcióvédelmi mátrix

| Funkció | Eredeti szerződés | OS implementáció | Kockázat | Kötelező ellenőrzés |
|---|---|---|---|---|
| Folyamat / BPMN | `data-view=bpmn`, swimlane és eredeti SVG | proxy az eredeti gombra; csak CSS shell | közepes | view, granularity, branch, zoom, step detail |
| Adatfolyam / Sankey | `data-view=sankey`, node/edge hover és detail | azonos DOM és listener; Command View skin | közepes | 221 link, category filter, node/edge drill-down |
| Endpoint térkép | `data-view=map` | azonos renderer, OS graph surface | alacsony | node click, detail, zoom/fit |
| Field lineage | `data-view=tracer` | azonos renderer, Field 360 skin | közepes | field route, detail tabs, timeline |
| Tervező | `data-view=planner` | azonos planner, új tokenek | alacsony | input, build, clear, export |
| Mapping | `data-modal=m-mapping` | proxy nyitás, dark workbench skin | közepes | keresés, KPI, táblázat, top scrollbar |
| Loader | `data-modal=m-loader` | proxy nyitás, audit pipeline skin | közepes | keresés, detail, empty/error state |
| Repository-k | `data-modal=m-repositories` | változatlan auth/refresh logika | magas | PAT, kapcsolatpróba, read-only refresh, report |
| Dataflow detail | `data-modal=m-flow` | változatlan három belső tab | közepes | matrix/impact/investigation, deep links |
| Export | `data-modal=m-export` | azonos config; csak `uiVariant=os` jelölés | magas | count, Excel, HTML, both, per-system |
| Evidence | `data-modal=m-evidence` | azonos filterek és facts, dark explorer | közepes | keresés, facet, KPI, detail |
| Rendszerek | `data-modal=m-systems` | azonos katalógus, OS landscape skin | közepes | 27 rendszertörzs, keresés, detail |
| Kézikönyv | `data-modal=m-manual` | azonos help contract, OS typography | alacsony | search, TOC, glossary, version |
| Mezőszűrő | `fieldSelect`, datalist, clear | eredeti vezérlő | magas | value, clear, hash, route megőrzés |
| Renderer/confidence/text filter | eredeti select/input | eredeti vezérlők | magas | minden viewban megmarad |
| Category panel | bal collapse/restore | eredeti vezérlő + dark context skin | közepes | state és focus megőrzés |
| Detail/Evidence Lens | igény szerint nyíló jobb panel | eredeti panel, OS Lens skin | magas | kezdetben helymentes; collapse/restore |
| Mező-életút | explicit fieldre automatikusan nyílik | eredeti timeline, OS lineage rail skin | magas | proven route, collapse/restore |
| Footer/status | generációs KPI és állapot | eredeti footer, OS status rail skin | alacsony | collapse/restore |
| Deep link/back-forward | URL hash az állapot forrása | proxy nem ír saját route-ot | magas | hash, reload, back/forward |
| Keyboard/accessibility | tab, Enter/Space, Esc, Ctrl+K, focus return | proxy gombok labellel; eredeti handlers | magas | keyboard-only smoke, focus-visible |
| Portable HTML | common package + sidecar + manifest | csak OS megjelenési ág | magas | offline file://, 13 tab, drawer, graph drill-down |
| Excel | közös package, 33 lap | változatlan | magas | workbook verifier és paritás |

## Tiltott megoldások

- Classic fájl felülírása vagy átnevezése.
- Második adatmodell, hardcoded KPI, kézzel felvett graph edge vagy renderer-oldali
  origin/owner/type inference.
- Eredeti route-, ID-, `data-view`, `data-modal`, state vagy event handler cseréje.
- Funkció elrejtése proxy nélkül.
- Külön export-adatcsomag az OS változathoz.
- Credential, token, repository-/Swagger-forrás vagy nyers orderérték beemelése.
