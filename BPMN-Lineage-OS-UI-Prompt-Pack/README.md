# BPMN Lineage OS — egységes UI látványterv- és AI promptcsomag

Ez a csomag nyolc jóváhagyási célú, 16:9-es UI-látványtervet és a hozzájuk tartozó részletes AI-promptokat tartalmazza. A képek nem új terméket találnak ki: a meglévő BPMN Lineage funkciókat rendezik át egységes, prémium, áttekinthető arculatba.

## Használat

1. Minden AI-feladat elején add át a `prompts/00_MASTER_NON_REGRESSION_PROMPT.md` teljes tartalmát.
2. Ezután add át a kiválasztott képernyőhöz tartozó promptfájlt és a vele azonos sorszámú PNG-t az `images/` könyvtárból.
3. Ha rendelkezésre áll a jelenlegi működő képernyő eredeti screenshotja vagy a forráskód, azt is add át külön **funkcionális referenciaként**. A csomagban lévő PNG a vizuális cél, az eredeti felület és kód pedig a működési igazság.
4. Kérd az AI-tól, hogy a változtatás előtt készítsen funkcióleltárt és regressziós invariánslistát. A képet tilos vakon, működésvizsgálat nélkül lemásolni.
5. A képeken látható számok és mintaszövegek csak akkor kerülhetnek a termékbe, ha az aktuális adatmodellből származnak. Statikus, kitalált KPI tilos.

## Képernyők

1. Adatfolyam — command view
2. Data Mapping Workbench
3. Evidence Explorer / Release Quality
4. BPMN folyamat / story map
5. Adatfolyam — fókusznézet
6. Field 360
7. Data Loader Audit
8. Rendszerkatalógus

## Legfontosabb szabály

Szebb megjelenés érdekében sem funkció, adat, szűrő, állapot, export, deep link, bizonyíték, hibajelzés, hozzáférhetőségi viselkedés vagy auditnyom nem veszhet el. Új nézet csak a meglévő adatokból képezhető; új truth-állítás nem található ki.
