# VERSIONING CONTROL — BPMN Lineage

Ez a fájl a projekt kötelező verziózási vezérlőpromptja. A changelog rövid,
kronologikus szállítási nyom; a két versioning rekord a követelmény-, döntés-,
végrehajtás- és bizonyítékszintű részletes dokumentáció.

## Vezérlőprompt minden fejlesztési körhöz

> Fejlesztést végzel a BPMN Lineage terméken.
>
> 1. Olvasd végig a `changelog.md`-t, ezt a fájlt, a legutóbbi rekordpárt,
>    `recreation_prompts/00_master_context_and_business_logic.md`-t és az érintett
>    modulhoz tartozó promptot/specifikációt.
> 2. Rögzítsd a baseline-t: aktuális `VERSION`, dashboard-verzió, snapshot ID,
>    releváns darabszámok, teszteredmények és ismert problémák.
> 3. Ne állíts inputból nem bizonyítható tényt; a statikus elemzés nem runtime evidence.
> 4. Kódolás előtt sorold fel az érintett invariánsokat és visszagörgetési tervet.
> 5. Implementálj kompatibilis, migrálható slice-ban; adat- vagy sémavesztéshez
>    külön felhasználói jóváhagyás és dokumentált migráció szükséges.
> 6. Futtass arányos unit, contract, integration, golden-fixture, security,
>    browser vagy performance ellenőrzést; csak a ténylegesen futott kapu lehet PASS.
> 7. Frissítsd a changelog indexét és appendeld a történeti blokkot.
> 8. Készíts két páros rekordot azonos dátum/package/verzió prefixszel.
> 9. A munka csak akkor kész, ha a változás, a miért, a követelmények, a
>    verifikáció, a regressziós állapot és a fennmaradó kockázat dokumentált.

## Fájlnév

```text
versioning/<YYMMDD>_<NN>_v<VERSION>_<slug>.md
versioning/<YYMMDD>_<NN>_v<VERSION>_ai-dev-prompt.md
```

- `YYMMDD`: a kör helyi dátuma.
- `NN`: aznapi kétjegyű change-package sorszám.
- `VERSION`: a release vagy dokumentációs baseline verziója.
- `slug`: rövid, kötőjeles scope.

## Verziószabály

- Patch: kompatibilis hibajavítás vagy kisebb dokumentációs korrekció.
- Minor: új termékképesség, parser, nézet, API vagy governance gate.
- Major: törő schema/API/azonosító- vagy működésváltozás.
- Tisztán tervezési kör nem emeli automatikusan a runtime verziót; az aktuális
  baseline verzió alatt dokumentálható, egyértelmű `docs-only` scope-pal.
- A `VERSION` az általános carrier; a `pom_lineage_dashboard.py`
  `_DASHBOARD_VERSION` értékének release-kor egyeznie kell vele.
- Párhuzamos, külön demózható UI-carrier saját presentation-verziót kaphat, ha a
  közös core-verziót külön fájlban rögzíti, a Classic carriert nem írja felül, és
  byte-azonos beágyazott adatpayloadot használ. A variáns nem emelheti és nem
  módosíthatja a gyökér `VERSION` értékét önálló core release nélkül.

## Részletes összefoglaló kötelező szekciói

1. Fejléc: verzió, dátum, package, scope, státusz.
2. Cél és autoritatív felhasználói követelmény.
3. Kiinduló állapot és mérési baseline.
4. Functional és non-functional requirements, egyedi requirement ID-kkal.
5. Added, Modified, Fixed és Removed fájl-/modulszinten.
6. Adat-, API-, schema-, UX-, security- és governance hatás.
7. Elfogadási kritériumok és requirements traceability.
8. Regressziós invariánsok és összehasonlító eredmény.
9. Pontos verification parancsok, exit kódok és eredmények.
10. Rollback/migrációs terv.
11. Fennmaradó kockázatok, NOT RUN kapuk és következő handoff.

## AI development record kötelező szekciói

