# LESSONS BANK — BPMN Lineage

Csak reprodukált, termékspecifikus tanulság kerülhet ide: esemény, ok,
megelőző szabály és gépi ellenőrzési lehetőség megadásával.

## L-001 — Idegen changelog hamis terméktörténetet hoz létre

- Esemény: a projekt changelogja és versioning rekordjai complyance.io tartalmúak voltak.
- Ok: referenciaanyag közvetlenül a projekt autoritatív history helyére került.
- Szabály: idegen referencia csak elkülönített `references/` helyen tartható;
  changelog és versioning kizárólag saját, bizonyított történetet tartalmazhat.
- Gépiesítés: tiltott idegen terméknevek szkennelése a governance fájlokban.

## L-002 — Zöld self-test sem bizonyít friss snapshotot

- Esemény: a 45/45 teszt zöld, miközben a dashboard modell régi abszolút rootot
  és korábbi generálási időt tartalmaz.
- Ok: a teszt a tartalmi feltételeket ellenőrzi, nem a workspace-frissességet.
- Szabály: release előtt kötelező snapshot manifest, root/config/input hash és
  freshness gate.
- Gépiesítés: a manifest rootját, config hashét és input maximális mtime-ját
  összevető release-kapu.

## L-003 — A statikus evidence nem runtime telemetry

- Esemény: kód/BPMN alapján könnyű tényleges futási sorrendet vagy gyakoriságot sugallni.
- Ok: a vizualizáció folyamatábrája erősebb bizonyosságérzetet kelt, mint az input.
- Szabály: minden claim source type, scope és confidence mezőt kap; runtime állítás
  csak hitelesített trace/log/metric connector után engedhető.
- Gépiesítés: source nélküli vagy scope nélküli claim release-gate hibát ad.

## L-004 — Fájljelenlét nem végrehajtási bizonyíték

- Esemény: a korábbi release runner több kaput pusztán szükséges fájlok létezése
  alapján PASS-ra állított, miközben a Python futtatás nem állt rendelkezésre.
- Ok: a governance artefaktumot összekeverte a működési bizonyítékkal.
- Szabály: kapu csak tényleges parancsból, exit kódból és megőrzött kimenetből kaphat
  PASS státuszt; belső FAIL esetén az orchestration is nem nulla kóddal áll le.
- Gépiesítés: fail-closed `release/gate_runner.py` és `tools/run_all.py`.

## L-005 — A másolt snapshot metaadata is regressziós input

- Esemény: a dashboard helyes tartalom mellett egy korábbi workspace abszolút rootját
  hordozta, a BOM-os CSV fejléc pedig hamis schema warningot okozott.
- Ok: a generátor megbízott a bemeneti metaadatban és nem normalizálta a kulcsokat.
- Szabály: generáláskor a tényleges workspace-root az autoritatív; CSV kulcsokat BOM
  és whitespace szempontból normalizálni, snapshotot pedig tartalomhash-sel rögzíteni kell.
- Gépiesítés: snapshot manifest root/hash gate és BOM-regressziós teszt.

## L-006 — Nyers integrációcímke külön rendszerlapot hozhat létre

- Esemény: az első XLSX-próbában ugyanaz a rendszer `consent` és
  `Consent Registry`, illetve fordított szórendű változatban külön lapot kapott.
- Ok: a field-evidence nyers integrációcímkéje elsőbbséget kapott a generált,
  kanonikus rendszerkatalógussal szemben.
- Szabály: rendszerorientált aggregáció előtt minden címkét az adott snapshot
  `systems_catalog` kulcsai alapján kell feloldani; statikus aliaslista tilos.
- Gépiesítés: raw-subset → canonical név unit teszt és exportált lapnév-audit.

## L-007 — Nagy JSON-t nem szabad teljes köztes sztringgé materializálni

- Esemény: a 163 MB-os dashboardmodell `json.dumps(...).write_text(...)` útvonala
  memóriahibát okozott és a célfájlt a kiírás előtt lenullázta.
- Ok: a modell mellett egy második, teljes JSON-sztring és a write buffer is
  egyszerre foglalt memóriát; a célfájl kiírása nem volt atomi.
- Szabály: nagy generált JSON-t `JSONEncoder.iterencode` használatával ideiglenes
  fájlba kell streamelni, majd siker után atomi cserét kell végezni.
- Gépiesítés: generátor-smoke, nem nulla outputméret és JSON parse ellenőrzés.

## L-008 — Új képesség nem válthatja le az autoritatív masterfelületet

- Esemény: az Excel-fejlesztés első bemutatása külön SaaS Control Center képernyőre
  került, miközben a felhasználói munkafolyamat mastere a Lineage Dashboard.
- Ok: a technikai képességet a legújabb felületi shellhez kötöttük a kanonikus
  navigáció és a helyhasználati invariáns ellenőrzése nélkül.
