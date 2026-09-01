# BPMN Lineage UI Transformation Plan

**Állapot:** Fázis 0 audit lezárva; runtime- és UI-kód nem módosult  
**Audit dátuma:** 2026-08-07  
**Auditált termékverzió:** 1.10.0  
**Elsődleges felület:** `http://127.0.0.1:8766/dashboard_pro.html`  
**Auditált HTML export:** `DASHBOARD/index.html` + `DASHBOARD/data/export-data.json`

## Vezetői összefoglaló

A termék nem egy hagyományos framework-alapú webalkalmazás, hanem Pythonból generált,
nagyméretű, önálló HTML/JavaScript/CSS snapshot, amelyet egy localhostra kötött Node
szolgáltatás egészít ki export-, repository- és Swagger-műveletekkel. A master dashboard
funkcionálisan gazdag és az alap adatregressziós tesztjei stabilak, de a vizuális rendszer
széttartó, az accessibility hiányos, a mobil shell gyakorlatilag nincs kialakítva, a kezdeti
adatbetöltés pedig túl nagy.

A `DASHBOARD` mappában lévő első HTML-export legsúlyosabb problémája nem a stílus, hanem
az adatgrain: a rendszer már aggregált mezősorokból próbál ismét payloadot képezni. Emiatt
egyetlen „payload” több HTTP-metódust, több endpointot, több rendszert és több üzleti lépést
mos össze. A 8 755 payload-mező kapcsolat közül egy sem egzakt DTO/schema-path kapcsolat;
mind `ROW_CONTEXT_PATH`. A redesign ezért csak egy adat- és payload-igazság kapu után
indulhat. A hibás adatot prémium felületbe csomagolni elfogadhatatlan.

## Baseline állapot és korlátozások

| Tétel | Auditált állapot |
|---|---|
| Git root | **Nincs** `.git` a workspace gyökerében |
| Branch | Nem meghatározható |
| Commit | Nem meghatározható |
| Working tree | Nem értelmezhető Git nélkül |
| Feature branch | **BLOCKED**; runtime-módosítás előtt kötelező rendezni |
| VERSION | `1.10.0` |
| Root package/build manifest | Nincs `package.json`, `pyproject.toml` vagy requirements fájl |
| Legutóbbi release evidence | 2026-08-07T19:11:10Z, 7/7 gate `STATIC_PASS` |
| Audit alatti kódmódosítás | 0 |

A `pom-repos/wa-source` alatt található Angular 19 workspace egy letöltött, elemzett
üzleti forrásrepository. Nem a BPMN Lineage dashboard frontendje, ezért annak Angular,
NgRx, Material, Yedi UI, TypeScript és Karma konfigurációja nem tekinthető a dashboard
saját UI-stackjének, és a UI-modernizáció során nem szabad összekeverni vele.

## 1. Alkalmazás-összefoglaló

A BPMN Lineage egy lokális, statikus evidence-alapú architecture intelligence és data
lineage eszköz. Java, BPMN/SVG, konfiguráció, OpenAPI/Swagger, mapper és ProductOrder
minták alapján állít elő kereshető folyamat-, endpoint-, rendszer-, mező-, mapping-,
payload- és evidence-nézeteket. A master felület öt fő vizualizációt, nyolc deep-dive
modalt és igény szerinti részletpanelt tartalmaz. A helyi Node szerver repository-frissítést,
Swagger újratöltést és Excel/HTML exportot vezérel.

A termék jelenleg elsősorban desktop, egyfelhasználós, localhoston működő elemzőeszköz.
Nem bizonyított többfelhasználós SaaS runtime, nincs integrált felhasználói session vagy
képernyőszintű permission enforcement. A `STATIC_PASS` kizárólag lokális statikus és
böngészőképes evidence-et jelent.

## 2. Technológiai stack

| Réteg | Jelenlegi technológia | Verzió/bizonyíték | Audit megjegyzés |
|---|---|---|---|
| Generátor | Python standard library | Python 3.12 runtime | `pom_lineage_dashboard.py` |
| UI | natív HTML, CSS, JavaScript | framework nélkül | `_dashboard_template.py` 3 157 soros inline template |
| Lokális API | Node `http` | bundled Node runtime | `tools/field_export_server.mjs` |
| Spreadsheet | `@oai/artifact-tool` | külső bundled runtime | nincs root package lock/pinning |
| Diagram | inline SVG; opcionális Mermaid/Cytoscape | lokális lib-fallback | nincs kötelező hálózati dependency |
| Adatmodell | nagy JSON snapshotok | schema részben dokumentált | dashboard és export modellek |
| Teszt | Python `unittest` | 45 teszt | főként adat- és statikus szerződés tesztek |
| Release gate | Python gate runner | 7 kapu | statikus, nem production runtime |
| Styling | inline CSS + CSS custom properties | részleges tokenkészlet | sok raw hex és inline style maradt |
| Routing | nincs SPA router | DOM state + export hash | master deep link hiányos |
| State | globális inline `STATE` objektum | memóriában | reloadkor elveszik; nincs localStorage |
| CI | nincs workspace-root CI | N/A | letöltött repók CI-je nem a termék CI-je |
| Lint/typecheck | nincs root konfiguráció | N/A | Node syntax és Python compile ellenőrzés van |
| Storybook | nincs | N/A | közös komponensdokumentáció nincs |

Fő kódméretek:

- `_dashboard_template.py`: 223 269 byte / 3 157 sor;
- `pom_lineage_dashboard.py`: 143 618 byte / 2 849 sor;
- `field_excel_export.py`: 84 953 byte / 1 420 sor;
- `tools/field_export_server.mjs`: 71 909 byte / 915 sor.

## 3. Route- és képernyőleltár

### HTTP és fájl route-ok

| Route/fájl | Szerep | Állapot |
|---|---|---|
| `/dashboard_pro.html` | elsődleges master dashboard | aktív, megtartandó |
| `/dashboard.html` | világos generált variáns | kompatibilitási output |
| `/dashboard_alt.html` | sötét/neon variáns | kompatibilitási output; termékirány nem tisztázott |
| `/dashboard_control.html` | control-plane variáns | kompatibilitási output |
| `/saas_dashboard.html` | korábbi control center | legacy/segédnézet |
| `/health` | snapshot-verzió és szerverállapot | aktív |
| `/api/export-count[.frame]` | export találatszám | aktív |
| `/api/export-xlsx` | legacy Excel adapter | aktív, kompatibilitási szerződés |
| `/api/export-artifact` | Excel/HTML/BOTH export | aktív |
| `/api/repositories/test-connection` | read-only Git kapcsolatpróba | aktív |
| `/api/repositories/refresh` | lokális repo clone/fetch/pull + opcionális regenerálás | aktív, magas kockázat |
| `/api/repositories/job*` | repository polling state | aktív |
| `/api/repositories/report*` | repository változásriport | aktív |
| `/api/swaggers/reload` | Swagger relevancia + regenerálás | aktív, magas kockázat |
| `/api/swaggers/job*`, `/report*` | Swagger polling/audit | aktív |
| `DASHBOARD/index.html` | átadható offline export viewer | aktív, jelenleg FAIL minőségű |
| `#tab=*` | offline export nézet | részleges deep link |
| `#field=*`, `#payload=*`, `#system=*`, `#step=*` | offline részlet deep link | aktív, accessibility hiányos |

### Master dashboard képernyői

1. BPMN folyamat / kódalapú swimlane / eredeti SVG.
2. Adatfolyam Sankey.
3. Endpoint térkép.
4. Field lineage tracer.
5. Folyamattervező.
6. Data Mapping modal.
7. Data Loader modal.
8. Dataflow detail modal.
9. Repository Control Center modal.
10. Export modal.
11. Evidence explorer modal.
12. Rendszerkatalógus modal.
13. Felhasználói kézikönyv modal.
14. Igény szerinti jobb oldali részletpanel és alsó timeline.

### Offline export képernyői

1. Áttekintés.
2. Mezők.
3. Rendszerek.
4. Step / milestone.
5. Adatminőség.
6. Payloadok.
7. Field/system/step/payload részletdrawer.

A master nézetválasztás, kategória, filter és kijelölt elem nincs URL-be kódolva, ezért
nem deep-linkelhető és a browser back/forward nem állítja vissza. Az offline export hash
deep linkjei részben működnek, de nincs teljes state-serializáció és route-validáció.

## 4. Komponensleltár

| Meglévő UI-egység | Implementáció | Újrahasznosíthatóság | Fő probléma |
|---|---|---|---|
| App header/topbar | template HTML/CSS | alacsony | három sűrű eszközsor, nincs nav landmark |
| Fő nézet tabok | `data-view` buttonok | közepes | hiányos ARIA tab pattern |
| Deep-dive action bar | nyolc gomb | közepes | minden action hasonló súlyú |
| Category rail | kattintható `div.cat` | alacsony | nem billentyűzetes control |
| Process canvas | inline SVG | domain-specifikus | apró feliratok, komplex fókuszkezelés |
| Canvas toolbar | dinamikus button/select | közepes | kevert ikonok, 28–36 px targetek |
| Details panel | `aside.panel.detail` | közepes | jó on-demand elv, hiányos fókusz/landmark |
| Timeline | flex/overflow | domain-specifikus | mobilon nincs alternatíva |
| Modal | nyolcszor ismételt markup | magas | nincs dialog role/focus trap/ESC |
| Drawer | offline export egyedi | közepes | nincs dialog semantics és focus return |
| Table | több egyedi innerHTML renderer | alacsony | nincs közös sorting/paging/a11y contract |
| Filter/search | több egyedi input | közepes | label hiány, nincs debounce |
| Badge/status | több CSS-változat | közepes | névadás és színek széttartanak |
| Toast | egy globális elem | közepes | nincs `aria-live`, csak időzített eltűnés |
| KPI card | master/repo/export külön | alacsony | token- és markup-duplikáció |
| Loading/progress | repository-specifikus | alacsony | nincs közös skeleton/state pattern |
| Empty/error state | ad hoc stringek | alacsony | nem konzisztens, retry ritka |
| Export format picker | modal-specifikus | közepes | „excel-*” technikai név maradt |
| Payload card | 250 teljes kártya + JSON | nem megtartandó | rossz grain, DOM- és információs túlterhelés |

## 5. Funkcióleltár és funkcióvédelmi mátrix