1. Objective és authoritative user requirement.
2. Files inspected before editing.
3. Assumptions és prohibited shortcuts.
4. Exact execution steps.
5. Files expected to change.
6. Requirement-to-file-to-test matrix.
7. Verification commands és completion rule.
8. Divergence from previous és rollback trigger.

## Állandó regressziós invariánsok

- A Classic és a választható UI-carrierek külön HTML belépési pontok. Ugyanazt a
  generált gzip/base64 dashboard payloadot, ugyanazt a `field_export_index.json`
  truth-indexet és ugyanazt az export common package-et fogyasztják. UI-variáns
  origin-, owner-, type-, length-, category-, step-, endpoint-, affected-system-
  vagy payload-állítást nem számolhat újra; a Classic carrier alapértelmezett és
  változatlanul indítható marad.

- 11 támogatott folyamatkategória.
- WSI 21 kanonikus mérföldkő összesen, amelyből 2 prologue.
- Activate Resources: nincs SOM.
- Consent Administration: `POST /v1/consents`, lista body.
- Resource Allocation: GET.
- Communication Notification: lista body és canonical endpoint.
- Minden WSI mérföldkőn kód szerinti igazság.
- Offline standalone export, JSON/CSV kimenet és Windows-kompatibilitás.
- A master dashboard egyetlen standalone HTML marad; nagy snapshotját determinisztikus
  gzip/base64 carrier tárolja és natív böngésző API tölti be explicit loading/error/retry
  állapottal. Tömörítetlen második modell vagy hálózati függőség nem vezethető be.
- A compound field kereső origin/target listája kizárólag az aktuális exportrekordokból
  képzett `field_truth` bizonyítékot használhat. Első step, első rendszer vagy
  `UNRESOLVED_EVIDENCE_GAP` alapján forrást választani tilos.
- Az Export Excel- és HTML-renderere mindig ugyanazt a verziózott, szűrt csomagmodellt fogyasztja. Új mező, szűrő, sorrend, szerep, típus/hossz vagy payload-kapcsolat csak mindkét formátum és a parity gate egyidejű frissítésével szállítható.
- A mezőszintű truth profil csak payload-irány, HTTP response-státusz, OpenAPI schema-kompozíció és egzakt strukturális identity szerint egyeztetett bizonyítékokat konvergáltathat. A request/response, sikeres/hibás response, `oneOf`/`anyOf` alternatíva és orderminta-forrás állításait tilos összemosni; valódi ellentmondásnál vagy hiánynál kötelező az abstention, az ok és a feloldási teendő.
- A beadott orderek csak értékmentes, egzakt path-alapú megfigyelési evidence-ek. Suffix/leaf egyezés alapján idegen DTO-hoz nem kapcsolhatók, nem bizonyítanak origint vagy megengedett domaint, és a dokumentum-lefedettséget, null előfordulást, valamint a megfigyelt/deklarált eltérést külön kell publikálni.
- A statikus BPMN-, Git-kód-, config-, OpenAPI- és order-snapshot nem nevezhető minden lehetséges runtime állapot abszolút igazságának. Minden truth rekord kötelező hatóköre `CURRENT_STATIC_MULTI_SOURCE_SNAPSHOT_NOT_RUNTIME_CERTAINTY`; a release gate a bizonyítékok teljességét és belső integritását igazolja, nem a jövőbeli runtime forgalmat.
- A HTML export offline, önhordozó ZIP: `index.html`, a megjelenített adatmodellt gzip/base64 formában tartalmazó `data/export-data.html`, valamint SHA-256 fájllistás `manifest.json`. Az adatdokumentum forrás-ellenőrzött, sandboxolt `postMessage` csatornán adja át a modellt; a `file://` működés nem támaszkodhat szerverre, hálózatra vagy külső JavaScriptre.
- Exportba nem kerülhet repository-/Swagger-forrásfájl, credential, token vagy nyers orderérték. A payload csak aktuális derivált szerkezeti/redaktált evidence lehet, és önmagában nem teremthet lineage-t.
- PII/secret leak nulla; real sample provenance megőrzött.
- Legacy self-test 45/45, küszöbgyengítés nélkül.
- Dinamikus drawer/modal tartalom minden belső linkjét létrehozáskor vagy delegáltan kell
  kötni; a link jelenléte önmagában nem elfogadási bizonyíték, a célállapotot élő browser
  teszttel kell igazolni.
