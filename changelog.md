# BPMN Lineage — Changelog

Ez a fájl a BPMN Lineage folyamat- és adatkapcsolati elemző saját, append-only
fejlesztési története. Minden fejlesztési kör elején teljes egészében el kell
olvasni, a kör végén pedig a newest-first indexet egy sorral és a történeti
törzset egy új, fájlvégi blokkal kell bővíteni.

## Legfrissebb kiadások — newest-first index

| Verzió | Dátum | Scope |
|---|---|---|
| **lineage-core 1.0.0 / frontend contract 1.0.0 / core 1.30.0** | 2026-09-01 | Additív, tenant-független import–elemzés–read-model határ, közös export-envelope és külön Copilot/frontend handoff; Classic/OS runtime változatlan |
| **Lineage OS 2.0.0-preview.3 / core 1.30.0** | 2026-08-28 | A nyolc UI Prompt Pack referencia külön, adatvezérelt képernyőszerződésként: Command View, Mapping Workbench, Evidence Explorer, Story Map, Focus Mode, Field 360, Loader Audit és Rendszerkatalógus; OS portable HTML-paritás, változatlan Classic és közös payload |
| **Lineage OS 2.0.0-preview.2 / core 1.30.0** | 2026-08-28 | Referenciakép-hű információs architektúra: globális termékfejléc, külön alfunkció-rail, responsive context/workspace/Lens shell, Sankey focus, BPMN ribbon, Field 360 és Mapping/Loader/System workbenchek a masterben és portable HTML-ben |
| **Lineage OS 2.0.0-preview.1 / core 1.30.0** | 2026-08-28 | A Classic 1.30.0 mellett külön, prompt-pack alapú prémium OS master- és portable HTML-carrier, azonos adatpayload/common package, 5 view + 8 alfunkciós paritás és változatlan Classic/Excel út |
| **1.30.0** | 2026-08-27 | Offline HTML Step/milestone-, integration endpoint- és Sankey-vizualizáció ugyanabból a common package-ből, három Excel auditlappal, billentyűzetes drill-downnal, cache- és memóriahardeninggel |
| **1.29.0** | 2026-08-27 | Strukturált repository/commit/file/line evidence factek, 11 külön claim namespace, conditional Java fallback guard, típusos irányított lineage gráf és dimenziós precision/exportparitás |
| **1.28.0** | 2026-08-27 | Full-identity/category-scope source candidate audit, Java value-flow publishability, short-name és DTO-populálás pseudo-origin kizárása, fail-closed 99%-os coverage/cardinality kapuk |
| **1.27.3** | 2026-08-27 | Felső, kétirányban szinkronizált vízszintes görgetés a master és portable HTML minden széles adatkeretén; kategóriazárt field-truth és workflow-contract; `productOrderId` egyetlen Cart2Order első forrása; hét részes üzleti truth/source specifikáció |
| **1.27.2** | 2026-08-27 | ProductOrder ID Cart2Order provenance helyreállítása, későbbi DTO-copy pseudo-origin kizárása, UUID/36 orderprofil és teljes workflow-global BPMN életút külön integration-inbound szemantikával |
| **1.27.1 / QA-01** | 2026-08-26 | Teljes-populációs field contract cardinality audit: egyedi claim/context, mezőnként egy owner/típus/length és deduplikált érintettrendszer-halmaz; őszinte FAIL-jegyzék a fennmaradó owner-, type- és rövidnév-problémákhoz |
| **1.27.1** | 2026-08-26 | Mező-életút visszaállítása explicit mezőválasztáskor és minden stepre kiterjedő fail-closed endpoint/request/response/mapping KPI, exact Java method+path × aktuális OpenAPI metszettel |
| **1.27.0** | 2026-08-26 | Field-truth precision hardening: egzakt Maven codegen/FQCN/allOf contractfeloldás, bizonyított Java létrehozási provenance, értékmentes order P95/P99 hosszprofil, 99%-os külön coverage kapuk és kézzel kurált golden pontossági benchmark |
| **1.26.2** | 2026-08-24 | Presentation-only premium observability UI-polish: egységes navy–blue enterprise tokenek, olvashatóbb shell/panelek/KPI/detail/timeline/modal és laptop drawer, változatlan adat- és funkcionális szerződéssel |
| **1.26.1** | 2026-08-24 | Négyirányú, hozzáférhető workspace collapse/restore, megőrzött vizsgálati kontextus és kereten belül tartott swimlane SVG-kártyák, nyilak és terminális esemény |
| **1.26.0** | 2026-08-24 | Field-identity alapú governált vizsgálati munkapad Business/Technical/Evidence perspektívákkal, Excel/portable investigation parityvel és fail-closed step/endpoint folyamatkötési kapuval |
| **1.25.0** | 2026-08-24 | Prémium Field 360 és evidence-alapú statikus hatásvizsgálat a master dashboardban, paritásos Excel/portable HTML impact nézet, globális vizsgálati kontextus és ismételhető memóriaizolált export |
| **1.24.0** | 2026-08-24 | Verziózárt, közös termék- és fejlesztői kézikönyv a dashboardon, portable HTML-ben és Excelben; kereshető feladatorientált útmutató, fogalomtár és dokumentációs release gate |
| **1.23.0** | 2026-08-23 | Determinisztikus, verziózott Java szabálytábla-origin, dinamikus assignment fail-closed kizárása és 96→92 P1 provenance-gap csökkentés |
| **1.22.0** | 2026-08-22 | Receiver-scope-olt EPC enrichment, teljes Spring-config origin, bizonyított outbound adapter targetek és 11 origin/5 célrendszeres exportparitás |
| **1.21.0** | 2026-08-22 | FQCN-/metódushatókörű Java mapping identity, cross-DTO típuskeveredés megszüntetése és memória-stabil teljes Excel/HTML export |
| **1.20.1** | 2026-08-21 | Array-elem határon át bizonyítható mapping-provenance, mezőszintű OpenAPI example-evidence és 87→85 P1 source-gap csökkentés találgatás nélkül |
| **1.20.0** | 2026-08-21 | Szerződés–minta konformitás szétválasztása, auditált provenance-jelöltek, P0-first quality export és generált-output-mentes snapshot fingerprint |
| **1.19.0** | 2026-08-20 | Auditálható evidence-fact → fail-closed truth-claim szerződés, kanonikus kontextusok, determinisztikus snapshot/release evidence, megerősített loopback API és memória-biztos Excel/HTML export |
| **1.18.0** | 2026-08-20 | Fail-closed evidence reliability: dimenziós forrás-/adatminőség, P0–P5 hard cap és teljes P0–P4 backlog; stale-server-biztos launcher; részletes, önálló rendszer-rekonstrukciós kézikönyv |
| **1.17.0** | 2026-08-20 | Vezetői döntéstámogató Excel/HTML export: executive minősítés, konfliktus- és gap-sor, rendszer-/kategória-kitettség és kattintható technikai drill-down |
| **1.16.0** | 2026-08-12 | Auditálható többforrású truth convergence: irány-/státusz-/schema-kompozíció-kötött Swagger, egzakt és értékmentes order evidence, forrásonkénti típusállítások, teljes truth workbench és közös dashboard/Excel/HTML export |
| **1.15.0** | 2026-08-11 | Origin-regresszió helyreállítása bizonyított 2xx response-lineage-dzsel, közös többmondatos exportoszlop-szótár a dashboardon/Excelben/HTML-ben és kisebb, teljesen verifikálható hordozható csomag |
| **1.14.0** | 2026-08-11 | Fail-closed field-truth feloldás: kontextuskötött típus és adattartomány, bizonyított technikai adatgazda, teljes szerepkódolt rendszerhatás, valamint auditálható hamis-lineage kizárások |
| **1.13.2** | 2026-08-11 | Mély prémium command-center polish: egységes inline SVG ikonrendszer, tisztább navigációs szintek, visszafogott adat- és BPMN-kártyák, valamint ugyanilyen vizuális nyelvű offline HTML export |
| **1.13.1** | 2026-08-10 | Regresszióvédett prémium UI/UX polish: egységes szemantikus design tokenek, nyugodt kétsoros master shell, hozzáférhető eszközállapotok, tisztább adat-workspace és azonos adatmodellre épülő prémium hordozható HTML export |
| **1.13.0** | 2026-08-10 | Többkörös adatpontossági hardening: scanner ön-visszaolvasás kizárása, auditálható nyers/igazolt mapping szétválasztás, evidence-grade és operation-kötés, valamint prémium master/portable vizualizáció |
| **1.12.1** | 2026-08-09 | Prémium desktop navigációs javítás: ütközésmentes kétsoros menüsáv, nem zsugorodó ikon-gombok és élő 1280/1600 px geometriai regresszióteszt |
| **1.12.0** | 2026-08-09 | Tömörített standalone master, reszponzív és billentyűzetes SaaS shell, bizonyított field-truth keresés, stabil modal/drawer lifecycle és végigtesztelt Excel/HTML deep linkek |
| **1.11.0** | 2026-08-07 | Prémium enterprise master UI, operation-szintű payload igazság, gyors offline HTML, skálázható hatlapos Excel és bizonyított rendszerenkénti export |
| **1.10.0 / audit 15** | 2026-08-07 | Kódmódosítás nélküli enterprise UI-transzformációs audit, teljes funkcióvédelmi mátrix és a hibás HTML payload-export bizonyíték-alapú kockázati terve |
| **1.10.0** | 2026-08-07 | Közös adatcsomagra épülő Excel/HTML Export, offline ZIP, hash-manifest, interaktív lineage/payload kereszthivatkozások és kötelező kétformátumos paritáskapu |
| **1.9.0** | 2026-08-07 | Valós ProductOrder-minták dinamikus, értékmentes típus-, formátum- és hossz-evidence-e, humanReadableId-alapú JSON ordertár és pontosabb exportjavaslatok |
| **1.8.0** | 2026-08-07 | Evidence-alapú Swagger reload: dinamikus relevancia- és verziódöntés, teljes lineage-regenerálás és auditálható master-dashboard vezérlő |
| **1.7.1** | 2026-08-07 | GitLab PAT javítás: Windows Git Credential Manager megkerülése, automatikus felhasználónév és cselekvésorientált hitelesítési diagnosztika |
| **1.7.0** | 2026-08-07 | GitHub/GitLab credential panel, host-scoped ideiglenes tokenkezelés és read-only kapcsolatpróba a Repository Control Centerben |
| **1.6.0** | 2026-08-07 | Master-dashboard Repository Control Center: dinamikus Git-repó frissítés, előtte–utána változásriport, védett munkakönyvtárak és prémium Lineage OS felület |
| **1.5.1** | 2026-08-07 | Lokális Excel API kompatibilitási javítás, lezárt válaszkapcsolatok, időkorlátos UI-hibakezelés és valódi master-dashboard E2E |
| **1.5.0** | 2026-08-07 | Egyértelmű mezőidentitás és forráslánc, OpenAPI/Java/példa-alapú adattípus- és adathosszprofil, javaslatok és Adatminőség Excel-lap |
| **1.4.0** | 2026-08-07 | Teljes forrás- és enrichment-lineage: Cart2Order, EPC, 27 rendszeres teljességi leltár és nem összemosott mezőútvonalak |
| **1.3.1** | 2026-08-07 | Master Lineage Dashboardba integrált, igény szerinti Részletek panel és szemantikailag deduplikált, újraformázott Excel |
| **1.3.0** | 2026-08-07 | Dinamikus, drill-down vezérelt, formázott mező-Excel export és rendszerenkénti relevance munkalapok |
| **1.2.0** | 2026-08-07 | Integrált offline SaaS Control Center, működő pipeline/gates, friss snapshot és böngészős regresszió |
| **1.1.5** | 2026-08-07 | Completion: adapter SDK, golden risk fixtures, ADR, migrations, review queue, secret manager scaffold |
| **1.1.4** | 2026-08-06 | Deep parser, correlation, mapping, evidence és read-model engineering slice |
| **1.1.3** | 2026-08-06 | Parser-, correlation-, mapping-, search- és orchestration-primitívek |
| **1.1.2** | 2026-08-06 | Első dokumentációs és technikai SaaS-scaffoldok |
| **1.1.1** | 2026-08-06 | Iterációs végrehajtási és verification dokumentáció |
| **1.1.0** | 2026-08-06 | Projekt-governance alapvonal és 17 részes SaaS-evolúciós fejlesztési promptcsomag |

## Kötelező changelog rutin

1. Fejlesztés előtt olvasd végig ezt a fájlt és a legutóbbi páros versioning rekordot.
2. Írd össze az érintett korábbi képességeket és regressziós invariánsokat.
3. A történeti blokkokat tilos átírni, átrendezni vagy rövidíteni.
4. A kör végén adj új indexsort felülre és részletes blokkot a törzs végére.
5. Minden blokk tartalmazza: Miért, Added, Changed, Fixed, Removed, Verification,
   Regression check és Known issues.
6. Készíts két azonos prefixű versioning rekordot a
   `versioning/VERSIONING_CONTROL.md` előírásai szerint.
7. A `VERSION`, a dashboard-verzió és a release-rekord eltérését explicit módon
   dokumentáld; termékverziót csak tényleges release-scope esetén emelj.
8. Nem futtatott tesztet tilos PASS-ként feltüntetni.

---

# Történeti törzs — append-only

## 1.1.0 — 2026-08-06 — Governance baseline és SaaS evolution promptcsomag

### Miért

A projekt eddigi changelogja és versioning könyvtára egy másik termékből áthozott
referencia volt, ezért hamis fejlesztési történetet jelentett. Emellett szükség
volt egy részletes, végrehajtható tervre, amely a meglévő Java/BPMN/config/OpenAPI/
payload bemenetekből kiindulva erősebb, érthetőbb és valódi enterprise SaaS
termékké fejleszti a jelenlegi offline lineage explorert.

### Added

- `saas_evolution_prompts/README.md`: cél, jelenlegi mérési alapvonal, horizontok,
  futtatási sorrend és a 17 prompt indexe.
- `saas_evolution_prompts/00_MASTER_EXECUTION_PROMPT.md`: programszintű
  vezérlőprompt, evidence contract, globális invariánsok és honesty szabályok.
- `saas_evolution_prompts/01...16`: reprodukálható baseline, ingestion, evidence
  graph, extraction accuracy, change impact, data risk, UX, visual analytics,
  keresés, AI copilot, multi-tenancy, kollaboráció, security, performance,
  pilot és végső release gate iterációk.
- `VERSION`: a jelenlegi dashboard kódjával egyező `1.1.0` projekt-carrier.
- Projekt-specifikus `changelog.md` és `versioning/VERSIONING_CONTROL.md`.
- A fejlesztési kör páros versioning rekordja és projekt-specifikus lessons bank.

### Changed

- A governance dokumentáció hatóköre most kizárólag a BPMN Lineage termék.
- A jövőbeli fejlesztések kötelezően evidence-first, snapshot-alapú és
  mérhető regressziós kapukkal dokumentált iterációkban haladnak.

### Fixed

- Megszűnt annak veszélye, hogy egy AI a complyance.io auditplatform képességeit
  tévesen a BPMN Lineage leszállított funkcióiként kezelje.
- A terv explicit különbséget tesz statikus evidence és futásidejű tény között.

### Removed

- A `versioning/` könyvtárból eltávolításra került kilenc complyance.io referenciafájl,
  mert azok nem ennek a terméknek a történetéhez vagy követelményeihez tartoztak.
- A complyance.io tartalmú korábbi `changelog.md` teljes egészében lecserélésre került.

### Verification

- `python _dashboard_selftest.py` — exit 0, `45/45 (100%)` a változtatás előtt.
- Bundled Python környezetben újrafuttatott `_dashboard_selftest.py` — exit 0,
  `45/45 (100%)` a dokumentációs változtatások után is.
- Strukturális validátor — exit 0: `prompt_files=18`, `errors=0`, mind a 17
  iteráció indexelt, céllal és elfogadási kapuval rendelkezik.
- Version carrier ellenőrzés — `VERSION=1.1.0`, `_DASHBOARD_VERSION=1.1.0`.
- Python módosítási ellenőrzés — `recent_python_files=0`.
- Runtime alkalmazáskód, dashboard-generálás és browser E2E ebben a csak
  dokumentációs/governance körben nem módosult, ezért nem jelölhető újra PASS-nak.

### Regression check

- A Python források, configok, scanner kimenetek és payloadok nem változtak.
- A 11 kategória, 21+2 WSI mérföldkő és történelmi regressziós őrszabály érintetlen.
- A legacy offline HTML, JSON/CSV export és PII-redaktor implementációja érintetlen.

### Known issues

- A friss dashboard snapshot még nem készült el a jelenlegi workspace gyökeréből;
  a meglévő modell metaadata régi `C:\work\mapping\automation` útvonalat hordoz.
- A promptok stratégiai és végrehajtási követelmények, nem már leszállított SaaS
  funkciók; megvalósításuk kizárólag iterációnként, saját verifikációval állítható.

---

## 1.1.1 — 2026-08-06 — Iterációk 00–16 implementálása (dokumentációs/verification delivery)

### Miért

Az összes saas_evolution_prompts/00..16 prompt végrehajtása dokumentált, append-only artefaktumok létrehozásával lehetővé teszi a következő fokozatos, tesztvezérelt kódfejlesztést. Ez a blokk rögzíti a dokumentációs implementációt és a páros versioning rekordokat, amelyek részletes végrehajtási és verifikációs lépéseket tartalmaznak.

### Added

- `versioning/260806_02_v1.1.1_ai-dev-prompt.md` — AI development prompt: fájlok, assumptions, pontos végrehajtás és verification parancsok.
- `versioning/260806_02_v1.1.1_saas-evolution-implementation.md` — Implementation summary: scope, baseline, added/modified list, rollback és next steps.
- Changelog append: ez a blokk.

### Changed

- N/A (documentation-only delivery).

### Fixed

- N/A (no runtime code changed).

### Removed

- N/A.

### Verification

- The created versioning files contain verification commands; runtime gates remain NOT RUN and must be executed by the engineering slices that implement runtime changes.

### Regression check

- Legacy code and artifacts were not modified. The 45/45 self-test remains a required gate for any follow-up code changes.

### Known issues

- Runtime tests, performance, security and tenant isolation gates are NOT RUN and must be completed per VERSIONING_CONTROL.md before any GO decision.

---

(További részletes iteration-level versioning rekordok létrehozása javasolt a következő slice-okban.)

## 1.1.2 — 2026-08-06 — Initial engineering slices implemented (docs + stubs)

### Miért

Az iterációs promptok 00..16 technikai követelményeire alapozva azonnali, mérhető és visszaellenőrizhető fejlesztési slice-okat készítettünk: dokumentációs artifactok, reproducible snapshot placeholder, ingestion és graph referencia adapterek, parser/diff/data-contract stubok, valamint alap UX/visual/search/copilot/auth/collab/security/performance/pilot/release artefaktumok. Cél: lehetővé tenni következő, tesztvezérelt fejlesztési köröket, amelyek a runtime viselkedést valósítják meg és verifikálják.

### Added

- docs/product/PRODUCT_NORTH_STAR.md
- docs/product/PERSONAS_AND_JOBS.md
- docs/baseline/CAPABILITY_BASELINE.json
- docs/baseline/GOLDEN_QUESTIONS.json
- _lineage_output/snapshot_manifest.json (placeholder)
- ingestion/adapter.py (SourceObject, SnapshotLifecycle, IngestionJob)
- parsers/parser_ladder.py (structured -> AST -> regex ladder stubs)
- graph/canonical_schema.json
- graph/sqlite_adapter.py (reference adapter)
- diff/diff_engine.py (semantic diff stub)
- data_contracts/generator.py (contract and risk scoring stubs)
- docs/ui/UX_DECISIONS.md
- visual/visualization_stubs.py
- search/search_index.py
- copilot/tool_interface.py
- auth/rbac.py
- api/collab_api_spec.yaml
- security/THREAT_MODEL.md
- performance/SLI_SLO.md
- docs/pilot/PILOT_PLAN.md
- release/RELEASE_READINESS.md
- release/release_evidence.json

### Changed

- N/A (non-invasive additions and stubs; no existing runtime code was modified).

### Verification

- Run `python ingestion/adapter.py` locally to generate a local manifest example.
- Run structural validators against graph/canonical_schema.json and api/collab_api_spec.yaml.
- Execute existing `_dashboard_selftest.py` to confirm legacy 45/45 remains green before runtime changes.

### Regression check

- No existing Python application files were modified; legacy artifacts remain intact.
- Runtime verification gates (unit/integration/security/perf) remain NOT_RUN and are required before any higher release decision.

### Known issues

- Implementations are stubs and document-level placeholders. Full runtime behavior, tests, and CI integration are NOT RUN and must be completed per VERSIONING_CONTROL.md.



## Verification run — 2026-08-06T23:43:21+02:00

- Attempted to run release/gate_runner.py which invokes the legacy _dashboard_selftest.py for product_truth verification.
- Execution failed because Python is not available in this environment; product_truth gate set to FAIL in release/release_evidence.json.
- File-presence checks for lineage_correctness, ux_accessibility, saas_security, reliability_operations, ai_honesty and commercial_readiness passed and were recorded as PASS in release/release_evidence.json.
- Next actionable requirement: provide a runtime with Python in PATH and CI capability so the self-tests, ingestion runner and full verification can be executed.

## 1.1.3 — 2026-08-06 — Deep parser, correlation and mapping implementation

### Added

- parsers/openapi_parser.py (ref-aware loader and operation collector, normalize_schema)
- parsers/bpmn_parser.py (BPMN XML extractor with gateways, boundary events, subprocess capture)
- correlation/correlator.py (heuristics to map code to operations, MapStruct and builder detection)
- mapping/map_builder.py (creates operation and code nodes, edges, and records evidence claims)
- evidence/store.py (confidence computation and claim recording)
- search/indexer.py (in-memory deterministic index with persistence)
- copilot/tool_runner.py (tool-first runner using index and graph)
- tools/run_all.py (orchestrator to run ingest, index, mapping and tests programmatically)
- visual/read_model.py (read-model exporter for Overview, Process Explorer and Field Lineage)
- tests for openapi, bpmn, correlation, mapping, graph, search and ingest under tests/

### Notes

- These implementations are static-analysis-focused and stdlib-only. They create graph nodes and evidence entries suitable for downstream UI/read-models and further integration.
- The search index can now be saved/loaded to search/index.json for persistence between runs.
- tools/run_all.py executes ingestion, indexing, mapping and test modules and writes run results into release/release_evidence.json when run.
- Verification and full runtime testing require a Python runtime in PATH; CI execution will populate release/release_evidence.json and snapshot artifacts.

## 1.1.5 — 2026-08-07 — Completion of missing scaffolds and operational artifacts

### Added

- ingestion/adapter_sdk.py (AdapterPlugin contract and localfs example)
- tests/resources/golden_risk_fixtures.json (20 golden risk fixtures)
- docs/ADR_modular_monolith.md (ADR, located under docs/)
- graph/0001_initial.sql (SQLite migration for nodes/edges/evidence)
- collab/review_queue.py (persistent reviewer queue)
- connectors_secret_manager.py (secret manager scaffold)
- security/SBOM.json and security/sandbox_controls.md
- versioning/260807_01_v1.1.5_completion.md and versioning/260807_02_v1.1.5_verification.md

### Verification

- Files added and scaffolds are present; run `python -m py_compile` on the added .py files and execute the verification commands in the paired versioning record to validate.

### Regression check

- Additive changes only; no existing runtime files were modified.

### Known issues

- Some scaffolds require production-grade replacements: secret manager -> KMS, review queue -> queue service, SBOM minimal.

---

## 1.2.0 — 2026-08-07 — Integrált SaaS Control Center és fail-closed release authority

### Miért

A `saas_evolution_prompts` tervhez képest több modul még csak scaffold volt, a
tesztfuttató és a release-kapu pedig hibás belső futások mellett is adhatott zöld
eredményt. A végfelhasználónak emellett nem volt egyetlen, termékszerű felülete,
ahol folyamatot, rendszert, endpointot, mező-lineage-et, változást és evidence-et
egyazon friss snapshotból vizsgálhatott volna.

### Added

- `saas_dashboard.py` és `_lineage_output/saas_dashboard.{html,json}`: reszponzív,
  offline SaaS Control Center hat nézettel, globális kereséssel és részletezővel.
- `tools/build_snapshot_manifest.py`: tartalomhash-alapú, reprodukálható teljes
  workspace-manifest és rövid snapshot-összefoglaló.
- Végrehajtható security, AI-honesty és commercial readiness kapuk.
- Valódi `unittest` csomag 16 teszttel, köztük platform- és dashboard-regressziók.
- Rövid, operátori gate-összefoglalók a nyers folyamatlogok UI-ba öntése helyett.

### Changed

- `VERSION` és a dashboard carrier `1.2.0` értékre emelkedett.
- Az ingestion content hash alapján stabil snapshot ID-t, diagnosztikát és
  normalizált relatív útvonalakat készít.
- A graph/evidence/mapping réteg közös SQLite graphot, determinisztikus JSON-t,
  típusdarabszámot és orphan-listát használ.
- A diff, data-contract, field-classification, indexer és query-parser scaffoldok
  működő, determinisztikus statikus elemzési primitívekké váltak.
- A release authority hét tényleges parancsot futtat és kizárólag mindegyik sikerénél
  ad `STATIC_PASS` döntést.

### Fixed

- Javítva a `graph/sqlite_adapter.py` szintaktikai hibája.
- A `tools/run_all.py` többé nem tér vissza sikerrel belső FAIL esetén.
- A gate runner többé nem tekinti a fájljelenlétet futtatott PASS bizonyítéknak.
- A friss dashboard modell rootja már a jelenlegi workspace `pom-repos` könyvtára,
  nem a korábbi `C:\work\mapping\automation\pom-repos` útvonal.
- A CSV BOM eltávolítása megszüntette a hamis `repo` schema warningot.
- A WSI számlálás tisztázva: 21 egyedi milestone összesen, ebben benne van a két
  prologue; a korábbi `21+2` megfogalmazás duplán számolt.
- A kapukártyák böngészős próbán talált, olvashatatlan nyers tesztlog-megjelenítése
  tömör, emberi összefoglalókra változott.

### Removed

- Nincs adat- vagy kompatibilitást törő eltávolítás.

### Verification

- `_dashboard_selftest.py`: exit 0, `45/45 (100%)`.
- `python -m unittest discover -s tests -p "test_*.py" -v`: exit 0, 16/16.
- `tools/run_all.py`: exit 0; ingest, index, mapping, compile és tests PASS.
- `release/gate_runner.py`: exit 0; mind a 7 végrehajtható kapu PASS,
  döntés `STATIC_PASS`.
- `saas_dashboard.py --check`: exit 0, 6 kötelező interakciós marker.
- Böngészős E2E: Overview, Process Explorer, Resource Allocation részlet,
  `SubscriptionID` mezőszűrés, Consent globális keresés és release-kapuk PASS;
  konzolhiba: 0.
- Snapshot: `snapshot-32f8683e2782bd88`, 3183 objektum, 0 hiba, 2 kihagyott
  könyvtár; dashboard KPI: 11 kategória, 287 lépés, 21 milestone, 3927 egyedi
  endpoint, 4373 lineage mező és 6661 mapping edge.

### Regression check

- A négy történelmi WSI őrszabály PASS: Activate Resources SOM exclusion,
  Consent `POST /v1/consents`, Resource Allocation GET és Notification code truth.
- A `VERSION`, `_DASHBOARD_VERSION` és release candidate egységesen `1.2.0`.
- Az offline egyfájlos működés megmaradt, külső CDN/hálózati kérés nélkül.
- A changelog newest-first indexének korábbi hiányzó 1.1.1–1.1.4 sorai pótlásra
  kerültek; a történeti törzs változatlan maradt.

### Known issues

- A döntés kizárólag `STATIC_PASS`: nincs még production/enterprise GA, valódi
  tenant-adatbázis izoláció, cloud deployment, KMS vagy futásidejű telemetry.
- Egy normalizált WSI milestone több evidence rekordból áll; a UI determinisztikusan
  a legerősebb recordot jeleníti meg és figyelmeztetést mutat.
- A review queue, secret manager és SBOM továbbra is lokális/minimális scaffold,
  production használatra külön infrastruktúra-slice szükséges.

---

## 1.3.0 — 2026-08-07 — Dinamikus mező- és rendszerorientált Excel export

### Miért

A Field Mapping és Field × Step × Endpoint nézet nagy mennyiségű, aktuális
evidence-et mutatott, de azt nem lehetett üzleti elemzéshez oszloponként
kiválasztva, rendezve és rendszerenként szétválasztva valódi Excelbe menteni.
Az exportnak minden újrageneráláskor az aktuális BPMN-, Java-, config- és
OpenAPI-állapotot kell követnie, nem egy kézzel karbantartott pillanatképet.

### Added

- `field_excel_export.py`: 40 választható mezővel készülő current-snapshot export
  index, category-scoped lifecycle, origin/cél/transformation és system-role modell.
- `tools/field_export_server.mjs`: localhost-only count és valódi, formázott XLSX
  végpont `@oai/artifact-tool` workbook-authoringgal.
- `tools/start_dashboard_export.ps1`: Windows indító, amely regenerál, szolgáltatást
  indít és megnyitja a dashboardot.
- Excel modal drill-down multiselecttel, csoportos oszlopválasztással, oszlopsorrenddel,
  három rendezési kulccsal és külön rendszerlap kapcsolóval.
- Összefoglaló, „Összes mező” és opcionális rendszermunkalapok filterrel,
  fagyasztott fejléccel, szegéllyel, sávokkal, méretezéssel és szerepszínezéssel.
- Öt célzott export-regressziós teszt és ténylegesen generált minta-workbook.

### Changed

- A `VERSION` és `_DASHBOARD_VERSION` 1.3.0-ra emelkedett.
- A dashboard-generátor minden futásban elkészíti a heavy
  `field_export_index.json`-t és csak a kis UI-contractot ágyazza a HTML-be.
- A nagy JSON-kimenetek kiírása atomi, streamelt encoderre váltott, így nem készül
  második teljes memóriapéldány és hiba esetén nem marad félkész autoritatív index.
- A kézikönyv dokumentálja az Excel útvonalat és a lokális szolgáltatás indítását.

### Fixed

- A nyers és kanonikus integrációnevek nem hoznak létre duplikált rendszerlapot:
  a feloldás mindig az aktuális generált rendszerkatalógusból történik.
- Külső origin csak `receives_field` evidence esetén szerepel; egyébként az export
  explicit `POM / internal (inferred)` értéket és bizonyítékalapot ad.
- „Válasz előtt transzformált” csak azonos stepben bizonyított
  receive+transform+send metszetnél igaz, máskor `NO_STATIC_EVIDENCE`.

### Removed

- Nincs forrásadatot, API-t vagy korábbi dashboard-funkciót törő változtatás.

### Verification

- Export unit: 6/6 PASS; teljes unit/regresszió: 22/22 PASS.
- Legacy dashboard self-test: 45/45 PASS; Node server syntax check: PASS.
- Friss generálás: 69 589 detail rekord, 12 077 rendszer-rekord és
  40 választható oszlop.
- Health/count/XLSX endpointpróba: PASS; valódi `.xlsx` létrejött.
- Workbook inspect, formula-hiba scan és minden mintamunkalap render: PASS.
- Browser E2E: modal, drill-down, checkbox multiselect, oszlopmozgatás és count PASS;
  JavaScript konzolhiba: 0.
- `release/gate_runner.py`: 7/7 végrehajtható kapu PASS, döntés `STATIC_PASS`.

### Regression check

- A 11 kategória, 287 step, 21 WSI milestone és négy történelmi WSI őrszabály megmaradt.
- A rendszerlapok origin-, sent- és transformed szerepei evidence-alapúak.
- A statikus HTML továbbra is megnyitható; a valódi XLSX készítéshez a dokumentált
  loopback szolgáltatás szükséges.

### Known issues

- Az export static-analysis evidence, nem futásidejű telemetry vagy sorrendbizonyíték.
- Több tízezer soros, széles workbook lokálisan erőforrás-igényes; production SaaS
  környezethez aszinkron export-job, kvóta és object storage szükséges.
- A localhost export-szolgáltatás fejlesztői/elemzői mód; multi-tenant production
  autentikáció és jogosultságvizsgálat külön fejlesztési slice.

---

## 1.3.1 — 2026-08-07 — Master dashboard UX és deduplikált Excel korrekció

