# BPMN Lineage Demo Generator — technikai és üzleti átadási kézikönyv

**Dokumentumverzió:** 1.0  
**Generator release:** 0.1.0  
**Átadási blueprint:** `demo_generator/blueprints/public_demo_enterprise.json`  
**Célközönség:** fejlesztő, platformmérnök, QA mérnök, biztonsági auditor és AI coding agent

## 1. Rövid üzleti cél

A BPMN Lineage SaaS olyan adatintenzív elemzőtermék, amely folyamatokat,
lépéseket, mérföldköveket, API-műveleteket, payloadokat, mezőket, mappingeket,
forrásrendszereket és bizonyítékokat kapcsol össze. Publikus demo- és
tesztadatokra van szükség, de a belső vállalati kód, Swagger, BPMN, order és
konfiguráció nem hagyhatja el a privát környezetet.

Ez a generátor ugyanazokat a technikai adatcsaládokat állítja elő, mint amelyeket
a SaaS feldolgoz, de minden üzleti tartalom fiktív. Így demonstrálható a
folyamatnézet, adatfolyam/Sankey, endpoint-térkép, field lineage, evidence,
payload és export működése anélkül, hogy a demo valós projektet vagy vállalatot
azonosíthatna.

## 2. Nem célok és biztonsági határ

- Nem készít production kódmásolatot, kód-anonimizálást vagy részleges redakciót.
- Nem csatlakozik GitHubhoz, GitLabhoz, internethez, adatbázishoz vagy AI-modellhez.
- Nem olvas eredeti fájlokat a `generate` és `all` parancs során.
- Nem ír a production `_lineage_output`, `_process_lineage_output` vagy
  `_bpmn_process_output` könyvtárba.
- Nem állít elő valódi credentialt, tokent, privát kulcsot vagy belső hostnevet.
- A generált `ReadModel` bemutatóadat, nem futásidejű üzleti igazságforrás.

## 3. Architektúra áttekintés

```text
opcionális privát forrásfa
        │  csak shape-bootstrap, tartalom nélkül
        ▼
sanitised blueprint JSON
        │  domain + shape + seed
        ▼
determinisztikus offline generator
        ├─ fictional domain pack
        ├─ source-shaped repositories
        ├─ BPMN 2.0 + SVG
        ├─ OpenAPI 3 contracts
        ├─ configs and endpoint registry
        ├─ orders and request/response payloads
        └─ tenant-scoped canonical ReadModel
        ▼
fail-closed validator
        ├─ privacy/secret gate
        ├─ syntax gates
        ├─ manifest/hash gate
        └─ ReadModel referential-integrity gate
```

A generátor két logikai fázisa szigorúan elválik:

1. **Bootstrap:** egyszeri, privát, shape-only mérés egy eredeti forrásfán.
2. **Generate:** teljesen autonóm, source-free előállítás blueprintből,
   domainből és seedből.

A második fázis működéséhez az eredeti forrásfa már nem szükséges.

## 4. Átadható fájlkészlet másik gépre

Minimum:

```text
demo_generator/
├─ __init__.py
├─ __main__.py
├─ cli.py
├─ blueprint.py
├─ domains.py
├─ generate.py
├─ validate.py
├─ VERSION
└─ blueprints/public_demo_enterprise.json
tools/generate_demo_dataset.py
```

Windowsos dupla kattintáshoz add hozzá:

```text
tools/run_demo_generator.cmd
tools/run_demo_generator.ps1
```

Szükséges futtatókörnyezet: Python 3.x; a generálás csak standard library-t
használ. A másik gépen a repository gyökeréből kell futtatni, vagy a projekt
gyökerét a `PYTHONPATH`-ba kell tenni.

Nem kell átadni:

```text
pom-repos/      pom-configs/      Swaggers/      orders/
```

Ezek a privát eredeti bemenetek. A generátor működése szempontjából a
`expected_read_model/read_model.json` kimenet, nem kötelező bemenet; akkor kell
átadni, ha egy már elkészült csomagot akarsz közvetlenül megjeleníteni.