- Governált vizsgálati assetet kizárólag a teljes `field_identity` aggregálhat; a
  `normalized_field` és a rövid levélnév csak keresési/mapping-segédkulcs. Az Excel
  `Investigation` és a portable `Vizsgálatok` nézet ugyanazt a szűrésfüggetlen
  `data.investigations` regisztert köteles használni.
- Step-, milestone-, endpoint- és stepből származó rendszerkitettség csak akkor nevezhető
  identity-szintűnek, ha ugyanaz a field identity + order category + fájl + sor + evidence
  aláírás egyetlen konkrét stephez kötődik. Több stepre rávetített, újrahasznált evidence
  kötelező státusza `AMBIGUOUS_REUSED_EVIDENCE_EXCLUDED`; auditnyomként megmarad, de a
  governált expozíciót nem növelheti.
- Step KPI endpointot kizárólag konkrét Java code-truth HTTP method+path bizonyítékból,
  request/response mezőt pedig csak az ezzel egzakt módon egyező aktív OpenAPI operation
  sémájából számolhat. Kategória-, azonos-stepnév-, komponens- vagy integrációszintű
  jelölthalmaz kizárólag auditnyom; bizonyítékhiánynál `—` és explicit gap kötelező.
- Az alsó Mező-életút panel explicit mezőválasztáskor automatikusan megnyílik. Saját
  collapse/restore állapota megmarad, de csak teljes field identityhez egyértelműen kötött
  stepet és bizonyított forrás-/célrendszert rajzolhat; a kizárt rávetítések száma látható.
- Desktopon az elsődleges nézetnavigáció és a master alfunkcióinak eszközsora külön
  grid-sorban marad. A feliratos ikon-gombok nem zsugorodhatnak; navigációs módosításnál
  1280 és 1600 px-en élő geometriai ellenőrzéssel kell igazolni a nulla blokk- és
  gombütközést, valamint a nulla oldal-szintű vízszintes overflow-t.
- A scannereknek ki kell zárniuk saját generált `_lineage_output`,
  `_process_lineage_output` és `_bpmn_process_output` könyvtáraikat. Nyers scanner-jelölt
  csak auditadat; termék-facing lineage-t kizárólag okkóddal verifikált mapping képezhet.
- A snapshot builder ugyanezeket a generált könyvtárneveket az inputgyökerek bármely
  mélységében kizárja. Csak név szerint allowlistelt gyökérartefakt (jelenleg
  `_lineage_output/code_source_of_truth.json`) lehet kivétel.
- Azonos nevű, eltérő objektumok közötti DTO-copy érvényes lineage. Java utility-call,
  technikai config/security/exception/test evidence vagy többértelmű operation-kötés
  nem jelenhet meg bizonyított üzleti adatmozgásként.
- Minden origin- és típusállításnak explicit grade/confidence és evidence scope értéke van;
  `GAP`/`CONFLICT` állapotot a UI és az export nem alakíthat bizonyított ténnyé.
- A master első fókuszálható eleme látható skip linket biztosít a munkaterülethez. Minden
  modal-alapú alfunkciógomb explicit `aria-pressed` állapotot tart fenn, bezáráskor pedig
  visszaadja a fókuszt az indító vezérlőnek.
- A részletpanel kezdetben és collapse után ténylegesen rejtett, ezért nem foglalhat canvas-
  területet; kiválasztásra megnyílik, visszaállító vezérlővel újra elérhető marad.
- UI release előtt 1600, 1280, 768 és 390 px szerződést kell ellenőrizni: desktopon nulla
  navigációs ütközés és oldal-overflow, mobilon minden kritikus eszköz elérhető és a
  munkaterület egyoszlopos. A végleges átadási viewportot vissza kell állítani.
- A portable export verifier kötelezően ugyanazt a package-sémaverziót validálja, amelyet
  az exporter manifestje kiír; sémaverzió-emelés csak együtt módosítható.