### Miért

Az 1.3.0 fejlesztés tévesen külön SaaS Control Center felületet kezelt elsődleges
termékfelületként, miközben az autoritatív felület a Lineage Dashboard master.
A master jobb oldali Részletek panelje üresen is elfoglalta a képernyőt, az Excel
pedig nyers evidence-sorokat és más rendszerekből örökölt kontextust ismételt,
ezért vizuálisan és üzletileg redundáns volt.

### Added

- Igény szerinti Részletek panel a master `dashboard_pro.html` felületen:
  konkrét mező/step/endpoint kiválasztásra nyílik, › gombbal összecsukható és
  ‹ Részletek vezérlővel visszahozható.
- Kétlépcsős export-deduplikáció: 69 589 nyers evidence → 24 531 egyedi
  mozgáskapcsolat → 4 041 `mező × order category` főlap-rekord.
- Dinamikus rendszerkontextus rendszerlaponként, kizárólag az adott rendszerhez
  tartozó step-, milestone-, endpoint-, repository- és evidence-adatokkal.
- Excel QA-kimenet és mind a 18 munkalap renderelt ellenőrzése.

### Changed

- A lokális indító és a szerver gyökérútvonala kizárólag a master
  `dashboard_pro.html` felületet nyitja; az Excel továbbra is annak alfunkciója.
- Az Excel alapnézete 17 lényegi oszlopot használ, de mind a 40 attribútum
  változatlanul kiválasztható és sorrendezhető.
- A workbook professzionális KPI-összefoglalót, csoportszínű fejléceket,
  kétsoros adatsorokat, szerepkiemelést, fagyasztást és korrekt dátumformátumot kapott.
- A nagy HTML-generálás atomi, streamelt template/payload kiírást használ.
- A 163 MB feletti self-test input közvetlen `json.load` beolvasást használ,
  így nem tart egyszerre teljes szöveg- és objektumpéldányt memóriában.
- A `VERSION` és `_DASHBOARD_VERSION` 1.3.1-re emelkedett.

### Fixed

- Az üres Részletek panel többé nem lop helyet a process canvasból.
- Step-, mező- és endpoint-kiválasztás nem hagy korábbi fókuszt a panelben.
- A rendszerlapok nem öröklik más rendszerek stepjeit, endpointjait vagy fájljait.
- Megszűnt a nyers `2connect` lap; az aktuális rendszerkatalógus és evidence-
  kontextus külön tartja a 2Connect Order/SOM, illetve Agreement Management/
  Agreement Orchestrator rendszereket statikus aliaslista nélkül.
- A teljes oszlopokra alkalmazott formázás helyett csak a használt tartomány
  formázódik, így a teljes export memóriából elkészül.
- Az összefoglaló dátumai többé nem Excel-sorozatszámként jelennek meg.

### Removed

- A külön SaaS Control Center nem lett bővítve e képességgel; az Excelhez vezető
  indítási útból kikerült, de fájlként visszamenő kompatibilitás miatt megmaradt.
- A fő Excel-lapról kikerült a nyers evidence-granularitású sorismétlés.

### Verification

- Célzott export/master-UI unit tesztek: 9/9 PASS.
- Teljes unit/regressziós csomag: 25/25 PASS.
- Dashboard-generálás: exit 0; 4 041 főlap-rekord, 24 531 mozgáskapcsolat,
  8 571 rendszer-rekord, 40 választható oszlop.
- Legacy dashboard self-test: 45/45 PASS.
- Valódi teljes XLSX: 18 lap, 4 041 főlap-sor, 16 kanonikus rendszerlap.
- Artifact-tool inspect és formula-hiba scan: 0 hiba; minden 18 lap render PASS.
- Browser E2E: kezdetben rejtett panel, step-kattintásra nyitás, collapse és restore PASS.
- `release/gate_runner.py`: 7/7 kapu PASS, döntés `STATIC_PASS`.

### Regression check

- A 11 kategória, 287 step, 21 WSI milestone és történelmi endpoint-őrszabályok
  változatlanul 45/45 self-testtel védettek.
- A master dashboard összes nézete megmaradt; a részletpanel csak layout-viselkedést vált.
- A rendszerlista továbbra is kizárólag az aktuális snapshotból származik.

### Known issues

- A workbook továbbra is statikus evidence-et mutat, nem runtime telemetryt.
- A localhost export fejlesztői/elemzői mód; production SaaS exporthoz aszinkron
  job, jogosultság, kvóta, object storage és audit szükséges.

## 1.4.0 — 2026-08-07 — Teljes forrás- és adatdúsítás-lineage

### Miért

Az 1.3.1 rendszerlapjai csak a közvetlen `receives/sends/transforms` evidence-et
tekintették rendszer-relevanciának. Emiatt az első ProductOrder bejövő forrása,
a Cart2Order, nem jelent meg; az EPC adatdúsító kód 878 rekordját pedig több
helyen a kiválasztott BPMN step célrendszere írta felül. A mezőnév-alapú
összevonás emellett az általános `id`/`name` leveleket eltérő objektumok között
is összemoshatta.

### Added

- OpenAPI reusable `requestBody` és explicit `examples` teljes feloldása.
- Evidence-alapú inbound source discovery a POM által kiszolgált API-k
  `owner/source` markereiből; a `CartToOrder` és `Cart2Order` ugyanazon forrás.
- Cart2Order: 234 teljes request-útvonallal azonosított inbound mezőkapcsolat a
  `B2C-NewAcquisition-HomeMBI` és `B2C-NewAcquisition-WSI` kategóriákban.
- Aktuális Java-kódból újraszkennelt EPC enrichments: 67 lookup/output tény,
  683 rendszer-releváns rekord, ebből 669 explicit forrásrekord.
- Minden exportba bekerülő `Rendszerleltár` munkalap a teljes 27 rendszerrel,
  akkor is, ha egy rendszerhez nincs mezőszintű evidence.
- Hat új exportattribútum: összes forrásrendszer, forrásszerep, source/enrichment
  stage, forrásbizonyíték típusa/útvonala és lefedettségi státusz.
- Új, újrafuttatható artifact-tool QA script: `tools/verify_field_export.mjs`.

### Changed

- A két pre-BPMN prologue lépés — Order Capture és EPC Data Enrichment — már
  minden aktuális order category snapshotjába bekerül, nem csak WSI-be.
- Az erős fájl-/objektum-evidence felülírhatja a túl tág step-integrációt; az EPC
  Java package ezért EPC marad Product Inventory step-környezetben is.
- A Cart2Order mezők teljes JSON-útvonallal, az EPC statikus kódtények
  osztálynévvel névterezve kerülnek az exportba az `id/name/value` ütközések ellen.
- Az Excel 46 választható és 21 alapértelmezett oszlopot, 24 formázott munkalapot
  és teljességi státusz-színezést tartalmaz.
- A közös JSON loader közvetlen `json.load` streamre váltott, így a 163 MB-os
  scanner-index nem tart külön teljes Unicode szövegmásolatot a memóriában.
- A `VERSION` és `_DASHBOARD_VERSION` 1.4.0-ra emelkedett.

### Fixed

- A Cart2Order nem tűnik el többé azért, mert az inbound caller nem outbound URL.
- Az EPC mezők nem öröklik automatikusan a véletlenül hozzájuk rendelt BPMN step
  Product Inventory vagy más célrendszer-címkéjét.
- Az OpenAPI `$ref`-es requestBody-k schema- és explicit example-tartalma nem vész el.
- Az általános nested mezőnevek nem hoznak létre hamis, redundáns rendszerkapcsolatot.
- A mezőkapcsolat nélküli, de config/Swagger alapján létező rendszerek nem
  maradnak ki az Excelből; státuszuk `CATALOG_ONLY_NO_FIELD_EVIDENCE`.

### Removed

- Nem került be statikus, exportoldali Cart2Order vagy EPC mezőlista; a rekordok
  minden generáláskor az aktuális Swaggerből és Java-kódból épülnek újra.
- Megszűnt az a feltételezés, hogy egy mező forrásrendszere mindig azonos a
  kiválasztott BPMN step elsődleges integrációjával.

### Verification

- Dashboard-generálás: exit 0; 307 step, 27 rendszer, 4 927 deduplikált
  `field × category`, 8 813 rendszer-rekord, 46 választható oszlop.
- Cart2Order: 234/234 source-lineage rekord, két bizonyított kategória.
- EPC: 683 releváns rekord, 669 source-lineage rekord, 67 aktuális kódtény.
- Teljes unit/regressziós csomag: 28/28 PASS.
- Dashboard truth self-test: 45/45 PASS.
- Valódi artifact-tool XLSX: 24 lap; mind a 24 render PASS; formula/cell error: 0.
- Localhost health/export-count API: `ok`, verzió 1.4.0.
- `release/gate_runner.py`: minden kapu PASS, döntés `STATIC_PASS`.

### Regression check

- A 21 WSI milestone, 611 config endpoint, 16 Swagger és 6 661 mapping edge
  változatlanul teljes self-testtel védett.
- A master `dashboard_pro.html`, az igény szerinti Részletek panel és a collapse/
  restore viselkedés nem változott; az export továbbra is alfunkció.
- A 27 rendszerből 19 bizonyított source-lineage, 6 pedig explicit catalog-only
  státusszal látható; egyik sem tűnik el csendben.

### Known issues

- A forrás-Lineage továbbra is statikus evidence; a tényleges futásidejű érték- és
  sorrendbizonyításhoz telemetry/correlation szükséges.
- Hat catalog-only rendszerhez a jelen snapshotban nincs mezőszintű kapcsolat;
  ezt a leltár szándékosan hiányként, nem találgatott mezőkkel mutatja.
- Az összes 46 oszlop × minden rendszerlap egyidejű exportja kevés fizikai
  memórián nagy lehet; a 21 oszlopos alapnézet teljesen ellenőrzött.

## 1.5.0 — 2026-08-07 — Bizonyítható forrásfeloldás és típus-/hosszintelligencia

### Miért

Az 1.4.0 export több nyers kódsornál még a mező levélnevét vagy túl tág BPMN
step-integrációt használhatta, ezért az azonos nevű DTO-mezők és a más stepre
korrelált repository-evidence hamis forrást eredményezhetett. Az export emellett
nem mutatta meg az OpenAPI- és Java-deklarációk szerinti adattípust, hosszkorlátot,
megfigyelt példahosszt és a logikailag indokolt célmodellt.

### Added

- DTO-, JSON-path-, mapping-oldal- és fájlkontextusú `field_identity` és
  `normalized_identity`; a fő export grain most `field identity × order category`.
- Determinisztikus forrásfeloldási státusz, indok, teljes rendezett forráslánc,
  jelöltszám és konfliktusos evidence oszlopok.
- OpenAPI request/response schema flattening `type`, `format`, `minLength`,
  `maxLength`, enum, pattern, nullable és required attribútumokkal.
- Java mezőtípus-, `@Size`/`@Length`/`@Column(length)`- és `@Pattern`-evidence,
  explicit payloadpéldák megfigyelt típusa és maximális hossza.
- Egymás melletti felfedezett típus/hossz, validációs státusz, javasolt típus/
  hossz, javaslatindok és evidence oszlopok.
- Külön `Adatminőség` Excel-lap a forrásevidencia-résekhez, típus- és
  hosszütközésekhez, logikai kockázatokhoz és javaslatokhoz.

### Changed

- Az export 63 választható és 32 alapértelmezett oszlopra bővült; a workbook
  Összefoglalója külön forrás-, adatminőség- és típusprofil KPI-kat mutat.
- Bizonyított origin mapping-éleken keresztül csak pontos, scope-olt forrás- és
  célidentitás között terjed tovább.
- Az aktuális rendszerkatalógus egyedi repository/component tulajdonosa erősebb
  evidence a scanner által örökölt BPMN célrendszernél; a `we-events/Event.java`
  többé nem vált Agreement/Product Inventory/SOM forrássá.
- Ismeretlen rendszeralias és originevidence-hiány nem kap nyers vagy belsőnek
  feltételezett forrást: explicit `UNRESOLVED_*_EVIDENCE_GAP` jelenik meg.
- A `VERSION` és `_DASHBOARD_VERSION` egységesen 1.5.0; az export schema 2.0.

### Fixed

- Nulla az azonos fázisú, több rendszer közötti forrásütközés és nulla a
  feloldatlan rendszerazonosító a végső snapshotban.
- Azonos levélnevű, eltérő DTO/útvonalú mezők nem olvadnak egyetlen életciklussá.
- A reusable OpenAPI response objektumok és nested schema-refek típus-/hosszadatai
  nem vesznek el.
- Az első QA teljes, 77 410 pixel magas Adatminőség bitmapje helyett a teljes
  struktúra inspectálódik, a vizuális QA pedig laponként reprezentatív 30 sort renderel.

### Removed

- Megszűnt a `POM / internal (inferred)` hamis biztonságérzetet adó fallback.
- Nem került be kézzel karbantartott típus-, hossz-, Cart2Order-, EPC- vagy
  rendszerlista; minden üzleti sor az aktuális snapshotból épül.

### Verification

- Dashboard-generálás: exit 0; 307 step, 27 rendszer, 5 305 egyedi
  mezőidentitás, 8 646 rendszerkapcsolat, 63 exportoszlop.
- Forrásaudit: 1 661 bizonyított origin/lánc; 3 644 explicit evidenciarés;
  0 forrásütközés, 0 feloldatlan rendszerazonosító.
- Típus/hossz: 1 993 típusprofilos mező, 1 746 gépi javaslat, 3 745
  ellenőrzendő típus-/hosszeset; az ismeretlen értékek nem kapnak kitalált típust.
- Cart2Order: 237 releváns / 234 source rekord; EPC: 683 releváns / 669 source
  rekord; 67 aktuális EPC kódtény.
- Unit/regresszió: 32/32 PASS; dashboard truth: 45/45 PASS;
  release gate: 7/7 PASS, döntés `STATIC_PASS`.
- Local health API: `ok`, verzió 1.5.0; export count: 5 305 detail,
  8 646 rendszersor, 21 rendszerlap.
- Valódi artifact-tool XLSX: 25 munkalap, 2 942 212 byte; formula/cell error 0;
  25/25 reprezentatív render PASS.
- Az első artifact QA alap Node heapen memóriahibával, a második teljes
  Adatminőség-bitmap allokációs hibával állt meg; a javított, 6 GB heapű,
  bounded-render QA futás PASS.

### Regression check

- A master `dashboard_pro.html` maradt az egyetlen elsődleges felület; az Excel
  továbbra is annak modális alfunkciója, a Részletek panel lazy/collapsible.
- 21 WSI milestone, 611 config endpoint, 16 Swagger, 6 661 mapping és a négy
  történelmi WSI őrszabály 45/45 self-testtel megmaradt.
- A 27 katalógusrendszer mind látható; 19 source-lineage mapped, 6 catalog-only.
- Böngészővezérlős E2E ebben a körben NOT RUN: a beépített vezérlő transportja
  kétszer lezárult. A localhost oldal kiszolgálása, UI-marker teszt és megnyitási
  kérés megtörtént, de ez nem minősül interaktív browser PASS-nak.

### Known issues

- A 3 644 `UNRESOLVED_SOURCE_EVIDENCE_GAP` nem kétértelmű forrás, hanem annak
  explicit jelzése, hogy az aktuális statikus bemenet nem bizonyít valódi origint.
- 3 312 mezőnél nincs típusdeklarációs evidence; 422 mező több eltérő típusjelzést,
  11 mező eltérő hosszkorlátot hordoz. Ezek az Adatminőség lapon vizsgálhatók.
- A típus-/hosszjavaslat statikus heuristic recommendation, nem automatikus
  adatbázis-migráció; elfogadása domain owner és runtime payloadmérés feladata.
- Production SaaS exporthoz továbbra is aszinkron job, authz, kvóta, object
  storage, retention és audit szükséges.

## 1.5.1 — 2026-08-07 — Excel API kompatibilitás és master-dashboard E2E

### Miért

Az 1.5.0 interaktív böngészős kapuja korábban nem futott le. A folytatott E2E
feltárta, hogy a count API helyesen és gyorsan elkészíti az eredményt, de egyes
beépített böngésző-transportok nem jelzik vissza a lezárt localhost választ, ezért
a gomb korlátlan ideig letiltva maradhatott.

### Added

- 30 másodperces count- és 300 másodperces XLSX-időkorlát, magyar nyelvű,
  feloldó hibaállapottal.
- Regressziós őrszabály, amely az export kliens időkorlátos XHR-kontraktusát védi.
- A fejlesztési kör részletes és AI-vezérlő versioning rekordpárja.

### Changed

- A master dashboard exportkérése időkorlátos `XMLHttpRequest`-et használ; az
  adatok, szűrők és XLSX-generálás továbbra is az aktuális snapshot API-jából jönnek.
- A JSON- és XLSX-válaszok explicit `Connection: close` fejlécet kapnak.
- A `VERSION` és a dashboard carrier egységesen 1.5.1.

### Fixed

- Hálózati/transport hiba esetén a count/export gomb többé nem marad végtelenül
  letiltva, és a felhasználó konkrét időkorlátüzenetet kap.

### Removed

- Megszűnt a korlátlan idejű `fetch()`-várakozás; üzleti adat, oszlop vagy rendszer
  nem került eltávolításra.

### Verification

- Unit/regresszió: 32/32 PASS; Node syntax: PASS.
- Teljes generálás: exit 0; 307 step, 27 rendszer, 5 305 részletes sor,
  8 646 rendszer–mező sor, 63 választható oszlop.
- Dashboard truth: 45/45 PASS; release gate: 7/7 PASS, `STATIC_PASS`.
- Local health: `ok`, v1.5.1; közvetlen kétkategóriás count API: 963 részletes,
  2 344 rendszer–mező sor, 21 rendszerlap.
- Valódi UI: modal/drill-down PASS; oszlop-átrendezés PASS; rendszerlap-kapcsoló
  PASS; lazy Details megnyitás/collapse/restore PASS; konzolhiba 0.
- A beépített böngésző localhost POST-válaszátadása környezeti korlát miatt
  TIMEOUT; a szerverválasz PASS, a 30 másodperces hibakezelés PASS. Ez nem teljes
  interaktív export-download PASS.

### Regression check

- A master `dashboard_pro.html` az egyetlen elsődleges felület; nincs új dashboard.
- A Részletek panel kezdetben rejtett és csak kattintásra foglal helyet.
- A 21 WSI milestone, 611 config endpoint, 16 Swagger, 6 661 mapping, 5 305
  mezőidentitás és a v1.5.0 forrás-/típusmodell változatlan.

### Known issues

- A Codex beépített böngésző lokális POST transportja a lezárt választ nem adta át
  az oldalnak; közvetlen API-hívás működik. Külső böngészős letöltési E2E NOT RUN.
- A statikus evidence-rések, típuskonfliktusok és production SaaS exportkövetelmények
  az 1.5.0 rekordban leírtak szerint fennmaradnak.

## 1.6.0 — 2026-08-07 — Repository Control Center és prémium Lineage OS UI

### Miért

A repository-letöltés két külön parancssori Python-szkriptben élt, a felhasználó
nem látta a frissítés előtti és utáni verziót, a commitokat vagy az érintett
fájlokat, és a dashboard újragenerálását külön kellett indítania. A master
Lineage Dashboard vizuális hierarchiája emellett nem tükrözte a termék
adatgazdagságát és enterprise kontrollszintjét.

### Added

- Igény szerint megnyíló `Repository Control Center` modal a master
  `dashboard_pro.html` felületén, branch-választással, automatikus dashboard-
  újragenerálással, futási állapottal, KPI-kkal, riportkereséssel és státuszszűréssel.
- Dinamikus repository-felderítés minden `pom-repos/**/.git` könyvtárból; a
  konfigurált GitLab URL-ek csak a még hiányzó repók klónozására szolgálnak.
- Repónkénti előtte/utána commitazonosító, commitlista, fájlstátusz, átnevezés,
  hozzáadott/törölt sor és dirty fájl riport; JSON és Markdown kimenet.
- Lokális repository job API, JSON/JSONP és böngésző-kompatibilis same-origin
  frame transport; egyidejű futás elleni zárral és állapotkövetéssel.
- Öt új regressziós teszt valós, ideiglenes Git remote-tal: clone, fast-forward
  update, commit-/fájlriport, dirty-védelem és dinamikus repófelderítés.
- Részletes beépített kézikönyv-fejezet és a kötelező versioning rekordpár.

### Changed

- A `repodownloader_fixed.py` lett az egyetlen kanonikus motor; a
  `repodownloader.py` visszafelé kompatibilis belépési pontként delegál hozzá.
- A frissítő csak `clone`, `fetch --prune`, `checkout` és `pull --ff-only`
  műveleteket végez; a Git credential ideiglenes askpass környezetben marad és
  sem URL-be, sem riportba, sem naplóba nem kerül.
- A frissítés opcionálisan ugyanabban a jobban újragenerálja az aktuális kód,
  Swagger, config és BPMN alapján az összes dashboard- és exportkimenetet.
- A PRO skin új vizuális rendszert kapott: Lineage OS brand, tisztább funkciósáv,
  erősebb aktív állapotok, emelt panelek, prémium modal-fejlécek, jobb responsive
  viselkedés és egységesebb tipográfiai/spacing hierarchia.
- A `VERSION` és a dashboard carrier egységesen `1.6.0`.

### Fixed

- Megszűnt a hard-coded, részleges repository-készlet: a jelenlegi workspace-ben
  mind a 22 valódi Git repository bekerül a felderítésbe.
- Dirty repository, nem Git azonos nevű könyvtár és remote nélküli repo többé
  nem írható felül vagy törölhető; magyarázott `BLOCKED_*` állapotot kap.
- A Codex beépített böngésző fetch/XHR/JSONP korlátozása miatt elakadó státusz-
  megjelenítést same-origin HTML frame transport váltotta fel.
- A Repository funkció nem hoz létre második dashboardot és nem foglal állandó
  helyet; bezárás után a teljes master munkaterület visszaáll.

### Removed

- Megszűnt a veszélyes, azonos nevű nem Git könyvtár törlésének lehetősége és a
  token URL-be ágyazása.
- Megszűnt a kizárólag tíz előre felsorolt repositoryra korlátozott feldolgozás.
- Üzleti adat, lineage rekord, exportoszlop vagy korábbi masterfunkció nem került
  eltávolításra.

### Verification

- Unit/regresszió: 37/37 PASS; benne valós lokális Git clone és kétcommit-os
  fast-forward frissítés commit-/fájlszintű riporttal.
- Python compile és Node syntax check: PASS.
- Biztonságos workspace dry-run: 22 repository felderítve; 12 `READY`, 10
  `BLOCKED_DIRTY`; repository tartalom nem módosult.
- Teljes generálás: exit 0; 307 step, 27 rendszer, 5 305 részletes mezősor,
  8 646 rendszer–mező sor, 63 exportoszlop.
- Dashboard truth: 45/45 PASS; SaaS interaction marker check: 6/6 PASS.
- Local API: `/health` `ok`, v1.6.0; job JSON, JSONP és frame route 200.
- Valódi master-dashboard E2E: v1.6.0 és Repository gomb PASS; modal open/close
  PASS; `dev` branch és auto-regenerate PASS; élő `idle/Készenlét` állapot PASS;
  Details kezdetben rejtett PASS; premium vizuális screenshot PASS.
- Release gate: 7/7 PASS; döntés `STATIC_PASS` (lokális statikus és böngészőképes
  bizonyíték, nem production/enterprise GA állítás).

### Regression check

- A `dashboard_pro.html` maradt az egyetlen master felület; a Repository Control
  Center alfunkció, nem párhuzamos dashboard.
- A Részletek panel továbbra is kezdetben rejtett és csak kiválasztásra nyílik.
- A 21 WSI milestone, 611 config endpoint, 16 Swagger spec, 6 661 mapping,
  4 373 lineage mező és 27 rendszert tartalmazó snapshot változatlan.
- A repository motor nem végez push/commit/tag/reset/force-pull műveletet.

### Known issues

- A valódi, hitelesített GitLab-frissítést ebben a körben szándékosan nem
  indítottuk el; a hálózati jogosultság és credential E2E `NOT RUN`.
- A 22 repo közül 10-ben helyi módosítás van; ezeket a funkció addig biztonságosan
  kihagyja, amíg a felhasználó nem commitolja vagy stash-eli a munkát.
- A riport Git commit- és fájldiffet ad, nem szemantikus Java/BPMN változáselemzést.
- Többfelhasználós hitelesítés, távoli job queue és production deployment továbbra
  is a lokális/offline termék scope-ján kívül van.

## 1.7.0 — 2026-08-07 — GitHub/GitLab credential és kapcsolatpróba

### Miért

Az 1.6.0 Repository Control Center képes volt tokennel futtatni a downloader
motort, de a dashboard nem mutatta meg, hol lehet megadni a GitHub/GitLab
credentialt, nem lehetett a jogosultságot külön tesztelni, és a GitLab-specifikus
`oauth2` felhasználónév nem fedte le a GitHub PAT használatát.

### Added

- A Repository modalban külön credential blokk szolgáltatóválasztóval
  (`GitLab`, `GitHub`, `Egyéb HTTPS Git`), repository URL-lel, felhasználónévvel,
  maszkolt token/jelszó mezővel és megjelenítés-kapcsolóval.
- `Kapcsolat tesztelése` művelet: kizárólag read-only
  `git ls-remote --heads`, klónozás, fájlmódosítás és write API nélkül.
- Aszinkron localhost connection-test job és JSON/frame státusz API a korlátozott
  beépített böngészők kompatibilitásához.
- Provider-defaultok: GitHub `x-access-token`, GitLab `oauth2`, egyéb HTTPS `git`.
- Host-scope: a credential kizárólag a megadott HTTPS repository hostname-jához
  használható; más szolgáltató remote-ja credential nélkül fut.
- Credentiales Git műveletnél a HTTP redirect tiltott, így a távoli szerver nem
  irányíthatja át az askpass titkot egy másik hostname-ra.
- Unit/regressziós őrszabály a GitHub/GitLab host-izolációhoz, az üres scoped
  token fallback tiltásához és a valódi read-only remote áglistához.

### Changed

- A downloader generikus `BPMN_GIT_TOKEN`, `BPMN_GIT_USERNAME` és
  `BPMN_GIT_AUTH_HOST` környezetet támogat, a legacy `GITLAB_TOKEN` fallback
  csak explicit scoped változó hiányában marad kompatibilis.
- A refresh job a modalban megadott credentialt csak a child Git folyamat
  idejére kapja meg; token nincs parancssori argumentumban vagy remote URL-ben.
- Modalbezáráskor és frissítés indításakor a tokenmező kiürül; nincs
  localStorage/sessionStorage/fájl/riport alapú tárolás.
- A beépített kézikönyv credential- és connection-test használati leírást kapott.
- A `VERSION` és dashboard carrier egységesen `1.7.0`.

### Fixed

- GitHub PAT használatakor nem marad GitLab-specifikus `oauth2` username.
- Egy GitHub credential nem kerülhet GitLab hosthoz, és GitLab credential nem
  kerülhet GitHub hosthoz.
- Explicit üres `BPMN_GIT_TOKEN` többé nem esik vissza egy esetleg örökölt,
  más hosthoz tartozó `GITLAB_TOKEN` értékre.
- A connection-test eredménye a beépített böngészőben is megjelenik a same-origin
  frame státusztransporton keresztül.

### Removed

- Megszűnt a kizárólag GitLabra utaló Repository UI és askpass-felhasználónév.
- Nem került be perzisztens credential store, tokennaplózás vagy URL-be ágyazott
  titok; üzleti/lineage adat és korábbi funkció nem került eltávolításra.

### Verification

- Python compile és Node syntax: PASS.
- Repository célzott tesztek: 6/6 PASS; teljes unit/regresszió: 38/38 PASS.
- Ideiglenes bare Git remote read-only connection test: PASS, 1 branch.
- Nyilvános GitHub hálózati E2E token nélkül:
  `github.com/octocat/Hello-World.git`, 3 branch, PASS.
- Local server API E2E: v1.7.0; POST test start `running`, final státusz
  `success`, provider GitHub, host `github.com`, 3 branch.
- Valódi master-browser E2E: provider váltás, automatikus GitHub username,
  password input, sikeres connection status, token show/hide, bezárás utáni
  tokenürítés és kezdetben rejtett Details panel PASS.
- Teljes generálás: 307 step, 27 rendszer, 5 305 mezősor, 8 646 rendszer–mező
  sor, 63 exportoszlop; dashboard truth 45/45 és interaction marker 6/6 PASS.
- Release gate: 7/7 PASS; döntés `STATIC_PASS` (lokális statikus és
  böngészőképes bizonyíték, nem production/enterprise GA állítás).

### Regression check

- A Repository Control Center továbbra is a master dashboard igény szerinti
  modalja; nincs második felület vagy állandóan helyet foglaló credential panel.
- A refresh továbbra is csak clone/fetch/checkout/pull `--ff-only`; nincs push,
  commit, tag, reset vagy force művelet.
- Dirty/non-Git/remote nélküli repo védelem, dinamikus 22 repós discovery és
  előtte–utána riportmodell változatlan.
- 21 WSI milestone, 611 config endpoint, 16 Swagger, 6 661 mapping és 4 373
  lineage mező megmaradt.

### Known issues

- Privát GitHub PAT és vállalati GitLab token credentialed E2E ebben a körben
  `NOT RUN`, mert valódi felhasználói titkot nem kaptunk és nem kérünk be chatben.
- A token nem perzisztens: dashboard-újratöltés vagy modalbezárás után újra meg
  kell adni. Ez szándékos lokális secret-védelmi döntés.
- OS credential vault/KMS, tokenrotáció, többfelhasználós RBAC és központi audit
  production scope-ban külön fejlesztési kör.

## 1.7.1 — 2026-08-07 — GitLab PAT és Windows Credential Manager javítás

### Miért

A valós vállalati GitLab kapcsolatpróba a helyesen megadott Personal Access Token
ellenére `missing OAuth configuration` és `HTTP Basic: Access denied` hibát
jelzett. A képernyőkép és a reprodukció alapján a Windows Git Credential
Manager a dashboard ideiglenes askpass csatornája előtt elfogta a hitelesítést.
Az üres felhasználónév emellett Git over HTTPS szinten érvénytelen volt,
noha GitLab PAT esetén az értéke nem azonosítási tényező.

### Added

- A credentiales Git child process explicit, csak az adott folyamatra érvényes
  credential-helper resetet és `GCM_INTERACTIVE=Never`/`GCM_GUI_PROMPT=0`
  védelmet kapott, így az alkalmazás saját ideiglenes askpass csatornája az
  egyetlen credential-forrás.
- A Repository Control Center GitLab PAT esetén automatikusan `oauth2`, GitHub
  esetén `x-access-token`, generikus HTTPS Gitnél `git` felhasználónevet tölt ki.
- GitLab auth-elutasításkor cselekvésorientált, titokmentes diagnosztika jelzi
  a lejárat/visszavonás, `read_repository` scope és projekt-hozzáférés
  ellenőrzését.
- Regressziós teszt rögzíti a helper-resetet, a GCM tiltását és a
  hitelesített HTTP redirect további tiltását.

### Changed

- A felhasználónév mező felirata `Felhasználónév (automatikus)`; PAT
  használatához a felhasználónak csak a repository URL-t és a tokent kell
  megadnia, deploy tokennél az automatikus érték felülírható.
- A beépített kézikönyv dokumentálja a GitLab `read_repository` minimumot,
  az automatikus felhasználónevet és azt, hogy a rendszer nem a Windows
  Credential Managert használja.
- A `VERSION` és a dashboard carrier egységesen `1.7.1`.

### Fixed

- A Windows Git Credential Manager többé nem indíthat hiányzó OAuth
  konfigurációra futó mellékágat, és nem írhatja felül a dashboardban megadott
  ideiglenes PAT-ot.
- Az üres username miatt a Git nem áll le jelszóbekérés előtt; a mező UI-ból
  és programozott kapcsolatpróbánál is determinisztikus alapértéket kap.
- A nyers, GCM/OAuth-specifikus hiba helyett a felhasználó a PAT tényleges
  érvényességéhez és jogosultságához kapcsolódó útmutatást kap.

### Removed

- Megszűnt a PAT kapcsolatpróba külön, kötelező manuális username-lépése.
- Megszűnt a globális vagy OS-szintű credential helper bevonása az
  alkalmazás által hitelesített Git parancsokba.