| Funkció | Route/képernyő | Komponensek | Bemenet | Kimenet | API | Jogosultság | Állapotok | Kockázat | Ellenőrzés | Eredmény |
|---|---|---|---|---|---|---|---|---|---|---|
| Fő nézetváltás | master | view tabs, canvas | kattintás | BPMN/Sankey/map/tracer/planner | nincs | nincs enforcement | active | közepes | browser | PASS |
| Order category választás | BPMN | category rail | kategória | újrarenderelt folyamat | nincs | nincs | selected/empty | magas | browser | PASS, de részletmeta-keveredés gyanú |
| Globális field keresés | topbar | datalist, search | mezőnév | highlight/detail | nincs | nincs | initial/result/empty | magas | manuális + adat teszt | PARTIAL |
| Szöveg és confidence filter | master | input/select | query/threshold | szűrt vizualizáció | nincs | nincs | result/empty | közepes | manuális | PASS |
| BPMN mód/granularitás | BPMN | toolbar, SVG | mód, milestone/business/task | ábra | nincs | nincs | selected/disabled | magas | browser smoke | PASS |
| Canvas zoom/fullscreen/theme | BPMN | icon controls | click | transzformált vászon | nincs | nincs | active | közepes | manuális | PARTIAL; a11y nincs |
| Sankey megjelenítés | Sankey | SVG renderer | category/filter | adatfolyam | nincs | nincs | data/empty | magas | browser smoke | PASS |
| Endpoint térkép | map | SVG/table/detail | endpoint/filter | endpointkapcsolatok | nincs | nincs | data/empty/detail | magas | browser smoke | PASS |
| Field lineage tracer | tracer | search + graph | mező | lineage útvonal | nincs | nincs | initial/result/empty | magas | browser smoke + truth | PASS/PARTIAL |
| Tervező input | planner | system chips, field input | rendszerek/mezők | tervmodell | nincs | nincs | dirty/empty/result | közepes | browser smoke | PASS |
| Terv export | planner | clipboard/JSON/MD | összeállított terv | letöltés/vágólap | nincs | nincs | success/error | közepes | manuális | PARTIAL |
| Részletpanel megnyitás | master | details aside | step/field click | evidence részlet | nincs | nincs | hidden/open | magas | browser | PASS |
| Részletpanel collapse/restore | master | collapse/restore | click | visszanyert canvas hely | nincs | nincs | open/collapsed | közepes | browser | PASS |
| Data Mapping keresés | modal | search/table | query | mapping sorok | nincs | nincs | data/empty | magas | browser modal smoke | PASS/PARTIAL |
| Data Loader keresés | modal | search/groups | query | loader evidence | nincs | nincs | data/empty | magas | browser modal smoke | PASS/PARTIAL |
| Dataflow detail | modal | search/table | query | field-step-endpoint mátrix | nincs | nincs | data/empty | magas | browser modal smoke | PASS/PARTIAL |
| Evidence explorer | modal | search/KPI/table | query | kódhelyek/evidence | nincs | nincs | data/empty | magas | browser modal smoke | PASS/PARTIAL |
| Rendszerkatalógus | modal | search/cards | query | 27 rendszer | nincs | nincs | data/empty | közepes | browser | PASS |
| Kézikönyv | modal | article | open | használati leírás | nincs | nincs | data | alacsony | browser | PASS |
| Modal close | minden modal | close button/backdrop | click | modal bezár | nincs | nincs | open/closed | magas | browser | PASS egérrel; keyboard FAIL |
| Git kapcsolatpróba | repository modal | credential form/status | URL/user/token | read-only branchlista | POST + polling | nincs UI role | idle/running/success/error | kritikus | unit + korábbi E2E | PASS, auditban nem futtatva |
| Repository refresh | repository modal | controls/progress/report | branch/credential | lokális clone/pull/report/regenerate | POST + polling | nincs UI role | idle/running/partial/error | kritikus | unit/release | PASS, auditban nem futtatva |
| Swagger reload | repository modal | reload/audit | click | releváns spec + dashboard rebuild | POST + polling | nincs UI role | idle/running/success/error | kritikus | unit/release | PASS, auditban nem futtatva |
| Export konfiguráció | export modal | facets/checkbox/radio/order | selection | validált config | count API | nincs | initial/count/error | magas | unit + browser | PASS |
| Excel export | export modal | action/download | config | XLSX | artifact API | nincs | running/success/error | magas | workbook parity | PASS |
| HTML/BOTH export | export modal | action/download | config | ZIP | artifact API | nincs | running/success/error | kritikus | integrity + browser audit | **FAIL tartalmi/UX** |
| Offline tab/search | exported HTML | tabs/search | click/query | szűrt listák | nincs | offline | data/empty | magas | browser | funkcionális, használhatóság FAIL |
| Offline deep link | exported HTML | hash links/drawer | click/hash | field/system/step/payload részlet | nincs | offline | closed/open/missing | magas | browser | PARTIAL |
| Offline payload megértés | exported HTML | payload grid/JSON | payload választás | request/response értelmezés | nincs | offline | list/detail | kritikus | adat- és browser audit | **FAIL** |
| Toast/értesítés | master | toast | esemény | időzített üzenet | nincs | nincs | show/hide | közepes | source audit | PARTIAL; screen reader FAIL |
| Polling cleanup | repo/swagger | timeout state | modal lifecycle | friss state / cleanup | polling API | nincs | running/timeout | magas | source + unit | PASS/PARTIAL |
| Back/forward | master/export | history/hash | browser nav | előző state | nincs | nincs | history state | közepes | audit | master FAIL, export PARTIAL |
| Responsive mobile | minden | shell/modal/table | 390–768 px viewport | használható layout | nincs | nincs | mobile | magas | CSS audit | **FAIL/PARTIAL** |
| Permissionfüggő elemek | minden | N/A | N/A | N/A | N/A | nincs integráció | N/A | kritikus SaaS esetén | source audit | BLOCKED/NEM IMPLEMENTÁLT |
| Session lejárat | minden | N/A | N/A | N/A | N/A | nincs session | N/A | közepes | source audit | N/A |
| Offline/partial state | export/master | notice/empty strings | adat hiány | korlátozott felület | nincs | nincs | partial/empty | közepes | browser/source | PARTIAL |

Nincs általános létrehozás/szerkesztés/mentés/törlés/undo workflow. A Planner kliensoldali
tervet állít össze és fájlba/vágólapra exportál, de nem ment szerveroldali üzleti entitást.
Nincs drag-and-drop, websocket, általános pagination vagy bulk-selection. Ezeket nem szabad
fiktív funkcióként beépíteni pusztán a redesign kedvéért.

## 6. Kritikus üzleti folyamatok

1. Aktuális repók és Swaggerek betöltése → generált snapshot → master dashboard.
2. Order category kiválasztása → folyamatlépések → step evidence → endpoint/payload/mező.
3. Mezőkeresés → field lineage → origin/source chain → target/transformation.
4. Rendszer vagy endpoint vizsgálata → kapcsolódó step-ek, mezők és evidence.
5. Repository kapcsolatpróba → frissítés → változásriport → regenerált dashboard.
6. Swagger relevanciadöntés → aktuális műveletek → mező- és típusprofil frissítése.
7. Export selection → közös csomag → Excel/HTML/BOTH → átadható artefaktum.
8. Offline exportban field → operation payload → system/step → visszanavigálás.

Minden redesign regressziós tesztnek ezeket az útvonalakat kell védenie. A 8. folyamat
jelenleg tartalmilag nem teljesíti a termékígéretet.

## 7. API- és adatfolyamok

```text
Java/BPMN/SVG/config/OpenAPI/order minták
        ↓ Python scanner + normalizálás + evidence összevezetés
dashboard_index.json (308,5 MB)
        ├─→ dashboard HTML variánsok (egyenként ~76 MB, embedded capped data)
        └─→ field_export_index.json (70,5 MB)
                 ↓ Node filter/sort/dedupe/package
          Excel renderer / offline HTML renderer / ZIP manifest
```

Repository és Swagger műveletek:

```text
Master modal → same-origin POST → localhost Node server
             → ideiglenes credential env / Python child process
             → job state polling → report → opcionális teljes regenerálás
```

Fő kockázat: a `tools/field_export_server.mjs` egyszerre HTTP szerver, job controller,
credential boundary, export domain builder, XLSX renderer, HTML renderer és ZIP writer.
Ez magas coupling és regressziós blast radius.

## 8. Jogosultsági modell

- A master felülethez nincs bejelentkezés és nincs integrált role/permission ellenőrzés.
- Az `auth/rbac.py` tartalmaz owner/admin/editor/reviewer/viewer/service szerepeket, de
  nincs bizonyíték arra, hogy a dashboard route-ok vagy gombok ezt alkalmaznák.
- A szerver csak `127.0.0.1` címre bindol, ez a jelenlegi fő védelmi határ.
- A Git token memória-only, host-scoped és child-process environmentben él; ez megtartandó.
- Repository refresh és Swagger reload POST endpointokhoz nincs CSRF/Origin token.
  Localhost esetén is szükséges same-origin/nonce védelem, mert külső oldal képes lehet
  cross-origin POST-ot küldeni a lokális szolgáltatásnak.
- A redesign nem teheti láthatóvá a tokeneket, nyers ordereket vagy elrejtett forrásfájlokat.

## 9. Jelenlegi tesztlefedettség

### Auditált eredmények

- Unit/regresszió: **45/45 PASS**, 56,6 s.
- Product truth: **45/45 PASS**.
- Python syntax compile: **7/7 kulcsfájl PASS**, írás nélküli `compile()` ellenőrzés.
- Node syntax: **PASS**.
- Security gate: **PASS**.
- AI honesty gate: **PASS**.
- Commercial gate: **PASS**.
- Export manifest SHA-256: **2/2 PASS**.
- Master fő nézetek: **5/5 browser smoke PASS**.
- Master deep-dive modalok: **8/8 megnyitás/egér-close PASS**.
- Konzol: export 0 error; masterben interakció után 1 `MutationObserver` hiba jelent meg,
  amelyre nincs találat a termékkódban; automation/browser eredet gyanús, izolálása szükséges.

### Amit a jelenlegi tesztek nem bizonyítanak

- valós WCAG 2.2 AA megfelelőség;
- modal/drawer focus trap, ESC, focus return;
- teljes keyboard navigation;
- mobil layout 390/768 px-en;
- screenshot-diff vagy vizuális regresszió;
- payload operation-grain és schema-path pontosság;
- browser back/forward state;
- nagy adatú keresés/render p95 teljesítmény;
- localhost API CSRF/Origin védelme;
- minden loading/error/timeout state felhasználói minősége.

A jelenlegi `ux_accessibility` release gate hat statikus markert ellenőriz; ezt nem szabad
accessibility auditként vagy WCAG PASS-ként kommunikálni.

## 10. Vizuális inkonzisztenciák

- Két vizuális nyelv él egymás mellett: régebbi kék/szürke master és újabb lila/gradiens
  repository/export felületek.
- Emoji ikonok platformfüggők és nem képeznek konzisztens ikonrendszert.
- Túl sok egymás mellett álló, azonos súlyú felső action; nincs világos primary/secondary
  hierarchia.