- A master és portable navigáció ikonja külső asset/CDN nélkül, egységes inline SVG
  rendszerből készül; minden kritikus művelet látható szöveges címkét is megtart.
- Portable template módosítása után a hosszú életű export-szervert újra kell indítani.
  Release artefakt csak akkor fogadható el, ha a generált HTML az aktuális template
  contract markerét és a várt navigációs ikonokat ténylegesen tartalmazza.
- A kanonikus mezőazonosító megőrzi az objektumútvonal pontjait és a tömbhatárt:
  `category.name`, `CATEGORY_NAME`, `category` és `category[]` nem mosható össze.
- OpenAPI leaf/suffix profil csak az aktuális integration, operation és order-category
  kontextus pontos egyezésével válhat típus- vagy tartomány-evidence-szé. `UNSCOPED`
  mezőhöz suffix-találatot választani tilos.
- Típus- vagy tartománykonfliktusnál nincs automatikus nyertes: a feloldott érték üres,
  a confidence 0, a jelöltek és evidenciák külön auditmezőben maradnak.
- Egy autoritatív contract-deklaráció és egy attól eltérő example/order megfigyelés nem
  deklarációs típuskonfliktus. A contract-típus megmarad, a mintaeltérés külön
  `OBSERVED_VALUE_SCHEMA_NONCONFORMANCE` státuszt, P0 kaput és auditált eltérőtípust kap;
  a teljes truth claim mindaddig fail-closed gap, amíg az inputot nem korrigálják.
- Feloldatlan originhez auditált candidate system és evidence basis adható, de egyik
  candidate sem publikálható originként explicit producer/response/mapping bizonyíték nélkül.
- Java mapper egyetlen elem-DTO útvonala csak akkor köthető OpenAPI/order tömbmezőhöz, ha
  ugyanabban az order categoryban az `object.field → object[].field` identity egyetlen
  source candidate-re vezet. Nested, leaf-only, cross-category vagy többjelöltes találatnál
  kötelező az abstention; a mapping evidence-nek mindkét identityt meg kell őriznie.
- Java member declaration típus-evidence lehet, de adatmozgást önmagában nem bizonyít.
  Teszt-, konstans-, utility-, MDC/diagnosztikai és gyenge szintetikus step-evidence
  product-facing lineage-ból okkóddal kizárandó és darabszámmal auditálandó.
- Az exportált adatgazda kizárólag bizonyított technikai provenance owner. Szervezeti,
  jogi vagy governance felelőst külön autoritatív törzsadat nélkül állítani tilos.
- Az érintett rendszerek lánca szerepkódolt és evidence-alapú; feloldatlan rendszer-token
  nem nevezhető át hasonló ismert rendszerre, és nem hozhat létre rendszerlapot.
- Export schema-2.4 field truth változás csak az Excel- és HTML-renderer, kereső, minőségi
  nézet, portable sidecar, verifier és parity teszt egyidejű frissítésével szállítható.
- Az affected-system vagy rendszerkatalógus-tagság önmagában nem origin evidence. Külső
  response-originhez egyszerre kell egzakt current code-truth vagy production operationId
  hívás, azonos integration aktuális OpenAPI 2xx terminális mezője és tényleges production
  object/member/getter olvasás. A 4xx/5xx, olvasatlan response és cross-system leaf kizárt.
- A teljes OpenAPI request/response contract a payload explorer része marad; field lineage-be
  csak kódban ténylegesen használt path kerülhet. A response identitás operation/DTO-névtérben
  marad, és a technikai owner jellege `EXTERNAL_RESPONSE_ORIGIN`.
- Minden választható exportoszlopnak egy közös, többmondatos verziózott leírása van. Ugyanez
  jelenik meg a dashboard hover/fókusz súgójában, az Excel `Oszlop-szótár` lapján és a
  portable HTML szótár/fejléc súgójában; hiányzó leírás fail-fast release hiba.
- Az evidence reliability külön source, data, type, domain, system-impact, runtime/sample
  és diversity dimenzióból készül. P0 konfliktus legfeljebb 19, P1 source provenance gap
  legfeljebb 39, kritikus system-impact gap legfeljebb 44, P2 type gap legfeljebb 49,
  P3 domain gap legfeljebb 69, P4 sample corroboration gap legfeljebb 84 lehet; erős
  részpontszám hard capet nem írhat felül.