- Token nem került naplóba, URL-be, riportba vagy perzisztens tárolóba; üzleti
  adat, lineage rekord és korábbi masterfunkció nem került eltávolításra.

### Verification

- Python compile és Node syntax: PASS.
- Repository célzott tesztek: 6/6 PASS; teljes unit/regresszió: 38/38 PASS.
- Vállalati GitLab URL elleni dummy-token diagnosztika: várt auth-elutasítás,
  de GCM/OAuth warning nincs, a saját askpass útvonal bizonyított; valós
  credential PASS-ként nem állítva.
- Local API dummy-token E2E: automatikus GitLab username, titokmentes célzott
  hibaüzenet és GCM-warning hiánya PASS.
- Valós master-browser E2E: üres username automatikusan `oauth2`, tokenmező
  maszkolt, bezárás/újranyitás után üres, GCM warning nincs — PASS.
- Teljes generálás: 307 step, 27 rendszer, 5 305 mezőrészlet, 8 646
  rendszer–mező sor, 63 exportoszlop; v1.7.1 carrier PASS.
- Dashboard truth: 45/45 PASS; az első futás memórianyomás alatt `MemoryError`
  volt, a szerver/böngésző felszabadítása utáni tiszta újrafuttatás PASS.
- SaaS interaction marker check: 6/6 PASS.
- Release gate: 7/7 PASS; döntés `STATIC_PASS` (lokális statikus és
  böngészőképes bizonyíték, nem production/enterprise GA állítás).

### Regression check

- A credential UI továbbra is a master Lineage Dashboard igény szerinti
  Repository modaljában van; nincs második dashboard vagy állandó oldalsáv.
- A Részletek panel kezdetben rejtett; a repository módosítás nem foglal el
  üres munkaterületet.
- A kapcsolatpróba továbbra is read-only `git ls-remote --heads`; a frissítés
  nem végez push/commit/tag/reset/force-pull műveletet.
- A host-scope, redirect-tiltás, dirty/non-Git védelem és a teljes aktuális
  lineage snapshot változatlan.

### Known issues

- A felhasználó valódi PAT-jával sikeres E2E `NOT RUN`: a titkot nem olvastuk
  ki, nem tároltuk és nem használtuk újra; a felületen ismét meg kell adni.
- Ha az új útvonalon is auth-elutasítás marad, a GitLab dokumentáció szerint
  ellenőrizendő a token lejárata/visszavonása, legalább `read_repository`
  scope-ja, a felhasználó projekt-hozzáférése és az instance token policy.
- A nagyméretű generált dashboard self-testje memóriaigényes; párhuzamos
  szerver/böngésző mellett egyszer `MemoryError` történt, tiszta futásban
  45/45 PASS.

## 1.8.0 — 2026-08-07 — Evidence-alapú Swagger reload és teljes modellfrissítés

### Miért

A `Swaggers/` mappába bekerültek az aktuális és szándékosan irreleváns
OpenAPI fájlok, miközben a korábbi loader minden felismert JSON-t aktív
adatforrásnak tekintett. Olyan egygombos, megismételhető frissítés kellett,
amely nem fájlnévlista alapján dönt, hanem az aktuális letöltött production
kód, build-, runtime config- és BPMN-evidence alapján, majd ugyanebből az aktív
készletből újraépít minden releváns lineage- és exportfunkciót.

### Added

- Dinamikus Swagger discovery és evidence-pontozás a `Swaggers/`, `pom-repos/`
  és `pom-configs/` aktuális tartalmából.
- Normalizált service-család, természetes verziórendezés, SHA-256
  duplikáció-felismerés és `ACTIVE`, `SUPERSEDED`, `DUPLICATE`, `IRRELEVANT`
  döntés minden jelölthöz.
- Atomikus `_lineage_output/swagger_reload_report.json` és `.md` audit az
  evidence-útvonallal, indokkal és előző–aktuális változásokkal.
- Aszinkron same-origin Swagger reload job/report API, repository refresh elleni
  kölcsönös kizárással.
- `↻ Swagger reload` gomb, KPI-k és teljes döntéslista a master dashboard
  meglévő, igény szerint megnyíló Repository Control Center modaljában.
- Két új Swagger-regressziós teszt és a 12. páros versioning csomag.

### Changed

- A Swagger parser kimenete már csak a bizonyítottan releváns service-családok
  legfrissebb, nem duplikált specifikációit adja a downstream modelleknek.
- A reload a kanonikus teljes generátort futtatja, ezért a Swagger-operationök,
  step-kapcsolatok, mezők, mappingek, type/length profilok, Excel index és HTML
  ugyanabból az aktuális aktív készletből készülnek.
- A `CustomerOverlayService` és `SAPInventory` explicit integráció-osztályozást
  kapott; a `VERSION` és dashboard carrier egységesen `1.8.0`.
- A generált modell 16-ról 18 aktív Swaggerre, 165-ről 203 operationre,
  580-ról 642 string-konstans mezőre, 4 373-ról 4 397 lineage mezőre és
  1 993-ról 2 083 típusozott exportrekordra bővült.

### Fixed

- Az irreleváns, de technikailag érvényes OpenAPI többé nem szennyezi a
  lineage-, mapping-, mező- vagy Excel exportmodellt.
- Egy service régi és új verziójának operationjei nem keverednek; byte-azonos,
  eltérő nevű másolat sem duplázza az adatokat.
- A service-azonosítás kezeli a case- és írásjel-eltéréseket, például
  `ProductCatalogManagement` és `product-catalog_management` ugyanaz a család.
- Az idle szerver a meglévő auditot és összegzést visszatölti, ezért a modal
  újraindítás után sem mutat hamis üres állapotot.

### Removed

- Megszűnt az a feltételezés, hogy a mappában található minden Swagger
  automatikusan releváns és aktív.
- Nem került eltávolításra forrásfájl vagy korábbi funkció; a kihagyott
  specifikációk megmaradnak auditálható jelöltként.

### Verification

- Python compile és Node syntax: PASS.
- Célzott Swagger/repository tesztek: 8/8 PASS; teljes unit/regresszió: 40/40 PASS.
- Éles local API reload: `running` → `completed` 161 másodperc alatt;
  27 jelölt, 18 aktív, 9 kihagyott, 203 operation, változatlan második futáson
  0 verzióváltozás.
- Valós in-app browser E2E: master modal, job-státusz, 27/18/9/203/0 KPI,
  evidence-útvonalak és minden jelölt döntése PASS.
- A négy szándékos csali (`document-management`, `InfraCo-Document`,
  `partyRoleManagementVendor`, `POQ-External`) mind `SKIPPED IRRELEVANT` PASS.
- Teljes generálás: v1.8.0, 307 step, 21 kanonikus WSI milestone, 611 config
  URL, 6 661 mapping, 5 305 mezőrészlet, 27 rendszer, 18 Swagger és 203 operation.
- Dashboard truth: 45/45 PASS; SaaS interaction marker: 6/6 PASS.
- Release gate: 7/7 PASS; döntés `STATIC_PASS` (lokális statikus és
  böngészőképes bizonyíték, nem production/enterprise GA állítás).

### Regression check

- A Swagger-audit ugyanabban az igény szerinti master modalban van; nincs második
  dashboard, állandó panel vagy feleslegesen lefoglalt munkaterület.
- A jobb oldali Részletek panel kezdetben rejtett és továbbra is összecsukható.
- A repository refresh, PAT host-scope, secret-nem-perzisztencia, GCM isolation és
  clone/fetch/pull `--ff-only` read-only-upstream szemantika változatlan.
- A 307 step, 21 WSI milestone, 611 config URL, 6 661 mapping és 5 305 deduplikált
  mezőrészlet regresszió nélkül megmaradt.

### Known issues

- A relevancia a rendelkezésre álló statikus code/config/build evidence-et
  bizonyítja, nem runtime forgalmat; reflectionnel vagy távoli registryből dinamikusan
  feloldott, sehol nem hivatkozott service külön adaptert igényelhet.
- A loader jelenlegi discovery-formátuma JSON OpenAPI; YAML input külön kör.
- Az első teljes generátor-wrapper 120 másodperces shell időkorlátot jelzett,
  de a gyermekfolyamatot nem minősítettük PASS-nak addig, amíg az szabályosan
  be nem fejeződött és az atomikus kimenetek, tesztek és E2E ezt nem igazolták.

## 1.9.0 — 2026-08-07 — ProductOrder-minta alapú típus- és hosszprofilozás

### Miért

A Swagger és a Java deklarációk sok mezőnél megadják a tervezett típust és
korlátot, de a tényleges ProductOrder-struktúrák megfigyelt alakja, kitöltött
hossza és numerikus pontossága eddig nem vett részt általános, újratölthető
evidence-ként az exportprofilban. A 21 felhasználói példaorderből úgy kellett
pontosítani a már felfedezett mezőket, hogy a nyers ügyféladatok ne kerüljenek a
dashboardba, és a megfigyelés ne írhassa felül az autoritatív OpenAPI/Java
deklarációt.

### Added

- `orders/`: 21 szigorú, egységesen formázott ProductOrder JSON, pontosan a
  `humanReadableId` értékből képzett fájlnévvel, valamint adatkezelési README.
- `tools/import_order_examples.py`: validáló, atomikusan író importáló; duplikált,
  hiányzó, Windows-reserved vagy útvonal-biztonságot sértő azonosítót elutasít.
- `order_examples.py`: rekurzív, tömb- és `@type`-tudatos profilozó, amely típust,
  UUID/dátum/dátum-idő/email formátumot, szöveghosszt, numerikus pontosságot és
  skálát számol, de nyers értéket nem ad vissza.
- Öt új, opcionálisan exportálható oszlop: megfigyelt formátum, numerikus
  pontosság, numerikus skála, order-megfigyelésszám és ordermintaszám.
- Öt új regressziós teszt az import, fájlnévkontraktus, profilozás,
  evidence-prioritás és nyersérték-mentesség védelmére.
- Same-origin rejtett frame POST az export-találatszámlálóhoz, amely az in-app
  böngészőben is megbízhatóan visszaadja az aktuális index eredményét.
- A 13. részletes versioning és AI-fejlesztési vezérlőprompt pár.

### Changed

- A teljes dashboard-generátor minden futáskor újraolvassa az `orders/*.json`
  aktuális állapotát; nincs beégetett order- vagy mezőlista.
- A mezőprofil-resolver DTO-szintű, típusos JSON aliasokat és csak globálisan
  egyértelmű leaf-evidence-et használ, ezért a generikus `id` nem válik hamis
  egzakt bizonyítékká minden objektumnál.
- Az Excel/export metadata már tartalmazza a felhasznált orderdokumentumok és
  aggregált profilok számát, valamint a nyersérték-beágyazás ellenőrző értékét.
- `VERSION` és dashboard carrier egységesen `1.9.0`; az exportoszlopok száma
  63-ról 68-ra nőtt, az alapértelmezett oszloprend kompatibilis maradt.

### Fixed

- A deklaráció nélküli, de a példákban konzisztensen kitöltött mezők most
  `OBSERVED_TYPE_ONLY` státusszal kapnak típust ahelyett, hogy indokolatlanul
  teljesen feloldatlanok maradnának.
- A deklarált maximumot meghaladó valós szöveghossz külön
  `OBSERVED_EXCEEDS_DECLARED_MAX` eltérésként és felfelé kerekített javaslatként
  jelenik meg, miközben az eredeti deklarált korlát változatlanul látható.
- A mintaalapú formátum nem kerül deklarált formátumként feltüntetésre; külön
  megfigyelt mezőben és alacsonyabb evidence-prioritással marad auditálható.
- A nagy exportindex első böngészős számlálása többé nem ragad XHR-időkorlátba;
  a szerver JSON és form-encoded configot is szigorúan parse-ol, frame-választ ad.

### Removed

- Nem került eltávolításra korábbi dashboard-, lineage-, repository-, Swagger-
  vagy Excel-funkció.
- Megszűnt az orderminták kézi, egyszeri értelmezésének igénye; az aggregált
  profil minden teljes generáláskor az aktuális mappából készül.

### Verification

- 21/21 csatolt dokumentum strict JSON; 21/21 egyedi, fájlnév-biztos
  `humanReadableId`; 1 152 532 byte eredeti bemenet.
- Profilozás: 21 dokumentum, 622 aggregált profil, 35 626 mezőelőfordulás,
  438 szöveghossz-, 23 numerikus alak-, 29 UUID- és 22 dátum-idő profil.
- Teljes generálás: PASS, v1.9.0; 307 step, 21 WSI milestone, 611 config URL,
  6 661 mapping, 4 397 lineage mező, 5 305 export-részletsor, 27 rendszer,
  18 aktív Swagger és 203 operation.
- Order-evidence lefedettség: 277 exportrekord, 136 egyedi mezőidentitás,
  273 megfigyelt hossz, 15 numerikus alak, 38 observed-only típus és 25
  felülvizsgálandó típus-/hossz-eltérés.
- Célzott order/export teszt: 21/21 PASS; teljes unit/regresszió: 45/45 PASS.
- Dashboard product truth: 45/45 PASS.
- Generált `dashboard_index.json`, `field_export_index.json` és
  `dashboard_pro.html`: 0/21 humanReadableId-érték találat; metadata szerint
  `raw_values_embedded=0`.
- Release gate: 7/7 PASS, döntés `STATIC_PASS`; ez lokális statikus és
  böngészőkész evidence, nem production/enterprise GA állítás.
- Valós in-app browser: v1.9.0, 68 oszlop, mind az öt új order-evidence oszlop,
  kezdetben rejtett Részletek panel és élő számláló (`5 305 / 8 644 / 21`) PASS;
  konzolhiba 0.

### Regression check

- A 307 step, 21 kanonikus WSI milestone, 611 config URL, 6 661 mapping,
  4 397 lineage mező és 5 305 deduplikált export-részletsor változatlan.
- Az OpenAPI/Java típus- és hosszdeklaráció továbbra is elsődleges; az orderminta
  csak kiegészít, eltérést jelez vagy hiány esetén ad megfigyelt javaslatot.
- A master dashboard, az igény szerinti Részletek panel, a repository/credential
  read-only biztonság és a Swagger-relevancia szűrés nem változott.
- Nyers orderérték nem kerül HTML-, dashboard- vagy Excel-index artefaktumba.

### Known issues

- A 21 dokumentum megfigyelési minta, nem teljes production-adatprofil és nem
  bizonyít adatbázis-korlátot; ritkább vagy hosszabb jövőbeli érték előfordulhat.
- A `null` csak nullable-megfigyelés, nem önálló üzleti típus; a motor a nem-null
  értékekből képez típust.
- Az `orders/` nyers lokális bemeneti tár érzékeny üzleti adatot tartalmazhat;
  publikálása és verziókezelésbe helyezése külön adatgazdai döntést igényel.

## 1.10.0 — 2026-08-07 — Kettős formátumú, hordozható és navigálható Export

### Miért

Az exportálás eddig Excel-központú volt, ezért az eredmény megosztásához irodai
szoftver kellett, és nem volt olyan önhordozó, kattintható artefaktum, amelyben a
mezők, rendszerek, step-ek és payloadok útja offline is végigkövethető. Külön HTML-
és Excel-logika viszont azonnali adateltérést és regressziót okozott volna, ezért
mindkét formátumot ugyanarra az egyszer felépített, verziózott exportcsomagra kellett
helyezni, végrehajtható paritás- és integritáskapukkal.

### Added

- `docs/export/DUAL_FORMAT_EXPORT_PLAN.md`: öt egymást megkérdőjelező és javító
  tervezési iteráció, végső architektúrával, elfogadási és rollback-kapukkal.
- `bpmn-lineage-export-package/1.0`: közös, szűrt csomagmodell a kiválasztott
  oszlopokkal, minőségi adatokkal, rendszerleltárral, payloadokkal és explicit
  mező–payload kapcsolatokkal.
- Három exportmód a master dashboard modaljában: csak Excel, csak HTML vagy mindkettő.
- Offline HTML ZIP: `index.html`, `data/export-data.json`, `manifest.json`; BOTH
  módban ugyanebben a csomagban a közös modellből renderelt XLSX is megtalálható.
- SHA-256 és byte-hossz fájlmanifest, valamint explicit kizárási lista.
- Offline HTML nézetek: Áttekintés, Mezők, Rendszerek, Step / milestone,
  Adatminőség és Payloadok; keresés, fokozatos renderelés, hash-alapú belső linkek
  és csak kattintásra megnyíló, bezárható részletdrawer.
- Aktuális snapshotból képzett strukturális request/response payloadok, DTO-,
  endpoint-, step-, milestone- és rendszerkapcsolattal; nyers üzleti értékek nélkül.
- `tools/verify_portable_export.py`: fail-closed ZIP-, hash-, offline-, JSON-paritás-,
  metrika- és kapcsolat-integritás ellenőrző.
- A 14. részletes versioning rekord és AI-fejlesztési vezérlőprompt pár.

### Changed

- A felület „Excel export” helyett egységesen „Export” nevet használ.
- Az XLSX-renderer és a HTML-renderer ugyanazt az egyszer felépített csomagobjektumot
  fogyasztja; egyik formátum sem végez önálló discoveryt, szűrést vagy deduplikációt.
- A találatszámláló már a payloadok és mező–payload linkek számát is mutatja.
- A `VERSION` és a dashboard carrier egységesen `1.10.0`.
- A `VERSIONING_CONTROL.md` kötelezővé teszi, hogy minden jövőbeli exportváltozás
  mindkét rendererben és a paritáskapuban egyszerre jelenjen meg.

### Fixed

- Megszűnt annak lehetősége, hogy az Excel és a hordozható HTML eltérő oszlop-,
  szűrés-, rendezés-, rendszer-szerep- vagy típus/hossz eredményt adjon.
- A megosztott HTML nem igényel szervert, repositoryt, Swaggert vagy hálózati assetet.
- A payloadmezők nem névegyezésből gyártanak lineage-et: a kapcsolat DTO/útvonal-
  evidence alapján `EXACT_DTO_PATH` vagy auditálható `ROW_CONTEXT_PATH` módszerrel készül.
- A részletek nem foglalnak állandó helyet: csak belső hivatkozásra nyílnak meg,
  bezárhatók, és a dashboard fő Részletek panelje továbbra is kezdetben rejtett.

### Removed

- Nem került eltávolításra a kompatibilitási `/api/export-xlsx` útvonal.
- Az exportcsomagból tudatosan kimarad minden Git-forrásfájl, Swagger/OpenAPI
  forrásdokumentum, BPMN-forrás, credential/token, nyers orderérték és ki nem
  választott snapshot-rekord.

### Verification

- Python compile és Node `--check`: PASS.
- Teljes unit/regresszió: 45/45 PASS; dashboard product truth: 45/45 PASS.
- Valós master-dashboard E2E: egy látható `Export` gomb, három formátumválasztó,
  `both` alapérték, 5 305 mezősor / 8 644 rendszer–mező sor / 1 702 payload /
  8 755 payload-link élő teljes-snapshot számláló, kezdetben rejtett Részletek panel.
- Három API-mód: HTML ZIP 511 176 byte; Excel XLSX 306 986 byte és helyes ZIP/XLSX
  magic; BOTH csomag sikeresen létrejött.
- Ellenőrzött B2B szelet: 603 mezősor, 479 minőségi sor, 1 074 rendszer–mező sor,
  15 releváns rendszer, 245 payload és 1 558 feloldható mező–payload link.
- Portable verifier: HTML és BOTH PASS; beágyazott/külső JSON paritás, offline asset,
  manifest-hash és kapcsolat-integritás hibák száma 0.
- Artifact-tool workbook QA: 19/19 lap renderelve, 0 képlethiba; Excel–HTML
  paritás PASS 603 mezősorra, 479 minőségi sorra és 18 kiválasztott oszlopra.
- Release gate: 7/7 PASS, `STATIC_PASS`; ez lokális statikus és böngészőkész
  evidence, nem production runtime vagy enterprise GA állítás.

### Regression check

- 307 step, 21 kanonikus WSI milestone, 611 config URL, 6 661 mapping,
  4 397 lineage mező, 5 305 export-részletsor, 27 rendszer, 18 aktív Swagger és
  203 Swagger-operation változatlan.
- A repository refresh upstream read-only, a credential memória-only és host-scoped.
- A Swagger-relevancia és csaliverzió-kizárás változatlan.
- A nyers ProductOrder-értékek nem kerültek a dashboard-, export- vagy HTML-modellbe.

### Known issues

- A strukturális payload a jelenlegi statikus code/OpenAPI/BPMN evidence magyarázó
  nézete, nem runtime hálózati capture és nem adatbázis-séma bizonyíték.
- A böngésző-automatizálási biztonsági szabályzat közvetlen `file://` navigációt
  tiltott; az offline önhordozást ezért a külső assetek hiányával, a beágyazott és
  külső JSON azonosságával, ZIP-manifesttel és a HTML vezérlők statikus kapujával
  igazoltuk. A master HTTP felület valós in-app böngészőtesztje PASS.

## 1.10.0 / audit 15 — 2026-08-07 — Enterprise UI transformation audit

### Miért

A következő vizuális fejlesztési kör előtt kötelező volt a működő üzleti funkciók,
adatfolyamok, tesztek, accessibility, reszponzivitás, teljesítmény és rollback
bizonyíték-alapú felmérése. A `DASHBOARD` mappába helyezett első teljes HTML-export
felhasználói visszajelzés alapján nem volt elfogadható, ezért külön meg kellett állapítani,
hogy a probléma vizuális vagy adat-szemantikai eredetű-e.

### Added

- `UI_TRANSFORMATION_PLAN.md`: a kért húsz auditfejezet, teljes funkcióvédelmi mátrix,
  route- és komponensleltár, design token és közös komponens architektúra, fázisok,
  rollback és mérhető elfogadási kritériumok.
- A 15. audit versioning rekord és a végrehajtást vezérlő AI-prompt pár.
- Valós browser baseline a master, offline overview és payload nézethez.

### Changed

- Runtime-, UI-, API-, adatpipeline- és generátorkód nem változott.
- `VERSION` és dashboard carrier változatlanul `1.10.0`.

### Fixed

- Ebben az audit-only körben nincs implementált javítás.
- Az audit pontosította, hogy az export payloadhibája nem pusztán megjelenítési hiba:
  az aggregált mezőgrain több operationt és rendszert mos össze.

### Removed

- Nincs eltávolított funkció, fájl vagy adat.

### Verification

- Unit/regresszió: 45/45 PASS; product truth: 45/45 PASS.
- Python syntax 7/7, Node syntax, security, AI-honesty és commercial gate PASS.
- Export manifest SHA-256: 2/2 PASS.
- Browser smoke: 5/5 fő nézet, 8/8 modal open/egér-close és részletpanel open/collapse PASS.
- Payload audit: 1 702 payload, 8 755 link; exact link 0, `ROW_CONTEXT_PATH` 8 755;
  1 597 multi-endpoint, 1 482 `UNSCOPED`, 4 999 üres link-adattípus — tartalmi FAIL.
- Accessibility baseline: FAIL/PARTIAL; responsive baseline: PARTIAL/FAIL.

### Regression check

- Runtime-kód nem módosult, a 307 step, 21 WSI milestone, 611 config URL,
  6 661 mapping és 4 397 lineage mező baseline változatlan.
- A repository/credential/Swagger és export endpointok nem változtak.

### Known issues

- A workspace gyökerében nincs Git repository, ezért branch, commit és dirty-state
  baseline nem készíthető; runtime-módosítás előtt emberi döntés szükséges.
- A teljes build audit közben nem futott újra, mert generált outputot írna; az aktuális
  release evidence buildje PASS.
- A browser viewport emuláció nem volt elérhető, ezért a mobil audit CSS-alapú és PARTIAL.

## 1.11.0 — 2026-08-07 — Enterprise UI és operation-truth export

### Miért

A master dashboard korábbi megjelenése nem érte el a prémium enterprise SaaS szintet,
az első hordozható HTML pedig nagy, redundáns és szemantikailag hibás payloadnézetet
adott. A v1.10 audit bizonyította, hogy a vizuális átalakítást csak operation-grain
adatjavítással, közös design rendszerrel és végrehajtható regressziós kapukkal szabad
elvégezni.

### Added

- Közös nyers/szemantikus tokenrendszer, focus-visible, reduced-motion és reszponzív
  alapok a master és a hordozható export számára.
- Prémium sötét termékfejléc, kétszintű navigáció, erős aktív állapotok, kompakt
  szűrősáv, professzionális kártya- és táblázathierarchia.
- Operation payload explorer 203 egzakt HTTP operationnel és 1 468 külön request/
  response státusz-sémanézettel.
- Offline HTML-export hat nézettel, kereséssel, belső kereszthivatkozásokkal,
  csak kattintásra nyíló drawerrel és strukturális OpenAPI JSON-sablonokkal.
- Gzip/base64 adatdokumentum sandboxolt, source-checked `postMessage` átadással;
  SHA-256 manifest és egyetlen csomagadat-forrás.
- Hatlapos Excel: Összefoglaló, Rendszerleltár, Adatminőség, Mezők, API műveletek,
  Payload mezők; továbbá opcionális rendszerenkénti relevance lapok.
- `versioning/260807_16_v1.11.0_*` implementációs és AI-vezérlő rekordpár.

### Changed

- A `VERSION` és dashboard carrier `1.11.0`.
- A master maradt az egyetlen fő felület; a részletek alapállapotban nem foglalnak
  grid-oszlopot, kijelölésre nyílnak, összecsukhatók és visszaállíthatók.
- Az Excel/HTML/count ugyanazt a `bpmn-lineage-export-package/1.1` modellt fogyasztja.
- A rendszer–mező evidence mindig bekerül a HTML-csomagba; a per-system checkbox csak
  az Excel fizikai munkalapjait kapcsolja.
- Az Excel az összes schema-szerkezetet operation template-ben őrzi, a külön
  payloadmező-lap pedig kizárólag a bizonyított kapcsolatokra fókuszál.
- A permanent export governance a `data/export-data.html` egyetlen sidecar modellt és
  kétformátumos paritást írja elő.

### Fixed

- Megszűnt a több method/path összevonás: egy rekord pontosan egy integráció + metódus
  + path; request és response státuszok külön kezeltek.
- A gyenge leaf-name/`id` egyezés nem teremthet lineage-et; a többértelmű útvonal
  `AMBIGUOUS_CANONICAL_PATH` és kötés nélkül marad.
- A korábbi 34 MB-os, parser-blokkoló lokális JavaScript oldalfájl helyett gyors,
  böngészőkompatibilis offline adatdokumentum készül.
- A korábbi több tízezer redundáns payloadmező-sor miatt elfogyó Excel-memória
  megszűnt adattruncation nélkül.
- A mezőkereső ikon nem törik külön sorba 1 280 px-en; a confidence és számláló
  kontrollok stabil szélességet kaptak.
- Az Excel Összefoglaló nem írja egyetlen cellába mind a 68 oszlopkulcsot.

### Removed

- Nem távolítottunk el route-ot, exportmódot, repository/Swagger funkciót vagy a legacy
  `/api/export-xlsx` adaptert.
- A csomagból továbbra is kimarad repository-/Swagger-/BPMN-forrás, credential/token és
  minden nyers orderérték.
- Nem készült guessed origin a 3 644 feloldatlan forrásmezőhöz.

### Verification

- Teljes generátor: exit 0; 307 step, 611 config URL, 18 aktív Swagger, 203 operation,
  5 305 mezősor, 8 644 rendszer–mező sor, `raw_values_embedded=0`.
- Dashboard self-test: 45/45 PASS; unit discovery: 48/48 PASS.
- Python compile, három Node `--check`, security, AI-honesty és commercial gate: PASS.
- Végleges BOTH ZIP: 6 243 449 byte; portable verifier PASS, 3/3 manifest hash,
  offline asset, relationship-integrity és operation-grain PASS.
- Élő master browser: 11 kategória, 0 konzolhiba, 0 body-overflow; részlet initial/open/
  collapse/restore PASS.
- Élő HTML-export: 6 tab, 203 operation, payloadvariáns-váltás, field drawer és Escape PASS.
- Végleges Excel QA: 6/6 lap renderelve, 0 formula-hiba; Excel–HTML paritás PASS
  5 305 mezősorra, 4 253 quality sorra és 68 oszlopra.
- Per-system teszt: 21/21 lap renderelve, 0 formula-hiba; 15 releváns rendszerlap.

### Regression check

- 307 step, 21 WSI milestone, 611 config URL, 6 661 mapping, 4 397 lineage entry,
  27 rendszer és 203 aktuális Swagger operation megőrzött.
- Git refresh upstream read-only; credential memória-only és host-scoped maradt.
- A master dashboard az egyetlen fő nézet, az Export továbbra is modal-alfunkció.
- A generált dashboardot nem kézzel módosítottuk; a reprodukálható pipeline kétszer
  sikeresen újraépítette.

### Known issues

- A 3 644 feloldatlan forrás a fail-closed evidence policy miatt nem kap kitalált
  origin rendszert; erősebb kód- vagy runtime evidence szükséges.
- A payload szerkezeti OpenAPI/code truth, nem production hálózati capture.
- A beépített böngészőben nincs viewport-resize capability, ezért a 390/768 eszköz-
  screenshot NOT RUN/PARTIAL; a reszponzív CSS nem jelent teljes device PASS-t.
- Production deployment, SSO/RBAC és runtime terhelésvizsgálat NOT RUN; a státusz
  lokális `STATIC PASS`.

## 1.12.0 — 2026-08-09 — Reszponzív, hozzáférhető és tömörített enterprise lezárás

### Miért

A v1.11 premium alapjai után a master standalone HTML még 76 MB feletti adatblokkot
parszolt, a mobil navigáció nem volt tényleges eszközméreten bizonyítva, a compound
mezőkereső egyes kontextusokban heurisztikus origin megjelenítést használhatott, és a
hordozható HTML dinamikusan létrejövő drawer-linkjei nem minden esetben kaptak
eseménykezelőt. A release célja ezért nem új dashboard, hanem a meglévő Lineage master
biztonságos hardeningje és a két exportformátum teljes átadási ellenőrzése volt.

### Added

- Gzip/base64 standalone master-adatcarrier natív `DecompressionStream` betöltéssel,
  explicit loading, hiba és retry állapottal.
- Mobil shell-toggle és összecsukható kétszintű navigáció; action után és Escape-re
  automatikus bezárás 840 px alatt.
- Master hash-route szerződés `view`, `category`, `step`, `field` és `modal` állapottal,
  működő böngésző back/forward visszaállítással.
- Billentyűzetes SVG/BPMN/Sankey/endpoint node-k, látható focus state, szemantikus
  compound field dialog és focus return.
- `field_export.ui_contract.field_truth`: értékmentes, aktuális exportrekordokból épített
  proven origin/target/category/role és resolved/partial/unresolved kontextusmodell.
- `tests/test_dashboard_shell_contract.py` és kibővített field-export truth contract.
- `versioning/260809_17_v1.12.0_*` implementációs és AI-vezérlő rekordpár.

### Changed

- A `VERSION` és dashboard carrier `1.12.0`.
- A standalone master 76 021 267 byte helyett 5 666 998 byte; egyetlen tömörített,
  offline adatpéldány maradt, külső dependency és sidecar nélkül.
- A compound field kereső csak bizonyított origin és target rendszereket ajánl; az
  `UNRESOLVED_EVIDENCE_GAP` nem válhat origin értékké.
- A modal overlay a sticky product header felett jelenik meg, megnyitáskor felülről indul,
  a részletező panel továbbra is csak kijelölésre foglal helyet.
- A hordozható HTML payloadlistája operationönként deduplikált; request/response variánsok
  az operation részletein belül válthatók.
- A kézikönyv és a permanent governance egységesen a `data/export-data.html` adatdokumentumot
  nevezi meg.

### Fixed

- A drawerbe dinamikusan létrehozott mező-, rendszer-, step- és payload-linkek lokális
  eseménykötést kapnak; a mező → payload → operation deep link ténylegesen bezárja a
  drawert és a megfelelő operationhöz navigál.
- Eltávolítottuk a hordozható template régi, duplikált `payloads()` renderelőjét.
- A compound kereső metaadata külön blokkban renderelődik, nem olvad a mezőnévbe.
- A modal nem kerülhet a sticky topbar mögé és nem örökölhet korábbi scrollpozíciót.

### Removed

