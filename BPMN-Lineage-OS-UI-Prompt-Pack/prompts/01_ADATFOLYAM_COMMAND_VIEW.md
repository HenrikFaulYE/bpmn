# 01 — Adatfolyam Command View

Használd a master non-regression promptot és az `images/01-adatfolyam-command-view.png` képet. A cél a jelenlegi Adatfolyam oldal prezentációs rétegének átalakítása a referencia szerinti command view-vá.

## Megőrzendő funkcionális szerkezet

- Felső route-szintű navigáció, globális keresés és user/system műveletek.
- Kontextussáv: környezet/domain, nézettípus, kiválasztott field, bizonyosság/coverage kontroll, aktív kapcsolatok szűrése és dinamikus scope-számok.
- Bal WSI folyamatkategória panel: keresés, kategóriák, folyamatlista, kiválasztás, confidence badge, lépés-/rendszerszám, scroll és összes kategória.
- Középső teljes lineage: Első forrás → Folyamat → Rendszerhatás. Minden jelenlegi node és kapcsolat maradjon elérhető. A kiválasztott productOrderId út legyen hangsúlyos, a nem kiválasztott topológia ne tűnjön el.
- Jobb Evidence Lens: full field identity, business meaning, első forrás, source type/API, jelenlegi típus és hossz, érintett rendszerek, confidence, evidence-elemek egyedi score-ral, részletes chain action.
- Alsó KPI/status rail: mező-, mapping-, lépés-, rendszer- és refresh/minőség adatok.
- Zoom, pan, fit, mini-map, szűrő, legend, node-selection, deep link, collapse/restore.

## Vizualizációs szabály

A középső gráf három világos területre oszlik. A source oszlopban a Cart2Order „Elsődleges forrás” állapotot kap; a process oszlopban a step-sorrend és státusz látható; a target oszlopban a downstream rendszer és mező együtt jelenik meg. A verified path solid cobalt-violet, a lehetséges/candidate path dashed, a nem kiválasztott kapcsolat világosszürke. A vonalak ne fedjenek feliratot, node-ot vagy kontrollt.

## Engedélyezett bővítések

- útvonal-összehasonlítás;
- pinned field comparison;
- overview/focus váltó;
- Lens tabok Evidence / Impact / Notes;
- kontextusmegőrző saved view.

Ezek kizárólag additívak lehetnek és a meglévő adatmodellből épülhetnek.

## Tiltott egyszerűsítések

- a bal lista KPI-kártyákra cserélése;
- a teljes gráf helyett 3–5 demonstrációs node;
- evidence score-ok összevonása egyetlen „AI confidence” számmá;
- kitalált runtime esemény vagy owner;
- a jobb panel statikus marketingmagyarázattá alakítása;
- a bottom status rail eltávolítása.

## Elfogadás

Ellenőrizd legalább a kiválasztásváltást, field-searchöt, kategóriaváltást, node drill-down-t, Lens collapse/restore-t, mini-mapet, zoomot, 1280 px drawert, deep linket és exportot. A gráf és Lens mindig ugyanazt a teljes field identityt mutassa.