- Szabály: minden új elemzőfunkció a master dashboard nem redundáns alfunkciója;
  passzív részletpanel nem foglalhat tartósan canvas-területet.
- Gépiesítés: template-marker teszt, kezdeti rejtett állapot és click/open/
  collapse/restore browser E2E.

## L-009 — Evidence-sor nem azonos üzleti exportrekorddal

- Esemény: 69 589 nyers evidence-sor ismételte ugyanazokat a mezőket, a
  rendszerlapok pedig más rendszerek teljes step/API kontextusát örökölték.
- Ok: a workbook exportgranularitása közvetlenül a scanner evidence-granularitása volt.
- Szabály: főlap `mező × order category`, rendszerlap `mező × category × rendszer`;
  minden lista egyedi, a rendszerkontextus kizárólag rendszer-specifikus evidence-ből áll.
- Gépiesítés: duplikált evidence fixture, cross-system leakage unit teszt, projected-row
  dedupe és workbook lap-/sorszámaudit.

## L-010 — A step integrációja nem bizonyítja minden csatolt mező forrását

- Esemény: 878 EPC package-ből származó mezőrekordot a kapcsolt BPMN step
  Product Inventory vagy más elsődleges integrációja címkézett át; a Cart2Order
  pedig outbound URL hiányában teljesen kimaradt.
- Ok: a modell a folyamatlépés elsődleges célrendszerét összekeverte az upstream
  callerrel és a köztes adatdúsító forrással; a nested mezőket csak levélnévvel
  azonosította.
- Szabály: külön kell modellezni inbound source, enrichment source, direct
  receive, target és transformation szerepeket; erős file/object evidence
  felülírhatja a step címkéjét; nested mezőhöz teljes útvonal vagy namespace kell.
- Gépiesítés: OpenAPI owner/note alias teszt, EPC evidence-precedence teszt,
  teljes rendszerleltár és catalog-only státusz, Cart2Order/EPC workbook-lapaudit.

## L-011 — A helyes generátor rossz root mellett is készíthet hihető snapshotot

- Esemény: a végleges UI-regenerálás első próbája csak a `pom-repos` alkönyvtárat kapta
  rootként, ezért a dashboard 0 Swagger specet mutatott, miközben maga a generálás lefutott.
- Ok: a szűkebb root szintaktikailag érvényes volt, de nem tartalmazta a workspace-szintű
  BPMN-, Swagger-, order- és konfigurációs bemenetek teljes körét.
- Szabály: release dashboard kizárólag a workspace gyökeréből generálható; a 18 releváns
  Swagger, 203 operation, 11 kategória és 21 WSI milestone kötelező freshness guard.
- Gépiesítés: generálás utáni self-test és böngészős footer/KPI count audit; eltérő root
  esetén a release artifact automatikusan elutasítandó.

## L-012 — A hosszú életű export-szerver régi template-modult tarthat memóriában

- Esemény: a v1.13.2 ZIP friss adatverzióval, de a korábbi számozott portable navigációval
  készült, mert a Node szerver a v1.13.1 template importját tartotta memóriában.
- Ok: a statikus ESM import csak process-startkor töltődött be; a fájl módosítása nem
  hot-reloadolta a futó szerver modult.
- Szabály: portable template változás után kötelező a szerver restart és az aktuális
  template marker/ikonrendszer ellenőrzése a tényleges ZIP-ben.
- Gépiesítés: artefakt contract teszt, böngészős `.nav-key svg` darabszám és verzió-marker;
  eltérő template esetén a QA csomag automatikus elutasítása.

## L-013 — A destruktív mezőnormalizálás hamis típuskonfliktust hoz létre

- Esemény: a pontot, aláhúzást és `[]` tömbhatárt eltávolító kulcs 430 konfliktust,
  425 összetett feloldott típust és távoli objektumok közötti profile-átvételt okozott.
- Ok: a normalizált leaf-key az objektumszerkezetet felcserélhető karakterhalmazként kezelte;
  a globális OpenAPI suffix fallback ezt más integration scope-okkal tovább erősítette.
- Szabály: a kanonikus field identity strukturális és veszteségmentes; suffix csak pontos
  integration/operation/category kontextusban használható, `UNSCOPED` mezőnél soha.
- Gépiesítés: delimiter-, array-boundary-, cross-operation-, cross-integration- és
  conflict-abstention unit tesztek; pipe/modifier-bearing resolved-type release gate.

## L-014 — Java deklaráció nem bizonyít adatmozgást

- Esemény: 19 183 class member declaration, továbbá 19 760 teszt/konstans/utility/MDC/
  gyenge szintetikus evidence product-facing mezőmozgásként jelent meg.