- Nem távolítottunk el route-ot, repository/Swagger műveletet, exportformátumot,
  munkalapot vagy legacy API-adaptert.
- Nem keletkezett kitalált origin, runtime payload vagy nyers orderérték.
- A masterben nincs redundáns, tömörítetlen második adatmodell.

### Verification

- Teljes generátor: PASS; v1.12.0, 307 step, 21 WSI milestone, 611 config URL,
  18 aktív Swagger, 203 operation, 5 305 mezősor, 8 644 rendszer–mező sor.
- Unit discovery: 50/50 PASS; dashboard self-test: 45/45 PASS.
- `security_gate.py`, `ai_honesty_gate.py`, `commercial_gate.py`: PASS; Python és Node
  syntax/compile, `git diff --check`: PASS.
- Master browser: 11 kategória, 21 billentyűzetes SVG node, detail initial/open/collapse,
  hash deep link és back/forward PASS; konzolhiba 0, body-overflow 0.
- Valódi responsive viewport: 390 px és 768 px PASS; mobil menu/dialog, egynoszlopos
  layout és vízszintes body-overflow ellenőrizve.
- Végleges BOTH ZIP: 3 922 397 byte; 3/3 manifest hash, offline asset,
  relationship-integrity és operation-grain PASS.
- Offline HTML: 6 nézet, 203 operation, 1 468 request/response sémanézet, nem üres
  strukturális JSON payload és kétirányú field–payload deep link PASS.
- Végleges Excel: 6/6 munkalap importálva és renderelve, 0 formula-hiba; Excel–HTML
  paritás PASS 5 305 mezősorra, 4 253 quality sorra és 32 kiválasztott oszlopra.

### Regression check

- Megmaradt 11 kategória, 307 step, 21 WSI milestone, 611 config URL, 6 661 mapping,
  4 397 lineage entry és 203 operation.
- A master maradt az egyetlen fő felület; Export, Repository, Swagger, Dataflow és
  Evidence továbbra is alfunkció/modal.
- A Git refresh read-only upstream viselkedése, a memory-only host-scoped credential és
  a relevancia-alapú Swagger reload szerződése változatlan.
- Excel és HTML ugyanazt a verziózott, aktuális csomagmodellt használja; raw value count 0.

### Known issues

- 3 644 / 5 305 origin rekord továbbra is fail-closed unresolved; ez bizonyítékhiány,
  nem UI-hiba, és csak új kód-/runtime evidence oldhatja fel.
- A payload OpenAPI/code truth alapú szerkezeti sablon, nem production traffic capture.
- Külső screen-reader audit, production deployment, SSO/RBAC/session és runtime
  terhelésvizsgálat NOT RUN; a státusz továbbra is lokális `STATIC PASS`.

## 1.12.1 — 2026-08-09 — Ütközésmentes prémium desktop navigáció

### Miért

A v1.12.0 desktop fejlécében a márka, az elsődleges nézetek és az eszközműveletek
nagy képernyőn egy háromoszlopos grid-sorban osztoztak. A blokkok minimális szélessége és
a flex-elemek zsugorodása bizonyos viewportokon összeérő feliratokat és egymásra csúszó
ikonokat okozott. A felület működött, de ez nem felelt meg az enterprise olvashatósági és
vizuális minőségi követelménynek.

### Added

- Forráskód-szintű dashboard shell regresszióteszt a kétsoros desktop navigációra,
  a teljes szélességű eszközsorra és a nem zsugorodó navigációs gombokra.
- Élő böngészős geometriai ellenőrzés 1280 és 1600 px szélességen, minden navigációs
  gombpár metszésének és a teljes oldal vízszintes overflow-jának mérésével.
- `versioning/260809_18_v1.12.1_*` implementációs és AI-vezérlő rekordpár.

### Changed

- A desktop product header stabil kétsoros gridet használ: a márka és az elsődleges nézetek
  az első sorban, a master összes alfunkciója egy elkülönített, teljes szélességű második
  eszközsorban jelenik meg.
- A fő és másodlagos menügombok `flex: 0 0 auto` szerződést kaptak, ezért ikonjuk és
  feliratuk szűk helyen sem tömörödhet egymásra.
- A navigációs sínek kontrollált vízszintes overflow-t és overscroll-containmentet kaptak;
  a workspace magassága az állandó kétsoros fejléc tényleges magasságához igazodik.
- A `VERSION` és a dashboard carrier verziója `1.12.1`.

### Fixed

- Megszűnt a Mapping, Field lineage, Loader és a környező műveletek közötti ikon-/felirat-
  átfedés nagy desktop viewportokon.
- Megszűnt a breakpointfüggő fejlécszerkezet-váltás, amely ugyanazt a navigációt eltérő
  sor- és oszlopgeometriával renderelte.

### Removed

- Nem távolítottunk el nézetet, route-ot, gombot, modal-alfunkciót vagy adatfunkciót.
- Nem változott a BPMN-, lineage-, repository-, Swagger-, credential- vagy exportlogika.

### Verification

- Teljes dashboard-generálás: PASS; a generált standalone master 5 667 176 byte,
  dashboard-verzió `1.12.1`.
- Unit discovery: 51/51 PASS; dashboard self-test: 45/45 PASS.
- Python compile, `security_gate.py`, `ai_honesty_gate.py` és `commercial_gate.py`: PASS.
- Élő browser 1600 px: navigációs blokkok metszése 0, 13 gomb minden páros ütközése 0,
  vízszintes body-overflow 0.
- Élő browser 1280 px: navigációs blokkok metszése 0, gombütközés 0,
  vízszintes body-overflow 0.
- A frissített képernyőt vizuálisan ellenőriztük; az elsődleges és eszköznavigáció
  egyértelmű, elkülönített és teljesen olvasható.

### Regression check

- A master maradt az egyetlen főfelület; Repository, Dataflow, Export, Evidence,
  Rendszerek és Kézikönyv továbbra is annak alfunkciói.
- A mobil `840px` alatti collapse-szerződés és a v1.12.0 route/modal/drawer logika
  változatlan maradt.
- Az export adatmodellje és mindkét renderere érintetlen; ebben a patchben nem volt
  exportváltozás, ezért nem készült szükségtelen új Excel/HTML csomag.

### Known issues

- Külső screen-reader audit, production deployment és terhelésvizsgálat továbbra is
  NOT RUN; a státusz lokális `STATIC PASS`.
- Rendkívül keskeny desktopnézetben a sínek kontrollált belső görgetést használnak,
  hogy a gombok olvashatósága megmaradjon és ne keletkezzen oldal-szintű overflow.

## 1.13.0 — 2026-08-10 — Evidence-grade adatpontosság és vizuális lineage control plane

### Miért

A mapping scannerek technikai Java segédhívásokat és saját korábbi generált outputjaikat
is üzleti evidence-ként olvasták vissza. Ez több ezer hamis mappinget, 797 710 endpoint-
jelöltet, tíz percen túl futó scant és félrevezető lineage KPI-t okozhatott. Emellett a
master BPMN teljes magas SVG-je túl kicsire zsugorodott, a portable HTML pedig nem mutatta
elég közvetlenül az origin–mező–cél útvonalat és az evidence erősségét.

### Added

- Nyers mapping-jelölt / igazolt mapping kettős auditmodell, fail-closed minőségi kapuval,
  elutasítási okkódokkal és korlátozott auditmintákkal.
- Export schema `2.2`: `source_evidence_grade`, `source_confidence`,
  `type_evidence_scope` és `type_confidence` mezők, valamint DTO/order-category szintű
  field-truth kontextusok.
- Egyedi integration + HTTP method + suffix alapján bizonyítható OpenAPI/code-truth kötés,
  külön `MEDIUM` confidence besorolással; a többértelmű esetek feloldatlanok maradnak.
- Master folyamatnézeti adatpontossági KPI-sor és olvasható, saját görgetési területű
  1:1 diagram.
- Portable HTML origin → mező/step/típus → célrendszer vizuális útvonala, evidence-grade
  jelzések és kétirányú payload/mező kereszthivatkozás.
- Két új célzott regresszióteszt a same-name DTO-copy megtartására, utility-call kizárására
  és a determinisztikus path-prefix operation-kötésre.

### Changed

- A három scanner nem járja be többé a `_lineage_output`, `_process_lineage_output` és
  `_bpmn_process_output` könyvtárakat; a master generátor repository-lokális outputot
  választ a korábbi dashboard-másolat előtt.
- A miniapp/framework/mapper builder felismerése kizárólag mapping-kontextusban működik,
  kibővített Java utility blocklisttel.
- A dashboard és minden export csak az 1 004 igazolt mappinget használja a 7 224 nyers
  jelöltből; a nyers készlet az audit indexben marad.
- A portable package schema `bpmn-lineage-export-package/1.2`, a közös Excel/HTML modell
  72 választható oszlopot tartalmaz.
- `VERSION` és dashboard carrier `1.13.0`.

### Fixed

- Megszűnt a scanner saját generált HTML/JSON/CSV outputjának rekurzív visszaolvasása:
  a miniapp scan 10 perces timeout helyett 9 másodperc alatt, a framework 797 710 helyett
  5 083 endpointtal fejeződött be.
- `equals`, `contains`, `warn`, `valueOf`, config-client `basePath` és hasonló technikai
  hívások többé nem jelennek meg üzleti mezőmappingként.
- Az azonos nevű valódi DTO-copy (`source.id → target.id`) továbbra is lineage marad;
  nem kerül tévesen „nincs transzformáció” indokkal kizárásra.
- A BPMN kártyák olvasható méretűek, a diagram nem zsugorodik a teljes magas folyamat
  viewportba illesztése miatt.

### Removed

- Nem töröltünk forrásadatot, route-ot, nézetet, exportformátumot vagy repository-funkciót.
- A termék-facing lineage-ből 6 220 nem igazolt mapping-jelölt került ki; ezek nem
  elvesztek, hanem auditálható raw candidate-ként maradtak meg.

### Verification

- Tiszta miniapp scan: PASS, 9 s, 5 455 mapping, 4 182 endpoint.
- Tiszta framework scan: PASS, 48 s, 277 mapping, 5 083 endpoint; mapper scan: PASS,
  1 679 mapping, 2 301 endpoint.
- Teljes snapshot-generálás: PASS; 307 step, 27 rendszer, 203 OpenAPI operation,
  5 213 exportrekord, 1 004 / 7 224 igazolt/raw mapping.
- Unit/integration discovery: 53/53 PASS; dashboard self-test: 45/45 PASS.
- Élő master browser: v1.13.0, 13 navigációs gomb, oldal-overflow 0, detail drawer
  zárt→nyitott→collapse→restore PASS, konzolhiba 0.
- Élő portable HTML: package 1.2, hat KPI, 203 operation, 683 mező–payload link,
  origin-route, response-variáns és payload→mező deep link PASS, konzolhiba 0.

### Regression check

- Megmaradt 11 kategória, 21 WSI milestone, 611 config URL, 18 releváns Swagger,
  203 operation és a 45/45 kanonikus önellenőrzés.
- A master maradt az egyetlen főfelület; az igény szerinti detail panel és az összes
  alfunkció megmaradt.
- Excel és HTML ugyanazt a schema-2.2/package-1.2 modellt használja; raw orderérték,
  repository-/Swagger-forrás és credential továbbra sem kerül exportba.

### Known issues

- 3 581 / 5 213 mező originje és 3 175 mező típusa továbbra is explicit evidence gap;
  a rendszer ezeket nem tölti ki heurisztikus ténnyel.
- A forrás- és típuslefedettség nem minősített pontossági százalék; címkézett truth corpus
  hiányában csak evidence-coverage mérhető.
- Külső screen-reader audit, production deployment, runtime traffic validation és
  terhelésteszt NOT RUN; a státusz lokális `STATIC PASS`.

## 1.13.1 — 2026-08-10 — Premium UI/UX polish

### Miért

- A master dashboard minden funkciója működött, de a navigáció, a vezérlősávok és az
  adatpanelek vizuális súlya nem alkotott egységes enterprise termékélményt.
- A hordozható HTML export adatmodellje már bizonyíték-alapú volt, de a felületének
  ugyanazt a minőségi és hozzáférhetőségi rendszert kellett követnie, mint a masternek.
- A polish kör nem változtathatta meg a route-okat, az üzleti logikát, a snapshotot vagy
  az Excel/HTML export szerződését.

### Added

- Közös szemantikus surface-, action- és elevation-tokenek a master és exportfelületekhez.
- Billentyűzetes „Ugrás a munkaterületre” skip link a master dashboardon.
- Explicit `aria-pressed` állapot az összes alfunkciógombon, aktív állapot-szinkronizálás
  és fókusz-visszaadás a modal bezárásakor.
- Automatizált shell/premium marker, portable schema-verifier és accessibility contract
  regressziótesztek.

### Changed

- A master fejléc nyugodt, kétsoros, mélykék application shellé alakult; a nézetfülek és
  alfunkciók továbbra is külön sorban, nem zsugorodó vezérlőkként működnek.
- A keresők, filterek, KPI-kártyák, order category lista, process toolbar, diagram stage,
  zoom kontrollok, modalok és részletfelület egységesebb információs hierarchiát kaptak.
- A portable HTML export railje, topbarja, KPI-kártyái, táblái, payload-nézetei,
  lineage-útvonala és drawere ugyanarra a prémium vizuális nyelvre került.

### Fixed

- Megszűnt a Repository alfunkció indokolatlan állandó kiemelése; csak a ténylegesen nyitott
  eszköz kap aktív állapotot.
- Javult a fókuszláthatóság, a kis képernyős filterelrendezés és a számlálók tördelése.
- A portable ZIP ellenőrzője a tényleges `bpmn-lineage-export-package/1.2` sémát validálja,
  így a release gate nem vár elavult package-verziót.

### Removed

- Üzleti funkció, route, adatmező, exportoszlop vagy evidence nem került eltávolításra.

### Verification

- Python/Node syntax és `git diff --check`: PASS.
- Unit/integration discovery: 54/54 PASS, 48.222 s.
- Dashboard self-test: 45/45 PASS.
- Security, AI-honesty és commercial gate: PASS.
- Teljes workspace-regenerálás: 307 step, 27 rendszer, 18 releváns Swagger,
  203 operation, 5 213 exportmező, 1 004 / 7 224 igazolt/raw mapping.
- Valódi portable ZIP verifier: PASS; 5 213 mező, 8 285 rendszerrekord,
  1 468 payloadnézet, 683 mező–payload link, hash/offline/relationship integrity PASS.
- Élő master browser: öt fő nézet, step-detail open/collapse/restore, 13 eszköz,
  nulla 1280 px ütközés/oldal-overflow és nulla konzolhiba PASS.
- Élő portable browser: overview, API operation, request/response, mező-deep-link és drawer
  PASS; nulla konzolhiba.

### Regression check

- Megmaradt a kanonikus masterfelület, a lusta/összecsukható részletpanel, mind a 13
  navigációs eszköz, 11 kategória és 21 WSI milestone.
- Az Excel és HTML ugyanazt a schema-2.2/package-1.2 exportmodellt fogyasztja; credential,
  repository-/Swagger-forrás és nyers orderérték továbbra sincs a csomagban.
- A 1 632 / 5 213 origin- és 2 038 / 5 213 típuslefedettség evidence coverage, nem
  pontossági állítás; a gap-ek változatlanul fail-closed láthatók.

### Known issues

- Külső WCAG/screen-reader tanúsítás, production deployment, runtime telemetry-validáció,
  terhelés- és bundle-profiler mérés NOT RUN; a kiadás lokális `STATIC PASS`.

## 1.13.2 — 2026-08-11 — Premium command center visual system

### Miért

- A v1.13.1 funkcionalitása és regressziós kapui megfelelőek voltak, de a kétbetűs
  ikonbadge-ek, az egyenrangú navigációs zaj, a pasztelles BPMN-kártyák és a túl sok apró
  dekoratív jel továbbra is prototípusérzetet keltett.
- A cél nem egy új dashboard, hanem a kanonikus master és a portable export közös,
  Grafana/Dynatrace minőségi szintjét célzó enterprise komponensnyelve.

### Added

- Tizennégy külső dependency nélküli, egységes stroke-alapú inline SVG ikon a brandhez,
  öt főnézethez, nyolc alfunkcióhoz és a mobil navigációhoz.
- Portable exportoldali hatikonos navigáció, ugyanazzal a vizuális ritmussal.
- Új `PREMIUM COMMAND CENTER 1.13.2` és `PORTABLE COMMAND CENTER 1.13.2`
  contract marker és regresszióteszt.

### Changed

- A master shell három világos szintre tagolódik: brand + nézetek, elemző eszközök,
  majd query/filter kontrollok.
- Feszesebb lett a fejléc, a filter deck, a panelek, a category lista, a toolbar,
  a KPI-sor, a process stage, a modal és a footer vizuális ritmusa.
- A lila integration chipek nyugodt, adatközpontú semleges/blue állapotot kaptak.
- A BPMN step-kártyák pasztell tile helyett kontrasztos evidence objectként jelennek meg;
  happy/business/active állapotuk finom, szemantikus stroke-ot használ.
- A portable rail, appbar, metric grid, táblák, payloadlista és drawer ugyanennek a
  komponensrendszernek a sűrűbb offline változata.

### Fixed

- Megszűnt a kétbetűs pszeudoikonok vizuális zajossága és a brand „BL” placeholder-érzete.
- A friss export template betöltéséhez külön új szerverpéldány készült; a memóriában maradt
  v1.13.1 template-tel generált első QA artefakt elutasításra került.
- A végleges portable QA csomag a 36 alapértelmezett, de teljesen reprezentatív oszloppal
  készült; mind a 72 oszlop továbbra is kiválasztható a termék Export felületén.

### Removed

- Üzleti funkció, route, mező, mapping, exportformátum, payload- vagy evidence-kapcsolat
  nem került eltávolításra.

### Verification

- Teljes workspace-generálás: PASS; v1.13.2, 307 step, 27 rendszer, 611 config endpoint,
  18 releváns Swagger, 203 operation, 5 213 mező és 1 004 / 7 224 verified/raw mapping.
- Unit/integration discovery: 54/54 PASS, 45.922 s; dashboard self-test: 45/45 PASS.
- Python/Node syntax, `git diff --check`, security, AI-honesty és commercial gate: PASS.
- Valódi portable ZIP: 2 193 094 byte; verifier PASS, hash/offline/relationship/operation
  integrity PASS; 5 213 mező, 8 285 system row, 1 468 payloadnézet, 683 field link.
- Master browser: öt főnézet, 13 eszköz, detail open/collapse/restore, modal pressed-state és
  focus return PASS; 1600/1280/768/390 px body-overflow 0, desktop overlap 0.
- Portable browser: hat ikonos tab, overview, PATCH operation, nyolc variáns, nem üres
  strukturális payload, field drawer és háromállomásos lineage route PASS.
- Master és portable konzol warning/error: 0.

### Regression check

- A kanonikus master, lusta részletpanel, összes route és alfunkció megmaradt.
- Megmaradt 11 kategória, 21 WSI milestone és a fail-closed evidence policy.
- Excel/HTML schema-2.2/package-1.2 paritás, offline sidecar, hash manifest és raw-value/
  credential/source exclusion változatlan.

### Known issues

- A mind a 72 oszlopot tartalmazó QA ZIP elkészült, de a lokális alapértelmezett Python
  verifier kitömörítés közben memóriakorlátba ütközött; a termék alapértelmezett 36 oszlopos
  artefaktja teljesen verifikált. Ez nem adat- vagy exportfunkció-vesztés.
- Külső WCAG/screen-reader tanúsítás, production deployment, runtime telemetry és
  terhelésteszt NOT RUN; a státusz lokális `STATIC PASS`.

---

## 1.14.0 — Bizonyíték-kötött field truth és adatgazda-feloldás (2026-08-11)

### Miért

- A korábbi export az objektumútvonal normalizálása és a túl tág névegyezések miatt
  különböző mezőket is összevonhatott, ezért 430 típuskonfliktus és 425 összetett
  „feloldott” típus jelent meg.
- Java deklarációk, tesztkódok, konstansok, utility hívások, MDC-adatok és gyenge
  step-asszociációk mezőmozgásnak látszhattak, holott legfeljebb típus- vagy audit-evidence-ek.
- Az adatgazda, az origin és az érintett rendszerek csak akkor használhatók döntésre,
  ha a szerepük és a bizonyítékuk egyértelmű; névhasonlóság vagy „első rendszer” nem elég.

### Added

- Kontextuskötött OpenAPI/Java/példa profilfeloldás teljes objektumútvonallal, tömbhatár-
  megőrzéssel, integration/operation/category scope-pal és evidence confidence értékkel.
- Deklarált adattartomány: minimum, maximum, min/max hossz, min/max elemszám, enum,
  pattern, required/nullable, feloldási státusz, indok és confidence.
- Bizonyított technikai adatgazda, adatgazda-jelleg és státusz; ez explicit technikai
  provenance, nem szervezeti/governance ownership állítás.
- Teljes szerepkódolt rendszerhatás-lánc origin, enrichment, transformer, target és
  technical-data-owner szerepekkel; minden 1 001 exportált mezőhöz elkészült.
- Kandidátuslista és konfliktusstátusz a valóban heterogén típusokhoz; konfliktus esetén
  a feloldott típus üres és a confidence 0 marad.
- Auditált lineage-kizárási okok és darabszámok a snapshot metadata, UI és export számára.

### Changed

- Export schema 2.2 → 2.3; 104 választható oszlop, közös Excel/HTML csomagmodell.
- A rendszerazonosítás strict alias feloldást használ; ismeretlen token nem válhat
  legközelebbi ismert rendszerré vagy rendszertabbá.
- A setter célmezők üzleti névre normalizálódnak (`setFoo` → `foo`), a Cart2Order
  top-level útvonalai pedig a `ProductOrder_FVO` szerkezethez igazodnak.
- Az online dashboard és az offline HTML ugyanazokat a forrás-, adatgazda-, típus-,
  tartomány- és rendszerhatás-státuszokat jeleníti meg.

### Fixed

- Megszűnt a pontot, aláhúzást és tömbhatárt eltüntető field-key ütközés.
- Megszűnt az `UNSCOPED` vagy más rendszerből származó OpenAPI leaf/suffix találat
  automatikus átvétele.
- Megszűnt a Java modifier/annotation szöveg adattípusként való exportálása.
- Megszűnt a teszt-, konstans-, utility-, diagnosztikai-, Java member-declaration és
  bizonyítatlan szintetikus step-asszociáció üzleti mezőmozgássá emelése.
- Az `integer` megfigyelés kompatibilis a deklarált `number` típussal; a `date`/
  `date-time` specializáció elsőbbséget kap a hordozó `string` típussal szemben.

### Removed

- Üzleti route, nézet, exportformátum vagy bizonyított mapping nem került eltávolításra.
- A product-facing mezőmozgásból 42 943 nem üzleti/nem mozgási evidence-sor került ki:
  5 543 teszt, 2 441 konstans, 1 183 utility, 280 MDC/diagnosztika, 19 183 Java
  deklaráció és 14 313 gyenge szintetikus asszociáció. Az okok auditként megmaradnak;
  a deklarációk továbbra is használhatók típus-evidence-ként.

### Verification

- Teljes workspace-generálás: PASS, 70,9 s; v1.14.0, snapshot
  `2026-08-11T11:56:01Z`, 307 step, 27 rendszer, 611 config endpoint, 18/27 releváns
  Swagger, 203 operation és 1 004 / 7 224 verified/raw mapping.
- Export: 1 001 üzleti field row, 1 091 system row, 104 oszlop; 914/1 001 bizonyított
  origin és technikai adatgazda, 510 típus, 244 deklarált tartomány, 1 001 teljes
  rendszerhatás.
- Unit/integration discovery: 65/65 PASS, 35,005 s; célzott field-export teszt: 32/32
  PASS; dashboard self-test: 45/45 PASS.
- Python/Node syntax, `git diff --check`, security, AI-honesty és commercial gate: PASS.
- Valódi Excel+HTML ZIP: 1 620 751 byte; verifier PASS, 1 001 field row, 770 quality row,
  1 091 system row, 159 operation, 1 102 payload, 587 payload-field link, hash/offline/
  relationship/operation-granularity integrity PASS.
- Élő master és portable DOM: v1.14.0, 91% bizonyított adatgazda, 51% típus, 24%
  tartomány, 100% rendszerhatás és fail-closed magyarázat megjelenik.

### Regression check

- Megmaradt 11 order category, 21 WSI milestone, 307 step, 27 rendszer, 18 releváns
  Swagger és 1 004 igazolt mapping.
- Excel és HTML ugyanazt a schema-2.3 modellt használja; offline sidecar, SHA-256 manifest,
  credential/source/raw-order-value kizárás és package-1.2 kompatibilitás megmaradt.
- A hat valódi típuskonfliktus egyikénél sincs kiválasztott „nyertes” típus; a jelöltek
  külön mezőben és 0 confidence-szel jelennek meg.

### Known issues

- 87 mezőnél nincs elegendő origin/adatgazda evidence, 485 mezőnél nincs egyértelmű
  típus, 757 mezőnél nincs deklarált adattartomány. Ezek explicit GAP-ek, nem kitalált értékek.
- Hat mezőnél a jelenlegi inputok valódi heterogén típust mutatnak (integer/string,
  object/string vagy boolean/integer/string); emberi/API-szerződés döntésig CONFLICT maradnak.
- A technikai adatgazda statikus provenance, nem szervezeti governance owner; runtime
  forgalom, adatminőségi SLO és felelősi törzsadat nem áll rendelkezésre.
- A master Export gomb közvetlen IAB-kattintása vezérlési timeout miatt NOT RUN; a tényleges
  HTTP export API-val készített ZIP, verifier és az élő portable HTML ellenőrzése PASS.
- Külső WCAG/screen-reader tanúsítás, production deployment, runtime telemetry és
  terhelésteszt NOT RUN; a státusz lokális `STATIC PASS`.

---

## 1.15.0 — Exportoszlop-szótár és bizonyított response-origin helyreállítás (2026-08-11)

### Miért

- A v1.14.0 helyesen zárta ki a Java deklarációkat az üzleti adatmozgásból, de a
  product-facing origin modellt nem pótolta elég széles response-evidence réteggel.
  Emiatt az Export origin facetje két rendszerre, Cart2Orderre és EPC-re szűkült,
  miközben a kód SOM, Customer Orchestrator, Product/Resource/SAP Inventory és más
  adapterek response mezőit is ténylegesen kiolvassa.
- A 104 választható exportoszlop technikai neve önmagában nem mondta el, hogy az
  oszlop milyen állítást tesz, milyen evidence-et hordoz és hogyan értelmezendő.
- A hordozható csomag redundánsan tárolt kontextus- és payload-sablon adatokat, ezért
  a nagy export ellenőrzése alacsony memóriakeret mellett meghiúsulhatott.

### Added

- Közös, verziózott többmondatos leírás mind a 104 exportoszlophoz; hiányzó leírás
  importkor fail-fast hibát ad.
- Dashboard hover- és billentyűzetfókusz-súgó az oszlopválasztóban és a kiválasztott
  sorrendlistában, látható `aria-live` magyarázó panellel.
- Formázott `Oszlop-szótár` Excel-lap sorrend, csoport, felirat, technikai kulcs és
  cél/adattartalom oszlopokkal.
- Hordozható HTML `Oszlop-szótár` nézet és fókuszálható táblafejléc-súgók.
- Aktuális production Java operationId-hívások és tényleges response getter/member
  olvasások indexe; ezek kizárólag az ugyanahhoz a rendszerhez kötött OpenAPI 2xx
  terminális mezőkkel együtt hozhatnak létre response-origint.
- Focused regresszióteszt SOM `createServiceOrder` 201 response-ra és más rendszerből
  származó, azonos levélnevű mapping kereszt-szivárgásának tiltására.

### Changed

- Export field schema 2.3 → 2.4; a portable package schema kompatibilisen 1.2 maradt.
- Response-origin mezők operation- és response-névtérben kapnak identitást, és
  `EXTERNAL_RESPONSE_ORIGIN` technikai adatgazda-jelleggel jelennek meg.
- A teljes OpenAPI response contract továbbra is elérhető a payload explorerben, de
  field lineage-be csak a production adapter által ténylegesen olvasott mező kerül.
- A hordozható HTML a strukturális JSON-sablont a mezőcontractból helyben építi fel;
  a csomag nem tárolja redundánsan minden payload mellett.
- A mapping-propagáció category+leaf indexet használ; response forrás csak azonos
  rendszerkontextusú, egyértelmű mappingen terjedhet tovább.

### Fixed

- Az Export origin facet ismét 10 bizonyított rendszerből választható; a SOM,
  Customer Orchestrator / BAN, Product Inventory, Resource Inventory, Agreement-
  rendszerek, SAP Inventory és 2Connect Order nem vesznek el.
- A rendszer tulajdonlását nem következtetjük belső POM package-névből, miután az
  integration már egzakt adapter-/operation-bizonyítékkal feloldható.
- A nagy BOTH csomag redundanciája csökkent; a portable verifier memóriahiba nélkül
  ellenőrzi a teljes 5 558 soros artefaktot.

### Removed

- Üzleti route, nézet, oszlop, exportformátum, Swagger payloadmező vagy igazolt mapping
  nem került eltávolításra.
- A portable JSON-ból csak a kiválasztott oszlopokkal azonos `_context` másolatok és
  a determinisztikusan újraépíthető payload template másolatok kerültek ki.

### Verification

- Teljes workspace-generálás: PASS, 79,2 s; snapshot `2026-08-11T16:35:12Z`,
  307 step, 11 category, 21 WSI milestone, 27 rendszer, 611 config endpoint,
  18/27 releváns Swagger és 203 operation.
- Export index: 5 558 field row, 5 648 system row, 104/104 leírt oszlop,
  5 471 feloldott origin/adatgazda és 87 explicit evidence gap.
- Response evidence: 4 557 ténylegesen használt 2xx source fact, 6 803 evidence link,
  14 636 payload-explorer contractmező és 9 response-origin rendszer.
- Origin facet: 10 rendszer, köztük SOM, Customer Orchestrator / BAN, Product Inventory,
  Resource Inventory, SAP Inventory, Agreement-rendszerek, 2Connect Order, Cart2Order, EPC.
- Unit/integration discovery: 67/67 PASS; focused export suite: 34/34 PASS;
  dashboard self-test: 45/45 PASS; Python/Node syntax: PASS.
- Security, AI-honesty, commercial és teljes release gate: PASS; végső döntés
  `STATIC_PASS`; `git diff --check`: PASS.
- Valódi Excel+HTML ZIP: 4 316 396 byte; portable verifier teljes PASS, SHA-256,
  offline asset, relation és operation integrity PASS; 5 558 field, 4 979 quality,
  5 648 system row, 181 operation, 1 262 payload és 725 payload-field link.
- Artifact-tool Excel QA: 23 lap renderelve, 0 képlethiba, 54/54 Excel–HTML
  oszlopparitás; az `Oszlop-szótár` vizuálisan ellenőrizve.

### Regression check

- Megmaradt 1 004 igazolt / 7 224 nyers / 6 220 elutasított mapping.
- A 42 943 non-production/non-movement kizárás és a 87 origin GAP nem lazult.
- Sem 4xx/5xx error schema, sem olvasatlan Swagger response mező, sem más rendszer
  azonos nevű levélmezője nem válhat response-originné.
- Excel és HTML ugyanazt az 1.2 package-et, kiválasztott oszlopokat és leírásokat kapja;
  raw orderérték, kód, Swagger dokumentum és credential továbbra sem exportálható.

### Known issues

- A 87 origin/adatgazda GAP, 493 típus-GAP és 30 típuskonfliktus szándékosan nincs
  kitalált értékkel kitöltve; a domain csak 616 mezőnél feloldott.
- A statikus response-origin nem runtime forgalmi bizonyíték és nem szervezeti owner.
- A közvetlen in-app browser QA a helyi URL browser-policy tiltása miatt NOT RUN;
  a HTTP API, health, source/DOM contract, valódi ZIP, portable verifier és renderelt
  Excel QA PASS. Külső WCAG-certifikáció, production runtime és load test NOT RUN.
- A 52 953 033 byte-os kitömörített sidecar alacsony memóriás verifier-futtatásakor a
  179 MB-os dashboard-indexet cache-elő export-szervert előbb le kell állítani; a
  szerver nélküli izolált verifier reprodukálhatóan PASS, ez nem csomagintegritási hiba.

