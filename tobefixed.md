Átnéztem mind a nyolc dokumentumot. A specifikáció üzleti szinten kifejezetten jó irányt ad: helyesen választja szét az origin, data_owner, affected_systems, aktuális típus, megfigyelt profil és javasolt típus fogalmát; előírja a category- és teljes field-identity-alapú scope-ot; valamint fail-closed működést vár el. A probléma valószínűleg nem az üzleti szabályok hiánya, hanem az, hogy az AI- és scannerlogika ezeket még nem bizonyíték-alapú gráfként, hanem mezőnév- és fájltalálat-alapú heurisztikaként kezeli.

Fő diagnózis
A jelenlegi hibák tipikusan ezekből származhatnak:

A leaf field name túl korán kanonikus kulccsá válik.
Például az összes id, productOrderId vagy customerId előfordulás egy közös rekordba kerülhet, noha külön DTO-khoz, JSON pathokhoz, categorykhoz és műveletekhez tartoznak.

A DTO-előfordulást mezőlétrehozásként értelmezi az AI.
Attól, hogy egy rendszer DTO-ja tartalmazza a mezőt, még nem bizonyított, hogy ott keletkezik. Ez különösen az EPC/Product Inventory típusú downstream rendszereknél okoz téves origint.

A repository-közelséget adatkapcsolatként kezeli.
Az azonos modulban, package-ben vagy repositoryban lévő mezők nem feltétlenül kapcsolódnak ugyanahhoz az értékhez.

A source authority egyetlen globális sorrendként működhet.
Az OpenAPI, Java, BPMN, config, DB és orderminta más-más állítást tud bizonyítani. Ezeket nem lehet egyetlen „legerősebb forrás” rangsorral összehasonlítani.

A confidence score döntési szabállyá válik.
A dokumentáció helyesen írja elő, hogy azonos erősségű konfliktusnál conflict legyen, ne pedig a magasabb confidence-tizedes nyerjen. Ezt technikailag is keményen tiltani kell.

A későbbi mapping vagy response source felülírja az origin provenance-ét.
Az érték továbbküldése, dúsítása vagy új DTO-ba másolása nem új origin.

A BPMN kapcsolatot szöveges kereséssel próbálja megoldani.
A BPMN-ben nem feltétlenül szerepel közvetlenül a Java-mező neve. A változó, expression, service task, delegate, message mapping és config lánc együttes feloldása szükséges.

Az aktuális és javasolt értékek összekeverednek.
Például 21 darab, 36 karakteres UUID minta nem bizonyít maxLength=36 aktuális szerződéses korlátot. A dokumentáció ezt helyesen tiltja.

Javasolt alaparchitektúra
A legfontosabb változtatás: az AI ne közvetlenül exportrekordokat generáljon, hanem több, szigorúan elválasztott fázison menjen keresztül.

text
Repository snapshot
        ↓
Forrás-specifikus parser/scanner
        ↓
Raw evidence facts
        ↓
Identity resolver
        ↓
Scope resolver
        ↓
Field lineage graph
        ↓
Claim resolver
        ↓
Conflict/gap detector
        ↓
Truth record
        ↓
Common export package
        ↓
Dashboard / Excel / HTML
Az AI csak a raw evidence facts és a lineage graph kialakításában segítsen. A végső origin, owner, type, length és category döntést determinisztikus resolver hozza meg.

1. Evidence fact legyen az egyetlen bemenet
Minden scanner kizárólag strukturált, értékmentes evidence factet adjon vissza. Például:

json
{
  "fact_id": "sha256:...",
  "evidence_family": "JAVA_MAPPING",
  "repository": "pom-order-service",
  "commit_sha": "abc123",
  "file": "src/main/java/.../ProductOrderMapper.java",
  "line_start": 42,
  "line_end": 42,
  "scope": {
    "order_category": "B2C-ProductOrder",
    "step_id": null,
    "operation": null
  },
  "source_identity": {
    "kind": "DTO_MEMBER",
    "type": "ProductOrderFVO",
    "path": "$.id"
  },
  "target_identity": {
    "kind": "DTO_MEMBER",
    "type": "ProductOrder",
    "path": "$.id"
  },
  "relation": "VALUE_PRESERVING_MAP",
  "system": "POM",
  "grade": "HIGH",
  "confidence": 0.98,
  "raw_value_embedded": false
}
Az evidence fact ne tartalmazzon már előre ilyen állítást:

json
{
  "origin": "Cart2Order",
  "owner": "Cart2Order"
}
Ez már resolver-output, nem scanner-output. Ha a scanner ezt maga dönti el, a későbbi auditban nem lesz világos, hogy tényről vagy heurisztikáról van szó.

Identity-feloldás
A canonical identity ne egyszerű string legyen, hanem strukturált objektum.

text
FieldIdentity =
  application/system context
  + DTO/class/object type
  + full member path
  + JSON path
  + direction
  + operation
  + version
  + category
Praktikusan:

json
{
  "system": "POM",
  "object_type": "ProductOrder",
  "java_path": "ProductOrder.id",
  "json_path": "$.id",
  "direction": "INBOUND",
  "operation": {
    "method": "POST",
    "path": "/productOrder"
  },
  "contract_version": "v1",
  "order_category": "B2C-ProductOrder"
}
A normalized_field vagy leaf name csak keresési index legyen:

text
normalized_field = productorderid
Soha ne legyen:

truth rekord kulcsa;

owner-összevonási kulcs;

category-öröklési kulcs;

step binding kulcsa;

origin-feloldási kulcsa.

A dokumentáció ezt már előírja, de a kódban valószínűleg több helyen mégis ilyen kulcs működik.

Kötelező technikai guard
A resolverben érdemes tiltani minden olyan csoportosítást, amely nem legalább ezen alapul:

python
truth_key = (
    order_category,
    full_field_identity,
    claim_type,
)
A teljes identity része legyen például:

python
full_field_identity = (
    system,
    object_type,
    java_path,
    json_path,
    direction,
    operation_method,
    operation_path,
    contract_version,
)
Ha valamelyik dimenzió ismeretlen, azt ne "" vagy None alapú globális kulccsal kezeljétek. Inkább:

text
IDENTITY_INCOMPLETE
állapotot kapjon.

A kód megfelelő elemzése
Ne regex legyen az elsődleges parser
Regex használható előszűrésre vagy gyors indexelésre, de a fontos állításokhoz AST-alapú elemzés szükséges.

Java/Kotlin esetén:

class és interface deklarációk;

field/member deklarációk;

getter/setter;

constructor assignment;

builder hívások;

method invocation;

return expression;

MapStruct mapping;

Jackson/Gson annotációk;

validation annotációk;

Feign/RestTemplate/WebClient kliensek;

service/delegate osztályok;

enum- és constant-inicializálás;

null-coalescing vagy fallback ágak;

converter és mapper metódusok.

A scanner ne azt kérdezze:

text
Hol szerepel a productOrderId szöveg?
Hanem ezt:

text
Melyik konkrét expression ad értéket ennek a teljes identitynek?
Honnan származik az expression jobb oldala?
Milyen control-flow ágakon történhet ez?
Melyik endpoint vagy process scope alatt fut?
Assignment- és value-flow elemzés
A lényegi kód-evidence a tényleges értékátadás:

java
target.setId(source.getId());
Ez erős, értékmegőrző mapping:

text
source.id → target.id
relation = VALUE_PRESERVING_MAP
Ezzel szemben:

java
target.setId(UUID.randomUUID().toString());
belső létrehozás:

text
relation = CREATE_INTERNAL
Ez:

java
target.setId(
    source.getId() != null
        ? source.getId()
        : UUID.randomUUID().toString()
);
két ágat jelent:

text
source.id → target.id       [normal branch]
UUID.randomUUID() → target.id [fallback branch]
A resolvernek nem szabad a fallback miatt automatikusan az origin-t belső POM-ra váltania. Az origin scope- és branchfüggő legyen:

text
normal inbound path:
  origin = Cart2Order

empty inbound fallback path:
  origin = POM
Ha a jelenlegi export nem tud branch-scope-ot ábrázolni, akkor a biztonságos megoldás:

text
origin = Cart2Order
origin_status = CONDITIONAL_WITH_INTERNAL_FALLBACK
és az auditban külön jelenjen meg a fallback.

Lineage graph használata
A mezőeredetet ne lineáris szöveges láncként számoljátok, hanem irányított gráfként.

Csomópontok
text
System
Repository
Class
Method
DTO member
JSON path
BPMN process
BPMN node
Operation
Config key
DB column
Workflow variable
Élek
text
RECEIVES
MAPS_TO
CREATES
READS
WRITES
SENDS
RETURNS
BINDS_TO
POPULATES
EXTRACTS
PERSISTS
TRANSFORMS
FALLBACKS_TO
Példa a productOrderId esetére:

text
Cart2Order
  ──RECEIVES──>
ProductOrderFVO.$.id
  ──VALUE_PRESERVING_MAP──>
ProductOrder.$.id
  ──WRITES──>
ProductOrderEntity.productOrderId
  ──POPULATES──>
workflow variable: productOrderId
  ──EXTRACTS──>
integration inbound step
  ──SENDS──>
downstream request
Az EPC vagy Product Inventory csak akkor kerülhetne origin pozícióba, ha lenne egy korábbi, ugyanahhoz a categoryhez kötött, direkt RECEIVE vagy CREATE_INTERNAL élük. Az, hogy később olvassák vagy küldik a mezőt, önmagában csak RECEIVER, TRANSFORMER vagy TARGET szerep.

Origin-resolver szabály
A resolver ne „legjobb jelöltet” keressen, hanem először jelölteket szűrjön, majd bizonyítási szinteket állapítson meg.

Ajánlott sorrend
text
1. Exact identity és category ellenőrzése
2. Production-only szűrés
3. Test/fixture/log/generated/stale kizárása
4. Lifecycle események létrehozása
5. Értékmegőrző mappingek összefűzése
6. Reachability és irány ellenőrzése
7. Legkorábbi szemantikai létrehozási pont keresése
8. Origin-jelöltek kompatibilitási csoportosítása
9. Conflict/gap vizsgálat
10. Owner levezetése kizárólag resolved originből
Szemantikai prioritás
Nem egyszerű fájl- vagy forrásprioritás kell, hanem lifecycle-prioritás:

text
DIRECT_INBOUND_RECEIVE
DIRECT_RESPONSE_SOURCE
CREATE_INTERNAL
VALUE_PRESERVING_MAP
WORKFLOW_POPULATION
SEND
RECEIVER
DTO_DECLARATION_ONLY
NAME_MATCH_ONLY
A fontos különbség:

DTO_DECLARATION_ONLY nem origin;

SEND nem origin;

RECEIVER nem origin;

NAME_MATCH_ONLY nem truth;

CREATE_INTERNAL csak akkor origin, ha nincs korábbi kompatibilis inbound érték;

VALUE_PRESERVING_MAP továbbviszi az origin-t, de nem hoz létre újat.

Conflict feltétel
Két jelölt akkor legyen valódi conflict, ha mindegyik teljesíti:

text
same category
same semantic field identity
same earliest lifecycle stage
same directness
same evidence grade
incompatible systems
Ha az egyik csak MEDIUM, a másik HIGH, az még nem feltétlenül conflict. A gyengébb jelölt maradjon audit candidate, de ne blokkolja a bizonyított eredményt.

Viszont ha két HIGH direkt inbound van ugyanabban a scope-ban, az eredmény:

json
{
  "origin_system": null,
  "data_owner_system": null,
  "truth_status": "STATIC_EVIDENCE_CONFLICT",
  "origin_candidates": [
    "Cart2Order",
    "AnotherSystem"
  ]
}
Nem szabad confidence alapján választani. Ez a dokumentáció egyik legfontosabb szabálya.

Category- és BPMN-feloldás
A categoryt ne a mezőből következtessétek ki. A helyes irány:

text
project profile/config
  → active process key
  → active BPMN file
  → BPMN process ID/key
  → category
  → node graph
  → expressions / variables / service tasks
  → code binding
BPMN parserből kötelezően tárolandó
json
{
  "category": "B2C-ProductOrder",
  "process_id": "productOrderProcess",
  "node_id": "Task_123",
  "node_kind": "serviceTask",
  "node_name": "Send to EPC",
  "sequence_index": 17,
  "source_file": "processes/product-order.bpmn",
  "variable_references": [
    "productOrderId"
  ],
  "expressions": [],
  "component_binding": null,
  "synthetic": false
}
Az azonos nevű step nem azonos step. A kulcs legalább:

text
(category, bpmn_process_id, bpmn_node_id)
A step_name csak megjelenítési adat.

BPMN és kód összekapcsolása
A step binding több lépcsőben történjen:

Exact node ID vagy explicit delegate/reference.

BPMN service task → Java delegate/class.

Delegate → konkrét method.

Method → operation/client invocation.

Client request → OpenAPI operation.

Request payload field → DTO/JSON path.

DTO field → upstream mapping/value-flow.

Ha csak a node neve és a kódban szereplő mezőnév hasonló, az legfeljebb:

text
binding_status = CANDIDATE
evidence_grade = LOW
Lehet, hogy a jelenlegi AI a _bpmn_latest fájlban talált egyezéseket aktív BPMN-evidence-ként kezeli. Ezt snapshot-szinten kell lezárni: az aktív BPMN csak configból, process ID-ból, verzióból és repository snapshotból oldható fel.

Source-specific resolverek
Minden forrásnak saját parserrel és saját claim-típusokkal kell rendelkeznie.

Forrás	Használható főként	Nem használható önmagában
Java/Kotlin AST	mapping, assignment, creation, client call, DTO type	runtime előfordulás, szervezeti owner
BPMN XML	process, node, sorrend, variable expression	payload teljes tartalma
Config	aktív process, component, URL, verzió	payload field vagy origin
OpenAPI	operation, schema, type, bounds, enum	tényleges hívás vagy BPMN step
Order profile	megfigyelt JSON type, null, hosszprofil	contract maxLength, origin
DB schema	perzisztált type, length, nullability	API/business type azonosság
Git history	snapshotváltozás, audit	jelenlegi tartalom fájlolvasás nélkül
Ez már szerepel a dokumentációban, de az implementációban ténylegesen külön claim namespace-ekre kell bontani:

text
CLAIM_FIELD_IDENTITY
CLAIM_CATEGORY_EXISTENCE
CLAIM_STEP_EXISTENCE
CLAIM_OPERATION_BINDING
CLAIM_ORIGIN
CLAIM_OWNER
CLAIM_CURRENT_TYPE
CLAIM_DECLARED_LENGTH
CLAIM_OBSERVED_PROFILE
CLAIM_RECOMMENDATION
CLAIM_AFFECTED_SYSTEM
Egy OpenAPI fact ne tudjon közvetlenül CLAIM_ORIGIN-t létrehozni. Egy orderminta ne tudjon CLAIM_DECLARED_LENGTH-et létrehozni.

Típus- és hosszfeloldás
A típusresolver külön fusson az originresolvertől.

Ajánlott output
json
{
  "current_type": {
    "value": "string",
    "format": "uuid",
    "status": "PROVEN"
  },
  "current_length": {
    "value": null,
    "status": "NO_DECLARED_UPPER_BOUND"
  },
  "observed_profile": {
    "min": 36,
    "max": 36,
    "p95": 36,
    "p99": 36,
    "document_count": 21,
    "coverage": 1.0
  },
  "suggested_type": "string",
  "suggested_format": "uuid",
  "suggested_max_length": 36,
  "suggestion_basis": [
    "observed_uuid_shape",
    "observed_max_36",
    "no_declared_contract_bound"
  ]
}
Fontos, hogy a null ne jelentse automatikusan azt, hogy 0, unknown, 36 vagy unbounded. A státusz mondja meg a jelentést:

text
UNBOUNDED_BY_CURRENT_CONTRACT
NO_DECLARED_UPPER_BOUND
NOT_APPLICABLE
UNRESOLVED_TYPE_EVIDENCE_GAP
CONFLICT
OpenAPI feloldás
Az OpenAPI schema resolvernek kezelnie kell:

$ref;

nested object;

array items;

oneOf;

anyOf;

allOf;

nullable;

discriminator;

request/response direction;

operation method + path;

status code;

aktív contract verzió;

additionalProperties;

format;

pattern;

min/max és exclusive bound.

A puszta schema-path egyezés kevés. Előbb bizonyítani kell, hogy az adott operation aktív és a kódban ténylegesen használt.

Orderminta-profil
Az orderprofil csak megfigyelési evidence:

text
observed_type
observed_null_rate
observed_length_min
observed_length_max
observed_p95
observed_p99
document_count
coverage
canonical_json_path
Soha ne kerüljön bele:

text
raw_value
és ne legyen a minta eredménye az aktuális contract mezője.

AI szerepe és korlátai
A legjobb megoldás hibrid:

Determinisztikus réteg
A kód döntsön ezekről:

identity-kulcsok;

category-scope;

production/stale/test kizárás;

OpenAPI $ref feloldás;

BPMN node-topológia;

source/target graph edge;

lifecycle sorrend;

cardinality;

conflict;

owner levezetése;

exportparitás.

AI-réteg
Az AI segíthet ezekben:

Java/Kotlin expression szemantikai osztályozása;

mapping transzformáció értelmezése;

aliasok feloldása;