- A kattintható quality backlog pontosan minden P0–P4 rekordot tartalmaz; P5 kontrollált
  rekord nem javítási backlog. A dashboard, Excel és portable HTML ugyanazt a priority,
  gate, score, failure-mode és required-action szerződést fogyasztja.
- A lokális launcher egy port listenert csak akkor állíthat le, ha a process command line
  bizonyítja az aktuális projekt `field_export_server.mjs` példányát. Sikeres újraindítás
  feltétele a helyes health verzió és az új process PID-jével egyező port owner.
- A `system_reconstruction_documentation/` a termék-, architektúra-, truth-, UX-, export-,
  security-, release-, runbook- és adatszerződések önálló újraépítési forrása. Input,
  schema, route, algoritmus vagy runtime lifecycle változásakor ugyanabban a fejlesztési
  körben frissítendő.
- Külső enrichment originhez nem elegendő, hogy egy Java fájl használja az adott klienst.
  A getter receiverének explicit külső DTO-típusból kell származnia, vagy ugyanabban a
  lexikális metódushatókörben bizonyított taint-propagációval kell rendelkeznie.
- Verziózott belső konfiguráció csak teljes `@ConfigurationProperties` prefix + Java
  property member + YAML key lánccal lehet origin. Belső config külső rendszerként vagy
  response-evidence-ként nem publikálható.
- Mapping target rendszer csak outbound adapter és az aktuális component-katalógus egyedi
  nem belső ownere alapján állítható. Ambiguous owner esetén abstention kötelező; a target
  faceta külön rendszerértékeket tartalmaz, nem összefűzött kompozit címkéket.
- Claim-szám csökkenésekor kötelező baseline-diff: a közös claim-ek origin/priority
  változását és az eltűnt szerepkategóriákat külön kell közölni. False-positive
  szintetikus evidence eltávolítása nem nevezhető üzleti adatvesztésnek, de bizonyítani kell.
- Verziózott Java szabálymező csak production `@Builder` deklaráció és az aktuális kódban
  kizárólag determinisztikus literál/enum/static-constant assignment együttállásával lehet
  belső origin. Egyetlen dinamikus/request/local assignment az egész memberre fail-closed
  kizárás; csak exact mapping-source identity kaphat lifecycle factet.
- A termék- és fejlesztői kézikönyv egyetlen autoritatív forrása a
  `ui/help-content.hu.json`. A `content_version`, a gyökér `VERSION` és a dashboard carrier
  verziója release-kor kötelezően azonos; eltérés fail-fast generálási hiba. Funkció,
  navigáció, evidence/truth/quality szemantika, input/scanner/resolver, export schema,
  security-, refresh-, teszt- vagy release-folyamat változásakor ugyanabban a körben
  frissítendő a help contract. A master dashboard, portable HTML és Excel csak ezt a közös,
  hash-elt szerződést renderelheti; rendererbe másolt párhuzamos kézikönyv tiltott.
- A help release gate legalább a fejezetszámot, fogalomtárat, egyedi ID-ket, kötelező
  dashboard/portable scope-ot, dinamikus tokeneket, content hash-t, Excel munkalapot,
  dashboard/portable keresést és belső tartalomjegyzék-navigációt ellenőrzi. A
  dokumentáció megléte önmagában nem PASS: a generált artefaktban és élő böngészőben is
  működnie kell.
- A Field 360 és minden impact nézet kizárólag a közös, aktuális `field_lineage` és
  `field_truth` read modelt vetítheti ki; külön UI-resolver, first-hit, leafnév- vagy
  affected-system-alapú inference tilos. A Dataflow mátrix marad kompatibilis és
  alapértelmezett, az Impact csak explicit második mód.
- Hatásvizsgálati változás ugyanabban a change package-ben frissíti a master dashboardot,
  az Excel `Impact analysis` lapot, a portable HTML `Hatásvizsgálat` nézetet, a közös
  kézikönyvet és a parity teszteket. Mindhárom ugyanazt a szűrt exportcsomagot használja.