---

## 1.16.0 — Többforrású truth convergence és bizonyítási workbench (2026-08-12)

### Miért

- Az orderminták, OpenAPI-sémák, production Java-kód, BPMN és rendszer-lineage külön-külön
  értékes evidence-et adtak, de a korábbi resolver nem mindenhol őrizte meg az irányt,
  HTTP response-státuszt, schema-kompozíciót és az evidence saját forráscsaládját.
- A felhasználói cél nem egy „legvalószínűbb” mezőkatalógus, hanem olyan auditálható
  igazságmodell, amely bizonyított tényt, valódi konfliktust és bizonyítékhiányt nem mos össze.
- A statikus inputokból minden jövőbeli runtime payload abszolút igazsága nem tanúsítható;
  ezért a terméknek fail-closed módon kell megmutatnia a snapshot bizonyítási határát és
  a hiányzó autoritatív evidence megszerzéséhez szükséges következő lépést.

### Added

- Schema 2.5 `truth_status`, `truth_confidence`, `truth_evidence_families`,
  `truth_assertion`, `truth_conflicts`, `truth_gaps`, `truth_required_action` és
  `truth_scope` mezők, origin + technikai owner + típus + domain + rendszerhatás közös
  konvergenciájával.
- `PROVEN_MULTI_SOURCE_CONSENSUS`, `PROVEN_CURRENT_STATIC_SNAPSHOT`,
  `PARTIAL_STATIC_EVIDENCE_GAP` és `STATIC_EVIDENCE_CONFLICT` fail-closed állapotmodell.
- Orderminta-dokumentumlefedettség, null-előfordulás és egzakt megfigyelési státusz; a
  21 beadott orderből 622 value-free profil és 35 626 strukturális megfigyelés készül.
- Forrásonként külön típusállítás, evidence authority lista és OpenAPI `oneOf`/`anyOf`
  deklarált uniókezelés.
- Dashboard truth-státusz drill-down facet; a 10 bizonyított origin rendszer golden
  halmaza továbbra is dinamikusan az aktuális exportrekordokból épül.
- Excel truth-mutatók, truth-színezés, százalék- és darabszámformázás; portable HTML
  Truth convergence health, gap/conflict workbench és mezőszintű truth drawer.
- `tools/verify_truth_convergence.py`: 21 order, 10 origin, raw-value kizárás,
  counter-integritás, request/response izoláció és orderlefedettség fail-closed kapuja.
- `tools/export_qa_artifact.mjs`: a valódi export API determinisztikus QA-kliense.

### Changed

- A típusevidence kiválasztása payload-irány-, operation-, response-státusz- és
  schema-kompozíció-kötött; a legjobb OpenAPI contract mellett az egzakt order- és
  implementációs megfigyelés is veszteségmentesen megmarad.
- A sikeres response mezőtruth nem fogyaszthat request vagy 4xx/5xx schema-evidence-et.
- Az orderminta csak egzakt strukturális pathon kapcsolható; globális vagy suffix-alapú
  idegen DTO-találat többé nem része a típusfeloldásnak.
- Az Excel/HTML közös exportmodell 104-ről 119 leírt oszlopra bővült, új
  `Igazságkonvergencia` és order-evidence mezőkkel.
- A portable quality nézet egyszerű hibajegyzékből bizonyítási workbenchné vált; minden
  réshez vagy konfliktushoz konkrét következő lépést mutat.
- A nagy standalone HTML atomikus publikálása Windows olvasói/antivírus lock esetén rövid,
  korlátozott újrapróbálást használ.
- Az XLSX–HTML verifier a változó összefoglaló-layoutot fejléc alapján, több inspektált
  régióból ellenőrzi, nem törékeny fix cellapozícióból.

### Fixed

- Megszűnt a Product Inventory `status` request/response sémáinak összemosása.
- Megszűnt az egzakt order evidence eldobása, amikor kontextuskötött OpenAPI is létezett.
- Megszűnt az order-example suffix/global-leaf átszivárgása eltérő DTO-kba.
- A valós, több orderben megfigyelt polimorf típus unióként jelenik meg, nem hamis
  deklarációs konfliktusként.
- Az OpenAPI `oneOf`/`anyOf` típus- és enumágai deklarált alternatívaként konvergálnak.
- A forrásonkénti típusassertion többé nem kapja meg más authority megfigyeléseit.
- A két valódi típusütközésnél nincs automatikus „nyertes”: a jelöltek, orderlefedettség,
  evidence és feloldási teendő külön mezőben marad.

### Removed

- Route, master dashboard alfunkció, exportformátum, origin rendszer, payload vagy
  bizonyított mapping nem került eltávolításra.
- Csak a bizonyítatlan kereszt-DTO orderillesztés, request/error-response átszivárgás és
  forráscsaládok közötti hamis assertion került ki a truth-feloldásból.

### Verification

- Teljes workspace-generálás: PASS; v1.16.0, snapshot `2026-08-12T11:22:01Z`,
  307 step, 18 releváns Swagger, 203 operation, 21 order, 5 558 field row,
  5 648 system row, 119 exportoszlop és 1 004 / 7 224 igazolt/nyers mapping.
- Truth convergence gate: PASS; 446 multi-source konszenzus, 5 110 explicit evidence-gap,
  2 valódi konfliktus, 0 sikeres response/request leakage és 10 origin rendszer.
- Python/Node syntax: PASS; unit/integration discovery: 73/73 PASS.
- Valódi Excel+HTML ZIP: 5 242 304 byte; 5 558 mező, 5 112 minőségi sor,
  5 648 rendszersor, 181 operation, 1 262 payload és 725 payload-field link; portable
  hash/offline/relation/operation/truth integrity PASS.
- Portable HTML élő browser QA: áttekintő, Truth workbench, oszlopsúgók és mező drawer
  PASS; nyers orderérték, forráskód, Swagger-dokumentum és credential továbbra sincs a csomagban.
- Dashboard self-test: 45/45 PASS; `release/gate_runner.py`: minden végrehajtható kapu
  PASS, döntés `STATIC_PASS`; security, AI-honesty és commercial gate: PASS.
- XLSX–HTML verifier: PASS; 23/23 munkalap renderelve, 0 képlethiba, 5 558 / 5 112
  mező- és quality-sor, valamint 62/62 kiválasztott oszlop paritása igazolt.

### Regression check

- Megmaradt mind a 10 bizonyított origin: 2Connect Order, Agreement Management,
  Agreement Orchestrator / Document Generation, Cart2Order, Customer Orchestrator / BAN,
  EPC / Product Catalog, Product Inventory, Resource Inventory, SAP Inventory és SOM.
- Request/request, 2xx/2xx, 4xx/5xx, `oneOf`/`anyOf` és exact order path elkülönítése
  automatizált fixture-ökkel védett.
- Excel és portable HTML ugyanazt a szűrt package-1.2 adatkészletet, 62 kiválasztott
  QA-oszlopot, truth-kontextust és oszlopleírásokat fogyasztja.
- A 45 legacy self-test elvárása, a repository/Swagger/raw-value/credential kizárás és
  a 10-origin golden set nem lazult.

### Known issues

- 5 110 mező legalább egy truth-dimenziójánál nincs elegendő autoritatív static evidence;
  ez nem adatvesztés, hanem névvel és következő bizonyítási lépéssel publikált rés.
- Két valódi inputütközés marad: `productOrderItem[].externalIdentifier[].id` és
  `productOrderItem[].productOffering.version`. Feloldásukhoz a szerződés/példa owner
  döntése szükséges; a rendszer nem írja felül önkényesen sem az OpenAPI-t, sem a 21 ordert.
- A `CURRENT_STATIC_MULTI_SOURCE_SNAPSHOT_NOT_RUNTIME_CERTAINTY` scope nem production
  telemetria, runtime schema registry vagy szervezeti governance-owner tanúsítás.
- Külső WCAG/screen-reader tanúsítás, production deployment és terhelésteszt NOT RUN;
  az átadott minősítés lokális, reprodukálható `STATIC_PASS` lehet.

---

## 1.17.0 — Vezetői döntéstámogató Excel/HTML export (2026-08-20)

### Miért

A portable HTML export technikailag részletes volt, de vezetőként lassan lehetett
felismerni, hol kell dönteni. A kezdőoldalnak a nyitott evidence-konfliktusokat,
bizonyítási hiányokat, rendszer- és order-category kitettséget kellett előre hoznia,
miközben a mező-, step-, rendszer- és payload részleteknek egy kattintásra elérhetőnek
kellett maradniuk.

### Added

- Vezetői minősítés, döntési sor, coverage és bizonyítási határ a portable kezdőlapon.
- Konfliktuslista és rendszer-/order-category kitettségi ranglista.
- Kattintható mező-, rendszer-, quality- és payload-drill-down.
- Azonos logikájú vezetői Excel összefoglaló.

### Changed

- A portable alapnézet technikai inventory helyett döntési sorrenddel indul.
- A technikai adat megmaradt a dedikált mező-, rendszer-, step-, quality-, dictionary-
  és payload nézetekben.
- A vezetői aggregáció kizárólag az aktuális, szűrt package 1.2 adatát használja.

### Fixed

- A két nyitott konfliktus nem marad több ezer sor között elrejtve.
- A vezető közvetlenül eljut a kockázati KPI-tól az érintett evidence-rekordhoz.

### Removed

- Route, exportmód, mező, rendszer, payload vagy evidence nem került eltávolításra.

### Verification

- Python/Node syntax és célzott exportcontract: PASS.
- Tényleges portable browser QA: executive overview, conflict és system drawer PASS.
- A v1.18.0 végső artefaktban újraverifikálva: 23/23 Excel lap, 0 formula error,
  közös Excel–HTML package parity PASS.

### Regression check

- Package schema 1.2 és offline sidecar/manifest szerződés változatlan.
- Raw ordervalue, repository-/Swagger-forrás és credential nincs az exportban.
- A statikus scope nem lett runtime PASS-ként átnevezve.

### Known issues

- A v1.17 executive sorrend truth státuszra épült; a többdimenziós forrás-/adatminőség
  és a hard-capelt P0–P5 prioritás a v1.18.0 körben készült el.

---

## 1.18.0 — Evidence reliability, biztonságos launcher és rekonstrukciós kézikönyv (2026-08-20)

### Miért

A truth convergence őszintén publikálta a hiányokat, de nem rangsorolta külön a source,
type, domain, system-impact és sample corroboration minőségét. Erős részpontszám
elméletileg elfedhetett volna kritikus provenance-hiányt. Emellett a hosszú életű export
szerver régi portable template-et tarthatott memóriában, és nem volt egyetlen, teljes,
kódszintű újraépítési kézikönyv.

### Added

- Export schema 2.6 és 137 közös leírással rendelkező oszlop.
- `source_quality_score`, `data_quality_score`, `type_quality_score`,
  `domain_quality_score`, `system_impact_quality_score`,
  `runtime_corroboration_score`, `evidence_diversity_score` és
  `evidence_reliability_score`.
- P0–P5 quality priority, hard cap, failure mode, required action és döntéstámogató scope.
- Source fact/family/path darabszám és családlista.
- Portable reliability cockpit, P0–P4 backlog és dimenziópontszámok.
- Excel source/data quality KPI és prioritásos Adatminőség lap.
- `system_reconstruction_documentation/`: tíz fájlból álló termék-, architektúra-,
  truth-, UX-, export-, security-, release-, runbook- és AI-control dokumentáció.
- Truth verifier hard-cap ellenőrzés és P0–P4 exact-set regresszió.

### Changed

- A quality backlog most pontosan minden P0–P4 rekordot tartalmaz; P5 nem javítási sor.
- A master compound field search reliability/source/data quality kontextust is mutat.
- Excel, HTML és package ugyanazokat a score-okat, kapukat és teendőket fogyasztja.
- A PowerShell launcher port owner command line-t, health verziót és friss PID-t ellenőriz.
- `.runtime/` géplokális állapot Git-ignore alá került.

### Fixed

- 458 P4 rekordból egyik sem marad ki a kattintható quality drill-downból.
- P0 konfliktus reliability maximum 19; P1 source gap maximum 39.
- A launcher nem fogadja el egy régi szerver health válaszát friss indításként.
- Idegen port owner automatikus leállítása tiltott.

### Removed

- Üzleti route, view, exportmód, mező, origin rendszer, mapping vagy payload nem került
  eltávolításra.
- Csak a hiányos quality backlog-szűrés és a stale health elfogadása szűnt meg.

### Verification

- Célzott field/export unit: 37/37 PASS.
- Teljes generátor: PASS; 307 step, 18/27 releváns Swagger, 203 operation, 21 order,
  35 626 value-free observation, 5 558 field, 5 648 system, 137 column,
  1 004 / 7 224 verified/raw mapping.
- Truth convergence: PASS; 10 origin rendszer; 446 konszenzus, 5 110 gap, 2 konfliktus;
  P0=2, P1=87, P2=483, P3=4 337, P4=458, P5=191.
- Végleges ZIP: 6 128 472 byte; 5 558 field, 5 367 quality, 5 648 system row,
  181 operation, 1 262 payload, 725 payload-field link; manifest hash, offline asset,
  relationship, operation és truth integrity PASS.
- Excel QA: 23/23 lap renderelve és vizuálisan ellenőrizve, 0 formula error,
  5 558 / 5 367 / 69 field-quality-column HTML parity PASS.
- Teljes unit discovery: 75/75 PASS; product truth self-test: 45/45 PASS.
- Release gate: minden product-truth, lineage, reliability, UX-contract, security,
  AI-honesty és commercial kapu PASS; döntés `STATIC_PASS` lokális statikus scope-pal.

### Regression check

- Mind a 10 bizonyított origin rendszer megmaradt; a lista nem hardcoded UI-adat.
- A két valódi konfliktus és 87 provenance gap nem kapott kitalált nyertest.
- Raw ordervalue 0; source document és credential nem exportálható.
- Package 1.2, portable offline működés és Excel/HTML közös modell változatlan.
- A rendszer-rekonstrukciós dokumentáció minden új fő szerződés karbantartási triggerét
  külön rögzíti.

### Known issues

- A két P0 konfliktus és 87 P1 provenance gap autoritatív contract-/owner-evidence-et
  igényel; statikus elemzés nem oldhatja fel önkényesen.
- A 137 oszlop × minden rendszerlap szélsőséges XLSX kombináció 6 GB Node heap mellett
  megszakadhat; a 69 alapértelmezett oszlop × 16 rendszerlap végigverifikált PASS.
- A quality score nem production DQ SLA, a truth nem runtime packet capture.
- Külső WCAG/screen-reader tanúsítás és production load test NOT RUN.

## 1.19.0 — Evidence contract, export capacity és release-hardening (2026-08-20)

### Mi változott és miért

A megbízhatóság további növeléséhez nem volt elég a mezősorokon belül felsorolni az
evidence-et: géppel is bizonyíthatóan szét kellett választani a megfigyelt factet, a
teljes elemzési kontextust és a publikálható truth claimet. Erre azért volt szükség,
hogy azonos mezőnevű, de eltérő DTO/operation/direction/status állítások ne olvadjanak
össze, és konfliktusban soha ne jelenjen meg kitalált nyertes.

### Added

- Field schema 2.7: stabil `claim_id`, `canonical_context_id`, `conflict_set_id` és
  `evidence_fact_count`; összesen 141 dokumentált választható oszlop.
- 5 558 kanonikus context, 5 558 truth claim és 22 403 külön evidence fact.
- Fail-closed `ABSTAINED_CONFLICT`/`ABSTAINED_GAP` claim; abstain esetén az object üres.
- Excel `Truth claim-ek` és `Evidence factek` auditlap; portable `Evidence lánc` nézet.
- Package fingerprint, fact/claim/context referenciaintegritás és raw-value marker.
- Loopback API Host/Origin/content-type/body-size/path-traversal executable security gate.
- Workbook capacity gate és memóriahatékony, 25 releváns oszlopos rendszerlap-vetület.
- Snapshot schema 1.1 stabil input fingerprinttel, normalizált manifest hash-sel,
  tool/script/config hash-sel és ingestion diagnosztikával.
- Release evidence schema 1.1 exact command/cwd/time/duration/exit/timeout/artifact hash adatokkal.
- Evidence contract ADR, v1.18 baseline és hét improvement prompt közös végrehajtási riportja.

### Fixed

- A fact, candidate és resolved truth korábbi összemoshatósága megszűnt.
- Az abstain claim többé nem hordoz feloldottnak látszó jelölt értéket.
- A 16 rendszerlapos mindkét-formátumos export nem omlasztja össze OOM-mal a Node
  folyamatot; túl nagy kérés kontrollált, cselekvésorientált 507 hibát kap.
- Hibás Host/Origin/type/body/path kérés nem jut el export vagy refresh művelethez.
- A release gate timeout vagy NOT_RUN állapotot nem minősíthet PASS-nak.
- A release QA keresőteszt többé nem írja felül a tracked `search/index.json` fixture-t;
  az ideiglenes index a generált `_lineage_output/qa/` könyvtárba kerül.

### Reprodukálható eredmény

- Snapshot `snapshot-14a65a88d2a3abf6`; input fingerprint
  `14a65a88d2a3abf6f0064cf07a8bc7fbd21177194a1308aa9b7141516b783530`.
- 307 step, 18 releváns Swagger, 21 order, 35 626 értékmentes order observation.
- 5 558 field; 10 origin; 446 konszenzus, 5 110 gap, 2 konfliktus.
- P0/P1/P2/P3/P4/P5: 2/87/483/4 337/458/191; a két P0 nem kapott kitalált nyertest.
- Mindkét-formátumos QA ZIP: 5 558 field, 69 közös oszlop, 16 rendszerbontás.
- Excel: 25/25 lap importált és renderelt, 0 formula error; HTML/Excel paritás PASS.

### Ellenőrzések

- Python compile és Node syntax: PASS.
- Unit/contract: 79/79 PASS.
- Legacy dashboard self-test: 45/45 PASS.
- Truth convergence és hard-cap invariánsok: PASS.
- Portable package/fingerprint/reference/offline/parity verifier: PASS.
- Local HTTP security: 6/6 PASS.
- Külső WCAG, production runtime traffic és production load test: NOT RUN.

### Regresszió és ismert korlát

- Mind a 10 bizonyított origin rendszer megmaradt; a lista nem hardcoded UI-adat.
- Raw ordervalue 0; credential, repository- és Swagger-forrás nem kerül exportba.
- Package schema 1.2 változatlan; a field schema minor bump 2.7.
- Két P0 típuskonfliktus és 87 P1 provenance gap autoritatív contract-owner vagy
  runtime evidence nélkül nem oldható fel becsületesen.

## 1.20.0 — Szerződés–minta konformitás és provenance precision (2026-08-21)

### Mi változott és miért

A v1.19.0 két P0 sorát a rendszer típusdeklarációs konfliktusként mutatta, noha az
OpenAPI contract mindkét mezőnél egyetlen, egyértelmű `string` típust deklarált, és az
eltérő `integer` csak request/example megfigyelésből érkezett. A feloldott contract-típus
eltüntetése ezért információvesztést okozott. Emellett a 87 feloldatlan origin sorhoz nem
volt látható, hogy mely rendszerek és mely evidence-ek vizsgálandók következőként, valamint
a snapshot fingerprint egy inputfa alá véletlenül generált outputot is befogadhatott.

### Added

- `sample_contract_conformance_status` és `sample_contract_nonconforming_types` mezők a
  dashboard, Excel és portable HTML közös field schema 2.8 szerződésében.
- `source_provenance_candidate_systems` és `source_provenance_candidate_basis`: a
  feloldatlan source sorokhoz auditálható jelöltlista és evidence-alapú vizsgálati nyom,
  anélkül hogy bármely jelöltet originként publikálná a rendszer.
- `sample_contract_nonconformance_rows` metadata és portable verifier-metrika.
- Célzott unit teszt a deklarált contract-típus megőrzésére és a mintaeltérés P0
  besorolására; snapshot-regresszióteszt a beágyazott generált outputok kizárására.
- v1.20.0 truth report és teljes Excel/HTML QA release-csomag.

### Changed

- A minta–contract eltérés státusza `OBSERVED_VALUE_SCHEMA_NONCONFORMANCE`; a deklarált
  `string` típus megmarad, az eltérő `integer` külön auditmezőbe kerül.
- Az ilyen sorok truth státusza továbbra is fail-closed
  `PARTIAL_STATIC_EVIDENCE_GAP`, kapuja `BLOCKED_SAMPLE_CONTRACT_NONCONFORMANCE`,
  prioritása P0, reliability maximuma 19.
- A választható exportoszlopok száma 141-ről 145-re, az alapértelmezett közös készlet
  69-ről 72-re nőtt; minden új oszlop többmondatos közös helper-leírást kapott.
- A quality backlog mind a dashboard API-ban, mind Excelben és portable HTML-ben
  determinisztikusan P0 → P5 sorrendet használ.
- A vezetői KPI megnevezése „P0 szerződés / minta”, hogy ne állítson hamis
  szerződés–szerződés konfliktust.
- A snapshot builder az inputgyökerek bármely szintjén kizárja a
  `_lineage_output`, `_process_lineage_output` és `_bpmn_process_output` fákat.

### Fixed

- A két P0 mezőnél többé nem törlődik a bizonyított `string` contract-típus.
- Az OpenAPI/example integer megfigyelés nem válik második autoritatív típusdeklarációvá.
- Mind a 87 P1 provenance gaphez megvan a jelölt rendszer és a jelölést alátámasztó
  audit evidence; egyik sem kap kitalált origin nyertest.
- A system-impact backlog kulcsnormalizálása nem veszti el az érintett rekordokat.
- Az export quality nézet első sorai ténylegesen a két P0 tétel, a felhasználói
  mezősorrend nem írja felül a javítási prioritást.
- A release snapshotot nem szennyezheti egy input repository alatt maradt generált output.

### Removed

- Üzleti route, nézet, mezőrekord, origin rendszer, mapping, payload vagy exportmód nem
  került eltávolításra.
- Csak a minta-megfigyelés deklarációként kezelését és a generált output snapshot-inputként
  elfogadását szüntettük meg.

### Verification

- Teljes unit/integration discovery: **81/81 PASS** a snapshot-guard hozzáadása után.
- Product truth self-test: **45/45 PASS**.
- Truth convergence: **PASS**; schema 2.8, 5 558 claim/context, 22 403 fact,
  10 origin rendszer, 446 consensus, 5 112 gap, 0 deklarációs konfliktus,
  2 minta–contract nonconformance.
- Quality: P0/P1/P2/P3/P4/P5 = **2/87/483/4 337/458/191**; a két P0 score 19.
- Portable package verifier: **PASS**; 5 558 field, 5 367 quality, 5 648 system row,
  16 rendszernézet, 181 operation, 1 262 payload, 725 field-link, 3/3 hash.
- Workbook QA: **25/25 lap**, 0 formula error; 5 558 / 5 367 / 72 field-quality-column parity.
- Loopback HTTP security: **6/6 PASS**; release pipeline: **7/7 PASS / STATIC_PASS**.
- Snapshot `snapshot-eb45e8f098156fc3`: 3 182 elfogadott input, 0 ingestion hiba,
  dashboard/tool contract verzió 1.20.0.

### Regression check

- Mind a 10 bizonyított origin rendszer megmaradt; az origin lista továbbra sem hardcoded.
- Raw orderérték 0; credential, repository-, BPMN- és Swagger-forrás nem kerül exportba.
- Package schema 1.2 és manifest schema 1.0 kompatibilis maradt; csak a field schema
  emelkedett 2.8-ra.
- A 87 P1 sor unresolved maradt, de javíthatóvá vált; jelöltjeik nem publikált truth értékek.
- A beágyazott generált output könyvtár megmaradt a lemezen, de sem scanner-, sem snapshot-
  inputként nem vehető figyelembe.

### Known issues

- A két P0 eltérés tényleges input-konformitási probléma: feloldásához az example/order
  előállítójának vagy az OpenAPI contractnak autoritatív korrekciója szükséges.
- A 87 P1 origin/owner hiányhoz továbbra is egzakt producer/read/mapping evidence kell;
  a candidate audit csak célzott következő lépés, nem bizonyítás.
- A statikus snapshot nem production packet capture vagy szervezeti owner-tanúsítás.
- Külső WCAG/screen-reader audit és production load teszt NOT RUN.

---

## 1.21.0 — FQCN mapping identity és teljes export megbízhatóság (2026-08-22)

### Mi változott és miért

A Java scanner korábban 5 011 stephez kötött builder-hívást globális `builder.*`
identitykbe vont össze. Így eltérő DTO-k azonos membernevei közös lifecycle-ba
kerülhettek, és a source DTO deklarációja a target adattípusába is átszivároghatott.
A teljes audit workbook emellett ugyanazt a formázást minden adatcellára külön
materializálta, ezért a 23 ezer feletti evidence factet tartalmazó export 4,8 GB körül
heap OOM-mal megszakadt. Mindkét hibát adat- és funkcióvesztés nélkül javítottuk.

### Added

- Explicit import/FQCN, parameter, multiline method, local declaration, `var = new`,
  `Type.builder()` és pattern-variable Java type resolution.
- Metódushatókörű fallback az ismeretlen source változókhoz; ismeretlen fluent target
  fail-closed elutasítása.
- `fqcn_scoped_field_identity_rows`, `global_builder_field_identity_rows` és
  `method_scoped_java_identity_rows` audit metadata.
- Öt scanner-unit teszt és target-only type/workbook-memory regressziós kontraktus.
- v1.21.0 versioning pár, ADR és részletes rekonstrukciós implementation report.

### Changed

- A Java mapping object identity receiver-változónév helyett deklarált/konstruált DTO,
  lehetőség szerint teljes FQCN.
- A source és target külön type-object lifecycle-t használ; same-name target mező nem
  örököl source DTO típusdeklarációt.
- A field schema 2.8-ról 2.9-re emelkedett; package 1.2 és manifest 1.0 változatlan.
- A workbook oszlop-/sor-property formázást használ redundáns dense style matrix helyett.

### Fixed

- Globális `builder.*` cross-DTO mezőösszemosás: 53 → **0** identity.
- Java utility/collection/control-flow hívások és duplikált setter/fluent mappingzaj.
- FQCN-azonos DTO member és OpenAPI suffix illesztés kontextusvesztése.
- Teljes 72 oszlopos, per-system Excel+HTML export heap OOM-ja.

### Verification

- Unit/integration discovery: **88/88 PASS**; product truth: **45/45 PASS**.
- Truth convergence: **PASS**; schema 2.9, 5 570 claim/context, 23 869 fact,
  10 origin, 0 declaration conflict, 2 sample–contract nonconformance.
- Quality P0/P1/P2/P3/P4/P5: **2/100/481/4 222/574/191**.
- Portable ZIP: **PASS**; 5 570 field, 5 379 quality, 5 654 system row,
  17 rendszernézet, 181 operation, 1 262 payload, 801 link, 3/3 hash.
- Workbook: **26/26 lap**, 0 formula error; 5 570/5 379/72 parity PASS.
- Security és AI honesty gate: **PASS**.
- Release pipeline: **7/7 PASS**, döntés `STATIC_PASS`;
  snapshot `snapshot-21a9b2e96f745b61`, 3 182 input, 0 ingestion hiba.

### Regression check

- Mind a 10 bizonyított origin megmaradt; globális builder identity és type conflict 0.
- A P1 85-ről 100-ra nőtt, mert a hamisan összevont DTO-mezők szétváltak. Ez 15
  korábban rejtett gap explicit megjelenése, nem origin-regresszió vagy adatvesztés.
- A két P0 változatlan külső contract/example eltérés; új P0 nem keletkezett.
- Raw orderérték, credential, repository-, Swagger- és BPMN-forrás nincs az exportban.

### Known issues

- A két P0 autoritatív inputkorrekciót, a 100 P1 egzakt producer/read/mapping evidence-et igényel.
- A statikus pass nem runtime packet capture vagy szervezeti owner-tanúsítás.
- Külső WCAG/screen-reader és production load teszt NOT RUN.

---

## 1.20.1 — Array-elem mapping provenance és mezőszintű example-evidence (2026-08-21)

### Mi változott és miért

A v1.20.0 P1 auditjában két célmező forrása statikusan bizonyítható volt, de a Java
mapper egyetlen DTO-elemet (`productOrderItem.id`, `consent.name`), az OpenAPI/order
payload pedig ugyanazt az elemet tömbútvonallal (`productOrderItem[].id`,
`consent[].name`) azonosította. A resolver ezt a strukturális határt korábban csak a
többértelmű leaf-fallback után vizsgálhatta, ezért helyesen abstainelt, de két valódi
mapping-lánc unresolved maradt. Az OpenAPI source participant mezői emellett minden
résztvevő-evidence útvonalát közösen örökölték, így a forrás helyes volt, a hivatkozás
viszont nem mindig a konkrét payloadmezőre mutatott.

### Added

- Szigorú `EXACT_ARRAY_ELEMENT_SCOPED_MAPPING_IDENTITY` feloldás kizárólag egyetlen
  `object.field → object[].field` kategórián belüli identitáshoz.
- `mapping_chain_resolved_source_rows` és
  `array_element_mapping_resolved_source_rows` snapshot metadata.
- Mezőszintű OpenAPI example-evidence: konkrét indexelt `field_path`, külön
  `source_marker_path`, operation, example, category és spec.
- Unit regresszióteszt két azonos `id` leaf mellett is bizonyítja, hogy csak a teljes
  array-aware scoped identity oldódhat fel.
- v1.20.1 ADR, páros versioning rekord, rekonstrukciós implementation report és QA
  artefaktum.

### Changed

- A mapping-chain evidence megőrzi az eredeti és a feloldott array-aware source keyt;
  az array-híd confidence felső korlátja 0,95.
- A két igazolt WSI célmező (`builder.orderItemId`,
  `consentsPostRequestInner.consentItemName`) originje és technikai adatgazdája
  Cart2Order, közvetlen payload-path → Java mapper → target lánccal.
- A P1 forrásbacklog 87-ről 85-re csökkent; a két rekord P2/P3-ba került a még nyitott
  típus- vagy domain-evidence alapján.
- A konkrét example-előfordulások külön evidence factként auditálhatók; a truth factek
  száma 22 403-ról 23 857-re nőtt nyers érték exportálása nélkül.

### Fixed

- Az array-határ miatt elvesző két bizonyítható origin/owner kapcsolat helyreállt.
- Az általános `id` vagy `name` leaf többé nem helyettesíti az egzakt array-aware
  source identityt ebben a feloldási ágban.
- A source evidence útvonal nem a teljes participant markerlistát mutatja minden
  mezőnél, hanem az adott mező konkrét example-pathjait és a hozzájuk tartozó markerét.

### Removed

- Üzleti rekord, route, nézet, exportmód, origin rendszer vagy input nem került
  eltávolításra.
- Nem vezettünk be leaf-only, cross-category vagy affected-system alapú originválasztást.

### Verification

- Teljes unit/integration discovery: **82/82 PASS**.
- Product truth self-test: **45/45 PASS**.
- Truth convergence: **PASS**; 5 558 claim/context, 23 857 fact, 10 origin,
  0 declaration conflict, 2 sample-contract nonconformance, 85 unresolved source gap.
- Quality P0/P1/P2/P3/P4/P5: **2/85/484/4 338/458/191**.
- Portable ZIP: **PASS**; 5 558 field, 5 367 quality, 5 650 system row,
  16 rendszernézet, 181 operation, 1 262 payload, 766 field-link, 3/3 hash.
- Workbook QA: **25/25 lap**, 0 formula error; 5 558 / 5 367 / 72 paritás PASS.
- Loopback HTTP security: **6/6 PASS**.
- Snapshot `snapshot-3d014e06f89de05d`: 3 182 input, 0 ingestion error.
- Release pipeline: **7/7 PASS**, döntés `STATIC_PASS` lokális statikus scope-pal.

### Regression check

- Mind a 10 bizonyított origin rendszer megmaradt; új origin nem került be.
- Pontosan két rekord kapott új mapping-chain source evidence-et; 85 bizonyítatlan sor
  továbbra is fail-closed P1.
- A két P0 sample–contract nonconformance és a deklarált `string` típus változatlan.
- Field schema 2.8, package schema 1.2 és manifest schema 1.0 kompatibilis maradt.
- Raw orderérték 0; credential, repository-, BPMN- és Swagger-forrás nincs az exportban.

### Known issues