## 5. Blueprint-szerződés

A publikus átadási blueprint:

`demo_generator/blueprints/public_demo_enterprise.json`

### Kötelező mezők

| Mező | Jelentés |
|---|---|
| `blueprint_version` | A blueprint JSON szerződésverziója |
| `generator_version` | A generátor kompatibilis release-e |
| `domain` | Fiktív domain pack alapértelmezett neve |
| `privacy` | Source-free és név/útvonal/érték-mentességi invariánsok |
| `shape` | Generálandó mennyiségek korlátozott alakja |
| `source_profile.kind` | Csak auditcélú, nem tartalmi profilnév |
| `source_profile.shape_only` | Kötelezően `true` |

### Shape dimenziók

- `repository_count`: generált service- és orchestrator-repository-k száma.
- `bpmn_file_count` és `process_count`: BPMN folyamatok/kategóriák száma.
- `category_count`: külön scope-ok száma; minden kategória saját step-listát kap.
- `steps_per_category`: BPMN service taskok száma kategóriánként.
- `system_count`: fiktív integrált rendszerek száma.
- `swagger_spec_count`: OpenAPI specifikációk száma.
- `operations_per_spec`: műveletek száma specifikációnként.
- `field_count`: kanonikus mezők száma kategóriánként.
- `order_example_count`: fiktív order dokumentumok száma.
- `payload_example_count`: request/response payload minták mennyisége.

`blueprint.py` minden értéket minimum- és maximumkapukkal normalizál. Kézzel
megnövelt értékek sem léphetik át a biztonságos felső korlátokat.

## 6. Fiktív domain packok

| Domain | Fiktív vállalat | Példa szerep |
|---|---|---|
| `logistics` | Northstar Freight Systems | szállítási és útvonal-orchestration |
| `banking` | Aurora Mutual Bank | tranzakciós és kockázati folyamatok |
| `pharma` | HelixNova Research | klinikai minta- és vizsgálatkezelés |
| `starship` | Orion Fleet Command | küldetés- és flottairányítás |

A domain csak a vocabularyt, rendszerneveket, mezőneveket és szemantikát cseréli.
Nem változtatja meg a privacy- és validációs kapukat.

## 7. Generált source pack szerkezete

```text
demo-output/
├─ config/project.json
├─ pom-configs/
│  ├─ application.yml
│  ├─ endpoints.json
│  └─ _config_index/config_endpoints.json
├─ pom-repos/
│  ├─ <fictional-service>/
│  │  ├─ pom.xml
│  │  ├─ README.md
│  │  └─ src/main/java/.../
│  │     ├─ model/OrderRequest.java
│  │     ├─ model/OrderResponse.java
│  │     ├─ mapping/OrderMapper.java
│  │     ├─ client/<Service>Client.java
│  │     ├─ service/OrderOrchestrator.java
│  │     └─ web/OrderController.java
│  └─ <fictional-orchestrator>/src/main/resources/processes/
│     ├─ <process>.bpmn
│     └─ <process>.svg
├─ Swaggers/*.openapi.json
├─ orders/DEMO-*.json
├─ payloads/*.request.json
├─ payloads/*.response.json
├─ expected_read_model/read_model.json
├─ expected_read_model/common_export_package.json
├─ manifest.json
├─ SECURITY_REPORT.md
└─ README.md
```

### Forráscsoportok üzleti jelentése

- **Repository-kód:** service-boundary, DTO, mapper, kliens és orchestrator
  kapcsolatok demonstrálása.
- **BPMN/XML/SVG:** folyamat, lépéssorrend, gateway, milestone és vizuális map.
- **Konfiguráció:** komponens, környezet, endpoint-registry és rendszerkapcsolat.
- **Swagger/OpenAPI:** művelet, request/response schema, type, format, enum és
  contract bound.
- **Order minták:** megfigyelt mezőútvonal és profil; a canonical ReadModel
  értékmentes claimet tart.
- **Payload minták:** művelet- és lépés-granularitású request/response bemutató.
- **ReadModel:** a frontend és portable export stabil, tenant-scoped bemenete.