- A master sok 9,5–13 px méretű szöveget használ; a BPMN és evidence nézet nehezen olvasható.
- Túl sok pill, badge, border-radius és gradient; a „prémium” hatást dekorációval próbálja
  elérni információs hierarchia helyett.
- A CSS tokenek mellett sok raw hex, inline style és komponens-specifikus duplikáció maradt.
- Négy külön generált theme-variáns létezik valódi közös theme-szerződés nélkül.
- Magyar és angol terminológia keveredik: step, field, payload, data loader, confidence.
- Az offline export Áttekintés lapja technikai JSON-szűrőket mutat felhasználói összefoglaló
  helyett.
- A payloadkártyák teljes JSON-blokkja vizuálisan egyenrangúvá tesz 1 702 elemet.

## 11. UX-problémák

### Kritikus payload- és exportproblémák

- 1 471/1 702 payload (86,4%) több HTTP-metódust mos össze.
- 1 597/1 702 payload (93,8%) több endpointot mos össze.
- 1 336/1 702 payload (78,5%) legalább négy rendszert rendel egy payloadhoz.
- 1 482/1 702 payload (87,1%) `UNSCOPED.*` mezőútvonalat tartalmaz.
- 8 755/8 755 link `ROW_CONTEXT_PATH`; `EXACT_DTO_PATH` nincs.
- 4 999/8 755 payload-mező linknél az adattípus üres.
- 1 702 payloadból csak 164 különböző sample-struktúra van; a legnagyobb azonos csoport 77.
- A placeholder leafek: 8 184 általános string, 214 nulla, 196 üres tömb, 107 üres
  objektum és 16 `false`. Valódi JSON `null` nincs, de a tartalom szemantikailag üres.
- A meglévő 203 releváns Swagger operation mind egyedi method+path értékkel rendelkezik,
  54 request és 198 response field profillal. Az export ezt az erősebb operation-szintű
  evidence-et nem használja közvetlenül.
- A 1 023 kódból gyűjtött „payload class” közül 447 nevében `Test` szerepel; ezeket nem
  szabad automatikusan üzleti DTO-ként megjeleníteni.

### Master UX

- A header három sűrű sorban több mint tucat elsődlegesnek tűnő műveletet mutat.
- A kategória- és diagramválasztás nincs billentyűzetre vagy deep linkre tervezve.
- A modalok egyszerre akár több százezer karaktert renderelnek lapozás nélkül.
- A részletpanel on-demand működése jó és megtartandó, de a kiválasztási kontextushoz
  tartozó category/meta összerendelést regressziós teszt nélkül kezeli.
- Loading, empty, partial és error állapotok képernyőnként eltérnek; több helyen puszta
  szöveg vagy toast jelzi az állapotot.
- A keresések többnyire minden billentyűre teljes tömböt szűrnek és újrarenderelnek.

## 12. Accessibility-problémák

### Master

- 8 modalból 0 rendelkezik `role="dialog"` és `aria-modal="true"` attribútummal.
- Nincs focus trap, ESC-close és megbízható focus return.
- 47 vizsgált controlból több input/select csak placeholderrel vagy közeli szöveggel van
  megnevezve, programozott label nélkül.
- A fő navigáción nincs `nav` landmark.
- A tablist buttonok nem teljes ARIA tab pattern szerint működnek; nincs `aria-selected`.
- A category cardok és több SVG-elem kattintható `div/g`, nem billentyűzetes control.
- Nincs `:focus-visible` szabály; a topbar inputok `outline:none` értéket kapnak.
- Nincs `prefers-reduced-motion` kezelés.
- A toast nem `aria-live` és nem kap role status/alert szemantikát.
- Több touch target 35–36 px, a sűrűség nem minden esetben indokolja a 44 px alatti méretet.

### Offline export

- A keresőnek nincs labelje vagy `aria-label` értéke.
- A taboknak nincs tablist/tab/aria-selected szemantikája.
- A drawernek nincs dialog role, accessible name, fókuszátadás, trap, ESC vagy focus return.
- A payloadnézet egyszerre 2 500+ fókuszálható linket hoz létre.
- Nincs `:focus-visible` és reduced-motion szabály.
- A table min-width 900 px; mobilon csak horizontális scroll marad, nincs prioritásos
  oszlopnézet vagy kártyás alternatíva.
- A sötét kódblokk 11 px betűmérete és a hosszú sorok olvashatósága gyenge.

Az accessibility baseline **FAIL/PARTIAL**, nem WCAG PASS.

## 13. Teljesítménykockázatok

| Artefaktum/mérés | Baseline |
|---|---:|
| `dashboard_pro.html` | 75 994 396 byte |
| `dashboard_index.json` | 308 482 403 byte |
| `field_export_index.json` | 70 548 800 byte |
| `DASHBOARD/index.html` | 46 892 422 byte |
| `DASHBOARD/data/export-data.json` | 57 763 205 byte |
| master helyi browser wall load | ~2 623 ms |
| export helyi browser wall load | ~3 466 ms |
| export tab click automation baseline | ~3 261–3 409 ms |
| payload első render | 250 teljes kártya, 2 564 link |

Fő okok:

- a teljes modell nagy része inline JSON-ként a HTML-ben él és main threaden parse-olódik;
- az offline csomag ugyanazt az adatot HTML-be ágyazva és külön JSON-ban is tárolja;
- nincs route/data chunking, worker vagy valódi lazy detail betöltés;
- a kereső `JSON.stringify`-t futtat minden objektumra minden input eventnél;
- az innerHTML rendererek több száz teljes sort/kártyát hoznak létre egyszerre;
- a master Node folyamat 6 GB heap limittel indul, ami önmagában jelzi a magas memóriaigényt;
- nincs root bundle budget vagy teljesítményteszt.

## 14. Regressziós kockázatok

| Kockázat | Szint | Védelem |
|---|---|---|
| Payload grain további torzulása | kritikus | operation-key contract + golden fixtures |
| Origin/source hamis feloldása | kritikus | abstention; unresolved explicit marad |
| Repository/Swagger művelet sérülése | kritikus | API contract + read-only/dirty-repo tesztek |
| Export Excel–HTML eltérés | kritikus | közös package + parity gate |
| Inline template nagy refaktorja | magas | kis commitok, karakterizációs DOM tesztek |
| Route/fájlnév változás | magas | változatlan master route és legacy adapter |
| Modal accessibility változás funkcióvesztéssel | magas | interaction + keyboard E2E |
| Nagy adat lazy loading selection-vesztéssel | magas | stable ID/state tests |
| SVG keyboard támogatás renderhibával | magas | külön adapter és vizuális diff |
| Mobil layout desktop regresszióval | közepes | breakpoint screenshot matrix |
| Új dependency/bundle növekedés | közepes | dependency tiltás és budget |
| Theme-váltás layout shifttel | közepes | dark theme halasztva, amíg nincs üzleti igény |
| Localhost POST támadhatóság | magas | Origin/CSRF token + negative security tests |

## 15. Biztonságos átalakítási sorrend

### Fázis 0A — verziókezelési és tesztelői előfeltétel

1. Emberi döntés a workspace-root Git repositoryról.
2. Branch/commit/dirty state rögzítés és `feat/ui-enterprise-transformation` branch.
3. Baseline screenshotok fájlba mentése 1440/1280/768/390 szélességen.
4. Minimális browser E2E harness a master és offline export számára.
5. Semmilyen vizuális módosítás nem indul e kapu nélkül.

### Fázis 0B — payload- és adat-igazság helyreállítása

1. Payload primary key: `spec + version + method + normalized path + direction + status + media type + schema/DTO`.
2. Közvetlenül a 203 releváns operation `request_fields`, `response_fields`, schema és
   redaktált sample evidence-ét használni.
3. Step-kapcsolat csak code truth verb+path vagy erős config/client call evidence alapján.
4. Az aggregált mezősorok nem hozhatnak létre payloadot.
5. `ROW_CONTEXT_PATH` mezők külön „kapcsolódó, nem payloadba kötött mezők” listára kerülnek.
6. `Test`, config és service helper osztályok kizárása a DTO-k közül, auditált okkal.
7. Agreement, Cart2Order/Receive Order, ProductOrder, EPC és SAP golden fixture.
8. Ha nincs bizonyíték, `UNKNOWN/UNBOUND` jelenjen meg; tilos fake string/0/false body.

### Fázis 1 — design foundation

- raw + semantic tokenréteg;
- typography, spacing, radius, elevation, focus ring;
- light theme stabilizálás;
- reduced-motion;
- új dependency nélkül.

### Fázis 2 — application shell

- egyértelmű product header, primary view navigation és secondary action group;
- desktop/tablet/mobile shell;
- collapse-olható category navigation;
- details panel on-demand jellegének megőrzése;
- route/state adapter deep linkhez, route-átnevezés nélkül.

### Fázis 3 — közös komponensek

- accessible button/input/select/search;
- tabs, modal, drawer, toast;
- data table, state panel, badge, metric;
- minden komponenshez keyboard és state teszt.

### Fázis 4 — referenciaképernyő

A `Rendszerkatalógus` legyen az első közepes kockázatú referenciaképernyő: keresés,
adatlista, badge, evidence, empty state és responsive layout jelen van, de nincs mutáló
üzleti művelet vagy komplex SVG. A payload explorer külön magas kockázatú migráció, csak
a 0B truth gate után.

### Fázis 5 — képernyőnkénti migráció

1. Evidence és Data Mapping.
2. Data Loader és Dataflow detail.
3. Offline export Overview/Fields/Systems/Quality.
4. Payload explorer.
5. BPMN/Sankey/Endpoint/Tracer.
6. Planner.
7. Repository és Swagger control center utolsóként.

### Fázis 6 — integrációs ellenőrzés

Route/API/credential/polling/export/back-forward/responsive/accessibility/performance.

### Fázis 7 — végső audit

Teljes build, lint/typecheck ahol bevezetésre került, 45+ regresszió, E2E, vizuális diff,
WCAG, performance budget, security és rollback rehearsal. Bármely kritikus gate hibája
megállítja a következő fázist.

## 16. Javasolt design token architektúra

### Raw tokenek

```text
--palette-neutral-0..950
--palette-blue-50..800
--palette-cyan-50..700
--palette-green-50..700
--palette-amber-50..700
--palette-red-50..700
--space-0, 1, 2, 3, 4, 6, 8, 10, 12, 16
--font-size-12, 13, 14, 16, 20, 24, 32
--radius-4, 8, 12, 16
--shadow-1, 2, 3
```

### Szemantikus tokenek