- A két P0 külső contract/example inputkorrekciót igényel.
- A 85 P1 rekordhoz nincs elég egzakt producer/response/mapping evidence; candidate-jeik
  nem publikált truth értékek.
- A statikus snapshot nem runtime packet capture vagy szervezeti owner-tanúsítás.
- Külső WCAG/screen-reader audit és production load teszt NOT RUN.

---

## 1.22.0 — Evidence-scope-olt origin- és célrendszer-pontosság (2026-08-22)

### Mi változott és miért

A korábbi EPC enrichment scanner egy EPC-aware Java fájl idegen ProductOrder gettereit is
EPC-eredetűnek tekinthette, mert nem a konkrét receiver típusát követte. Közben a
verziózott Spring konfigurációból létrejövő mezők unresolved maradtak, az export target
facetája pedig nem látta az egyértelmű outbound adapter mapping célokat. A v1.22.0 ezeket
mezőszintű, fail-closed evidence-láncokra cseréli.

### Added

- Lexikális EPC receiver-taint explicit EPC DTO importtal, generic típussal és metóduson
  belüli assignment-propagációval.
- Spring konfigurációs origin scanner teljes annotation-prefix + Java member + YAML key
  feltétellel.
- `RESOLVED_EXACT_INTERNAL_CONFIGURATION`, `SPRING_CONFIGURATION_BINDING` és
  `INTERNAL_VERSIONED_CONFIGURATION_ORIGIN` audit-szemantika.
- Outbound `st-*` adapter target resolution az aktuális component ownership alapján.
- 11 dinamikus origin és 5 bizonyított target rendszer; 81 adapter target lifecycle sor.
- Négy célzott pontossági unit teszt, ADR, páros versioning és reconstruction report.

### Changed

- Az EPC enrichment csak proven-tainted receiver getterét fogadja el, nem teljes fájlt.
- A többes target érték rekordban veszteségmentes marad, a faceta külön rendszerekre bontja.
- A dashboard, Excel és portable HTML 5 257 közös mezőclaimet, 5 399 system sort és
  23 459 evidence factet fogyaszt.
- Product/dashboard/portable marker `1.22.0`; field schema 2.9, package 1.2 és manifest
  1.0 kompatibilis maradt.

### Fixed

- 670 nem receiver-bizonyított EPC-szintetikus claim/context kikerült; verified mapping,
  BPMN, Swagger, order és payload input nem veszett el.
- Hat config source identity és három propagált target sor bizonyított belső eredetet kapott.
- A P1 source backlog 100-ról 96-ra csökkent explicit config evidence alapján.
- A target faceta 0-ról öt bizonyított rendszerre nőtt hardcoded lista nélkül.
- A közös v1.21 claim-ek között 0 origin- és 0 priority-regresszió történt.

### Removed

- A fájlszintű EPC-proximity origin szabály és a mesterséges kompozit target-facet.
- Üzleti route, nézet, input, verified mapping vagy exportmód nem került eltávolításra.

### Verification

- Unit/integration discovery: **92/92 PASS**; product truth: **45/45 PASS**.
- Truth convergence: **PASS**; 5 257 claim/context, 23 459 fact, 11 origin,
  0 truth conflict, 2 P0 és 96 P1.
- Quality P0/P1/P2/P3/P4/P5: **2/96/170/4 224/574/191**.
- Portable ZIP: **PASS**; 5 257 field, 5 066 quality, 5 399 system row,
  17 rendszernézet, 1 262 payload, 801 link, 3/3 hash.
- Workbook: **26/26 lap**, 0 formula error; 5 257/5 066/72 parity PASS.
- Snapshot `snapshot-82f2b217d096fd98`: 3 182 input, 0 ingestion hiba.
- Release pipeline: **7/7 PASS**, döntés `STATIC_PASS`.

### Regression check

- 11 process category, 307 step, 21 WSI milestone és 973 verified mapping megmaradt.
- A két ismert P0 változatlan; új P0 vagy truth conflict nincs.
- A rendszer nem választ origint vagy targetet affected-system, első találat, leafnév vagy
  repository-közelség alapján.
- Raw orderérték, credential, repository-, BPMN- és Swagger-forrás nincs az exportban.

### Known issues

- A két P0 autoritatív contract/example vagy order-előállító korrekciót igényel.
- A 96 P1-hez további egzakt producer/read/response/mapping evidence szükséges.
- A statikus pass nem runtime packet capture vagy szervezeti owner-tanúsítás.
- Külső WCAG/screen-reader audit és production load teszt NOT RUN.

---

## 1.23.0 — Verziózott Java szabálytábla-origin (2026-08-23)

### Mi változott és miért

A v1.22.0 P1 auditjában a 2Connect outbound `productSpecificationId` és
`productSpecificationName` célmezők forrása még unresolved volt, miközben az aktuális
production Java kód egy verziózott builder-szabálytáblában literálból és enum-konstansból
hozza létre őket. Ugyanezek közül a névmező korábban EPC-origin jelöltet is örökölhetett.
A v1.23.0 egy szigorú, általános Java rule scannerrel különíti el a bizonyított belső
kódszabályt a requestből vagy lokális dinamikus értékből származó assignmenttől.

### Added

- Production `@Builder` modellek class-depth alapú mezőleltára és gyökér-builder láncok
  kiegyensúlyozott parenthesis elemzése.
- Literál, enum/static constant és `getValue()` alapú determinisztikus expression policy.
- Fail-closed member szabály: egyetlen dinamikus assignment az egész mező internal-origin
  jogosultságát elutasítja.
- `INTERNAL_VERSIONED_RULE_FIELD`, `JAVA_VERSIONED_RULE_ASSIGNMENT`,
  `RESOLVED_EXACT_INTERNAL_CODE_RULE` és
  `INTERNAL_VERSIONED_CODE_RULE_ORIGIN` audit-szemantika.
- Metadata: `java_rule_origin_facts` és `java_rule_origin_mapping_identities`.
- Két új regresszióteszt, új ADR, páros versioning rekord és reconstruction report.

### Changed

- Az exact mapping source identityvel rendelkező Java rule mezők `POM internal service`
  originből propagálódnak a target DTO-kba; nincs leaf-, repo- vagy fájlközelségi választás.
- A dashboard, Excel és portable HTML közös indexe 5 261 claimet, 5 399 system sort és
  23 471 evidence factet tartalmaz.
- Product/dashboard/portable marker `1.23.0`; field schema 2.9, package 1.2 és manifest
  1.0 kompatibilis maradt.

### Fixed

- Négy `productSpecificationId/name` outbound mapping P1 provenance-gapje explicit
  Java rule evidence-dzsel feloldódott; a P1 backlog 96-ról 92-re csökkent.
- Nyolc rekord kapott `RESOLVED_EXACT_INTERNAL_CODE_RULE` státuszt: négy exact source
  lifecycle és négy mappinggel propagált target.
- A versioned rule neve többé nem jelenik meg téves EPC adatgazdaként az érintett
  kategóriákban.

### Removed

- Dinamikus builder assignment, request getter, lokális lower-case receiver, `new`, lambda
  és method reference nem válhat internal rule originné.
- Üzleti route, input, verified mapping, rendszer, nézet vagy exportmód nem került ki.

### Verification

- Unit/integration discovery: **94/94 PASS**; product truth: **45/45 PASS**.
- Truth convergence: **PASS**; 5 261 claim/context, 23 471 fact, 11 origin,
  0 truth conflict, 2 P0 és 92 P1.
- Quality P0/P1/P2/P3/P4/P5: **2/92/174/4 228/574/191**.
- Portable ZIP: **PASS**; 5 261 field, 5 070 quality, 5 399 system row,
  17 rendszernézet, 1 262 payload, 801 link, 3/3 hash.
- Workbook: **26/26 lap**, 0 formula error; 5 261/5 070/72 parity PASS.
- Snapshot `snapshot-59f21a8e697cf769`: 3 182 input, 0 skip, 0 ingestion hiba.
- Élő browser: master v1.23, 11 origin/5 target drill-down és portable vezetői nézet PASS.
- Release pipeline: **7/7 PASS**, döntés `STATIC_PASS`.

### Regression check

- 11 process category, 307 step, 21 WSI milestone, 18 Swagger és 973 verified mapping
  megmaradt; a két P0 változatlan, új conflict nincs.
- A scanner 12 determinisztikus Java factet talált, de csak két exact mapping-source
  identityt emelt lineage-be; a nem mappingelt factek nem szennyezik a facettákat.
- A 92 bizonyítatlan P1 továbbra is explicit abstain; conditional `ProductOrder.id` és
  `humanReadableId` nem kapott hamis egyforrású origint.
- Raw orderérték, credential, repository-, BPMN- és Swagger-forrás nincs az exportban.

### Known issues

- A két P0 külső contract/example vagy order-előállító korrekciót igényel.
- A 92 P1-hez további exact producer/read/response/mapping evidence szükséges.
- A statikus kapu nem runtime packet capture vagy szervezeti owner-tanúsítás.
- Külső WCAG/screen-reader audit és production load teszt NOT RUN.

---

## 1.24.0 — Verziózárt termék- és fejlesztői kézikönyv (2026-08-24)

### Mi változott és miért

A master dashboard korábbi, egyetlen hosszú statikus kézikönyvoldala nem tette gyorsan
érthetővé a termék fogalmait, bizonyítási határait, használati útvonalait és fejlesztési
szerződéseit. A hordozható HTML-ben pedig nem volt önálló, az aktuális release-hez kötött
útmutatónézet. Emiatt a dokumentáció könnyen elavulhatott a kódtól, és az export átvevője
nem kapott elegendő kontextust a számok, quality gate-ek, payloadok és evidence-ek helyes
értelmezéséhez.

### Added

- `ui/help-content.hu.json`: egyetlen, verziózott magyar termékdokumentációs szerződés
  29 fejezettel, közülük 15 portable hatókörrel, valamint 34 elemű fogalomtárral.
- `product_help.py`: séma-, tartalom-, egyediség- és release-verzió validálás, SHA-256
  content hash, valamint fail-fast betöltés.
- Premium, kereshető master modal: élő snapshotmutatók, sticky kategorizált
  tartalomjegyzék, progresszív fejezetkibontás, technikai parancsok/fájlok és fogalomtár.
- A portable HTML kilencedik, önálló `Használati útmutató` nézete, belső nézetugrásokkal,
  felhasználói/átadási fejezetekkel és aktuális exportmetrikákkal.
- Formázott Excel `Használati útmutató` munkalap; minden kézikönyvi fejezet, lépés,
  korlát, kapcsolódó fájl és fogalom auditálható táblázatos alakban.
- `tests/test_product_help.py` és `tools/verify_export_workbook.mjs` dokumentációs,
  verziózár-, workbook-, képlethiba- és teljes munkalap-render kapuk.

### Changed

- Product/dashboard marker `1.24.0`; field export schema `3.0`; hordozható package schema
  `bpmn-lineage-export-package/1.3`. A manifest schema `1.0` kompatibilis maradt.
- A dashboard generator a help contractot ugyanabba az aktuális snapshotmodellbe tölti,
  amelyből a dashboard és az exportindex készül.
- Az Excel összefoglaló most közvetlenül jelzi a használati útmutató jelenlétét; a
  workbook 26-ról 27 munkalapra bővült.
- A kézikönyv dinamikus tokenjei a generált snapshotból töltik ki a verziót, időpontot,
  mező-, rendszer-, operation- és P0/P1 értékeket; nincs release-be égetett snapshotadat.

### Fixed

- Megszűnt a dashboard és az átadott export külön-külön karbantartott, elavulásra hajlamos
  kézikönyvtartalma: mindhárom renderer ugyanazt a hash-elt szerződést használja.
- A felhasználó most egyértelmű magyarázatot kap az origin, technikai adatgazda,
  affected system, truth claim, evidence fact, confidence, P0–P5 és payload fogalmakhoz.
- A dokumentáció explicit elkülöníti a statikus snapshotot a runtime bizonyosságtól és a
  technikai ownert a szervezeti/jogi adatgazdától.

### Removed

- Új release esetén nem engedélyezett a verziótól független kézikönyv csendes továbbvitele:
  a `content_version` eltérése generálási hibát okoz.
- Funkció, route, input, truth-szabály, mapping vagy exportmód nem került eltávolításra.

### Verification

- Unit/integration discovery: **98/98 PASS**.
- Dashboard-generálás: **PASS**; 307 step, 18 releváns Swagger, 203 operation,
  5 261 field, 5 399 system row, 23 471 evidence fact, 29/34 help contract.
- Portable ZIP: **PASS**; package 1.3, 5 261 field, 5 070 quality, 17 rendszernézet,
  1 262 payload, 801 link, 3/3 manifest hash.
- Workbook: **27/27 lap renderelt**, 0 formula error; a 219 tartalmi soros
  `Használati útmutató` és a 34 fogalom megtalálható.
- Élő browser: master keresés/TOC és portable keresés/TOC/deep link **PASS**;
  desktop és 390 px portable overflow **PASS**; konzolhiba 0.
- Product truth **45/45 PASS**; loopback security **6/6 PASS**; security, honesty és
  commercial gate **PASS**; release pipeline **7/7 PASS**, döntés `STATIC_PASS`.
- Input snapshot `snapshot-b178113a0761ff56`: 3 182 input, 0 skip, 0 ingestion hiba,
  dashboard/tool contract 1.24.0.

### Regression check

- 11 process category, 307 step, 21 WSI milestone, 18 Swagger és 973 verified mapping
  megmaradt; quality P0/P1/P2/P3/P4/P5 változatlanul 2/92/174/4 228/574/191.
- 11 origin, 5 target, 5 261 claim, 23 471 fact és 0 truth conflict változatlan.
- A dashboard, Excel és portable HTML ugyanazt a help content versiont és
  `713b64d0409d9e97…` tartalmi hash-t hordozza.
- Credential, raw order value, repository-, BPMN- vagy Swagger-forrás továbbra sem kerül
  az exportba.

### Known issues

- A két P0 és 92 P1 továbbra is autoritatív input/evidence döntést igényel; a
  dokumentáció nem minősíti ezeket automatikusan feloldottnak.
- Külső WCAG/screen-reader audit és production runtime/load teszt NOT RUN.
- A kézikönyv magyar nyelvű; többnyelvű content contract külön jövőbeli fejlesztés.

---

## 1.25.0 — Premium Field 360 és statikus lineage impact intelligence (2026-08-24)

### Mi változott és miért

A master dashboard meglévő mátrix- és részletfunkciói sok technikai adatot adtak, de egy
mező teljes eredetét, technikai adatgazdáját, upstream/downstream mappingjét, rendszer-,
step-, endpoint- és evidence-kitettségét több helyen kellett összerakni. A vezető
lineage-termékek asset-first, impact, trust-overlay és progresszív drill-down mintáit ezért
a meglévő truth modell fölé, második resolver vagy redundáns dashboard nélkül építettük be.

### Added

- Hatfájlos, kódolás előtt commitolt v1.25.0 tervcsomag a
  `saas_evolution_prompts/v1.25.0_premium_lineage_intelligence/` könyvtárban.
- Master globális vizsgálati kontextus: aktuális nézet, category, kijelölés, snapshot,
  `STATIC EVIDENCE` hatókör és másolható deep link.
- Field 360 három tabbal: Áttekintés, Lineage és impact, Evidence és contract; külön
  upstream/downstream KPI, truth/quality overlay és kattintható step/mapping műveletek.
- Dataflow `Impact explorer` a meglévő, változatlan alapértelmezett Field × Step mátrix
  mellett; statikus route, mapping-, step-, rendszer- és endpoint-érintettség.
- Evidence Explorer `Mind / Mapping / Endpoint / Field` facet, találati KPI-k és aktív
  field scope; Step 360 vezetői összegző hero a meglévő technikai blokkok előtt.
- Portable HTML `Hatásvizsgálat` nézet és Excel `Impact analysis` munkalap ugyanabból a
  szűrt, verziózott exportcsomagból.
- Ismételhető Excel-export: minden workbook külön workerfolyamatban épül és befejezéskor
  felszabadítja az artifact-tool nagy natív/workbook memóriáját.

### Changed

- Product/dashboard/help/portable marker `1.25.0`; a field package `1.3`, field schema
  `3.0` és manifest `1.0` kompatibilis maradt, mert új truth adat nem keletkezett.
- A közös kézikönyv 30 fejezetre, 16 portable fejezetre és 37 fogalomra bővült;
  dokumentálja a Field 360-at, az upstream/downstream jelentést és a három renderer paritását.
- A portable navigáció tíz szakértői/vezetői nézetet tartalmaz; az Impact táblázat minden
  exportoszlophoz ugyanazt a verziózott hover-leírást használja.
- Az Excel verifier a release-verziót a `VERSION` fájlból olvassa, és mind a 28 lapot,
  köztük az A:W szélességű Impact lapot rendereli.

### Fixed

- Egy mező vizsgálatához több modal és nyers táblázat manuális összevetése helyett két
  interakción belül elérhető a teljes, scope-helyes statikus hatásburok.
- A részletpanel továbbra is igény szerint nyílik és collapse/restore után megtartja a
  Field 360 tartalmát; üres panel nem vesz el canvas-területet.
- Megszűnt az ismételt nagy Excel-export kumulatív memóriahibája: a tiszta export után
  mért ~5,1 GB working set helyett a hosszú életű szerver ~59 MB working setre áll vissza.
- A workbook-verifier többé nem tartalmaz előző release-re hardcode-olt verziószöveget.

### Removed

- Nem került ki route, mátrixoszlop, kereső, modal, részletblokk, exportmód vagy truth-adat.
- Nem került be runtime conformance, future-state, AI-feloldás, RBAC/workflow vagy más,
  a jelenlegi statikus evidence-ből nem bizonyítható versenytársi képesség.

### Verification

- Unit/integration discovery: **98/98 PASS**; product truth: **45/45 PASS**.
- Generálás: **PASS**; 11 category, 307 step, 21 WSI milestone, 18 releváns Swagger,
  203 operation, 973 verified mapping, 5 261 field és 23 471 evidence fact.
- Master browser: Field 360, Impact↔Mátrix, Evidence facet és collapse/restore **PASS**;
  1600/1280/768/390 px, 0 nav-ütközés és 0 body-overflow.
- Két egymás utáni teljes BOTH export rendszerenkénti lapokkal: **PASS**; a végleges ZIP
  10 576 126 byte, 72 kiválasztott oszlop, 17 rendszernézet.
- Portable verifier: **PASS**; 3/3 hash, offline asset, relationship, operation, truth és
  structured-evidence integritás, 0 hiba.
- Excel: **28/28 lap renderelt**, `Impact analysis` jelen van, guide contract PASS,
  formula error 0.
- Final release pipeline: **7/7 PASS**, döntés `STATIC_PASS`; release candidate 1.25.0,
  input snapshot `snapshot-b178113a0761ff56`, 3 182 elfogadott input, 0 hiba.

### Regression check

- P0/P1/P2/P3/P4/P5 változatlanul 2/92/174/4 228/574/191; 0 truth conflict.
- 11 origin- és 5 target-faceta, 5 261 claim, 5 399 system row és 973 verified mapping
  változatlan; a UI a meglévő `field_lineage` + `field_truth` modellt csak olvassa.
- A mátrix maradt alapértelmezett, keresése/confidence/1 200 soros korlátja megmaradt.
- Credential, nyers orderérték, repository-, BPMN-, kód- vagy Swagger-forrás továbbra
  sem kerül az exportcsomagba; a scope nem runtime bizonyosság.

### Known issues

- A 2 P0 és 92 P1 autoritatív contract/provenance bizonyítást igényel; a premium UI nem
  minősíti át őket és nem választ önkényes nyertest.
- Külső WCAG/screen-reader, production runtime telemetry és production load NOT RUN.
- Revision/future-state, policy propagation és kollaborációs workflow külön adatmodell-
  és jogosultsági fejlesztés nélkül nem szállítható.

## 1.26.0 — 2026-08-24 — Governált investigation workbench és identity-szintű folyamatkötés

### Miért

A premium Field 360 mellett szükség volt egy döntésorientált, mégis auditálható
vizsgálati munkapadra, amely ugyanazt a mezőassetet Business, Technical és Evidence
nézőpontból mutatja a master dashboardon és az exportokban. A QA közben kiderült,
hogy a korábbi alapbányászat egy újrahasznált Java mapper-sort több BPMN stepre is
rávetíthetett; ezt az investigation réteg nem kezelhette egzakt step/endpoint tényként.

### Added

- Hatfájlos `saas_evolution_prompts/v1.26.0_governed_investigation_workbench/`
  terv-, adatkontraktus-, UX/parity-, QA/rollback- és AI-végrehajtási csomag.
- A master Dataflow modal harmadik, igény szerint megnyíló `Vizsgálati munkapad`
  alfunkciója, Business/Technical/Evidence perspektívával, identity-választóval és
  ciklusvédett 1/2-hop exact mapping útvonalakkal.
- Field-identity alapú, stabil ID-s `data.investigations` regiszter; egy teljes
  DTO/FQCN/JSON-path identity egy asset, a rövid/normalizált név csak keresési segédlet.
- Portable HTML `Vizsgálatok` nézet vezetői portfólióval, trust/quality/exposure
  mutatókkal, kereshető regiszterrel, hover súgókkal és kattintható field drawerrel.
- Excel `Investigation` munkalap, státusz- és expozícióformázás, oszlopszótár-paritás,
  identity-szintű step/endpoint/rendszer oszlopok.
- `IDENTITY_SCOPED_STATIC`, `AMBIGUOUS_REUSED_EVIDENCE_EXCLUDED` és
  `NO_PROCESS_BINDING_EVIDENCE` folyamatkötési státuszok, valamint kizárt kontextusszám.

### Changed

- Export package schema `bpmn-lineage-export-package/1.4`; az Excel és a portable HTML
  ugyanabból az investigation-regiszterből készül, a kiválasztott kijelzési oszlopok
  nem csökkenthetik az aggregáció igazságtartalmát.
- A statikus kitettség csak bizonyított origin/owner, identity-szintű rendszer/target,
  egyértelmű step/endpoint és exact mapping-szomszéd alapján számolódik.
- A közös kézikönyv és fogalomtár leírja az identity- és folyamatkötési kaput, a
  státuszokat, a képletet, a használatot és a runtime bizonyosság korlátját.
- Az exportoszlopok száma 145-ről 153-ra nőtt; minden új mező közös, többmondatos
  dashboard/Excel/HTML definíciót kapott.

### Fixed

- Megszűnt az eltérő DTO-k azonos rövid nevű mezőinek investigation-szintű összemosása;
  977 asset = 977 egyedi `field_identity`, 0 hiányzó identity.
- Az ismételten több stepre rávetített fájl+sor+evidence aláírás nem növeli többé a
  step-, endpoint- és rendszerkitettséget. A célzott `Error.code` példa 100/VERY_HIGH
  helyett 12/LOW, 0 identity-szintű step/endpoint/rendszer, explicit kizárási státusszal.
- Az Excel folyamatkötési státusz oszlopa szélesebb, tördelhető és szemantikusan
  színezett lett; a portable leírás többé nem nevezi az assetet normalizált mezőnek.

### Removed

- Nem törlődött nyers evidence vagy korábbi exportmező: a rávetített alapkapcsolat
  auditnyomként megmarad, csak a governált expozícióból kerül kizárásra.
- Nem került be runtime/future-state inference, szervezeti owner-jóváhagyás vagy
  versenytársi márka/layout másolata.

### Verification

- Python/Node/JSON syntax és `git diff --check`: **PASS**.
- Unit/integration discovery: **100/100 PASS**; product truth: **45/45 PASS**.
- Truth convergence: **PASS**; 5 261 claim, 23 471 fact, 11 origin, 0 conflict,
  153 közös exportoszlop.
- Master browser: identity selector (3 `action` identity), Business/Technical/Evidence,
  1/2 hop és folyamatkötési scope banner **PASS**; konzolhiba 0.
- Final BOTH portable verifier: **PASS**; 10 964 328 byte, 977 investigation asset,
  200 HIGH/VERY_HIGH, 3/3 hash, offline/relationship/operation/truth/evidence integrity.
- Excel: **29/29 lap renderelt**, guide contract PASS, formula error 0; `Investigation`
  és 17 rendszerenkénti munkalap jelen van.
- Release pipeline: **7/7 PASS**, döntés `STATIC_PASS`; release candidate 1.26.0.

### Regression check

- 11 category, 307 step, 21 WSI milestone, 18 releváns Swagger, 203 operation,
  973 verified mapping, 5 261 field és 5 399 system row megmaradt.
- P0/P1/P2/P3/P4/P5 továbbra is 2/92/174/4 228/574/191; 0 truth conflict.
- A Dataflow mátrix default mód, Field 360, drawer/modal lifecycle, deep link, export
  filter/sort/column selection, rendszerenkénti lapok és payload explorer megmaradt.
- Portable keresésben a célzott `Error.code` pontosan egy assetet ad 12/100 LOW
  expozícióval és látható `AMBIGUOUS_REUSED_EVIDENCE_EXCLUDED` státusszal.

### Known issues

- A 2 P0 és 92 P1 autoritatív contract/provenance feloldást igényel; 4 699 truth gap
  és 33 903 unbound payload field látható marad, nincs automatikus találgatás.
- Az excluded folyamatkötés feloldásához teljes field_identity→step→operation evidence
  szükséges; a mező létezését a kizárás nem cáfolja.
- Külső WCAG/screen-reader, production runtime telemetry és production load NOT RUN.

## 1.26.1 — 2026-08-24 — Összecsukható workspace és keretbiztos swimlane SVG

### Miért

A master folyamatnézet bal oldali kategóriapanelje, jobb részletpanelje, alsó field-lineage
timeline-ja és footere egyszerre túl sok helyet vehetett el a középső canvasból. Az alsó
régiót nem lehetett lefelé elrejteni, az oldalsó régiók visszaállítása nem alkotott egységes
workspace-szerződést. Emellett hosszú milestone- és integration-feliratok, sequence-számok,
nyílmarkerek, illetve az activation ág terminális eseménye vizuálisan kilóghatott a saját
kártya- vagy lane-keretéből.

### Added

- Négy egymástól független, irányhelyes workspace vezérlés: bal kategóriapanel, jobb
  részletpanel, alsó field-lineage timeline és footer collapse/restore.
- A rejtett régión kívül maradó, feliratozott restore vezérlők; `aria-controls`, dinamikus
  `aria-expanded`, `aria-hidden`, billentyűzetes működés és fókusz-visszaadás.
- Hibatűrő, verziózott helyi UI-preferencia a bal/timeline/footer boolean állapotokhoz;
  érzékeny adatot, mezőértéket, route-ot vagy credentialt nem tárol.
- Kártyánkénti SVG content clipPath, sequence-helyfoglalás, badge-szélességkorlát,
  él-clearance és lane-en belüli terminális eseménysáv.

### Changed

- A master grid a bal/jobb panel minden állapotkombinációjában dinamikusan visszaadja a
  felszabadult teret a process canvasnak; a responsive szabályok ugyanazt a szerződést
  követik desktopon, tableten és mobilon.
- A timeline és footer saját shellt, állapotot és restore affordance-t kapott; a field-
  kijelölés és renderelt timeline collapse alatt nem törlődik.
- A swimlane SVG szélességszámítása eseménysáv-paddinggel bővült; a terminális esemény
  és kapcsolata az activation lane része, a nyílhegyek nem fedik a node-kereteket.
- A közös magyar kézikönyv 1.26.1-re frissült a panelhasználattal és helyreállítással.

### Fixed

- Az alsó field-lineage sáv és footer immár igény szerint eltüntethető, majd egyetlen
  látható vezérlővel visszaállítható.
- Megszűnt a bal/jobb panel elrejtése utáni elveszett visszaút és a canvas-terület
  felesleges foglalása; a detail panel továbbra is csak kijelölésre nyílik.
- A hosszú kártyacím, integration badge és sequence-szám nem lóg ki és nem fedi egymást.
- A kártyák közötti nyílmarker nem ül rá a keretre, az activation end event teljes köre
  a zöld szaggatott kereten belül marad.

### Removed

- Nem törlődött route, menü, paneltartalom, adat, BPMN lépés, truth claim, exportmező vagy
  üzleti logika. A teljes kártyakeret látható marad; csak a belső SVG-tartalom klippelt.

### Verification

- Teljes workspace-root generálás: **PASS**; v1.26.1, 307 step, 18 releváns Swagger,
  203 operation, 973 verified mapping, 5 261 field és 5 399 system row.
- Unit/integration discovery: **102/102 PASS**; product self-test: **45/45 PASS**.
- Commercial gate és security gate: **PASS**; Python compile/JSON és `git diff --check`: PASS.
- Élő böngésző: négy panel külön cycle, collapse→reload perzisztencia és teljes restore
  **PASS**; route/category/field megmaradt, konzolhiba 0.
- SVG DOM-geometria: 21 kártya / 21 clip, 0 kereten kívüli tartalom, 0 title/sequence
  overlap és activation lane-en belüli end event.
- Responsive: 1900×930, 1280×800, 768×900 és 390×844 **PASS**, body-overflow 0;
  minden collapse vezérlő elérhető maradt.

### Regression check

- 11 category, 307 step, 21 WSI milestone, 18 releváns Swagger, 203 operation,
  973 verified mapping, 5 261 field és 5 399 system row változatlan.
- A `B2C-NewAcquisition-WSI` + `action` deep link, a field timeline, a detail state és a
  master nézet collapse/restore után változatlanul működik.
- Az export-, repository-, dataflow-, evidence-, rendszer- és kézikönyv-funkciók
  szerződése nem változott; nincs export schema- vagy truth resolver-módosítás.

### Known issues

- Külső WCAG 2.2 AA/screen-reader, production device-lab és production load NOT RUN.
- A meglévő statikus evidence/truth backlog változatlan; ez a UI-release nem minősít át
  forrást, típust, adatgazdát vagy rendszerhatást.

## 1.26.2 — 2026-08-24 — Premium observability presentation polish

### Miért

A master dashboard funkcionálisan és adatoldalon erős volt, de a több fejlesztési körben
kialakult lokális stílusrétegek miatt a shell, panelek, KPI-k, timeline és részletnézet
nem mindenhol ugyanazt a vizuális mélységet és sűrűséget használta. A túl hasonló erősségű
keretek, apró kontrolltipográfia, telített timeline és 1280 px-en keskenyre szoruló canvas
csökkentette a prémium enterprise termékérzetet.

### Added

- Egyetlen, szemantikus `PREMIUM OBSERVABILITY POLISH 1.26.2` Pro CSS-réteg navy–blue
  tokenekkel, közös surface-, border-, shadow-, focus- és motion-szerződéssel.
- 1360 px alatti detail drawer: a meglévő részletpanel ugyanazzal a tartalommal és collapse
  lifecycle-lal overlayként jelenik meg, így a process canvas használható szélességű marad.
- Explicit reduced-motion, egységes focus ring és 44 px-es fő filterkontroll-geometria.

### Changed

- Kifinomult kétszintű dark product chrome, egyértelmű aktív nézet és nyugodtabb tool row.
- Egységes filterplane, panelmélység, category selection, process toolbar, pontozott canvas,
  adatminőségi KPI-k, canvas controlok és SVG-kártya árnyékok.
- Olvashatóbb Field 360 hero/KPI/action/tab/surface rendszer és modal-depth hierarchy.
- A timeline telített, vastag keretei helyett fehér kártyák, szemantikus felső status rail,
  visszafogott background és következetes tipográfia készült.
- Footer, toast, scrollbar és responsive spacing ugyanazt a tokenrendszert használja.

### Fixed

- Megszűnt a prototípusérzetet okozó vizuális keretverseny és az inkonzisztens radius/shadow.
- A filterkontrollok, toolbar-gombok, KPI-k és category sorok könnyebben szkennelhetők.
- 1280 px laptopnézetben a main process panel 958 px széles marad, a 499 px detail drawer
  nem hoz létre body-overflow-t és bármikor összecsukható.
- A timeline továbbra is irány- és státuszhelyes, de nem uralja túl a folyamatnézetet.

### Removed

- Nem törlődött funkció, DOM-elem, route, handler, adat, truth claim, exportmező, dependency
  vagy standalone működés. A `_dashboard_template.py` és az export/runtime logika érintetlen.

### Verification

- Teljes workspace-root generálás: **PASS**; v1.26.2, 307 step, 18 releváns Swagger,
  203 operation, 973 verified mapping, 5 261 field és 5 399 system row.