- Nagy Excel-munkafüzet nem épülhet a hosszú életű loopback szerver folyamatában, ha a
  használt könyvtár memóriát tart vissza. Az izolált worker temp package/workbook fájljait
  success és error ágon is törölni kell; két egymás utáni teljes export kötelező kapu.
- A master workspace bal oldali kategóriapanelje, jobb oldali részletpanelje, alsó field
  lineage timeline-ja és footere egymástól függetlenül, a térbeli helyüknek megfelelő
  irányban összecsukható és visszaállítható. Az állapotváltás megőrzi az aktuális route-ot,
  categoryt és field-kijelölést; `aria-expanded`/`aria-controls`, billentyűzetes fókusz és
  látható restore vezérlő kötelező. Perzisztálni csak nem érzékeny UI-boolean értékeket
  szabad; tárolási hiba nem törheti a dashboardot.
- A generált swimlane SVG minden kártyatartalmát saját kártyahatárára klippeli, miközben
  a keretet nem vágja le. A sequence-szám számára fenntartott hely, az integration badge
  maximális szélessége, az élvégpontok clearance-e és a lane-en belüli terminális esemény
  kötelező geometriai invariáns; desktop és mobil nézetben body-overflow nem keletkezhet.
- Kizárólagos UI-polish körben presentation-only diff szükséges: adatresolver, route,
  eseménykezelő, DOM-szerződés, export schema és üzleti logika nem módosítható. A polish
  központi szemantikus tokenekből, meglévő komponensosztályokra épülő CSS override-okból
  és dokumentált responsive szabályokból állhat; új párhuzamos komponens tilos.
- Premium shell kiadásakor kötelező a 1900/1280/768/390 vizuális baseline, navigációs
  ütközés-, body/panel-overflow-, filter control-height-, detail drawer-, modal- és négy
  paneles collapse/restore ellenőrzés. A build és unit PASS önmagában nem vizuális PASS.
- Generált Java modell típusát csak egzakt Maven `inputSpec→modelPackage` execution vagy
  pontos dependency-version→lokális OpenAPI title/version kötés bizonyíthatja. Dependency
  vagy package-egyezés önmagában origin evidence nem lehet; a JSON/YAML `allOf` öröklést
  és az OpenAPI→Java névtranszformációt a generatorral azonosan kell kezelni.
- FQCN mezőtípushoz egyszerű Java classnév csak akkor kapcsolható, ha a deklaráció
  fájlútja ugyanazt a teljes package+class suffixet bizonyítja. Azonos egyszerű osztály-
  vagy leafnév globális típusegyezése tilos.
- Field-truth release-kapu külön méri a legalább 99%-os origin-, konkrét konfliktusmentes
  típus- és jelenlegi hosszstátusz-lefedettséget. Az explicit `any` nem konkrét típus.
  Coverage nem nevezhető pontosságnak; a külön kézzel kurált golden corpus 100%-os
  assertion PASS-a is kötelező.
- Egy resolved single origin nem tartalmazhat összefűzött több rendszert. Több bizonyított
  runtime producer branch/operation scope nélkül nem publikálható lapos originmezőben:
  kötelező az abstention és a külön candidate/conflict audit. Provenance segédfact nem
  növelheti az üzleti movement/field sorok számát.
- Az „összes mező teljes és egyedi” állításhoz külön teljes-populációs cardinality audit
  kötelező. Ez claim/context ID egyediséget, full field identity konszolidációt, pontosan
  egy proven ownert, konkrét típust, explicit current length-t és egy deduplikált canonical
  affected-system halmazt ellenőriz. Azonos rövid levélnév eltérő DTO-ban nem mosható össze;
  FAIL baseline nem nevezhető release PASS-nak és csak evidence-alapon oldható fel.
- Korábbi, bizonyított inbound vagy response-origin után végrehajtott Java `new`, builder,
  constructor, setter vagy DTO/event copy nem teremthet új origint. A későbbi
  object-creation fact auditnyom marad, de az időben korábbi forrásláncot nem írhatja felül.
