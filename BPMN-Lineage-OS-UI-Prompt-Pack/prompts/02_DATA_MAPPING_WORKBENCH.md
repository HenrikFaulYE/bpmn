# 02 — Data Mapping Workbench

Használd a master promptot és az `images/02-data-mapping-workbench.png` referenciát. A cél egy sűrű, mérnöki mapping-munkapad, amely egyszerre gyorsan szkennelhető és evidence-grade.

## Kötelező régiók

1. Felső filterbar: mapping scope, kategória, DTO/model, relation type, source system, target system, confidence threshold, status és saved view.
2. Kompakt mapping KPI-k: verified, candidate, conflict, gap. A számokat a tényleges modellből olvasd, ne a képből hardcode-old.
3. Kiválasztott mapping vizuális trace-e: source field → transformation/method → target field; normal upstream és conditional fallback külön.
4. Fő táblázat sticky headerrel, rendezéssel, kereséssel, top horizontal scrollbar-ral, column pickerrel és exporttal.
5. Jobb Publishability & Trace panel a kiválasztott mapping minden bizonyítékával.

## Kötelező táblázati tartalom

Source full field identity; source class/schema; relation; target full field identity; target class/schema; repository; commit; file:line; status; step/mapping count; confidence; publishability; rejection/blocking reason. Rövid mezőnév csak display/search célra használható, identity-ként nem.

## Trace panel

Mutassa a typed edge-et, exact Java/OpenAPI/MapStruct anchorokat, accepted facteket, rejected candidate-eket reason code-dal, confidence komponenseket, conditional fallback státuszt, upstream origint, valamint az Evidence megnyitása / Lineage-ben mutatás / Audit export műveleteket.

## Interakciók

- sor kiválasztása frissíti a trace-et és a mini-gráfot;
- multi-select összehasonlítás;
- status/confidence filter;
- exact identity search;
- oszlop szélesség és sorrend megőrzése;
- oldalazás/virtualizálás nagy rekordszámhoz;
- billentyűzetes row navigation és Lens fókusz;
- URL/deep-link a kiválasztott mappinghez.

## Tilos

Oszlopot vagy auditadatot törölni; confidence-et egyetlen homályos AI-score-ra cserélni; candidate-et verifiedként mutatni; mappinget rövid név alapján összemosni; a táblát dekoratív gráffal helyettesíteni; sötét témában elégtelen kontrasztot használni.

## Elfogadás

A kiválasztott row, trace, evidence és lineage-link ugyanazt a mapping identityt használja. A táblázat 1280 px-en is használható legyen felső szinkron scrollbar-ral. Export és UI ugyanazt a contractot adja vissza.