- Unit/integration discovery: **103/103 PASS**; product self-test: **45/45 PASS**.
- Élő desktop 1900: 0 body/panel X-overflow, 0 nav-overlap, 44 px filterek, 499 px detail.
- Laptop 1280: 0 body/header X-overflow, 958 px main panel, 499 px drawer.
- Tablet/mobil 768/390: responsive vizuális smoke és mobil Field 360 screenshot **PASS**.
- Bal/jobb/timeline collapse/restore és Export modal nyitás/bezárás: **PASS**.
- Konzolhiba: 0; `git diff --check`, Python compile és help JSON: **PASS**.

### Regression check

- 11 category, 307 step, 21 WSI milestone, 18 releváns Swagger, 203 operation,
  973 verified mapping, 5 261 field és 5 399 system row változatlan.
- A `B2C-NewAcquisition-WSI` + `action` deep link, Field 360, timeline és process canvas
  minden tesztelt viewporton megmaradt.
- Folyamat/Adatfolyam/Endpoint/Field lineage/Tervező route, összes tool, modal, export és
  v1.26.1 collapse/SVG containment contract változatlan.

### Known issues

- Külső WCAG 2.2 AA/screen-reader, production device-lab és production load NOT RUN.
- A statikus evidence/truth backlog változatlan; a vizuális polish nem minősít át adatot.

## 1.27.0 — 2026-08-26 — Bizonyítékzárt mezőgazda-, típus- és hosszpontosság

### Miért

A mezőgazda/origin, a legelső bizonyítható beérkezési pont, a jelenlegi adattípus és
hossz, valamint a javasolt típus és hossz a termék egyik legfontosabb döntéstámogató
funkciója. A korábbi 98,25%-os origin-lefedettség mellett 92 sor maradt feloldatlan,
és a generált Java modellek azonos egyszerű osztálynevei, a Maven codegen bindingok,
az `allOf` öröklés és a minták hosszeloszlása még nem alkotott elég szigorú, közös
bizonyítási láncot. A cél legalább 99% mennyiségi lefedettség volt találgatás nélkül,
külön kézzel kurált pontossági kapuval.

### Added

- `codegen_contract_truth.py`: egzakt Maven `inputSpec→modelPackage`, dependency-
  verzió→lokális OpenAPI title/version, JSON/YAML `allOf` és OpenAPI→Java névfeloldás.
- Egzakt FQCN/package-path ellenőrzés, Java object/member létrehozási provenance és
  codegen mapping-source factek; a segédfactek nem duplikálják az üzleti mezősorokat.
- Értékmentes orderstatisztika: megfigyelt minimum, nearest-rank P95/P99, maximum,
  valamint külön dokumentált javasolt hossz-bázis.
- Új exportmezők az originváltozatokhoz, jelenlegi hossz státuszához, order-
  eloszláshoz, ajánlási alaphoz és codegen/aktív Swagger illeszkedéshez.
- `tests/fixtures/field_truth_golden.json`: 16 kézzel kurált, evidence-rétegenként
  rétegzett eset 84 egzakt állítással; `tools/verify_field_truth_precision.py` külön
  coverage- és golden-accuracy kapukkal.
- `tests/fixtures/codegen_equal_indent_allof.yaml` és codegen contract unit tesztek.
- `saas_evolution_prompts/v1.27.0_field_truth_precision/` ötlépcsős végrehajtási és
  regressziós terv; rekonstrukciós dokumentáció és közös terméksúgó frissítése.

### Changed

- A típusresolver a repository aktuális codegen input specjét elsőrendű contract-
  evidence-ként kezeli; az aktív Swagger verzióeltérés látható státusz, nem csendes
  felülírás.
- A Java declaration egyezés csak a teljes package+class fájlútvonal azonosságával
  érvényes; azonos `ProductOrder`, `Error`, `Note`, `id` vagy `value` név nem mosódhat
  össze más namespace-ből.
- Az OpenAPI `any` explicit `DECLARED_UNCONSTRAINED_ANY`; nem számít konkrét típusnak.
- A javasolt hossz determinisztikus hierarchiát használ: contract/format/enum, majd
  order P99 + 25% headroom és dokumentált fallback. A jelenlegi contract-hossz és a
  javaslat külön állítás marad.
- A dashboard, Excel és portable HTML közös exportcontractja 164 választható mezőre
  bővült; a kész QA-exportban 83 kiválasztott oszlop és 34 formázott munkalap szerepel.
- A teljes truth snapshot 5 261 egyedi mezősor mellett 5 974 rendszerkontextust és
  23 409 evidence factet publikál; a kontextusbővülés nem növelte az üzleti mezősorokat.

### Fixed

- Megszűnt az egyszerű Java classnév miatti cross-package típusszennyezés.
- Javítva lett a szabványos, azonos behúzású YAML `allOf` lista és az örökölt mezők
  feloldása; a state-change `ErrorMessage.code` többé nem hamis string/integer konfliktus.
- A közvetlen Java assignment típusinformációja megmarad a verziózott kódszabály-factben.
- Az Excel/HTML QA verifier az új összefoglaló kártyaelrendezésben is helyesen olvassa
  vissza a mezősorszámot.
- Két export-contract teszt a szándékos 153→164 oszlopséma-bővítéshez igazodott.

### Removed

- Nem törlődött mező, route, BPMN step, mapping, payload, exportformátum vagy master-
  dashboard funkció. Tiltott lett a leaf-only típus-/originpromóció és a bizonyítatlan
  `any` konkrét típusként történő publikálása.

### Verification

- Teljes generálás: **PASS**; v1.27.0, 11 kategória, 307 step, 21 WSI milestone,
  18 releváns Swagger, 203 operation, 973 verified mapping, 5 261 mezősor.
- Truth convergence: **PASS**, 0 failure és 0 publikált truth conflict.
- Field-truth precision: **PASS**; 16/16 golden eset, 84/84 állítás, 100% golden
  assertion accuracy. Ez kézi fixture-accuracy, nem runtime-tanúsítvány.
- Origin coverage: **5 220/5 261 = 99,2207%**; konkrét konfliktusmentes típus:
  **5 253/5 261 = 99,8479%**; jelenlegi hosszstátusz: **5 261/5 261 = 100%**.
- Unit/integration discovery: **105/105 PASS**; product self-test: **45/45 PASS**.
- Portable ZIP: **PASS**; manifest hash, offline asset, single-sidecar, kapcsolat- és
  truth-integritás. Excel: **34 lap**, **0 formulahiba**, guide contract PASS.
- Excel/HTML paritás: **PASS**; 5 261 mező, 5 070 quality sor és 83 kiválasztott oszlop.
- AI honesty, security, commercial és 6/6 loopback server security check: **PASS**.

### Regression check

- A 11/307/21, 18/203/973 és 5 261 üzleti mezősor baseline megmaradt.
- Az origin faceta 20 bizonyított forrásrendszert tartalmaz, köztük Cart2Order, EPC,
  2Connect, SOM, Customer Orchestrator, Agreement, Product/Resource Inventory és SAP.
- A forrásváltozatok külön enumeráltak; egyetlen resolved origin sem összefűzött
  több-rendszeres címke.
- Dashboard, Excel és portable HTML ugyanazt a v1.27.0 snapshotot és help contractot
  használja; a régi funkciók teljes 105 tesztes regressziós csomagja zöld.

### Known issues

- 41/5 261 origin/owner sor (0,7793%) autoritatív producer-/response-/mapping-
  bizonyíték nélkül fail-closed `UNRESOLVED_SOURCE_EVIDENCE_GAP`; egyik sem lett
  heurisztikával vagy hasonló névvel feloldva.
- 8 mező contractja explicit OpenAPI `any`; konkrét típusnak nevezni ezeket hamis lenne.
- 2 orderminta eltér az autoritatív contracttípustól és P0 nonconformance marad.
- 4 463 mezőnél nincs deklarált értéktartomány. Ez nem típus- vagy hosszfeloldási hiba,
  hanem külön domain-contract backlog.
- Külső runtime telemetry, szervezeti/jogi data-owner törzs, production load és külső
  WCAG/screen-reader audit **NOT RUN**; a scope jelenlegi statikus multi-source snapshot.

## 1.27.1 — 2026-08-26 — Governált step evidence és Mező-életút helyreállítás

### Miért

A v1.26.1 óta perzisztált timeline-collapse miatt az alsó field lifecycle egy korábbi
összecsukás után új mező kiválasztásakor is rejtve maradt. Emellett a step evidence motor
közvetlen, azonos nevű, kategória+integráció, név- és kategóriaszintű scanner sorokat
unionolt, így a Customer Administration egyetlen hívása 98 endpointnak, valamint 40/40
küldött/fogadott mezőnek és 22 mappingnek látszott. Ez a bányászati jelölteket tévesen
lépésszintű tényként jelenítette meg.

### Added

- Minden stephez additív `verified_evidence` contract: státusz, ok, exact operationök,
  request/response schema mezők, step mapping és külön candidate/audit számlálók.
- Strukturális HTTP path kanonizálás exact method-egyezéssel; a path-paraméter neve nem
  változtat route-identitást, fuzzy vagy substring egyezés nincs.
- Aktuális Swagger operation request/response mezőprofiljának továbbvitele a dashboard-
  modellbe; a teljes Swagger katalógus keresése nem függ a böngészős 40-es megjelenítési
  captől.
- Célzott regressziós fixture: 98 endpoint-, 40/40 field- és 22 mappingjelöltből 1 exact
  operation, 2 request és 1 response fixture-mező, 0 bizonyítatlan mapping.
- `tools/verify_step_evidence_precision.py`: a tömörített master dashboardból ellenőrzi
  mind a 307 step státuszát, operation-integritását és a Customer golden eredményt; a
  közös `tools/run_all.py` kapusor kötelező része.
- v1.27.1 help, versioning, rekonstrukciós dokumentáció és implementation report.

### Changed

- A step hero és a részletes mezőtáblák kizárólag `verified_evidence` adatot használnak.
  Bizonyítékhiány `—`, nem hamis nulla vagy nyers jelöltdarabszám.
- A széles endpointjelöltek összecsukott, egyértelműen „audit, KPI-ból kizárva” blokkba
  kerültek; az adat és a rollback-nyom megmaradt.
- A Field 360 step/endpoint/rendszer KPI identity-szintű `field_truth` kontextusból épül;
  a régi `field_lineage.steps` rávetítése csak excluded darabszám.
- Az alsó panel magyar, egyértelmű `Mező-életút` nevet kapott. Mezőinput vagy belső
  mezőlink explicit kiválasztásakor automatikusan megnyílik; saját collapse/restore
  kontrollja és route-/field-kontekstusa változatlanul megmarad.

### Fixed

- `Customer Administration / Promote2CustomerCompleted`: 98 helyett 1 bizonyított
  `POST /v2/promoteCustomerOrPreCustomer` hívás.
- A korábbi 40/40 UI-cap helyett az exact OpenAPI operation 6 request- és 75 response-
  schema pathja jelenik meg; 22 bizonyítatlan mapping helyett `—` és magyarázott gap.
- `BUYER_CUSTOMER_ID`: a 72 széles hatókörű step-rávetítés többé nem jelenik meg
  bizonyított életútként; a panel az evidence hiányát és a kizárt darabszámot mutatja.
- `action`: a lifecycle két bizonyított forrást és egy exact stepet mutat, 144 régi
  rávetített step látható kizárási számlálóval.

### Verification

- Teljes current-snapshot generálás: **PASS**; v1.27.1, 307 step, 18 releváns Swagger,
  203 operation, 973 verified mapping és 5 261 exportmező.
- Step evidence státusz: 40 Java+OpenAPI exact, 57 Java exact/schema gap, 210 explicit
  unverified; 99 code-truth operation; 15 492 széles endpointjelölt kizárva a KPI-kból.
- Step-evidence precision verifier: **PASS**, 0 failure.
- Unit/integration discovery: **107/107 PASS**.
- Dashboard product truth: **45/45 PASS**.
- Release pipeline: **PASS**, döntés `STATIC_PASS`; field precision, security, AI honesty,
  commercial readiness és UX/accessibility statikus kapuk PASS.
- Élő browser: Customer 1/6/75/—, Mező-életút auto-reveal, exact `action` út és
  BUYER_CUSTOMER_ID gap/exclusion **PASS**.

### Regression check

- Nem törlődött route, modal, panel, API, exportformátum, repository/Swagger funkció,
  BPMN step, payload, raw evidence vagy scannerjelölt.
- A 11 category, 307 step, 21 WSI milestone, 18 Swagger, 203 operation, 973 verified
  mapping és 5 261 exportmező baseline megmaradt.
- A candidate és verified adatkör külön szerződés, így a régi diagnosztika auditálható,
  a termék-facing KPI viszont fail-closed marad minden későbbi refresh után is.

### Known issues

- 210 stephez nincs konkrét Java method+path bizonyíték; szándékosan unverified.
- 57 code-proven híváshoz nincs exact aktív Swagger-séma; endpoint látható, a mezőszám
  bizonyíték hiányában `—`.
- A scope továbbra is current static multi-source snapshot, nem runtime forgalmi vagy
  szervezeti adatgazda-tanúsítvány.

## 1.27.1 / QA-01 — 2026-08-26 — Field contract cardinality teljes-populációs audit

### Miért

A korábbi 99%-os kapuk aggregált lefedettséget és golden pontosságot mértek, de nem
bizonyították külön, hogy minden teljes mezőidentitásnak pontosan egy publikálható
technikai ownere, konkrét típusa és current lengthje van, valamint hogy a rekord- és
névduplikációk valóban hiányoznak. A jelen kör célja kizárólag e szigorú állítás
reprodukálható ellenőrzése volt; product truth automatikus átírására nem adott felhatalmazást.

### Added

- `tools/verify_field_contract_cardinality.py`: mind az 5 261 context claimet és 977
  kanonikus `field_identity`-t végigvizsgáló fail-closed auditor.
- Claim ID, canonical context ID, normalized identity, field name, owner, concrete type,
  current length és affected-system kardinalitási invariánsok.
- Egy mezőidentitásra konszolidált, 977 soros canonical field registry a teljes JSON
  riportban; az érintett rendszerek egyetlen rendezett, duplikációmentes halmazként szerepelnek.
- Három unit fixture a teljes PASS, a többhibás FAIL és a duplikált rendszerlista esetre.
- Reprodukálható teljes riport:
  `_lineage_output/qa/field_contract_cardinality_report.json`.

### Changed

- A „duplikált mező” fogalma kettéválik: azonos teljes `field_identity`+context claim valódi
  duplikáció; azonos rövid levélnév eltérő DTO/object útvonalon névütközés, amelyet tilos
  automatikusan egy mezővé összemosni.
- Az explicit `UNBOUNDED_BY_CURRENT_CONTRACT` és `NOT_APPLICABLE_TO_LOGICAL_TYPE` ismert
  current-length ténynek számít; kitalált numerikus limit továbbra sem elfogadható.

### Fixed

- Tesztinfrastruktúra-szinten megszűnt az a vakfolt, amely mellett claim-szinten 99% feletti
  coverage ellenére a canonical identity-szintű owner-egyértelműség külön mérés nélkül maradt.
- Product adatfeloldás ebben a QA-körben nem változott.

### Verification

- Új auditor unit tesztjei: **3/3 PASS**.
- Teljes aktuális állomány: **5 261 claim**, **977 canonical field identity**.
- Claim ID uniqueness: **PASS**, 0 duplikáció.
- Canonical context ID uniqueness: **PASS**, 0 duplikáció.
- Normalized identity collision: **PASS**, 0 ütközés.
- Current length: **977/977 PASS**, 0 hiány, 0 konfliktus.
- Affected systems: **977/977 PASS**, 0 hiány, 0 ismételt rendszertag.
- Concrete type: **973/977**, 4 explicit unconstrained-any gap, 0 típuskonfliktus.
- Exactly one proven owner: **943/977**, 34 érintett identitás; ebből 14 több owner-jelöltes.
- Rövid mezőnév: 9 névütközés 35 eltérő teljes identitás között.
- Szigorú teljes-populációs audit: **FAIL**, a fenti eltérések miatt.

### Regression check

- Nem módosult dashboard, resolver, export schema, route, scanner, evidence vagy product adat.
- A teszt kizárólag olvassa az aktuális `field_export_index.json` fájlt és generált QA-riportot ír.
- A gyökér `VERSION` változatlanul 1.27.1; ez QA-audit, nem termékkiadás.

### Known issues

- 34 identitás nem teljesíti az egyetlen, minden kontextusban bizonyított owner feltételt.
- Négy characteristic `value` identity szerződése szándékosan unconstrained `any`; konkrét
  típus bizonyíték nélkül nem minősíthető teljesnek.
- Az `id`, `name`, `code`, `value`, `role`, `externalId`, `humanReadableId`, `atType` és
  `atReferredType` rövid nevek több DTO-ban előfordulnak. Egyediséghez a teljes
  `field_identity` kötelező; a rövid nevek erőszakos átnevezése adatregresszió lenne.

## 1.27.2 — 2026-08-27 — ProductOrder ID provenance és workflow-global életút

### Miért

A `productOrderId` Field lineage nézete tévesen EPC / Product Catalog és Product
Inventory origint mutatott. Az aktuális ProductOrder create request, production mapper és
service kód viszont bizonyítja, hogy a WSI rendelésben a Cart2Ordertől már root `id`
érkezik; a POM ezt megőrzi, majd workflow-változóként végigviszi a folyamaton. A hibát egy
későbbi event DTO-copy originnek minősítése és az implicit MapStruct same-name híd hiánya
okozta.

### Added

- Production MapStruct interface scanner és exact, scope-helyes same-name DTO-híd.
- Négy production code anchorból képzett workflow-global variable contract, kategóriánként
  külön minden-node és executable integration-inbound step listával.
- ProductOrderId-specifikus golden case és három generikus pozitív/negatív/szemantikai
  unit regresszióteszt.
- Részletes közös kézikönyvfejezet, rekonstrukciós leírás és v1.27.2 implementation report.

### Changed

- A lifecycle source resolver a későbbi Java object/event copy facteket nem engedi
  korábbi, bizonyított inbound origin fölé.
- Az exact root request path order/OpenAPI profilja MapStruct szerződésen át eljut a
  `productOrderId` célmezőhöz.
- A Mező-életút a közös `field_truth.workflow_scope` contractból felrajzolja a teljes
  kiválasztott BPMN scope-ot, külön `workflow scope` és `integration inbound` címkével.
- A Field 360 rendszer-KPI ugyanebből a kategóriaszűrt workflow-contractból egészíti ki
  az explicit lifecycle-touch rendszereket, így a részletpanel és az életút paritásban van.
- A gyökér-, dashboard- és help-verzió 1.27.2; az aktuális artefaktok újragenerálva.

### Fixed

- `productOrderId` origin és technikai adatgazda: **Cart2Order**, HIGH/0.99.
- A hamis EPC/Product Inventory elsőforrás-lánc eltűnt; a Product Inventory csak az
  explicit későbbi lifecycle-rendszerhatásban maradhat.
- Jelenlegi típus: string; jelenlegi contract hossz: explicit
  `UNBOUNDED_BY_CURRENT_CONTRACT`; 21/21 order alapján UUID, min/max/P95 36, javasolt 36.
- Aktuális WSI scope: 187 tényleges BPMN node-on elérhető, 110 executable integration
  stepnek inbound változó. Event node nem jelenik meg külső API-küldésként.

### Removed

- Funkció, route, adat, fallback, evidence vagy exportformátum nem lett törölve.
- Csak a későbbi Java DTO-copy téves origin-jogosultsága szűnt meg; auditnyomként megmarad.

### Verification

- Teljes current-snapshot generálás: **PASS**; 11 category, 307 step, 18/27 aktív
  Swagger, 203 operation, 973/7 184 verified/raw mapping, 5 261 exportrekord.
- Compile: **PASS**.
- Field export/provenance tesztek: **52/52 PASS**.
- Teljes unit/integration discovery: **113/113 PASS**.
- Dashboard product truth: **45/45 PASS**.
- Truth convergence: **PASS**; 5 261/5 261 claim integritás, 39 P1 source gap és 1
  külön publikált conflict.
- Field truth precision: **PASS**; 17 golden case, **95/95 assertion**, source coverage
  99.2587%, concrete type 99.8289%, current length 99.9810%.
- Teljes-populációs cardinality audit: **FAIL, nem blocking baseline**; 32 owner-, 4 type-,
  4 length identity eltérés és 9 rövidnév-ütközés maradt. Claim/context/identity és
  affected-system egyediség/deduplikáció PASS.
- Release pipeline: **PASS**, döntés `STATIC_PASS`; product truth, 113 teszt,
  reliability, UX/accessibility, security, AI honesty és commercial readiness PASS.
- Élő browser QA: **PASS** a v1.27.2 masteren. Pontosan 1 Cart2Order origin kártya,
  187 workflow-step (77 scope-only + 110 integration inbound), 15 downstream rendszer,
  0 konzol warning/error, 0 oldal- és timeline-overflow.

### Regression check

- A category/step/milestone/Swagger/operation/mapping/record baseline változatlan.
- Az Excel/HTML Export, Repository és Swagger refresh, BPMN/Dataflow/Endpoint/Planner,
  Field 360, detail és négypaneles collapse/restore szerződés nem változott.
- A POM üres inbound id esetén továbbra is generál fallback UUID-t; csak az aktuális WSI
  evidence-scope elsődleges ownerének téves felülírása szűnt meg.
- A workflow darabszám dinamikus snapshotadat, nem hardcoded állandó.

### Known issues

- A teljes-populációs cardinality audit nem zöld a fenti, más identityket érintő
  evidence-gapek miatt; ezeket külön fejlesztési körben kell forrásból feloldani.
- Az aktív ProductOrder contract nem deklarál maxLength-et. A 36 ezért megfigyelt és
  javasolt érték, nem hamisan visszaírt jelenlegi szerződéses limit.
- A statikus workflow-contract nem runtime trace és nem szervezeti adatgazda-certifikáció.

## 1.27.3 — 2026-08-27 — Felső görgetés, kategóriazárt field truth és üzleti specifikáció

### Miért

A széles master- és portable táblák vízszintes görgetősávja a frame alján volt, ezért
hosszú listáknál a felhasználónak előbb a tartalom végére kellett jutnia. Ezzel párhuzamosan
a Field lineage kategória nélküli globális fallbackje más order category evidence-ét is
beengedhette az aktuális nézetbe: ez okozhatta, hogy a `productOrderId` életútjában az EPC /
Product Catalog és Product Inventory tévesen első forrásként jelent meg. A felhasználó
egyértelműen kérte, hogy a field- és step-létezést az aktuális config/BPMN/kód bizonyítsa,
és a teljes forrásfeloldási módszer üzleti specifikáció szinten dokumentált legyen.

### Added

- Közös `ui/top-scrollbar-controller.js`, amely kizárólag valóban túlcsorduló keretek fölé
  helyez felső vízszintes görgetősávot, kétirányban szinkronizálja az eredeti scroll
  pozíciót, figyeli a dinamikus DOM-/méretváltozást, valamint billentyűzetes és ARIA
  scrollbar-szerződést biztosít.
- Hét részes üzleti truth/source specifikáció a
  `system_reconstruction_documentation/business_truth_specification/` mappában:
  követelmények és fogalmak, forráshierarchia, döntési szabályok, category/step scope,
  típus/hossz/domain, `productOrderId` worked example és refresh/export/QA governance.
- A workflow-contract új `scope_basis` és `evidence_paths` auditmezői, továbbá explicit
  `PROVEN_SINGLE_ORIGIN_VIA_WORKFLOW_VARIABLE` és
  `PROVEN_SINGLE_TYPE_VIA_WORKFLOW_VARIABLE` állapotok.
- Negatív category-scope és shared top-scroll szerződés-regressziótesztek.

### Changed

- A master dashboard és a portable HTML ugyanazt a felső scrollbar controllert ágyazza
  be; széles tábláknál, BPMN/SVG-, payload-, timeline-, panel-, modal- és drawer
  kereteknél a vezérlés a frame tetején jelenik meg.
- Aktív order category mellett a Field 360, Mező-életút, owner/origin, érintett rendszer,
  típus/hossz, quality KPI és truth-státusz kizárólag az adott kategória bizonyított
  rekordjait használja; globális fallback nincs.
- Workflow-variable category contract csak akkor jön létre, ha az aktív BPMN egzakt
  változóreferenciát tartalmaz, vagy az adott kategóriában production data-I/O evidence
  található. Generált fallback/prologue BPMN nem bizonyít üzleti scope-ot.
- A process-variable origin/owner és type/format/length csak akkor propagálható, ha a
  kategórián belüli lifecycle rekordok egyetlen, egymással egyező bizonyított eredményt
  adnak; ellenkező esetben a rendszer tartózkodik a feloldástól.
- A gyökér-, dashboard- és help carrier verzió 1.27.3; az aktuális master és portable
  artefaktok újragenerálva.

### Fixed

- `productOrderId` WSI Mező-életút: pontosan egy első forrás, `Cart2Order`; EPC/Product
  Catalog és Product Inventory nem jelenik meg első forrásként.
- A `productOrderId` WSI típusa `string (uuid)`, a jelenlegi contract hossza
  `UNBOUNDED_BY_CURRENT_CONTRACT`, a 21 értékmentes orderből megfigyelt és javasolt
  hossz 36.
- A mező nem kerül automatikusan mind a 11 order categoryba. Az aktuális snapshot csak
  három evidence-scope-ot igazol: B2B product order (12/9), B2C product order (12/9) és
  B2C-NewAcquisition-WSI (187/110), ahol az első érték a BPMN-node elérhetőség, a második
  az executable integration inbound step.
- Nem támogatott category esetén a nézet explicit
  `NO_FIELD_TRUTH_IN_SELECTED_CATEGORY` gapet mutat üres eredet-/életút-projekcióval.
- A hosszú adatminőségi táblák használatához nem kell a frame legaljára görgetni.

### Removed

- Funkció, route, exportformátum, adatforrás vagy evidence nem lett törölve.
- Csak a kategóriák közötti implicit UI-fallback és az ugyanazon mezőre több első
  forrást publikáló bizonyítatlan projekció szűnt meg.

### Verification

- Python compile és három érintett Node/ESM syntax check: **PASS**.
- Teljes unit/integration discovery: **114/114 PASS**.
- Dashboard product truth: **45/45 PASS**.
- Field truth precision: **PASS**; 17 golden case, **95/95 assertion**, source coverage
  99.2587%, concrete type 99.8289%, current length 99.9810%.
- Teljes release pipeline: **PASS**, döntés `STATIC_PASS`; product truth, lineage,
  reliability, UX/accessibility, security, AI honesty és commercial readiness kapuk PASS.
- Portable ZIP verifier: **PASS**; 5 261 mezősor, 5 059 quality sor, 977 investigation,
  hash-manifest, offline asset- és relationship-integritás PASS.
- Élő master browser QA: **PASS**; WSI timeline 1× Cart2Order első forrás, 0× EPC/Product
  Catalog első forrás, típus `string (uuid)`, 0 body-overflow és 0 warning/error.
- Élő portable browser QA: **PASS**; 120 renderelt quality sor, a felső scrollbar a
  tartalom fölött, `End` után bar és target `scrollLeft=11230`, 0 body-overflow és 0
  warning/error.
- Teljes-populációs cardinality audit: **FAIL, nem blocking és nem maszkolt baseline**;
  32 owner gap, 13 owner conflict, 4 concrete-type gap, 1 length gap, 4 length conflict,
  továbbá 9 rövidnév-ütközés 35 identity között. Claim/context/normalized identity,
  affected-system jelenlét és deduplikáció PASS.

### Regression check

- A snapshot baseline megmaradt: 11 category, 307 step, 18/27 releváns Swagger,
  203 operation, 973/7 184 verified/raw mapping, 5 261 exportrekord és 3 633 lineage mező.
- Excel/HTML Export, Repository/Swagger refresh, BPMN/Dataflow/Endpoint/Planner, Field 360,
  detail, deep link és négypaneles collapse/restore szerződés változatlan.
- A top-scroll presentation controller nem módosít adatot, API-t vagy route-ot; az alsó
  natív WebKit scrollbar vizuálisan rejtett, a target továbbra is natívan scrollozható.
- A scope darabszámok dinamikusan az aktuális inputból készülnek; nincs hardcoded
  category-, step- vagy origin-lista.

### Known issues

- A teljes-populációs cardinality audit fennmaradó evidence-gapjei más identityket is
  érintenek; ezek nem oldhatók fel találgatással vagy rövidnév-összemosással.
- Az aktív WSI BPMN jelenlegi autoritatív példánya nem tartalmaz szó szerinti
  `productOrderId` referenciát; ezért a WSI scope `CATEGORY_FIELD_EVIDENCE` alapon,
  production DTO/data-I/O és workflow anchorokból igazolt. A régi `_bpmn_latest` példány
  nem autoritatív input.
- A `STATIC_PASS` nem runtime trace és nem szervezeti adatgazda-certifikáció.

## 1.28.0 — 2026-08-27 — Evidence-fact, teljes identity és fail-closed publishability

### Miért

A független elemzés és a kód auditja igazolta, hogy a truth engine több helyen rövid
mezőnévre, DTO target-populálásra vagy categoryn kívüli fallbackre támaszkodott. Emiatt
egy downstream DTO-ban jelen lévő azonos nevű mező első forrásnak tűnhetett, és azonos
erősségű inkompatibilis originjelöltek egyetlen flat értékké fűződhettek. A javítás célja
a publikált tények precisionjének védelme: bizonyítékhiánynál gap, konfliktusnál abstention,
nem pedig confidence- vagy coverage-optimalizált találgatás.

### Added

- Külön, raw-value-free `_lineage_output/qa/field_source_candidate_audit.json`, amely
  category, teljes identity, relation, lifecycle, evidence és gépi döntési ok szerint
  tartalmaz minden accepted/rejected/blocked/published source candidate-et.
- `tools/verify_truth_publishability.py` nyolc blocking invariánssal: origin/owner
  egyediség, short-name tilalom, current/observed length szétválasztás, candidate
  publishability, rejection reason, raw-value mentesség és auditméret-kapu.
- Golden candidate fixture-ek és külön precision tesztek a rövidnév-, DTO-populálás- és
  multi-origin hibák ellen.
- Részletes source candidate/publishability rekonstrukciós dokumentáció és frissített
  fejlesztői help/governance prompt.

### Changed

- A truth kulcs és cardinality scope category + teljes field identity alapú; rövid név
  csak keresési index és névütközés-observation.
- A Java builder/setter scanner az expressiont vizsgálja: literal/konstans/generator
  belső creation; exact typed getter value-preserving mapping; dinamikus expression
  verifikáció nélkül nem publikálható origin.
- A MapStruct wildcard feloldás csak egyértelmű model namespace esetén hoz FQCN edge-et.
- Explicit category step-keresés nem esik vissza más category azonos step ID-jára.
- Workflow origin/type propagáció csak exact typed identityből történik; leaf fallback
  `REJECTED_SHORT_NAME_ONLY` auditdöntés.
- Inkompatibilis legkorábbi originjelöltek joined string helyett
  `UNRESOLVED_EVIDENCE_GAP` / `ABSTAINED_EVIDENCE_CONFLICT` állapotot kapnak.
- A candidate audit külön artefakt, nem ágyazódik minden business field rekordba; stabil
  fact ID és cikluskorlát védi a mapping gráf méretét.
- A gyökér-, dashboard- és help carrier verzió 1.28.0.

### Fixed

- EPC `ProductSpecificationRefFVO.atType` és Product Inventory
  `ProductRelationship.atType` többé nem kapcsolódik csak a közös `atType` levélnév
  alapján; a getteres target-populálás nem válik első forrássá.
- DTO builder/setter target többé nem automatikus belső creation.
- Kategóriák között újrahasznált BPMN step ID nem szivárogtat stepet másik categoryba.
- Egy flat scope-ban több inkompatibilis origin/owner többé nem publikálható egyetlen
  összefűzött igazságként.
- A cardinality auditor nem mossa össze a külön categorykban vagy DTO/pathokon létező
  azonos leaf name-eket.
- A scanner most felismeri a teljesen kvalifikált lokális Java konstruktort is; az exact
  typed getter-lánc a Cart2Order `ProductOrder.id` eredetét a POM entityn és
  `ProcessFlowParametersRequest` workflow DTO-n át viszi tovább leaf-name fallback nélkül.