```text
--surface-canvas / raised / overlay / inverse
--text-primary / secondary / muted / inverse / link
--border-subtle / default / strong
--action-primary / hover / active / disabled
--status-success / warning / danger / info
--focus-ring-color / width / offset
--control-height-sm / md / lg
--motion-fast / normal / slow
--ease-standard / emphasized
--z-sticky / dropdown / modal / toast
--container-content / wide
--breakpoint-sm / md / lg / xl
```

Szabályok:

- 4 px alapú spacing, 8 px komponensritmus;
- default control minimum 40 px, kritikus touch control 44 px;
- radius alapérték 8–10 px, nem minden blokk kártya;
- light theme az első cél; dark csak külön elfogadási körben;
- a master és export ugyanazt a semantic tokent fogyasztja;
- inline raw érték csak domainvizualizáció színskálán, dokumentált indokkal.

## 17. Javasolt közös komponensek

Frameworkváltás nélkül, először template/JS primitive-ként:

| Komponens | Kötelező szerződés |
|---|---|
| AppShell | header/nav/main/aside landmark, responsive state |
| PrimaryNav | tab pattern, URL/state sync, keyboard arrows |
| ActionToolbar | primary/secondary/danger grouping, overflow |
| SearchField | label, clear, debounce, result count |
| FilterBar | aktív filter summary, reset, mobile drawer |
| Button/IconButton | accessible name, 40/44 px, loading/disabled |
| StatusBadge | text + icon + semantic color |
| Metric | label/value/help, nem minden esetben card |
| DataTable | caption, sticky header, sort, bounded rows, mobile fallback |
| Modal | dialog role, focus trap/return, ESC, backdrop contract |
| Drawer | dialog/region mód, focus, close, deep link |
| Toast/Alert | aria-live, persistent error action, timeout policy |
| StatePanel | loading/empty/partial/error/retry/permission |
| PayloadIndex | kompakt operationlista, faceted search |
| PayloadTree | lazy collapsible schema tree, required/type/constraint/evidence |
| EvidenceLink | trust tier, source location, safe local linking |

Nem javasolt React/Angular/új design library bevezetése. Előbb a jelenlegi generátorban
kell kialakítani a közös szerződéseket, később mérés alapján dönthető el frameworkigény.

## 18. Nyitott kérdések és bizonytalanságok

1. Létrehozható-e Git repository a workspace gyökerében, vagy van külön kanonikus repo,
   amelyben a feature branchnek élnie kell?
2. A négy dashboard theme-variánsból kizárólag `dashboard_pro.html` marad terméktámogatott,
   vagy mind a négynek pixel- és funkcióparitást kell tartania?
3. Mobilon a BPMN diagram teljes interaktív vászna szükséges, vagy elfogadható egy
   prioritásos listanézet + „diagram megnyitása” alternatíva?
4. Az unresolved origin mezők üzleti elfogadása: maradjanak explicit blokkolt/unknown
   állapotban, amíg nincs evidence, vagy szükséges új autoritatív input?
5. Payload truth: csak OpenAPI-operation legyen „API payload”, a code-only DTO-k pedig
   külön „code structure” kategóriába kerüljenek? Ez az ajánlott modell.
6. Támogatott browser- és OS-mátrix az offline `file://` artefakthoz.
7. Magyar marad-e az egyetlen UI-nyelv, vagy kell i18n tokenizáció?
8. Dark theme üzleti requirement-e, vagy halasztható?

E kérdések megválaszolása nélkül nem szabad működést kitalálni.

## 19. Rollback-stratégia

1. Runtime-módosítás csak rendezett Git branchből indulhat.
2. Commitok logikai egységek: tests → tokens → shell → primitives → screen migration.
3. Generated HTML/JSON nem kézi szerkesztés tárgya; mindig forrásból regenerálandó.
4. Route, API és export package schema verziója kompatibilitási adapterrel marad.
5. Minden fázis előtt és után baseline screenshot + funkciómátrix diff.
6. Feature flag vagy template-switch tartja elérhetően az előző shellt a migráció alatt.
7. Payload truth change külön schema minor versiont kap; a régi renderer olvasása vagy
   egyértelmű fail-closed hiba szükséges.
8. Rollback nem töröl repositoryt, Swagger inputot, ordert vagy user artefaktumot.
9. Kritikus gate hiba esetén az adott commitcsoport visszavonandó, nem tesztgyengítendő.

## 20. Elfogadási kritériumok

### Funkció és adat

- Minden jelenlegi master route és API endpoint kompatibilis.
- Az 5 fő view, 8 modal, detail panel, repository, Swagger és három exportmód működik.
- A canonical snapshot védett számai nem regresszálnak indokolatlanul.
- Egy payload pontosan egy method + normalized path + direction + response status/media
  type + schema/DTO identitást jelent.
- Method/path mezőben nincs aggregált `|` vagy `AND` lista.
- `UNSCOPED` mező nem kerül payload bodyba; külön unbound evidence-ként jelenik meg.
- Payload bodyba csak exact schema/DTO path kerül; context link elkülönített.
- Test/helper/config osztály nem jelenhet meg üzleti payloadként explicit klasszifikáció nélkül.
- Ismeretlen origin vagy type nem kap kitalált értéket; reason és következő lépés látszik.
- Agreement, Cart2Order/Receive Order, ProductOrder, EPC és SAP fixture-ek PASS.

### Accessibility

- Alkalmazható WCAG 2.2 AA automated + manuális keyboard audit.
- Minden controlnak programozott neve van.
- Tab, modal, drawer, toast és form pattern megfelel az ARIA szerződésnek.
- Focus visible, trap/return, ESC és reduced motion PASS.
- Státusz nem csak színnel kommunikál.

### Responsive és vizuális

- 1440, 1280, 768 és 390 px screenshot matrix PASS.
- Nincs body-szintű horizontális overflow.
- Mobilon minden kritikus action elérhető; hover-only funkció nincs.
- Vizuális változások szándékos screenshot-diffként dokumentáltak.
- Emoji nem kritikus ikonforrás; ikonok konzisztens, könnyű rendszerből származnak.

### Teljesítmény

- Egyetlen HTML shell sem tartalmaz duplikált teljes adatmodellt.
- Offline export HTML shell célértéke ≤ 2 MB; adat oldalfájl/chunk, nem második teljes másolat.
- Master kezdeti HTML legalább 70%-kal kisebb a 75,99 MB baseline-nál.
- DOM payload listában egyszerre legfeljebb 50 kompakt sor és egy részletes JSON/tree van.
- Interakció p95 ≤ 200 ms, keresés p95 ≤ 300 ms a baseline gépen.
- DOM node budget és heap trend automatizáltan mérhető; nincs növekvő listener/poll leak.
- Új nagy dependency nincs mérés és jóváhagyás nélkül.

### Minőség és biztonság

- Unit, integration, E2E, visual, a11y, performance és security gate PASS.
- Alkalmazásból származó új konzolhiba 0.
- Root lint/typecheck/build parancs dokumentált és reprodukálható, vagy explicit N/A indokolt.
- Localhost mutáló POST-ok Origin/nonce védelemmel rendelkeznek.
- Credential, raw order, source repository és Swagger dokumentum nem szivárog exportba.
- Changelog, versioning, fázisjelentés és rollback-utasítás naprakész.

---

## Fázisjelentés — Fázis 0 Audit

### Elvégzett módosítások

- Runtime- és UI-kód: **nem módosult**.
- Teljes repository-, stack-, route-, komponens-, funkció-, API-, accessibility-,
  teljesítmény-, biztonsági és export-adat audit készült.
- Létrejött ez a tervdokumentum.

### Érintett fájlok

- `UI_TRANSFORMATION_PLAN.md` — új audit- és végrehajtási terv.
- Runtime/generált termékfájl: változatlan.

### Érintett funkciók

- Nincs megváltozott funkció; kizárólag felmérés és browser smoke történt.

### Regressziós kockázat

- **Alacsony**.
- Indoklás: nincs runtime-kód vagy adatpipeline-változás.

### Lefuttatott ellenőrzések

- Build: **PASS a 2026-08-07T19:11:10Z release evidence szerint**; teljes regenerálás
  audit közben NOT RUN, mert generált outputot írna.
- Typecheck: **Not available** a dashboard rootban.
- Lint: **Not available** a dashboard rootban.
- Unit test: **Pass — 45/45**.
- Integration test: **Partial** — release/API tesztek PASS, mutáló externális műveletek auditban nem futottak.
- E2E test: **Partial** — main views/modal/detail browser smoke PASS; teljes workflow suite nincs.
- Accessibility: **Fail/Partial**.
- Responsive check: **Partial/Fail** — CSS audit megtörtént; teljes viewport screenshot matrix eszközkorlát miatt nincs.

### Ismert problémák

- Nincs workspace-root Git, ezért branch/commit/dirty baseline blokkolt.
- HTML payload export tartalmilag és használhatóságban FAIL.
- Master és export nagy, main-threadre terhelt snapshotokat használ.
- Accessibility és mobile shell nem teljes.
- Payload- és origin-evidence hiányt a jelenlegi KPI-k nem magyarázzák el kellően.

### Következő lépés

- Emberi döntés a Git root/feature branch kérdésben.
- Ezután Fázis 0A védőteszt és vizuális baseline infrastruktúra.
- A vizuális transzformáció előtt Fázis 0B payload-truth javítás.

---

## Implementációs fázisjelentések — v1.11.0

### Fázis 1 — Design foundation

- **Elvégzett:** közös nyers/szemantikus tokenek, tipográfia, spacing, surface,
  focus-visible és reduced-motion.
- **Fájlok:** `ui/design-tokens.css`, `ui/README.md`, dashboard/export template-ek.
- **Funkciók:** vizuális alapok; üzleti adat és API nem változott.
- **Kockázat:** alacsony; központi CSS rollbackkel visszavonható.
- **Ellenőrzés:** Python/Node syntax PASS, unit PASS; accessibility Partial.
- **Ismert probléma:** nincs külön Storybook/token-dokumentációs site.
- **Következő:** application shell.

### Fázis 2 — Application shell

- **Elvégzett:** dark enterprise product header, kétszintű navigáció, stabil filter grid,
  master-only IA, 1 280 px body-overflow javítás.
- **Fájlok:** `_dashboard_template.py`, `_dashboard_enhancements.py`.
- **Funkciók:** öt main view és nyolc elemző action megőrzött.
- **Kockázat:** közepes; minden fő navigációt érint.
- **Ellenőrzés:** browser 11 kategória, 0 konzolhiba, `scrollWidth <= innerWidth` PASS.
- **Ismert probléma:** 390/768 viewport screenshot NOT RUN.
- **Következő:** accessible primitives.

### Fázis 3 — Közös interakciók

- **Elvégzett:** tab/dialog/drawer/toast szemantika, modal focus trap, Escape és focus return;
  detail initial/open/collapse/restore lifecycle.