- Implicit MapStruct same-name mezőhíd csak egzakt egybemenetű source DTO→target DTO
  production mapper szerződéssel, azonos mezőnévvel és kompatibilis order-category
  scope-ban képezhet lineage-t. B2B/B2C családok között, leaf-only egyezéssel,
  `ignoreByDefault` vagy explicit ignore esetén propagáció tilos.
- Workflow-global process variable külön evidence-szerep. A process-start populáció és az
  egzakt inbound-variable extractor együtt bizonyíthatja, hogy a változó minden tényleges
  BPMN node-on elérhető; külső rendszernek küldést csak executable integrációs stepnél
  szabad állítani. Event/node elérhetőségből endpoint-hívás nem következtethető.
- Aktív order category esetén field truth, owner/origin, típus/hossz, affected systems,
  quality KPI és Mező-életút kizárólag az adott category bizonyított rekordjaiból készülhet.
  Kategória nélküli globális fallback aktív category contextben tilos; hiány esetén explicit
  `NO_FIELD_TRUTH_IN_SELECTED_CATEGORY` abstention kötelező.
- Workflow-variable category contracthoz az aktív, autoritatív BPMN egzakt
  változóreferenciája vagy ugyanabban a categoryban production data-I/O field evidence
  szükséges. Generált fallback/prologue és régi cache/inputmásolat nem bizonyít üzleti
  scope-ot. A category step-készlete az aktuális BPMN/config snapshotból számítandó.
- Workflow-variable origin/owner vagy típus/hossz csak akkor propagálható, ha a categoryn
  belüli releváns lifecycle identitások egyetlen, egyező bizonyított állítást adnak. Több
  jelölt, konfliktus vagy hiány esetén a rendszernek tartózkodnia kell a feloldástól.
- Minden, ténylegesen vízszintesen túlcsorduló master- vagy portable HTML-frame tetején
  hozzáférhető felső scrollbar szükséges. A master és portable ugyanazt a controllert
  használja, a scrollpozíció kétirányban szinkron, a body-overflow nulla, és a dinamikusan
  létrejövő panel/modal/drawer/tábla is automatikusan felderítendő.
- A source scanner kizárólag candidate/evidence factet állíthat elő. Publikált origin és
  technikai owner csak `(order_category, full_field_identity, claim_type)` scope-ban,
  determinisztikus lifecycle/publishability kapu után keletkezhet. Leaf név, DTO-
  deklaráció, repository-közelség, affected-system tagság, SEND/RECEIVER vagy downstream
  member population önmagában nem origin evidence.
- Production Java object population expressionét osztályozni kell. Literál, compile-time
  primitive/String konstans és generált UUID exact target identityn belső creation;
  explicit típusú getter value-preserving mapping; feloldatlan vagy dinamikus expression
  auditcandidate. Setter/builder/new önmagában nem létrehozási bizonyíték.
- Minden source candidate döntése `PUBLISHED_SUPPORT`, `ACCEPTED_CHAIN_SUPPORT`,
  `REJECTED` vagy `BLOCKED_CONFLICTING_SCOPE`; minden elutasítás gépi rejection reasont
  kap. Confidence auditadat, inkompatibilis candidate-ek között soha nem winner rule.
- A source candidate audit külön, értékmentes QA-artefakt; nem része az Excel/portable
  üzleti exportcsomagnak. Evidence pathja korlátos, teljes alapja stabil hash, rekordszáma
  legfeljebb `max(10000, field_count × 25)`; túllépés mappingciklus miatti release FAIL.
- A release pipeline blocking része a truth publishability és a teljes-populációs
  cardinality audit is. A 100%-os golden assertion nem maszkolhat 99% alatti source/type/
  length coverage-et; a coverage növelése érdekében bizonyítatlan origin visszaadása tilos.
- Minden truth-alapot képező evidence fact strukturált claim type, repository/commit,
  file/line, source/target identity, relation és scope provenance-t hordoz. A scanner
  factje nem tartalmazhat kész owner/origin döntést vagy nyers orderértéket.