- Ok: a scanner bármely stephez csatolt field evidence-et azonos erősségű lineage-ként
  kezelte, függetlenül attól, hogy deklaráció, diagnosztika vagy tényleges read/write volt.
- Szabály: deklaráció csak típus-evidence; üzleti mozgáshoz irány, objektum, fájl/repo,
  step és rendszerkontextus szükséges. Minden kizárás okkódja és száma auditálható marad.
- Gépiesítés: test/static/utility/MDC/declaration/synthetic fixture tesztek és teljes
  snapshot exclusion-count metadata gate.

## L-015 — A korrekt feloldó is használhatatlan lehet ismételt teljes bejárással

- Esemény: az első kontextuskötött field resolver ismételt category- és identity-szkennelése
  többperces generálást okozott ugyanazon változatlan adatokon.
- Ok: a profile-, source- és impact-feloldás minden exportrekordnál újra felépítette a
  category-lokális jelöltkészletet és a lifecycle indexet.
- Szabály: immutable snapshotból képzett category/identity/lifecycle cache megengedett,
  ha a cache kulcsa a teljes kontextust tartalmazza és nem lazítja az evidence policyt.
- Gépiesítés: teljes root-generálás időmérése, eredményazonossági teszt és cache nélküli/
  cache-elt fixture diff; v1.14.0 baseline 70,9 s teljes generálás.

## L-016 — A deklarációk kizárása response-origin pótlás nélkül forrásrendszereket tüntet el

- Esemény: a v1.14.0 Export origin facetje Cart2Orderre és EPC-re szűkült, miközben a
  production adapterkód SOM, Customer Orchestrator, Product/Resource/SAP Inventory és más
  rendszerek sikeres response mezőit is ténylegesen felhasználta.
- Ok: a Java member declaration helyesen megszűnt mozgásnak számítani, de az exporter a
  teljes Swagger response-ot vagy egyáltalán nem, vagy túl tágan tudta volna forrássá tenni.
  Az affected-system lista nem helyettesítheti a hiányzó mezőszintű origin evidence-et.
- Szabály: response-origin csak exact code operation binding + current OpenAPI 2xx terminal
  field + actual production object/member read együttállásából készülhet. A teljes contract
  payload explorer adat, nem automatikusan lineage; cross-system leaf propagation tilos.
- Gépiesítés: SOM 201/getter pozitív fixture, 400/error és más rendszer azonos leaf negatív
  fixture, origin facet golden set, response-fact/link/system metrikák és teljes package QA.

## L-017 — A bizonyítékok összegyűjtése még nem jelent helyes konvergenciát

- Esemény: ugyanazon levélnév request-, sikeres response- és hibás response-sémái hamis
  típuskonfliktust okoztak; az OpenAPI `oneOf` ágak megengedett uniója ütközésként jelent
  meg, az orderminták pedig suffix alapján idegen DTO-khoz is kapcsolódhattak. A
  forrásonkénti assertion egy közös observed-uniót írt vissza minden authorityhez.
- Ok: a resolver a bizonyítékdarabokat megtalálta, de nem őrizte meg elég szigorúan a
  payload irányát, HTTP response státuszát, schema-kompozícióját és a megfigyelés saját
  forráscsaládját. A strukturális identity lazítása a mintát szerződésnek láttatta.
- Szabály: request csak requesttel, sikeres response csak az adott 2xx státusz és operation
  response-sémájával konvergálhat; 4xx/5xx nem szivároghat át. `oneOf`/`anyOf` alternatíva
  deklarált unió, nem konfliktus. Order csak egzakt path vagy egzakt typed alias alapján
  kapcsolható, és minden authority kizárólag a saját deklarált/megfigyelt típusait állíthatja.
- Gépiesítés: irány- és response-status fixture, `oneOf` típus/enum union fixture, idegen DTO
  suffix-negatív teszt, forrásonkénti assertion teszt, 10-origin golden gate és a
  `tools/verify_truth_convergence.py` fail-closed snapshot-verifier.

## L-018 — A sikeres nagy export is regresszív, ha a következő exportot ellehetetleníti

- Esemény: az első v1.25.0 per-system BOTH export tiszta szerveren sikerült, de az
  artifact-tool több mint 5 GB working setet tartott vissza; ugyanabban a folyamatban a
  következő export `Out of memory` hibával zárult.
- Ok: a workbook és natív renderelőmemória a hosszú életű loopback szerver processzében
  maradt, ezért a funkcionális egyszeri PASS nem bizonyította az ismételhetőséget.
- Szabály: minden nagy Excel workbook külön, egyszer használatos Node workerben épül;
  a package- és xlsx-tempfájl success/error esetben is eltűnik. A master szerver csak a
  kérést koordinálja és a kész byte-okat szolgálja ki.