- **Fájlok:** master és portable template.
- **Funkciók:** modals, detail, keyboard interaction.
- **Kockázat:** közepes.
- **Ellenőrzés:** DOM roles és élő open/collapse/restore/Escape PASS.
- **Ismert probléma:** teljes külső screen-reader audit NOT RUN.
- **Következő:** reference screen.

### Fázis 4 — Referenciaképernyő / portable export

- **Elvégzett:** hatnézetes offline export, operation payload explorer, search és belső linkek.
- **Fájlok:** `ui/portable-export-template.mjs`, export server/verifier.
- **Funkciók:** Excel/HTML/Both, package 1.1, manifest, offline data document.
- **Kockázat:** magas; export-contract és nagy adatmennyiség.
- **Ellenőrzés:** portable verifier PASS; 203 operation; payload variant/drawer/Escape PASS.
- **Ismert probléma:** statikus evidence, nem runtime capture.
- **Következő:** master és workbook migráció.

### Fázis 5 — Képernyő- és workbook-migráció

- **Elvégzett:** master premium skin, kompakt filterek, hatlapos workbook, proven-link payload
  sheet, 15 releváns per-system lapos teszt.
- **Fájlok:** enhancements, server, Excel verifier.
- **Funkciók:** fields, systems, quality, API operations, payload links.
- **Kockázat:** magas; adatintenzív táblázatok és memória.
- **Ellenőrzés:** 6/6 és 21/21 lap render, 0 formula-hiba.
- **Ismert probléma:** teljes 27 rendszerből 21-hez van field evidence; a maradék katalógus-only.
- **Következő:** integration.

### Fázis 6 — Integrációs ellenőrzés

- **Elvégzett:** teljes generator, package, master, export, repository/Swagger kompatibilitás.
- **Fájlok:** generator, common JSON reader, exporter, tests/verifiers.
- **Funkciók:** aktuális code/OpenAPI/BPMN/order evidence feldolgozás.
- **Kockázat:** magas.
- **Ellenőrzés:** full generator PASS; self-test 45/45; unit 48/48; security gates PASS.
- **Ismert probléma:** production network/session/SSO flow NOT RUN.
- **Következő:** final audit.

### Fázis 7 — Végső audit

- **Elvégzett:** changelog/versioning, rollback, portable integrity, Excel/HTML parity és
  vizuális QA.
- **Fájlok:** governance dokumentumok és release carrier.
- **Funkciók:** teljes helyi statikus scope.
- **Kockázat:** közepes; a változás több UI/export modult érint, Git rollback adott.
- **Ellenőrzés:** build/generator PASS; typecheck/lint N/A a natív rootban; unit PASS;
  integration PASS; browser E2E PASS; accessibility Partial; responsive Partial.
- **Ismert problémák:** device matrix, production load, SSO/RBAC és runtime capture NOT RUN;
  3 644 origin továbbra is fail-closed unresolved.
- **Következő:** külön, mért mobile/a11y/performance hardening kör.

---

## Implementációs lezárás — v1.12.0 / package 17

Ez a szakasz a v1.11 utáni hardening tényleges eredménye. A korábbi, viewport-eszközre
vonatkozó NOT RUN történeti állítást nem írja át: az új körben a böngésző viewport
capability elérhetővé vált, ezért 390 és 768 px-en új bizonyíték készült.

### Fázisjelentés — Fázis 0 / baseline és kockázati audit

#### Elvégzett módosítások
- A `a67d1f3` commit, a tiszta feature-branch baseline, a v1.11 funkciómátrix és a
  76 021 267 byte-os standalone master rögzítve.
#### Érintett fájlok
- Auditált: master/export template-ek, exporter, tesztek és governance.
#### Érintett funkciók
- Master shell, details, field search, route state, Excel/HTML export.
#### Regressziós kockázat
- **Közepes** — nagy standalone bootstrap és minden analitikai nézet érintett.
#### Lefuttatott ellenőrzések
- Build: Pass; Unit: Pass; E2E: Partial baseline; Accessibility: Partial; Responsive: Partial.
#### Ismert problémák
- Nagy literal master, bizonyítatlan 390/768, dinamikus drawer link lifecycle.
#### Következő lépés
- Foundation és védőtesztek.

### Fázisjelentés — Fázis 1–3 / foundation, shell és közös interakciók

#### Elvégzett módosítások
- Determinisztikus tömörített bootstrap, loading/error/retry, mobil nav, route/history,
  focus és keyboard node szerződés, modal z-index/scroll javítás.
#### Érintett fájlok
- `_dashboard_template.py`, `_dashboard_enhancements.py`, shell contract teszt.
#### Érintett funkciók
- App shell, navigation, modals, details, BPMN/Sankey/endpoint interaction.
#### Regressziós kockázat
- **Közepes** — UI shell változott, üzleti adatmodell nem.
#### Lefuttatott ellenőrzések
- Build: Pass; Unit: Pass; E2E: Pass; Accessibility: Partial/Pass; Responsive: Pass.
#### Ismert problémák
- Külső screen-reader audit NOT RUN.
#### Következő lépés
- Referenciaképernyő és truth search.

### Fázisjelentés — Fázis 4–5 / field truth és portable export

#### Elvégzett módosítások
- Evidence-only field truth, deduplikált operation explorer, dinamikus drawer linkkötés,
  Excel/HTML/Both végleges csomag és vizuális QA.
#### Érintett fájlok
- `field_excel_export.py`, portable template, export tesztek és verifikátorok.
#### Érintett funkciók
- Origin/target keresés, payloadok, cross-linkek, workbook és offline HTML.
#### Regressziós kockázat
- **Magas** — evidence és két renderer együtt érintett.
#### Lefuttatott ellenőrzések
- Build: Pass; Unit: Pass; Integration: Pass; E2E: Pass; 6/6 sheet QA: Pass.
#### Ismert problémák
- 3 644 origin fail-closed unresolved; runtime capture NOT RUN.
#### Következő lépés
- Teljes integrációs kapuk.

### Fázisjelentés — Fázis 6–7 / integráció és végső audit

#### Elvégzett módosítások
- Teljes regenerálás, szerver újraindítás, master/portable browser QA, unit/self-test,
  security/honesty/commercial kapuk, changelog/versioning és rollback.
#### Érintett fájlok
- Teljes v1.12 változáskészlet és a generált release artefaktok.
#### Érintett funkciók
- Minden helyi/statikus master, repository/Swagger-kompatibilitási és exportútvonal.
#### Regressziós kockázat
- **Közepes** — több UI/export modul; logikai Git rollback adott.
#### Lefuttatott ellenőrzések
- Build: Pass; Typecheck: Not available; Lint: Not available; Unit: 50/50 Pass;
  Integration: Pass; E2E: Pass; Accessibility: Partial; Responsive: Pass.
#### Ismert problémák
- Production deployment, SSO/RBAC/session, külső screen reader és load test NOT RUN.
#### Következő lépés
- Production pilot során runtime evidence és enterprise auth/load kapuk végrehajtása.

---

## Fázisjelentés — v1.12.1 desktop navigációs hardening

### Elvégzett módosítások
- A desktop menüsáv állandó kétsoros gridet, teljes szélességű eszközsort és nem
  zsugorodó navigációs gombokat kapott.
- A korábbi breakpointfüggő háromoszlopos szerkezet megszűnt.

### Érintett fájlok
- `_dashboard_enhancements.py`, `pom_lineage_dashboard.py`, `VERSION`.
- `tests/test_dashboard_shell_contract.py` és a release-governance dokumentumok.

### Érintett funkciók
- Fő nézetnavigáció és a master Mapping/Loader/Repository/Dataflow/Export/Evidence/
  Rendszerek/Kézikönyv alfunkciós sora.

### Regressziós kockázat
- **Alacsony** — csak a header layout- és vizuális szerződése változott; üzleti logika,
  adatmodell, route, modal és export nem.

### Lefuttatott ellenőrzések
- Build: Pass
- Typecheck: Not available
- Lint: Not available
- Unit test: 51/51 Pass
- Integration test: 45/45 dashboard self-test Pass
- E2E test: Pass — 1280/1600 px élő menügeometria
- Accessibility: Partial — feliratok és fókuszszerződés megőrzött; külső audit Not run
- Responsive check: Pass — 1280/1600 px nulla ütközés és nulla body-overflow

### Ismert problémák
- Production, külső screen-reader és terhelési validáció NOT RUN.

### Következő lépés
- A master dashboard további UI-módosításainál ugyanezt a két viewportos geometriai
  regressziókaput kötelező lefuttatni.

## Fázisjelentés — v1.13.1 regresszióvédett prémium UI/UX polish

### Elvégzett módosítások
- Szemantikus surface/action/elevation tokenekkel egységesült a master és a portable HTML.
- A kétsoros master shell, filter deck, adatkártyák, process stage és dialógusok finomabb
  információs hierarchiát, kontrasztot és fókuszállapotot kaptak.
- Skip link, `aria-pressed` eszközállapot és fókusz-visszaadás került a masterbe.
- A portable export railje, KPI-rendszere, táblái, payload- és drawerfelülete prémium,
  adatintenzív olvashatóságra optimalizált megjelenést kapott.

### Érintett fájlok
- `ui/design-tokens.css`, `_dashboard_template.py`, `_dashboard_enhancements.py`.
- `ui/portable-export-template.mjs`, `tools/verify_portable_export.py`.
- `tests/test_dashboard_shell_contract.py`, `tests/test_field_excel_export.py`.
- `pom_lineage_dashboard.py`, `VERSION` és release-governance dokumentumok.

### Érintett funkciók
- Master shell és összes főnézet; Mapping/Loader/Repository/Dataflow/Export/Evidence/
  Rendszerek/Kézikönyv modal lifecycle; igény szerinti Részletek panel.
- Offline portable HTML overview, mezők, rendszerek, step/milestone, adatminőség és
  operation/payload nézetek.

### Regressziós kockázat
- **Alacsony** — a változtatás additív CSS/token és accessibility-state réteg; route,
  snapshot-adat, üzleti logika és export-séma változatlan.

### Lefuttatott ellenőrzések
- Build/generation: Pass
- Typecheck: Not available — nincs TypeScript build
- Lint: Not available — nincs konfigurált linter
- Unit test: 54/54 Pass
- Integration test: 45/45 dashboard self-test Pass
- E2E test: Pass — öt master nézet, detail lifecycle, portable payload/deep link
- Accessibility: Partial — skip link, fókusz, pressed-state, keyboard lifecycle Pass;
  külső screen-reader audit Not run
- Responsive check: Pass — 1600/1280 desktop és 768/390 responsive szerződés; 1280 px
  végleges renderben nulla navigációs ütközés és nulla body-overflow