- A WSI `productOrderId` mező-életút ismét Cart2Order első forrást és technikai ownert,
  string típust, valamint 187 category-scoped workflow lépést mutat; EPC és Product
  Inventory nem jelenhet meg alternatív első forrásként.

### Removed

- Funkció, route, exportformátum, refresh képesség vagy bizonyítékforrás nem lett törölve.
- Kizárólag a nem bizonyítható short-name, DTO-populálás és cross-category fallback
  jogosultsága szűnt meg; minden ilyen candidate auditnyomként megmarad.

### Verification

- Python compile: **PASS**.
- Teljes unit/integration baseline: **129/129 PASS**.
- Dashboard product truth: **45/45 PASS**.
- Step evidence precision: **PASS**, 307 step / 99 verified operation.
- Truth publishability: **PASS, 8/8 hard invariant**; 5 261 field és 22 976 candidate.
- Golden truth/candidate/workflow: **PASS, 114/114 assertion**; 17 truth + 3 candidate
  + 1 workflow case.
- Source coverage: **FAIL**, 98.7075% < kötelező 99%; 65 evidence gap és 3
  fail-closed konfliktusscope.
- Concrete type coverage: 99.8289%; current length coverage: 99.9810%.
- Cardinality: **FAIL**, 68 owner gap, 9 type gap és 1 length gap; több publikált
  owner/type/length konfliktus nincs.
- Valós in-app browser QA: **PASS**, v1.28.0; a WSI `productOrderId` életút Cart2Orderből
  indul, a részletpanel és alsó lineage sáv megjelenik, konzol warning/error 0.
- Teljes pipeline: ingest/index/mapping/compile/tests/publishability/step precision PASS;
  összesített **FAIL/NO-GO** kizárólag a dokumentált source-coverage és cardinality
  evidence-gapek miatt.

### Regression check

- Snapshot baseline: 11 category, 307 step, 18/27 releváns Swagger, 203 operation,
  973 verified mapping és 5 261 field rekord.
- Dashboard/Excel/HTML közös truth package, Repository/Swagger refresh, route-ok,
  credential-kezelés, BPMN/Dataflow/Endpoint/Planner és collapse szerződés változatlan.
- Candidate audit growth gate megakadályozza a ciklikus mappingből vagy rekordonkénti
  beágyazásból eredő artefaktrobbanást.

### Known issues / release-döntés

- A v1.28.0 jelenlegi release-döntése **NO-GO**: a 99%-os source coverage és a blocking
  teljes-populációs cardinality kapu nem zöld.
- Legalább 16 további full identity exact production RECEIVE/CREATE evidence-e szükséges
  a 99%-os forráskapuhoz. Ezt confidence-emeléssel vagy rövidnév-összemosással tilos
  pótolni.
- A statikus snapshot nem runtime trace és nem szervezeti adatgazda-certifikáció.

---

## 1.29.0 — 2026-08-27 — Strukturált evidence, claim namespace és lineage gráf

### Miért történt

A v1.28.0 már megszüntette a rövidnév-, cross-category és DTO-populálás-alapú hamis
origint, de a `tobefixed.md` elemzés több, valóban nyitott szerkezeti rést azonosított.
Az evidence factek provenance-e nem volt eléggé strukturált; az egyes truth-dimenziók
egy közös claim rekordban maradtak; a conditional Java fallbacket nem lehetett külön
normál és védelmi ágra bontani; nem volt exportálható típusos lineage-edge registry; a
golden pontosság pedig nem közölt claim-dimenziónként külön precisiont.

### Added

- Strukturált evidence fact szerződés stabil `fact_id`, `claim_type`, repository,
  commit SHA, file/line, source/target identity, relation, observed system context és
  strukturált evidence scope mezőkkel.
- Minden 5 261 truth contexthez pontosan 11 külön `value/status/basis` claim namespace:
  identity, category, step, operation, origin, owner, current type, declared length,
  observed profile, recommendation és affected system.
- Típusos, irányított és raw-value-free `lineage_graph_edges` registry; a teljes indexben
  6 143 edge, ebből 5 215 publikált origint támogató edge.
- Ternary és `Optional.orElse` / `orElseGet` feltételes value-flow felismerés;
  `CONDITIONAL_INTERNAL_FALLBACK`, `FALLBACKS_TO` relation és
  `REJECTED_CONDITIONAL_FALLBACK_NOT_PRIMARY_ORIGIN` reason.
- Három választható exportoszlop: conditional origin status, fallback kind és fallback
  evidence, közös többmondatos oszlopszótár-magyarázattal.
- Excel `Lineage gráf` munkalap; bővített `Truth claim-ek` és `Evidence factek` lap.
- Portable HTML evidence detail és típusos gráftábla ugyanabból a közös package-ből.
- Claim-dimenziós precision, origin abstention rate, golden false-positive rate és
  conflict preservation rate a field truth QA riportban.
- Részletes rekonstrukciós fejezet, implementációs riport és páros v1.29.0 versioning
  requirement/AI-control fájl.

### Changed

- A truth evidence többé nem csak szöveges path/hash; repository snapshot és
  source/target relation szinten auditálható.
- A scanner fact, a lineage edge és a publikált claim külön réteg. A scanner nem ad
  közvetlen owner/origin döntést.
- Conditional belső fallback megtartja a normál exact typed upstream mappinget, de nem
  emelhető elsődleges originné. A ProductOrder ID normál ága Cart2Order, a POM UUID csak
  üres inbound ID-nél aktiválódó valós védelmi ág.
- Az Excel/HTML renderer nem számol új truthot; a common package szűrt gráfját és
  strukturált factjeit jeleníti meg.
- Exportoszlopok száma 164-ről 167-re, help contract 1.29.0-ra nőtt.

### Fixed

- A conditional upstream + internal fallback nem omlik egyetlen `CREATE_INTERNAL`
  állítássá és nem írhatja felül a bejövő origint.
- Egy összesített golden PASS többé nem rejtheti el, hogy valamely claim-dimenzió
  precisionje eltér; minden értékelt dimenzió külön jelentésben szerepel.
- Evidence auditnál visszakereshető, mely repository commit és konkrét fájl/sor adta a
  relationt; az egyszerű evidence szöveg nem az egyetlen provenance.
- Portable package hiányos claim namespace, structured fact vagy lineage edge esetén
  fail-closed módon hibásnak minősül.

### Removed

- Funkció, route, refresh, credential-, repository-, Swagger- vagy exportformátum nem
  lett törölve.
- Kizárólag a conditional belső fallback elsődleges-origin jogosultsága tiltott; az ág
  audit evidence-ként és gráfélként megmarad.

### Verification

- Python compile és JSON parse: **PASS**.
- Node syntax: **PASS**.
- Teljes unit/integration: **130/130 PASS**.
- Dashboard product truth: **45/45 PASS**.
- Step evidence precision: **PASS**, 307 step / 99 verified operation.
- Truth publishability: **PASS, 8/8 hard invariant**; 5 261 field / 22 976 candidate.
- Golden truth/candidate/workflow: **PASS, 114/114**.
- Dimenziós golden precision: origin 43/43, owner 14/14, current type 33/33,
  declared length 12/12, recommendation 8/8, step binding 1/1; mind **100%**.
- Golden false-positive rate: **0**; conflict preservation rate: **1,0**; origin
  abstention: 68/5 261, azaz 1,2925%.
- Portable ZIP: **PASS**; 5 261 field, 23 432 evidence fact, 5 713 szűrt graph edge,
  manifest/offline/relationship/truth/structured-evidence hiba 0.
- Excel: **PASS**, 30/30 munkalap render, 0 formulaerror, 5 261 soros HTML paritás.
- Élő portable browser QA: **Not available**, mert a böngésző biztonsági policyje a
  helyi `file://` artefaktot blokkolta; a korlátozást nem kerültük meg.
- Teljes pipeline: ingest/index/mapping/compile/tests/publishability/step precision PASS;
  összesített **FAIL/NO-GO** a dokumentált coverage és cardinality gapek miatt.

### Regression check

- Snapshot: 11 category, 307 step, 18/27 releváns Swagger, 203 operation, 973 verified
  mapping, 5 261 field, 5 607 system-field és 167 választható exportoszlop.
- Truth claim: 5 261; claim namespace: 57 871; evidence fact: 23 432; committal
  bizonyított fact: 1 840; typed graph edge: 6 143.
- Current/observed/suggested type és length külön claim maradt; affected systems nem
  szolgál visszafelé originforrásként.
- Repository/Swagger refresh, credential-kezelés, route-ok, deep linkek és master
  dashboard viselkedése változatlan.

### Known issues / release-döntés

- Source coverage: **FAIL, 98,7075% < 99%**; 65 evidence gap és 3 fail-closed conflict.
- Cardinality: **FAIL**, 68 owner gap, 9 concrete-type gap, 1 current-length gap;
  többszörös publikált owner/type/length conflict nincs.
- A v1.29.0 feature-kör implementált, de a termék kiadási döntése **NO-GO**, amíg a
  blocking source-coverage és cardinality kapu nem zöld.
- A statikus snapshot nem runtime trace és nem szervezeti adatgazda-certifikáció.

---

## 1.30.0 — 2026-08-27 — Portable folyamatvizualizáció és Excel-paritás

### Miért történt

Az exportált HTML-ből hiányzott a master dashboard két legfontosabb vizuális nézete,
az integration endpoint térkép és az adatfolyam/Sankey, miközben a Step/milestone oldal
egy mezőkeresés mellett tévesen `0 step` állapotot adott. A vezetői Hatásvizsgálat
keskeny kártyákba omlott, friss export után a böngésző régi sidecart használhatott, a
teljes BOTH Excel pedig a korábbi 6 GB worker heap mellett kifogyott a memóriából.

### Added

- Package schema `bpmn-lineage-export-package/1.5` három közös vizuális adatkörrel:
  307 `process_steps`, 81 `integration_edges` és 221 `sankey_links`.
- Offline, kattintható és kereshető `Adatfolyam`, `Endpoint térkép` és
  `Step / milestone` portable HTML nézet.
- Category-zárt milestone→component→system Sankey és component→integration endpoint
  térkép URL-, config-, step-, field- és evidence-drill-downnal.
- Billentyűzetes SVG node/edge aktiválás, fókusz, ARIA szerep és leíró címke.
- Három Excel auditlap: `Step - milestone`, `Endpoint térkép`, `Sankey kapcsolatok`.
- Portable verifier process-visual integritás-, metrika- és dangling-ID kapu.
- Workbook verifier az új lapok szerződésével és mind a 33 lap renderelésével.
- Közös help fejezet a portable folyamatnézetek használatához és értelmezéséhez.

### Changed

- A Step/milestone leltár a kiválasztott mezősorok helyett az aktív BPMN-modellekből
  készül; field link csak exact identity-scoped evidence esetén kerül a stepre.
- A globális field keresés exact step binding hiányában a teljes aktív topológiát és
  külön fail-closed magyarázatot ad, nem hamis üres találatot.
- A portable sidecar iframe version/schema/export-timestamp cache kulcsot kapott.
- A Hatásvizsgálat vezetői összefoglalója stabil 7/5 oszlopos elrendezést használ.
- A teljes workbook izolált worker heap-limitje 6 144-ről 8 192 MB-ra nőtt, a
  launcher és az újraépítési runbook ezzel egyezik.
- A gyökér, dashboard és help carrier verzió 1.30.0.

### Fixed

- A Step/milestone export többé nem mutat `0 step`-et csak azért, mert a keresett mező
  nincs exact identityvel az aggregált step-re kötve.
- `Map`/`Set` iterator tömbként kezelése többé nem üríti ki a category- és gráflistát;
  minden ilyen konverzió explicit `Array.from(...)`.
- Az új shell nem tölthet be böngészőcache-ből korábbi export sidecart.
- A Hatásvizsgálat kártyái 1280 px-en nem törnek olvashatatlan keskeny oszlopokba.
- A teljes 33 lapos BOTH export 1 055 408 becsült cellánál nem omlik össze 6 GB OOM-mal.

### Removed

- Termékfunkció, route, exportformátum, repository/Swagger refresh, credential- vagy
  truth-forrás nem lett törölve.
- Nem került be hardcoded folyamat-, endpoint- vagy Sankey-adat; a rendererek saját
  truth-heurisztikája továbbra is tiltott.

### Verification

- Python/JSON compile: **PASS**.
- Node syntax: **PASS**.
- Teljes unit/integration: **131/131 PASS**.
- Dashboard product truth: **45/45 PASS**.
- Portable ZIP verifier: **PASS**, 5 261 field, 23 432 fact, 5 713 szűrt graph edge,
  307 process step, 125 milestone, 81 integration edge, 221 Sankey link, 0 hiba.
- Excel: **PASS**, 33/33 munkalap renderelt, 0 formulaerror, 17 rendszertab megmaradt.
- Élő portable browser: **PASS**; Sankey 63 node / 75 csoportosított kapcsolat,
  Endpoint 42 node / 81 edge, Step 307/307, keyboard drill-down PASS, console error 0.
- `git diff --check`: **PASS**.
- Teljes pipeline: ingest/index/mapping/compile/tests/publishability/step precision PASS;
  összesített **FAIL/NO-GO** a dokumentált truth coverage/cardinality kapuk miatt.

### Regression check

- Az export mindhárom új vizuális nézete és Excel-lapja ugyanazt a package 1.5
  rekordkészletet használja; külön HTML-heurisztika nincs.
- A korábbi 30 workbook lap, 17 rendszernézet, mező-, quality-, payload-, evidence- és
  lineage-gráf adat megmaradt; az új teljes munkafüzet 33 lap.
- Repository/Swagger refresh, credential-kezelés, master route-ok, field truth,
  conditional fallback, claim namespace és raw-value redaction nem változott.

### Known issues / release-döntés

- A v1.30.0 export feature-slice minden célzott kapuja zöld.
- A teljes termék release továbbra is **NO-GO**: source coverage 98,7075% < 99%; a
  cardinality auditban 68 owner-, 9 concrete-type- és 1 current-length-gap maradt.
- A vizualizációk statikus snapshotot mutatnak, nem production runtime trace-et.

---

## Lineage OS 2.0.0-preview.1 / core 1.30.0 — 2026-08-28 — Párhuzamos UI-carrier

### Miért történt

A megrendelői döntéshez a meglévő Classic 1.30.0 és a külön prompt pack alapján
megtervezett Lineage OS vizuális irány egyszerre, egymás felülírása nélkül demózandó.
Mindkettőnek ugyanazt az evidence/truth snapshotot és teljes funkciókészletet kell
használnia, és az új designnak az offline HTML exporton is meg kell jelennie.

### Added

- Külön `_lineage_output/dashboard_os.html` master carrier, saját
  `2.0.0-preview.1` presentation-verzióval és explicit `1.30.0` core-kötéssel.
- Prompt-pack alapú scoped OS design system: dark precision shell, ikonrail, világos
  adat-workspace, Evidence Lens, graph focus, responsive és reduced-motion állapotok.
- Additív runtime adapter az öt fő nézet és nyolc alfunkció eredeti vezérlőinek
  proxyzására, Classic visszalinkkel.
- OS portable HTML theme és `ui_variant` manifest auditmező, változatlan common
  package/sidecar/13-tabos funkciókészlettel.
- Reprodukálható OS builder, Classic/OS launcher-választó, négy contract teszt,
  funkcióvédelmi mátrix, demóútmutató és rekonstrukciós dokumentáció.

### Changed

- A normál generátor a Classic carrier után külön OS carriert is készít.
- A launcher új `-Variant Classic|OS` paramétert kapott; az alapérték továbbra is
  Classic.
- Az export szerver csak allowlistelt presentation flag alapján választ Classic vagy
  OS portable shellt; a szűrés, common package és Excel nem ágazik el.

### Fixed

- A Classic portable export az eredeti háromargumentumos rendererhívás külön ágán
  marad, így az OS-bővítés nem változtatja meg a korábbi alapértelmezett szerződést.
- Az OS brand az aszinkron Classic bootstrap után is stabilan megmarad.
- A Classic fájl felülírása build-szintű immutability és payload-hash kapuval tiltott.

### Removed

- Funkció, route, adatforrás, truth claim, exportnézet, Excel-lap, credential- vagy
  refresh-képesség nem lett törölve.
- A Classic 1.30.0 carrier nem lett átnevezve és nem kapott OS stílust.

### Verification

- Python compile és Node syntax: **PASS**.
- Teljes unit/contract/integration: **135/135 PASS**.
- Classic immutability és Classic/OS embedded payload equality: **PASS**.
- Élő master browser: **5/5 view és 8/8 alfunkció PASS**.
- OS portable smoke: **PASS**, package schema 1.5, `ui_variant=os`, 13 tab,
  Sankey, endpoint drawer és Step/milestone linkek.
- 1280×720 responsive geometry: **PASS**, oldal-overflow 0, rail control minimum 44 px.
- Teljes külső WCAG és többböngészős vizuális labor: **NOT RUN**.

### Regression check

- Classic SHA-256: `FCF17EB5259DCD31B75DB0CD5473E7C2972A6797F1627931E93E8E273FE993F7`,
  az OS build előtt és után változatlan.
- Classic és OS ugyanazt a beágyazott `lineage-data` payloadot használja.
- Az Excel, a field truth index, az origin/owner/type/length/category/step/endpoint/
  affected-system logika és a common export package változatlan közös authority.
- A Classic launcher és portable renderer továbbra is default.

### Known issues / release-döntés

- A Lineage OS presentation **preview**, a megrendelői választás után szükséges a
  végleges semantic version és teljes külső WCAG/többböngészős vizuális audit.
- A core 1.30.0 ismert truth coverage/cardinality NO-GO állapota változatlan; a design
  nem tölti ki és nem rejti el a gapeket.
- A statikus snapshot továbbra sem production runtime certainty.

---

## Lineage OS 2.0.0-preview.2 / core 1.30.0 — 2026-08-28 — Referenciahű UI-kompozíció

### Miért történt

A `preview.1` biztonságosan létrehozta a külön OS-carriert, de a látványtervek
képernyőarchitektúrája helyett túlságosan theme-szinten alkalmazta azok vizuális
nyelvét. A felület ezért a vártnál sötétebb maradt, a nézetek nem kapták meg a
referenciák saját munkapad-kompozícióit, 1280 px szélességen pedig a fix jobb panel
használhatatlanul keskenyre szorította a gráfot.

### Added

- 64 px magas globális OS fejléc öt főnézettel, Evidence-belépéssel és globális
  keresővel.
- 52 px széles, kizárólag alfunkciókat tartalmazó ikonrail Classic visszalinkkel.
- Sankey háromzónás guide és teljes vásznas fókusz mód, visszanyitható Context és
  Evidence dockkal.
- Valódi BPMN milestone-node-okból készülő kattintható milestone-ribbon.
- Aktuális field/detail evidence-ből épülő Field 360 tényrail, koncentrikus
  hatásgyűrűk és technikai lineage-váltó.
- Kijelölhető Mapping táblázat jobb oldali publishability/trace Lens-szel.
- Loader audit journey az aktuális scanner-csoportokból, evidence sorokból és
  deduplikált fájlokból.
- Kattintható System landscape a meglévő 27 rendszerkártyából.
- Portable `data-os-tab` presentation state és nézetfüggő világos/sötét drawer.

### Changed

- A master layout sötét category context, világos elemzővászon és nézetfüggő Lens
  kompozícióra váltott.
- 1360 px alatt a nyitott detail overlay drawer, ezért 1280×720-on a középső
  elemzővászon kb. 942 px széles marad.
- A portable OS appbar a globális master shellt követi, miközben a tartalom
  olvasható világos evidence-workspace marad.
- Az OS presentation verzió `2.0.0-preview.2`; a core továbbra is `1.30.0`.

### Fixed

- Megszűnt a „csak besötétített Classic” megjelenés.
- Megszűnt a brand és a főnézetek duplikációja az ikonrailen.
- Javítva a felső navigáció örökölt lila gombstílusa és a sötét category kártyák
  névkontrasztja.
- A Field 360 most az eredeti technikai tracer helyén jelenik meg, nem alatta.
- A DOM-megfigyelés attribútumírása idempotens és frame-debounced; megszűnt az
  önmagát gerjesztő szinkronhurkok lehetősége.

### Removed

- Sem Classic funkció, route, filter, collapse, modal, adatforrás, truth claim,
  exportnézet, workbook-lap vagy API nem lett eltávolítva.

### Verification

- Node syntax és Python build: **PASS**.
- Élő 1280×720 master geometry: **PASS**, `scrollWidth=1270` a 1280-as viewportban,
  main workspace 942 px, detail overlay.
- BPMN ribbon: **21/21 aktuális milestone**.
- Field 360: **3 fact card / 4 ring**, aktuális `productOrderId` contexttel.
- Mapping workbench: **10 aktuális sor / 1 kijelölt trace**, keyboard-képes sorokkal.
- Loader audit journey: **4/4 szakasz**, 1668 aktuális auditrekord és 913
  deduplikált forrásfájl a vizsgált snapshotban.
- System landscape: **27/27 rendszer**.
- Teljes automatizált suite: **136/136 PASS (66,928 s)**; a portable csomag
  schema-, manifest-, hash-, lineage-, operation-, evidence- és process-visual
  ellenőrzése: **PASS**.

### Regression check

- Classic SHA-256 változatlan:
  `FCF17EB5259DCD31B75DB0CD5473E7C2972A6797F1627931E93E8E273FE993F7`.
- A Classic és OS beágyazott payload SHA-256 értéke azonos:
  `ED4829F5F28BC863B7D75DD2E0E236859B057EBBA5767FD18ABE5BB501F161F1`.
- Az új komponensek kizárólag meglévő DOM/evidence értékeket olvasnak; saját
  origin-, owner-, type-, length-, step- vagy system-resolver nem került a UI-ba.
- Az Excel és a common export package változatlan közös authority.

### Known issues / release-döntés

- A presentation preview marad a megrendelői Classic/OS designválasztásig.
- A teljes külső WCAG és többböngészős labor továbbra is szükséges a végleges OS
  semantic release előtt.
- A core 1.30.0 ismert fail-closed truth coverage/cardinality NO-GO állapota
  változatlan és látható marad.

---

## Lineage OS 2.0.0-preview.3 / core 1.30.0 — 2026-08-28 — Nyolc referencia-képernyő adatvezérelt rekonstrukciója

### Miért történt

A `preview.2` már helyreállította a világos elemzővászon és sötét OS shell
alaparchitektúráját, de több nézet továbbra is a Classic kompozíció stílusozott
változata maradt. A felhasználói elvárás a nyolc átadott látványterv tényleges
képernyőszerkezetének alkalmazása volt: nézetenként eltérő munkapad, Lens,
topológia, filterbar, táblázat és fókusz mód, a meglévő funkciók és adatok
felülírása nélkül.

### Added

- Adatfolyam Command View valódi háromoszlopos forrás–folyamat–rendszerhatás
  topológiával, görbékkel, kiemelt útvonallal, minimappal és Evidence Lens-szel.
- Teljes képernyős Data Mapping Workbench aktuális mapping sorokkal,
  source–transform–target trace-szel és publikálhatósági jobb panellel.
- Evidence Explorer release-quality munkapad statikus evidence-hálóval,
  kapuösszesítővel, evidence-táblával és Resolution Lens-szel.
- BPMN Story Map aktuális category stepjeiből és milestone-jaiból, tényleges
  integration-lane csoportosítással, ribbonnal és step evidence panellel.
- Adatfolyam Focus Mode teljes elemzővászonnal és visszanyitható Context/Evidence
  dockokkal.
- Field 360 origin-, szerződés-, hatás- és evidence ténykártyákkal, valamint
  koncentrikus mező/origin/folyamat/rendszer hatásgyűrűkkel.
- Data Loader Audit, amely a jelenlegi statikus snapshot scanner- és
  evidence-regisztereit mutatja, kitalált betöltéstörténet nélkül.
- Domaincsoportos Rendszerkatalógus és System Lens az aktuális 27 rendszerből és
  category-scope kapcsolatokból.
- OS-aware QA exportkapcsoló (`--ui-variant os`) a reprodukálható portable
  vizuális regressziós artefakt létrehozásához.

### Changed

- Az OS builder read-only módon publikálja a már dekódolt közös `DATA` és `STATE`
  objektumot a prezentációs adapternek; a Classic fájlt továbbra sem módosítja.
- Az OS runtime a nézetek saját vizuális kompozícióját az aktuális category,
  field, step, mapping, rendszer- és evidence-adatokból építi.
- Az OS presentation verzió `2.0.0-preview.3`; a termék core és gyökér `VERSION`
  szándékosan `1.30.0` marad.
- A hordozható HTML azonos OS shellben tartja meg az Adatfolyam, Endpoint térkép
  és Step/milestone kattintható common-package nézeteket.

### Fixed

- Megszűnt az a megközelítés, amely a referenciaképeket főleg szín- és
  sötéttéma-inspirációnak kezelte.
- Javítva a mapping KPI/topológia ütközése, a Field 360 1280 px-es gyűrűmérete,
  a fejléc brand-duplikációja és a rendszerkatalógus lapos, domain nélküli listája.
- A fókusz mód a termék saját „Teljes nézet” vezérlőjével működik, és nem veszi át
  az eredeti gráf zoomkezelőjének szerepét.
- A portable Step/milestone nézet a teljes 307 aktív lépést jeleníti meg, nem
  hamis nulla rekordot.

### Removed

- Nem lett eltávolítva Classic carrier, route, filter, modal, exportformátum,
  Excel-lap, truth-claim, repository/Swagger refresh vagy credential funkció.
- Nem került a kódba referenciaképről átmásolt, fiktív üzleti adat.

### Verification

- Node syntax és Python compile: **PASS**.
- Teljes automatizált suite: **136/136 PASS (50,875 s)**.
- Portable verifier: **PASS** — 5 261 field, 307 step, 125 milestone, 81
  integration edge, 221 Sankey link, 181 operation, minden manifest hash érvényes.
- Élő böngészős vizuális ellenőrzés: Command View, Mapping, Evidence, Loader,
  Systems, Story Map, Focus Mode, Field 360 és portable Adatfolyam/Endpoint/Step
  nézet: **PASS a támogatott lokális Chromium környezetben**.
- A sandboxolt első teljes tesztfutás 32 ideiglenesfájl-írási hibával környezeti
  **FAIL** volt; ugyanaz a suite normál Windows tempjoggal 136/136 PASS.

### Regression check

- Classic SHA-256 változatlan:
  `FCF17EB5259DCD31B75DB0CD5473E7C2972A6797F1627931E93E8E273FE993F7`.
- Classic és OS közös beágyazott payload SHA-256:
  `ED4829F5F28BC863B7D75DD2E0E236859B057EBBA5767FD18ABE5BB501F161F1`.
- A presentation adapter kizárólag olvassa a közös modellt; origin-, owner-,
  type-, length-, category-, step-, endpoint- és affected-system resolver nincs
  benne.
- A portable export ugyanazt a schema 1.5 common package-et és sidecart használja;
  az OS flag csak allowlistelt presentation-ág.

### Known issues / release-döntés

- A presentation továbbra is preview a Classic/OS megrendelői döntésig.
- Külső WCAG-labor, Safari/Firefox és dedikált mobil-eszköz mátrix **NOT RUN**.
- A core 1.30.0 ismert 71 blokkolt quality sora és 98,7075%-os source coverage
  állapota változatlan; ez adatminőségi NO-GO, nem UI-regresszió.

---

## lineage-core 1.0.0 / frontend contract 1.0.0 / core 1.30.0 — 2026-09-01 — Tenant-független komponenshatár és handoff

### Miért történt

A termék továbbfejlesztéséhez a UI-t és a forrásokból felépülő BPMN/processz-,
lineage- és payload-logikát külön átadható komponensekre kellett bontani. A
változás célja a multitenant működés és az, hogy egy frontend-fejlesztő vagy
Copilot a GitLab/GitHub, BPMN, Swagger és order-minták nélkül is tovább tudja
fejleszteni a felületet érvényes read-model fixture alapján. A meglévő Classic
és Lineage OS dashboardot, exportot és truth-logikát nem írtuk át.

### Added

- `lineage_core/contracts.py`: versionált `TenantScope`, `SourceManifest`,
  `AnalysisResult` és `ReadModel` szerződés.
- `lineage_core/sources.py`: repository/BPMN/OpenAPI/config/order-sample
  felismerés, SHA-256 manifest, generated/cache/credential kizárás nyers adatok
  beágyazása nélkül.
- `lineage_core/tenant.py`: validált tenant/workspace/project azonosítók,
  traversal-védelem és izolált artifact útvonalak.
- `lineage_core/graph.py`: explicit BPMN/process node- és edge-összeállítás;
  hiányzó végpontok diagnosztikaként megmaradnak.
- `lineage_core/read_model.py`: tiszta process projection és determinisztikus
  hordozható payload helper; a UI nem inferál hiányzó category/step rekordot.
- `lineage_core/export_package.py`: egy közös, hash-elhető envelope Excel és
  portable HTML fogyasztóknak.
- `lineage_core/pipeline.py`: Protocol-alapú ingest → analyze → read-model
  pipeline, atomikus manifest/read-model írással.
- `lineage_core/adapters/existing_dashboard.py`: opt-in kompatibilitási bridge a
  jelenlegi generátorhoz, minden futás külön temporary outputtal.
- `lineage_core/cli.py`, `lineage_core/VERSION`, `lineage_core/README.md`.
- `frontend/contract.json`, `frontend/README.md`, `frontend/VERSION`: explicit
  UI handoff és nem-inferáló renderer szabályok.
- `docs/ARCHITECTURE_SEPARATION_MULTITENANT.md` és 10 új boundary teszt.

### Changed

- A fejlesztési dokumentációban rögzítettük a frontend/import/elemzés/read-model
  felelősségi határokat és a külön átadható fájlkészletet.
- A kötelező versioning controller mostantól külön rögzíti a core/frontend,
  tenant-path, manifest-ID és közös export-envelope invariánsokat.
- A legacy adapter `--output` paraméterrel tenant- és futásizolált ideiglenes
  könyvtárat használ; a közös `_lineage_output` nem kerül megosztásra.
- A core CLI alapértelmezett manifest-only módja megmaradt; a legacy dashboard
  adapter csak explicit `--mode legacy-dashboard` kapcsolóval futtatható.
- A root `VERSION=1.30.0`, Classic/OS carrier, generált payload és help-lock nem
  változott; az új package-ek saját `1.0.0` szerződésverziót kaptak.

### Fixed

- Megszűnt annak kockázata, hogy két tenant ugyanabba a generált outputba írjon.
- A nem bizonyított, hiányzó vagy dangling process-kapcsolat nem javul csendben
  hamis edge-dzsé; látható diagnosztikaként marad.
- Az analyzer más snapshotból származó eredménye pipeline-szinten elutasításra
  kerül.
- A frontend handoff most egyértelműen elválik a forrásadatok runtime
  hozzáférésétől.

### Removed

- Semmi a meglévő termékből nem lett törölve, átnevezve vagy felülírva.

### Verification

- Bundled Python `compileall`: **PASS**.
- Új boundary/isolation suite: **10/10 PASS**.
- Teljes meglévő unittest suite az új tesztekkel: **146/146 PASS (56,648 s)**.
- A sandboxolt temp-futtatás környezeti permission hibája után az engedélyezett
  Windows runtime-ban minden teszt zöld lett.

### Regression check

- Classic SHA-256 változatlan:
  `FCF17EB5259DCD31B75DB0CD5473E7C2972A6797F1627931E93E8E273FE993F7`.
- A meglévő OS/Classic közös payload- és exportút nem módosult.
- A core package nincs automatikusan bekötve a régi generator default útjába;
  a bridge és CLI opt-in, ezért rollback esetén a legacy carrier önmagában fut.
- A root VERSION/help contract nem kapott eltérő verziót.

### Known issues / release-döntés

- A jelenlegi legacy scanner tényleges claim-resolverének teljes, runtime
  párhuzamos tenant-integrációja külön, következő migration slice; most csak a
  stabil adapter-határ és izolált staging készült el.
- Storage ACL, titkosítás, retention és külső auth továbbra is deployment-
  felelősség; az alkalmazás scope- és snapshot-integritást biztosít.
- A teljes UI- és export-generálás továbbra is a meglévő common package-ből
  történik, amíg a következő parity gate egy új analyzer bekötését nem engedi.