- Minden kanonikus truth context pontosan 11 külön claim namespace-et tartalmaz:
  identity, category, step, operation, origin, owner, current type, declared length,
  observed profile, recommendation és affected system. A namespace-ek evidence-e nem
  örökölhető egymásból implicit módon.
- Conditional ternary/Optional belső fallback külön `FALLBACKS_TO` relation és auditált
  lifecycle; a bizonyított normál inbound origint nem írhatja felül.
- A típusos, irányított lineage graph a közös package része. Excel és portable HTML
  ugyanazt a szűrt edge-regisztert rendereli, a portable gate pedig ellenőrzi az edge
  source/target/relation teljességét és raw-value-free jellegét.
- A portable process-, endpoint- és Sankey-vizualizáció kizárólag az aktív BPMN/config
  modellből képzett common package adatkört renderelheti. Ugyanennek veszteségmentes
  Excel auditlapja kötelező; külön renderer-heurisztika vagy kézzel rögzített él tilos.
- A portable shell és az export sidecar verzióazonosságát package-verziózott cache kulcs
  védi. Új shell régi sidecarral nem indulhat el csendben; a portable verifier a query
  paraméteres, egyetlen sidecar hivatkozást és a manifest hash-eket is ellenőrzi.
- JavaScript `Map.keys()`, `Map.values()` és `Set.values()` iterator rendezés/szeletelés
  előtt `Array.from(...)` konverziót igényel. Browser release gate-ben a categorylista,
  SVG node/edge szám és billentyűzetes drill-down nem lehet nulla.
- A teljes, rendszerenként bontott, 33 lapos workbook izolált, 8 192 MB heap-limitű
  workerben épül. Memóriahiba esetén adat-, sor-, munkalap- vagy formátumelhagyás tilos;
  a kapacitást vagy a streaming implementációt kell javítani.
- A portable Step/milestone nézet exact mező–step binding hiányában nem mutathat hamis
  nulla folyamatlépést. A teljes aktív BPMN-topológia megmarad, és külön fail-closed
  állapot jelzi, hogy a keresett mezőhöz nincs publikálható identity-scoped step kapcsolat.

## Component-boundary and multitenant invariants

- `lineage_core/` az import, analyzer-adapter, graph, read-model és common export
  határa; `frontend/` a presentation handoff. A frontend és egyik renderer sem
  olvas repositoryt, BPMN-t, Swaggert vagy order mintát, és nem számol újra truth
  claimet.
- A core közös bemeneti szerződése a `TenantScope → SourceManifest →
  AnalysisResult → ReadModel` lánc. Analyzer-eredmény csak az aktuális manifest
  ID-jával publikálható; más tenant vagy snapshot eredménye FAIL.
- Tenant artifact kizárólag validált
  `<storage>/<tenant_id>/<workspace_id>/<project_id>/` alatt írható. Traversal,
  path separator és reserved identifier kötelezően elutasítandó.
- Excel és portable HTML ugyanazt a `common_export_package` envelope-ot, manifest
  hash-t és filtered record ID-készletet fogyasztja. Renderer-paritástól eltérő
  második üzleti truth-modell tilos.
- `ExistingDashboardAnalyzer` csak opt-in compatibility bridge; futásonként
  ideiglenes outputot használ, és nem írhat megosztott legacy `_lineage_output`
  könyvtárba. Bekötése előtt common-package és quality-count parity gate szükséges.
- A `frontend/contract.json` a handoff ABI: érvényes `ReadModel` fixture-rel a UI
  fejleszthető forrásrepository nélkül; hiányzó adat gap/empty state, nem kitalált
  rekord.

## Honesty contract

- `STATIC PASS` nem jelent runtime vagy production PASS-t.
- `NOT RUN` soha nem értelmezhető PASS-ként.
- Generated sample, heuristic match és LLM-összefoglaló nem elsődleges evidence.
- Pontossági százalékhoz címkézett korpusz és reprodukálható mérés szükséges.
- A changelogba csak ténylegesen leszállított képesség kerülhet Addedként;
  terv vagy prompt külön `planned` státuszt kap.