## 8. Kanonikus azonosítás és kapcsolatmodell

Minden jelentős elem determinisztikus, kontextusos azonosítót kap:

```text
field:<category>:<field>
step:<process>:<sequence>
endpoint:<system>:<operation>
```

A mező nem pusztán leaf névként szerepel. A kategória, objektumtípus, JSON path,
irány és művelet együtt biztosítja, hogy az azonos nevű mezők külön scope-ban is
megkülönböztethetők legyenek.

Az origin és data owner minden generált mezőnél explicit fiktív rendszerre
mutat. A rendszerkapcsolatok, mappingek és payload-hivatkozások nem névkeresésből,
hanem ugyanabból a seedelt ID-készletből épülnek.

## 9. ReadModel és frontend handoff

Az `expected_read_model/read_model.json` a `frontend/contract.json` szerinti
nézetfüggetlen bemenet. A frontend feladata kizárólag a supplied claims
megjelenítése; origin, owner, type, length vagy affected-system értéket nem
számolhat újra.

Kötelező top-level elemek:

```json
{
  "contract_version": "...",
  "scope": {
    "tenant_id": "demo-tenant",
    "workspace_id": "demo-workspace",
    "project_id": "..."
  },
  "manifest_id": "...",
  "analysis": {},
  "process_view": {}
}
```

Az `analysis` fő részei: `categories`, `systems`, `steps`, `process_steps`,
`fields`, `field_lineage`, `mappings`, `endpoints`, `evidence`, `payloads`,
`step_payloads`, `process_graph`, `quality` és `project`.

## 10. Determinizmus és reprodukálhatóság

```text
output = f(generator_version, blueprint, domain, seed)
```

Azonos blueprint + domain + seed azonos byte-szintű fájlokat, manifest ID-t és
content hash-t eredményez. Seedváltás új, auditálható demo snapshotot ad.

Ez lehetővé teszi a CI-reprodukciót, bug-reprodukciót, két gép hash-összevetését,
release-artifact visszaazonosítását és az eredeti források törlése utáni
újragenerálást.

## 11. Használati parancsok

### Enterprise blueprint

```powershell
python -m demo_generator all `
  --blueprint demo_generator/blueprints/public_demo_enterprise.json `
  --output .runtime/demo-enterprise `
  --seed 20260904
```

### Domain felülírása szándékosan

```powershell
python -m demo_generator all `
  --blueprint demo_generator/blueprints/public_demo_enterprise.json `
  --domain banking `
  --output .runtime/demo-banking `
  --seed 42
```

### Már elkészült csomag ellenőrzése

```powershell
python -m demo_generator validate --input .runtime/demo-enterprise
```

### Shape-only bootstrap privát gépen

```powershell
python -m demo_generator bootstrap `
  --input <private-source-root> `
  --output .runtime/private-shape-blueprint.json `
  --domain logistics
```

A bootstrap kimenetét ellenőrizd, majd csak a JSON-t add át. A forrásfát ezután
elkülönítheted vagy törölheted a saját adatkezelési szabályaid szerint.

### Windows one-click launcher

```powershell
.\tools\run_demo_generator.ps1 `
  -Domain banking `
  -Seed 42 `
  -Output C:\Demo\aurora-pack