component- és service-nevek normalizálása;

BPMN expression és kód közötti jelölt kapcsolat keresése;

domain/pattern/format felismerése;

bizonytalan candidate-ek indoklása;

hiányzó evidence megjelölése.

Az AI outputja mindig jelölt legyen:

json
{
  "ai_hypothesis": {
    "relation": "VALUE_PRESERVING_MAP",
    "confidence": 0.91,
    "reason": "target setter receives source getter"
  },
  "required_verification": [
    "AST_ASSIGNMENT_CONFIRMED",
    "SAME_CATEGORY_CONFIRMED",
    "PRODUCTION_FILE_CONFIRMED"
  ],
  "publishable": false
}
Csak akkor váljon publikálhatóvá, ha a determinisztikus validátor minden kötelező feltételt teljesített.

Kötelező quality gate-ek
Identity gate
text
full identity present
category resolved
claim type resolved
scope not inferred from leaf name
Evidence gate
text
production source
exact file/path or line
evidence family
scope
grade
raw_value_embedded = false
Origin gate
text
direct receive or proven internal create
reachable through valid mappings
no stronger earlier conflict
Owner gate
text
origin resolved
chain non-conflicting
owner system is technical system
not a role/person/department
Step gate
text
active BPMN
exact category
node ID
real or explicitly synthetic
no name-only binding
Type gate
text
current ≠ suggested
observed ≠ declared
array ≠ item
missing maxLength ≠ observed max
conflict preserved
Export gate
text
one common truth package
one origin per scope
one owner per scope
same manifest hash
same filtered record IDs
same quality counts
A dokumentáció ezt a közös exportcsomaggal már jól előkészíti. A rendererben semmilyen saját origin- vagy owner-heurisztika nem maradhat.

Konkrét implementációs terv
1. Első lépés: debug evidence export
Készítsetek egy belső, nem üzleti exportot, amely minden mezőhöz megmutatja:

text
field identity
leaf name
category
candidate origin
candidate owner
candidate type
source file
line/path
evidence family
lifecycle event
relation
grade
confidence
rejection reason
A cél nem a szép dashboard, hanem annak megértése, hogy az AI miért választott rossz rendszert.

2. Rejection reason kötelezővé tétele
Minden elutasított candidate kapjon gépi okot:

text
REJECTED_SHORT_NAME_ONLY
REJECTED_WRONG_CATEGORY
REJECTED_STALE_BPMN
REJECTED_TEST_SOURCE
REJECTED_NO_EXACT_IDENTITY
REJECTED_DOWNSTREAM_ONLY
REJECTED_NO_ACTIVE_OPERATION
REJECTED_CONFLICTING_SCOPE
REJECTED_UNVERIFIED_MAPPING
REJECTED_LOW_EVIDENCE
Ez sokkal hasznosabb lesz, mint egyetlen általános confidence=0.62.

3. Golden truth készlet bővítése
A meglévő productOrderId példa mellé legalább az alábbi eseteket vegyétek fel:

inbound mező későbbi DTO-kon keresztül továbbadva;

fallback UUID csak null/üres inputnál;

két külön category azonos mezőnévvel;

két külön DTO azonos leaf mezővel;

upstream és downstream azonos névvel;

két inkompatibilis direkt inbound origin;

OpenAPI string maxLength nélkül;

OpenAPI oneOf;

array és array item type;

minta szerint 36 karakter, contract szerint unbounded;

BPMN-ben szereplő változó, de production code binding nélkül;

stale _bpmn_latest hivatkozás;

test/fixture találat production találat mellett;

MapStruct implicit mapping;

converter által megváltoztatott érték.

4. Cardinality audit
Automatikus release-kapu:

python
assert count_published_origins(scope) <= 1
assert count_published_owners(scope) <= 1
assert not published_origin_from_name_only
assert current_length != observed_max_without_declared_evidence
assert no_cross_category_step_leakage
A conflict rekordok számát ne csak logoljátok, hanem exportáljátok is.

5. AI-visszatesztelés
Minden release előtt mérjétek külön:

text
origin precision
origin recall
owner precision
category precision
step binding precision
type precision
declared length precision
false-positive rate
abstention rate
conflict detection rate
A lineage rendszerben a hamis pozitív sokkal veszélyesebb, mint a hiányzó találat. Ezért célszerű az első célértékeket így megadni:

text
origin / owner precision: 100% a publikált rekordokon
category precision: 100% a publikált rekordokon
step precision: 100% a publikált rekordokon
recall: fokozatosan javítandó
Vagyis ha az AI nem tud bizonyítani, inkább gap vagy abstained legyen, ne hibás adat.

Különösen fontos javítások
A dokumentáció alapján ezeket tekinteném sürgős hibakeresési pontoknak:

Keressétek meg az összes groupby, dict-kulcs és deduplikációs kulcs használatot.
Nagy eséllyel valahol még field_name, normalized_field vagy rövid mezőnév alapján történik összevonás.

Keressétek meg, hol lesz a candidate-ből published truth.
Itt kell bevezetni a kötelező publishability gate-et.

Ellenőrizzétek, hogy az affected_systems nem szolgál-e visszafelé origin- vagy ownerforrásként.
Ez kifejezetten tiltott logikai irány.

Ellenőrizzétek a stale/generated BPMN fájlok kizárását.
A _bpmn_latest vagy cache-másolat nem lehet az aktív BPMN-nel azonos rangú.

Ellenőrizzétek az OpenAPI-összerendelést.
A schema jelenléte önmagában nem bizonyítja sem a tényleges klienshasználatot, sem a BPMN stepet.

Ellenőrizzétek a fallback-ágakat.
A UUID.randomUUID(), default érték, enum fallback vagy configból töltött érték külön lifecycle edge legyen.

Ellenőrizzétek a type resolver nullkezelését.
Tipikus bug, hogy hiányzó maxLength üres értékből vagy observed maxból származó fallbackként jelenik meg.

Ajánlott végső truth modell
A publikált rekord ne lapos, bizonytalan mezőhalmaz legyen, hanem nagyjából ilyen struktúra:

json
{
  "scope": {
    "order_category": "B2C-ProductOrder",
    "field_identity": {
      "system": "POM",
      "object_type": "ProductOrder",
      "java_path": "ProductOrder.id",
      "json_path": "$.id"
    },
    "step_id": "Task_123",
    "operation": {
      "method": "POST",
      "path": "/productOrder"
    }
  },
  "claims": {
    "origin": {
      "value": "Cart2Order",
      "status": "PROVEN",
      "basis": ["fact-1", "fact-2", "fact-3"]
    },
    "technical_owner": {
      "value": "Cart2Order",
      "status": "PROVEN",
      "basis": ["origin-claim-1"]
    },
    "current_type": {
      "value": "string",
      "format": "uuid",
      "status": "PROVEN",
      "basis": ["openapi-fact-1", "java-fact-1"]
    },
    "current_length": {
      "value": null,
      "status": "NO_DECLARED_UPPER_BOUND",
      "basis": ["openapi-fact-1"]
    },
    "observed_profile": {
      "max": 36,
      "p99": 36,
      "coverage": 1.0,
      "status": "OBSERVED_PROFILE_AVAILABLE",
      "basis": ["order-profile-1"]
    },
    "suggestion": {
      "max_length": 36,
      "status": "RECOMMENDED",
      "basis": ["observed-profile-1", "uuid-rule-1"]
    }
  },
  "affected_systems": [
    {
      "system": "Cart2Order",
      "roles": ["ORIGIN", "RECEIVER"]
    },
    {
      "system": "EPC",
      "roles": ["RECEIVER", "TRANSFORMER"]
    }
  ],
  "truth_status": "PROVEN_CURRENT_STATIC_SNAPSHOT",
  "quality": {
    "publishable": true,
    "conflicts": [],
    "gaps": []
  }
}
Végső javaslat
A legfontosabb elv:

Az AI ne adatot „találjon”, hanem bizonyítékokból rekonstruáljon állításokat; és csak akkor publikáljon, ha az állítás minden kötelező scope-, identity-, lifecycle- és evidence-feltételt teljesít.

A mostani dokumentáció ezt az elvet már nagyrészt jól rögzíti. A következő fejlesztési szint az, hogy a specifikáció minden normatív pontjához legyen:

konkrét evidence schema;

determinisztikus resolver;

AI-hypothesis és machine verification különválasztása;

rejection reason;

golden fixture;

cardinality assertion;

export parity assertion.

Ha ezt megvalósítjátok, az AI kevesebb mezőt fog „kitalálni”, viszont a publikált adatok sokkal megbízhatóbbak lesznek. A BPMN Lineage esetében ez a helyes optimalizáció: először a hamis pozitív origin, owner, category és step kapcsolatok nullára csökkentése, majd csak ezután a coverage növelése.