### Ismert problémák
- Production, külső WCAG tanúsítás, runtime traffic és terhelésteszt NOT RUN.
- Az origin- és típuslefedettségi gap-ek valós evidence-hiányok; UI polish nem rejti el őket.

### Következő lépés
- Következő adat- vagy exportváltoztatásnál ugyanez a master/portable paritás-,
  accessibility-, geometria- és valódi ZIP-verifier kapu kötelező.

## Fázisjelentés — v1.13.2 premium command center

### Elvégzett módosítások
- A master kétbetűs jelölőit koherens, dependency-free inline SVG ikonrendszer váltotta.
- A brand/nézet/eszköz/filter információs szintek elkülönültek és sűrűbbé váltak.
- A category lista, KPI-sor, process stage és BPMN step-kártyák dekoratív pasztell helyett
  nyugodt, evidence-orientált vállalati vizuális nyelvet kaptak.
- Ugyanez az ikon-, sűrűség- és surface-rendszer került a portable HTML exportba.

### Érintett fájlok
- `_dashboard_template.py`, `_dashboard_enhancements.py`.
- `ui/portable-export-template.mjs`.
- `tests/test_dashboard_shell_contract.py`, `tests/test_field_excel_export.py`.
- `pom_lineage_dashboard.py`, `VERSION` és release-governance dokumentumok.

### Érintett funkciók
- Öt master nézet, nyolc alfunkció, mobil shell, kategóriaválasztó, folyamattoolbar,
  BPMN canvas, detail lifecycle és modalok.
- Portable overview, mezők, rendszerek, step/milestone, adatminőség és API payloadok.

### Regressziós kockázat
- **Alacsony** — ikonmarkup, additív végső CSS és portable render styling változott;
  route, adatmodell, API, exporter schema és evidence algoritmus nem.

### Lefuttatott ellenőrzések
- Build/generation: Pass
- Typecheck: Not available — nincs TypeScript build
- Lint: Not available — nincs konfigurált linter
- Unit test: 54/54 Pass
- Integration test: 45/45 dashboard self-test Pass
- E2E test: Pass — master öt nézet/detail/modal és portable payload/field route
- Accessibility: Partial — látható label + aria-hidden SVG, pressed-state és focus return
  Pass; külső screen-reader audit Not run
- Responsive check: Pass — master és portable 1600/1280/768/390 px, body-overflow 0;
  desktop navigációs overlap 0, mobilon mind a 13 eszköz elérhető

### Ismert problémák
- 72 oszlopos verifier memória-limit; alapértelmezett 36 oszlopos artefakt Pass.
- Production, külső WCAG, runtime traffic és terhelésteszt NOT RUN.

### Következő lépés
- Következő portable template-módosításnál server restart + aktuális marker/icon artefakt
  gate legyen automatikus release-lépés.

## Fázisjelentés — v1.17–1.18 vezetői export és evidence reliability

### Elvégzett módosítások

- A portable kezdőoldal vezetői decision cockpit lett, P0–P4 döntési sorral,
  dimenziópontszámokkal és rendszer-/kategória-kitettséggel.
- A source, data, type, domain, system-impact, sample és evidence-diversity külön score-t,
  a kompozit reliability pedig kritikus hiánynál hard capet kapott.
- A P0–P4 quality backlog és minden mező/system/payload drill-down konzisztens lett.
- Az Excel vezetői summary, quality lap és 16 rendszerlap ugyanazt a package-et használja.
- A launcher saját process-, verzió- és PID-ellenőrzéssel zárja ki a stale template-et.
- Tíz fájlos, önálló rendszer-rekonstrukciós kézikönyv és AI control prompt készült.

### Érintett fájlok

- `field_excel_export.py`, `_dashboard_enhancements.py`, `pom_lineage_dashboard.py`.
- `tools/field_export_server.mjs`, `tools/start_dashboard_export.ps1`.
- `ui/portable-export-template.mjs`, `tools/verify_truth_convergence.py`.
- `tests/test_field_excel_export.py`, `system_reconstruction_documentation/*`.
- `VERSION`, `changelog.md`, `versioning/260820_01_*`, `versioning/260820_02_*`.

### Érintett funkciók

- Field truth, source/type/domain/system-impact quality, master compound search.
- Excel/HTML export, executive overview, quality backlog és operation payload explorer.
- Lokális server lifecycle és teljes újraépítési/release folyamat.

### Regressziós kockázat

- **Közepes** — a field export schema 2.6-ra bővült és minden downstream renderer frissült;
  a package/API backward-compatible maradt, a kockázatot truth, parity és browser gate védi.

### Lefuttatott ellenőrzések

- Build/generation: Pass — 307 step, 5 558 field, 5 648 system row
- Typecheck: Not available — nincs TypeScript
- Lint: Not available — nincs konfigurált linter
- Unit test: célzott 37/37 Pass; teljes discovery 75/75 Pass
- Integration test: truth convergence Pass; 10 origin, P0–P5 counter integrity
- E2E test: portable verifier Pass; workbook parity Pass; browser végső ellenőrzés
- Accessibility: Partial — keyboard/drawer/scope contract; külső audit Not run
- Responsive check: portable/master szerződés browser gate-ben ellenőrizve

### Ismert problémák

- Két P0 konfliktus és 87 P1 provenance gap autoritatív evidence-et igényel.
- 137 oszlop és minden rendszerlap egyszerre meghaladhatja a helyi XLSX memóriakeretet;
  69 default oszlop és 16 rendszerlap végigverifikált.
- Production runtime, külső WCAG és load test Not run.

A teljes release authority döntése `STATIC_PASS`; minden security, AI-honesty és
commercial readiness kapu PASS.

### Következő lépés

- Az autoritatív source/type/domain evidence pótlását P0→P4 sorrendben kell vezetni;
  minden új input után teljes generator + truth + dual-format parity gate szükséges.

## Fázisjelentés — v1.19.0 evidence-contract és release-hardening

### Elvégzett módosítások

- A megfigyelt evidence fact, a kanonikus elemzési kontextus és a feloldott truth claim
  három külön, stabil ID-val hivatkozható adatkör lett.
- Konfliktus és hiány esetén a claim fail-closed módon abstain állapotú; a jelöltek
  auditálhatók, de nincs kitalált nyertes.
- Az Excel és a portable HTML ugyanazokat a claim/fact/context rekordokat, csomag-
  fingerprintet és raw-value-mentességi markert kapja.
- A workbook két auditlappal bővült; a rendszerlapok célzott 25 oszlopos nézete
  megszünteti a felesleges redundanciát és kezelhetővé teszi a 16 rendszerlapos exportot.
- A loopback API Host-, Origin-, content-type-, body-size- és path-traversal-védelme
  külön executable security gate-et kapott.
- A snapshot és release evidence normalizált hash-t, tool/config contractot, egzakt
  parancsot, időtartamot, exit státuszt és artefakthash-t rögzít.

### Érintett fájlok

- `field_excel_export.py`, `tools/field_export_server.mjs`, `ui/portable-export-template.mjs`.
- `tools/build_snapshot_manifest.py`, `tools/verify_truth_convergence.py`,
  `tools/verify_portable_export.py`, `tools/verify_local_server_security.py`.
- `release/gate_runner.py`, `tests/test_field_excel_export.py`, governance dokumentumok.

### Érintett funkciók

- Origin, owner, típus, hossz, domain, rendszerhatás és evidence provenance.
- Excel/HTML export, rendszerenkénti bontás, portable Evidence lánc és payload drill-down.
- Lokális export API, snapshot, release gate és újraépítési audit.

### Regressziós kockázat

- **Közepes** — az export field schema 2.6-ról 2.7-re változott; a package schema 1.2
  kompatibilis maradt, és minden downstream renderer ugyanabban a körben frissült.

### Lefuttatott ellenőrzések

- Build/generation: Pass — snapshot `snapshot-14a65a88d2a3abf6`
- Typecheck: Not available — nincs TypeScript
- Lint: Not available — nincs konfigurált linter
- Unit test: 79/79 Pass
- Integration test: truth convergence Pass; 5 558 claim, 22 403 fact, 10 origin rendszer
- E2E test: portable parity Pass; 25 Excel lap, 0 formula error; security 6/6 Pass
- Accessibility: Partial — statikus/keyboard kontraktus Pass; külső screen-reader audit Not run
- Responsive check: master 1280 px geometria Pass; portable render QA Pass

### Ismert problémák

- Két P0 típuskonfliktus és 87 P1 provenance gap továbbra is autoritatív inputot igényel;
  ezeket a rendszer nem oldja fel találgatással.
- Production runtime traffic, külső WCAG audit és production load test Not run.

### Következő lépés

- A P0/P1 backlogot contract-owner vagy runtime-capture evidence-dzsel kell feloldani;
  minden új inputnál teljes snapshot → truth → export parity → release gate szükséges.

## Fázisjelentés — v1.20.0 conformance és provenance precision

### Elvégzett módosítások

- A normatív típusdeklaráció és a request/example/order megfigyelés külön evidence-class.
- A két P0 sor megtartja a bizonyított `string` contract-típust; az eltérő `integer`
  minta külön `OBSERVED_VALUE_SCHEMA_NONCONFORMANCE` állapot.
- Mind a 87 unresolved source sor auditált candidate rendszert és basis evidence-et kap,
  published origin nyertes nélkül.
- A dashboard, Excel és portable HTML közös field schema 2.8-at, 145 választható és
  72 default oszlopot használ; a quality nézet mindenhol P0-first.
- A snapshot builder kizárja az inputfák alatt maradt generált lineage-outputot.

### Érintett fájlok

- `field_excel_export.py`, `tools/field_export_server.mjs`, `ui/portable-export-template.mjs`.
- `tools/verify_truth_convergence.py`, `tools/verify_portable_export.py`.
- `tools/build_snapshot_manifest.py`, `tests/test_snapshot_manifest.py` és field export tesztek.
- Changelog, versioning, ADR és rekonstrukciós dokumentáció.

### Érintett funkciók

- Mezőtípus, conformance, source provenance, quality gate és vezetői kockázati megnevezés.
- Dashboard export modal, Excel `Adatminőség`, portable quality/system/field drill-down.
- Reprodukálható input snapshot és release evidence.

### Regressziós kockázat

- **Közepes** — a field schema 2.7-ről 2.8-ra változott, de package 1.2 kompatibilis;
  producer, mindkét renderer, UI, verifier és teszt együtt frissült.

### Lefuttatott ellenőrzések

- Build/generation: Pass — 5 558 field, 5 648 system row, 145 column.
- Typecheck: Not available — nincs TypeScript.
- Lint: Not available — nincs konfigurált linter.
- Unit test: 81/81 Pass.
- Integration test: truth convergence Pass; 10 origin, 0 declaration conflict,
  2 sample nonconformance, 87/87 candidate audit.