- Gépiesítés: két egymást követő, 72 oszlopos per-system BOTH export; mindkettő artifact-
  és manifest-verifikációja, a szerver export utáni working-set ellenőrzése, valamint
  worker marker contract teszt.

## L-019 — A normalizált leaf név nem vizsgálati asset-azonosító

- Esemény: az első investigation aggregáció 5 261 mezősort 112 rövid mezőnévre vont
  össze; például 428 külön `id` identity egyetlen assetként jelent volna meg.
- Ok: a kereséshez hasznos `normalized_field` elveszíti a DTO/FQCN/JSON-path scope-ot.
- Szabály: investigation, trust, quality és exposure aggregáció kulcsa kizárólag a teljes
  `field_identity`; rövid név és normalizált leaf csak kereséshez használható.
- Gépiesítés: asset count = unique identity count, missing identity = 0 és a 428 `id`
  asset = 428 unique identity invariant minden Excel/HTML package-ben.

## L-020 — Egy mező kódevidence-e nem bizonyít minden rávetített BPMN stepet

- Esemény: a `TaskFlowMapper.java:142 .code(error1.getCode())` ugyanaz az evidence
  116 B2C stepre került rá, és a korai investigation export 100/VERY_HIGH expozíciót,
  több idegen endpointot és rendszert mutatott az `Error.code` identityhez.
- Ok: az alap scanner repository/component szinten újrahasznált mappinget vetített a
  folyamatlépésekre; ez a mező/mapping létezését, de nem minden stepbeli előfordulását igazolja.
- Szabály: identity-szintű process/API impact csak egyetlen stephez oldott fájl+sor+evidence
  aláírásból készülhet. Több jelölt esetén fail-closed kizárás, explicit státusz és teendő kell.
- Gépiesítés: helper unit fixture, teljes `Error.code` portable keresési golden check
  (1 asset, 12/LOW, 0 scoped step/endpoint/system) és Excel/HTML shared registry gate.

## L-021 — A rejtett panel csak akkor használható, ha a visszaút mindig látható

- Esemény: az adatintenzív master nézet bal, jobb és alsó paneljei hasznosak, de egyszerre
  jelentős canvas-területet foglalnak; egyszerű `display:none` esetén a felhasználó könnyen
  elveszítené a panelt vagy a kijelölési kontextust.
- Ok: a panel láthatósága, a route/kijelölés és a restore affordance külön állapot, ezért
  egyetlen CSS class vagy csak ikonból álló, panelen belüli gomb nem elég.
- Szabály: minden összecsukható workspace-régió külön boolean állapotot, külső restore
  vezérlőt, ARIA-szerződést és fókuszátadást kap; a route- és adatállapot nem törlődhet.
- Gépiesítés: négyirányú collapse/restore cycle, reload-perzisztencia, 1900/1280/768/390
  geometriai teszt, látható restore-gomb és 0 body-overflow kapu.

## L-022 — Az SVG szöveg és jelölő is tartalom, ezért geometriai szerződés kell neki

- Esemény: hosszú milestone-cím, sequence badge, integration label, nyílmarker és a
  terminális esemény vizuálisan kilóghatott a saját kártya- vagy lane-keretéből.
- Ok: a kártyaszélesség csak a téglalapot korlátozta; a szöveg, marker és end event nem
  osztozott ugyanazon clipping-, padding- és reserved-space szabályon.
- Szabály: a kártya belső tartalma clipPathot kap, a sorszám számára helyet kell foglalni,
  a badge szélességét korlátozni, az élvégeket a kerettől eltartani, a végponteseményt pedig
  a lane kiterjesztett eseménysávján belül kell tartani.
- Gépiesítés: kártyánkénti clip contract, content-vs-frame DOM-geometria, title/sequence
  overlap és end-event-within-lane mérés minden teljes dashboard-generálás után.

## L-023 — A prémium adatfelületet nem több dekoráció, hanem kevesebb vizuális verseny adja

- Esemény: a dashboard funkcionálisan gazdag volt, mégis prototípusérzetet keltett a sok
  hasonló erősségű keret, apró tipográfia, telített timeline-kártya és összenyomott laptopnézet.
- Ok: a funkciók külön fejlesztési körökben kaptak lokális stílust, ezért a shell, filter,
  panel, KPI, detail, timeline és modal nem ugyanazt a mélység- és sűrűségnyelvet használta.
- Szabály: a premium polish egyetlen szemantikus tokenrétegből, nyugodt surface-hierarchiából,
  egy elsődleges accentből és progresszív információfelfedésből épül; adat vagy DOM újraírása tilos.
- Gépiesítés: CSS-only diff contract, computed control-height/overflow/nav-overlap mérés,
  laptop drawer breakpoint és élő desktop/mobil screenshot a teljes regressziós kapu mellett.