```

A launcher friss, üres kimeneti mappát követel meg. Nem ír felül meglévő
mappát, így nem keverhető régi demo- vagy véletlenül bemásolt privát fájl az új
manifestbe.

## 12. Fail-closed validációs kapuk

Az `all` csak akkor ad sikeres kilépési kódot, ha minden kapu teljesül.

### Privacy gate

- tiltott production név- és tokenlista;
- GitHub/GitLab token-prefixek;
- `Bearer` és credential minták;
- privát kulcsblokkok;
- abszolút felhasználói fájlutak;
- nem-demo adatbázis- és host URL-ek.

### Syntax gates

- minden JSON parse-olható;
- BPMN 2.0 folyamatnak pontosan egy processze, stepje és flow-ja van;
- OpenAPI 3 document tartalmaz pathot, operationt, schema-t és `.demo.invalid`
  server URL-t;
- order ID-k egyediek és `DEMO-` prefixűek.

### Integrity gates

- manifest inventory és SHA-256 fájlhash-ek egyeznek;
- field- és step-ID-k nem duplikáltak;
- step payload endpoint- és mezőhivatkozásai nem lógnak a levegőben;
- BPMN binding operation ID-k léteznek az OpenAPI katalógusban;
- tenant scope és `synthetic_only` zászlók jelen vannak.

Egyetlen hiba esetén a `SECURITY_REPORT.md` `FAIL` állapotú, és a csomag nem
publikálható.

## 13. AI coding agent utasítások

1. Olvassa el ezt a dokumentumot, a `demo_generator/README.md`-t és a
   `frontend/contract.json`-t.
2. Tekintse a blueprintet kizárólag shape- és privacy-szerződésnek.
3. Ne keressen és ne kérjen eredeti repositoryt, Swaggert, ordert vagy tokent.
4. A generálás módosítása előtt futtassa a `tests/test_demo_generator.py` tesztet.
5. Új domain vagy shape dimenzió esetén bővítse a determinisztikus packot, de ne
   másolja át egy meglévő domain neveit vagy forráskódját.
6. Minden új ID-kapcsolatot ugyanabba a seedelt canonical ID-modellbe kössön.
7. A rendererben ne legyen origin/owner/type/length heurisztika.
8. A validátort minden új kimeneti fájltípusra terjessze ki.
9. Módosítás után futtassa az `all` parancsot, privacy scan-t, referential-integrity
   ellenőrzést és a teljes regressziós suite-ot.
10. Frissítse a `changelog.md`-t és a `versioning/` rekordot; a release-jelentésben
    külön írja le az ismert kompatibilitási határokat.

## 14. Másik SaaS-ba integrálás

### Ajánlott út — ReadModel handoff

1. Generáld le a packot.
2. Validáld a `SECURITY_REPORT.md`-t.
3. A cél frontendnek add át az `expected_read_model/read_model.json` fájlt.
4. Ellenőrizd a `frontend/contract.json` contract versiont.
5. A frontend minden nézetét ugyanebből a modellből rendereld.

### Forrás-alapú kompatibilitási út

A generált `pom-repos`, `pom-configs`, `Swaggers`, `orders` és `payloads` a
forrás-szkenneres pipeline tesztelésére is alkalmas. A jelenlegi legacy
dashboard azonban történeti `data_io` scanner-outputot várhat a field-exporthoz.
Ezért közvetlen legacy buildnél külön kompatibilitási bridge szükséges; az
üres legacy export-indexet nem szabad úgy értelmezni, hogy a canonical ReadModel
hiányos.

## 15. QA és release checklist

```text
[ ] blueprint privacy flags: false/false/false/false
[ ] output directory initially empty
[ ] all command exit code 0
[ ] SECURITY_REPORT.md status PASS
[ ] no forbidden token/host/credential/private-key hit
[ ] JSON/BPMN/OpenAPI/order syntax PASS
[ ] manifest inventory/hash PASS
[ ] unique field/step IDs PASS
[ ] every payload and mapping reference resolves
[ ] same seed reproduces same content hash
[ ] different seed produces a different manifest ID
[ ] generated pack can be processed without original source directories
[ ] frontend contract version compatible
[ ] changelog and versioning record updated
```

## 16. Visszavonás és adatkezelés

Generátor-visszavonáskor a `demo_generator/`, az átadási blueprint, a launcher,
az ehhez tartozó dokumentáció és teszt eltávolítható; a production dashboard,
resolver és export pipeline nem függ tőlük. A generált `.runtime` kimenet
újragenerálható, ezért nem szükséges verziókezelésbe felvenni.

Publikus kiadás előtt csak olyan könyvtárat adj át, amelynek
`SECURITY_REPORT.md`-ja PASS, és amelyben nincs privát forrásfa, credential,
cache vagy korábbi kimeneti könyvtár.