- E2E test: portable parity Pass; 25 Excel lap, 0 formula error; security 6/6 Pass.
- Accessibility: Partial — meglévő keyboard/ARIA contract Pass; külső audit Not run.
- Responsive check: a dashboard shell szerződés tesztelt; végső browser smoke Pass.

### Ismert problémák

- A két P0 inputkorrekcióra, a 87 P1 exact producer/response/mapping evidence-re vár.
- Production runtime traffic, külső WCAG/screen-reader és production load test Not run.

### Következő lépés

- A P0 eltéréseket a Swagger/example gazdával, a P1 sorokat a candidate basis alapján
  célzott kód- vagy runtime evidence-dzsel kell feloldani; találgatott origin továbbra is tiltott.

## Fázisjelentés — v1.20.1 array-elem provenance és evidence precision

### Elvégzett módosítások

- Két bizonyítható `object.field → object[].field` mapping source feloldása saját,
  category-scoped resolution kinddal és 0,95 confidence cappal.
- Konkrét, indexelt OpenAPI example field-path és külön source-marker evidence.
- P1 source backlog 87-ről 85-re csökkent; a többi rekord fail-closed maradt.
- Dashboard/Excel/portable HTML közös 2.8 field modellt és evidence-láncot használ.

### Érintett fájlok

- `field_excel_export.py`, `pom_lineage_dashboard.py`, field export unit tesztek.
- `VERSION`, portable marker, changelog, versioning, ADR és rekonstrukciós dokumentáció.

### Érintett funkciók

- Origin, technikai adatgazda, mapping-chain evidence és quality priority.
- Export mezőrészlet, Excel/HTML evidence path és truth fact audit.

### Regressziós kockázat

- **Közepes** — source propagation változott, de csak egyetlen két-szegmenses,
  category-scoped array-variáns engedett; leaf-only feloldás nem került be.

### Lefuttatott ellenőrzések

- Build/generation: Pass — 5 558 field, 5 650 system row, 23 857 fact.
- Typecheck: Not available — nincs TypeScript.
- Lint: Not available — nincs konfigurált linter.
- Unit test: 82/82 Pass.
- Integration test: truth convergence Pass; 10 origin, 2 P0, 85 P1.
- E2E test: portable parity Pass; 25 Excel lap, 0 formula error; security 6/6 Pass.
- Release gate: 7/7 Pass; döntés `STATIC_PASS`.
- Accessibility: Partial — meglévő keyboard/ARIA contract teszt Pass; külső audit Not run.
- Responsive check: shell contract unit Pass; ebben a logikai patchben layout nem változott.

### Ismert problémák

- 2 P0 és 85 P1 további autoritatív inputot igényel.
- Production runtime traffic, külső WCAG/screen-reader és production load Not run.

### Következő lépés

- A 85 P1 candidate basisét egzakt producer/response/mapping evidence-dzsel egyenként
  kell feloldani; identity bridge csak az ADR-ben rögzített feltételekkel bővíthető.

## Fázisjelentés — v1.21.0 mapping identity és export reliability

### Elvégzett módosítások

- Java mapping object identity explicit DTO/FQCN-re és ismeretlen source esetén
  metódushatókörre kötve; globális `builder.*` megszüntetve.
- Source/target type lifecycle szétválasztva; target-only same-name type resolution.
- Teljes Excel/HTML workbook formázás memóriahatékony property-alapúvá téve.
- Field schema 2.9, új identity audit metadata és célzott regressziótesztek.

### Érintett fájlok

- `pom_process_lineage_framework.py`, `field_excel_export.py`.
- `tools/field_export_server.mjs`, verifierek és unit tesztek.
- `VERSION`, portable marker, changelog, versioning, ADR és rekonstrukciós dokumentáció.

### Érintett funkciók

- Mezőazonosság, mapping edge, origin/owner, target adattípus és evidence backlog.
- Dashboard/Excel/portable HTML közös index és nagy auditcsomag exportja.

### Regressziós kockázat

- **Közepes** — a kanonikus Java object identity pontosodott, de a resolver szűkebb,
  fail-closed, és a package/route/UI funkciók kompatibilisek maradtak.

### Lefuttatott ellenőrzések

- Build/generation: Pass — 5 570 field, 5 654 system row, 23 869 fact.
- Typecheck: Python compile Pass; TypeScript nincs.
- Lint: Not available — nincs konfigurált linter.
- Unit test: 88/88 Pass.
- Integration: truth convergence Pass; 10 origin, 0 conflict, 2 P0, 100 P1.
- E2E/export: portable Pass; 26 Excel lap, 0 formula error; 72 oszlop parity Pass.
- Security és AI honesty: Pass.
- Release gate: 7/7 Pass; döntés `STATIC_PASS`.
- Accessibility: Partial — meglévő keyboard/ARIA contract Pass; külső audit Not run.
- Responsive check: shell contract unit Pass; ebben a körben layout nem változott.

### Ismert problémák

- 2 P0 és 100 P1 autoritatív input/evidence feloldást igényel.
- Production runtime, külső WCAG/screen-reader és production load Not run.

### Következő lépés

- A P1 listát FQCN/context szerint kell priorizálni és csak új exact producer/response/
  mapping evidence birtokában feloldani; a backlog mérete nem csökkenthető találgatással.

## Fázisjelentés — v1.22.0 evidence-scope-olt origin és target precision

### Elvégzett módosítások

- Receiver-scope-olt EPC enrichment lexical tainttel, fájlszintű false positive nélkül.
- Teljes Spring configuration binding-láncból bizonyított belső origin.
- Outbound adapter ownerből bizonyított target lifecycle és 5 értékű célrendszer-faceta.
- Dashboard, Excel és portable HTML közös, újragenerált 2.9 field indexe.

### Érintett fájlok

- `field_excel_export.py`, `tests/test_field_excel_export.py`.
- `pom_lineage_dashboard.py`, `VERSION`, `ui/portable-export-template.mjs`.
- Changelog, versioning, ADR és rendszer-rekonstrukciós dokumentáció.

### Érintett funkciók

- Origin, technikai adatgazda, érintett/célrendszer, evidence path és quality backlog.
- Export modal origin/target facet, Excel rendszerlapok és portable system view.

### Regressziós kockázat

- **Közepes** — 670 korábbi széles EPC-szintetikus rekord eltűnt, de baseline diff
  bizonyítja, hogy verified mapping/input nem veszett el, a 4 900 közös claimnél pedig
  0 origin- és 0 priority-változás történt.

### Lefuttatott ellenőrzések

- Build/generation: Pass — 5 257 field, 5 399 system row, 23 459 fact.
- Typecheck: Python compile/release gate Pass; TypeScript nincs.
- Lint: Not available — nincs konfigurált külön linter.
- Unit test: 92/92 Pass.
- Integration test: truth convergence Pass; 11 origin, 0 conflict, 2 P0, 96 P1.
- E2E test: portable Pass; 26 Excel lap, 0 formula error; 72 oszlop parity Pass.
- Accessibility: Partial — meglévő keyboard/ARIA contract tesztelt; külső audit Not run.
- Responsive check: meglévő shell contract tesztelt; layout ebben a logikai körben nem változott.

### Ismert problémák

- 2 P0 és 96 P1 autoritatív input/evidence feloldást igényel.
- Production runtime, külső WCAG/screen-reader és production load Not run.

### Következő lépés

- A 96 P1-et explicit producer/read/response/mapping evidence alapján kell tovább
  csökkenteni; receiver-, config- és adapter-feloldás csak az ADR szerződésével bővíthető.

## Fázisjelentés — v1.23.0 verziózott Java rule-origin precision

### Elvégzett módosítások

- Production `@Builder` szabálymodellek determinisztikus assignment-scannere.
- Dinamikus/request/local expression fail-closed kizárása member-szinten.
- Külön internal code-rule source/owner státusz és exact mapping-propagáció.
- Négy P1 mapping-gap feloldása, 96→92 backlog; közös dashboard/Excel/HTML modell.

### Érintett fájlok

- `field_excel_export.py`, `tests/test_field_excel_export.py`.
- `pom_lineage_dashboard.py`, `VERSION`, `ui/portable-export-template.mjs`.
- Changelog, versioning, ADR és rendszer-rekonstrukciós dokumentáció.

### Érintett funkciók

- Origin, technikai adatgazda, mapping-chain evidence és quality priority.
- Export modal origin faceta, Excel rendszerlapok, portable evidence és vezetői backlog.

### Regressziós kockázat

- **Közepes** — új statikus source family került be, de csak production code, kizárólag
  determinisztikus member és exact mapping-source identity mellett; dinamikus találat kizár.

### Lefuttatott ellenőrzések

- Build/generation: Pass — 5 261 field, 5 399 system row, 23 471 fact.
- Typecheck: Python compile/release gate Pass; TypeScript nincs.
- Lint: Not available — nincs konfigurált külön linter.
- Unit test: 94/94 Pass.
- Integration: truth convergence Pass; 11 origin, 0 conflict, 2 P0, 92 P1.
- E2E/export: portable Pass; 26 Excel lap, 0 formula error; 72 oszlop parity Pass.
- Accessibility: Partial — meglévő ARIA/keyboard contract és élő browser smoke Pass;
  külső screen-reader audit Not run.
- Responsive check: master és portable élő desktop nézet Pass; layout-kód nem változott.
- Release gate: 7/7 Pass; döntés `STATIC_PASS`.

### Ismert problémák

- 2 P0 és 92 P1 autoritatív input/evidence feloldást igényel.
- Production runtime, külső WCAG/screen-reader és production load Not run.

### Következő lépés

- Az unconditional, egyetlen production write-tal rendelkező belső generált mezők külön
  control-flow-aware evidence familyként vizsgálhatók; conditional mezőnél multi-origin
  kontraktus kell, nem önkényes nyertes.

## Fázisjelentés — v1.24.0 verziózárt kézikönyv és export-help parity

### Elvégzett módosítások

- Egyetlen, verziózárt 29 fejezetes/34 fogalmas help contract és fail-fast loader.
- Premium, kereshető master termék- és fejlesztői kézikönyv live snapshotkártyákkal.
- Portable HTML `Használati útmutató` nézet és formázott Excel guide munkalap.
- Help version/hash, scope, workbook és élő interakció regressziós kapuk.

### Érintett fájlok

- `product_help.py`, `ui/help-content.hu.json`, `tests/test_product_help.py`.
- Dashboard template/enhancement, generator, field exporter, portable template és export server.
- Changelog, paired versioning és reconstruction dokumentáció.

### Érintett funkciók

- Master Kézikönyv modal, portable export navigáció/keresés és Excel munkalapstruktúra.
- Release schema/versioning és dokumentációs governance.

### Regressziós kockázat

- **Alacsony–közepes** — a truth- és mappinglogika nem változott; a kockázat a három
  renderer, a package schema és a hosszú életű export-szerver verzióparitása volt.

### Lefuttatott ellenőrzések

- Build/generation: Pass — v1.24, 5 261 field, 23 471 fact, 29/34 help.
- Typecheck: Python/Node syntax Pass; TypeScript nincs.
- Lint: Not available — nincs külön konfigurált linter.
- Unit test: 98/98 Pass.
- Integration/E2E: portable verifier Pass; 27 Excel lap, 0 formula error.
- Accessibility: Partial — ARIA/keyboard/search/TOC browser smoke Pass; külső audit Not run.
- Responsive check: desktop és 390 px portable overflow Pass; viewport visszaállítva.
- Release gate: 7/7 Pass; döntés `STATIC_PASS`; snapshot
  `snapshot-b178113a0761ff56`, 3 182 input, 0 hiba.

### Ismert problémák

- 2 P0 és 92 P1 autoritatív evidence-feladat; többnyelvű help nincs.
- Külső WCAG/screen-reader és production runtime/load Not run.

### Következő lépés

- A következő funkció- vagy szemantikaváltozás ugyanebben a körben frissítse a help JSON-t;
  a version lock miatt enélkül új release nem generálható.

## Fázisjelentés — v1.25.0 Premium Lineage Intelligence

### Elvégzett módosítások

- Piaci capability-auditból kiválasztott asset-first Field 360, statikus impact,
  business/technical/evidence réteg és globális vizsgálati kontextus.
- Master-only integráció: a Dataflow eredeti mátrixa mellett Impact mód, Step 360 hero,
  Evidence facet és igény szerinti, visszaállítható részletpanel.
- Közös Excel/portable impact nézet, frissített help contract és izolált workbook worker.

### Érintett fájlok

- `_dashboard_template.py`, `_dashboard_enhancements.py`.
- `ui/portable-export-template.mjs`, `ui/help-content.hu.json`.
- `tools/field_export_server.mjs`, `tools/verify_export_workbook.mjs`.
- `tests/test_field_excel_export.py`, `VERSION`, generator és governance dokumentumok.

### Érintett funkciók

- Field/Step detail, Dataflow, Evidence Explorer, deep link és globális context bar.
- Excel/HTML export, impact- és kézikönyvparitás, ismételt teljes export stabilitása.

### Regressziós kockázat

- **Közepes** — nagy interakciós és exportmegjelenítési slice, de nincs truth/resolver,
  input, route vagy schema-törés; a régi mátrix default és minden adat read-only projekció.

### Lefuttatott ellenőrzések

- Build/generation: Pass — v1.25.0, 307 step, 18 Swagger, 203 operation, 5 261 field.
- Typecheck: Python compile és Node syntax Pass; TypeScript nincs.
- Lint: Not available — nincs konfigurált külön linter.
- Unit test: 98/98 Pass.
- Integration test: portable truth/relationship/operation/evidence integrity Pass.
- E2E test: két egymást követő teljes per-system BOTH export Pass.
- Accessibility: Partial — tab/ARIA/focus/collapse élő browser Pass; külső audit Not run.
- Responsive check: 1600/1280/768/390 Pass; 0 nav-overlap és 0 body-overflow.
- Excel: 28/28 sheet render, guide contract Pass, 0 formula error.
- Release gate: 7/7 Pass; döntés `STATIC_PASS`, release candidate 1.25.0.

### Ismert problémák

- 2 P0 és 92 P1 input/evidence backlog változatlan.
- Külső WCAG/screen-reader, runtime és production load Not run.

### Következő lépés

- Revision/future-state vagy runtime conformance csak külön evidence/model scope-pal;
  a jelenlegi Field 360 nem nevezhető runtime monitorozásnak.

## Fázisjelentés — v1.26.0 Governált Investigation Workbench

### Elvégzett módosítások

- Master Dataflow modalba integrált Business/Technical/Evidence investigation mód.
- Teljes field identity selector, exact 1/2-hop mapping és döntési/trust scorecard.
- Közös Excel/portable `data.investigations` regiszter, vezetői portfólió és oszlopszótár.
- Fail-closed folyamatkötési kapu az újrahasznált mapper evidence túlterjesztése ellen.

### Érintett fájlok

- `_dashboard_template.py`, `_dashboard_enhancements.py`, `field_excel_export.py`.
- `tools/field_export_server.mjs`, `ui/portable-export-template.mjs`.
- `ui/help-content.hu.json`, verifier/test és release/governance dokumentáció.

### Érintett funkciók

- Field 360 → Dataflow Vizsgálati munkapad, identity-választás és mapping navigation.
- Excel Investigation, portable Vizsgálatok, közös hover/help és per-system export.
- Step/endpoint/rendszer kitettségi számítás és evidence-gap megjelenítés.

### Regressziós kockázat

- **Közepes** — új cross-view aggregáció és exportlap; a folyamatkötési javítás az
  alapnyomot nem törli, csak a governált döntési expozícióból zárja ki a nem egyértelműt.

### Lefuttatott ellenőrzések

- Build: Pass — teljes workspace-root generálás, v1.26.0.
- Typecheck: Python compile és Node syntax Pass; TypeScript nincs.
- Lint: Not available — nincs konfigurált külön linter; `git diff --check` Pass.
- Unit test: 100/100 Pass.
- Integration test: truth convergence és final portable package Pass.
- E2E test: master Business/Technical/Evidence + 1/2 hop, portable célzott search Pass.
- Accessibility: Partial — tab/ARIA/keyboard/focus contract és élő browser Pass;
  külső screen-reader audit Not run.
- Responsive check: a meglévő master responsive contract Pass; végső mobil/desktop
  browser smoke Pass, külső device-lab Not run.
- Excel: 29/29 lap render, guide contract Pass, 0 formula error.
- Release gate: 7/7 Pass; döntés `STATIC_PASS`.

### Ismert problémák

- 2 P0, 92 P1 és 4 699 statikus truth gap autoritatív evidence-et igényel.
- Az excluded folyamatkötések feloldásához explicit field identity→step→operation evidence kell.
- Production runtime, külső WCAG/screen-reader és production load Not run.

### Következő lépés

- Runtime conformance vagy revision/future-state csak külön evidence-adatmodellel;
  a statikus investigation index nem nevezhető incidenskockázatnak.

## Fázisjelentés — v1.26.1 Összecsukható master workspace és SVG containment

### Elvégzett módosítások

- A bal kategóriapanel, jobb részletpanel, alsó field-lineage timeline és footer külön,
  irányhelyes collapse/restore vezérlést kapott, megőrzött route- és field-kontextussal.
- A nem érzékeny panelpreferenciák biztonságos helyi perzisztenciát, a gombok ARIA-
  szerződést, fókuszátadást és billentyűzetes működést kaptak.
- A swimlane kártyák belső tartalma kártyahatárra klippelt; a sequence-szám, badge,
  nyílmarker és terminális activation event külön geometriai védelmet kapott.

### Érintett fájlok

- `_dashboard_template.py`, `_dashboard_enhancements.py`.
- `tests/test_dashboard_shell_contract.py`, `ui/help-content.hu.json`.
- `VERSION`, `pom_lineage_dashboard.py`, release/governance dokumentáció.

### Érintett funkciók

- Master Process flow workspace, kategóriaválasztó, igény szerinti Részletek panel.
- Field lineage timeline, footer/evidence scope és generált kódalapú swimlane SVG.

### Regressziós kockázat

- **Közepes** — több shell-régió layoutállapota változott, de az adatmodell, resolver,
  export schema, route/hash és üzleti logika változatlan; a kijelölés collapse alatt megmarad.

### Lefuttatott ellenőrzések

- Build: Pass — teljes root-generálás, v1.26.1.
- Typecheck: Python compile Pass; TypeScript nincs.
- Lint: Not available; `git diff --check` Pass.
- Unit test: 102/102 Pass.
- Integration test: 45/45 product self-test, commercial és security gate Pass.
- E2E test: négy panel cycle + reload-perzisztencia Pass.
- Accessibility: Partial — ARIA/fókusz/keyboard élő browser Pass; külső audit Not run.
- Responsive check: 1900/1280/768/390 Pass; 0 body-overflow.

### Ismert problémák

- Külső WCAG/screen-reader és production device-lab audit Not run.
- A statikus truth/evidence backlog változatlan; ez a kör kizárólag UI-geometriát érint.

### Következő lépés

- Felhasználói használati visszajelzés alapján a panelpreferenciák alapértékei finomíthatók;
  truth- vagy exportfejlesztés csak külön change package-ben történjen.

## Fázisjelentés — v1.26.2 Premium observability UI-polish

### Elvégzett módosítások

- Egységes navy–blue szemantikus polish tokenréteg, nyugodt shell- és surface-hierarchia.
- Olvashatóbb navigáció, 44 px filterkontrollok, kifinomult category/toolbar/KPI/canvas.
- Kevésbé telített timeline, premium Field 360 detail, tabok, modalok és footer.
- 1360 px alatt canvasvédő, igény szerint összecsukható detail drawer viselkedés.

### Érintett fájlok

- `_dashboard_enhancements.py`; presentation-only CSS.
- `tests/test_dashboard_shell_contract.py`; CSS és responsive contract.
- `VERSION`, `pom_lineage_dashboard.py`, `ui/help-content.hu.json` és release dokumentáció.

### Érintett funkciók

- Vizuális megjelenés: master shell, navigáció, filter, panelek, BPMN canvas, timeline,
  Field 360, modal, footer és responsive rétegek.
- Funkcionális szerződés, route, adat, export és eseménykezelés nem változott.

### Regressziós kockázat

- **Alacsony–közepes** — széles CSS presentation override, de nincs DOM/JS/adat/schema diff;
  az összes kritikus interakció és breakpoint élő böngészőben ellenőrzött.

### Lefuttatott ellenőrzések

- Build: Pass — teljes root-generálás, v1.26.2.
- Typecheck: Python compile Pass; TypeScript nincs.
- Lint: Not available; `git diff --check` Pass.
- Unit test: 103/103 Pass.
- Integration test: 45/45 product self-test Pass.
- E2E test: collapse/restore + Export modal lifecycle Pass.
- Accessibility: Partial — focus/reduced-motion/ARIA contract Pass; külső audit Not run.
- Responsive check: 1900/1280/768/390 vizuális smoke Pass; 0 body-overflow.

### Ismert problémák

- Külső WCAG/screen-reader és production device-lab audit Not run.
- A változatlan statikus evidence/truth backlog nem része ennek a vizuális körnek.

### Következő lépés

- További UI-változás csak konkrét használhatósági mérésre vagy képernyőhibára épüljön;
  az egységes v1.26.2 tokenréteget ne kerülje meg lokális ad-hoc stílus.
