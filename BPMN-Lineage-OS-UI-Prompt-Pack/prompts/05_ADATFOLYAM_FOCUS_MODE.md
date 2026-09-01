# 05 — Adatfolyam fókusznézet

Használd a master promptot és az `images/05-adatfolyam-focus-mode.png` referenciát. Ez az Adatfolyam command view második, additív nézete: a gráf kapja a teljes teret, a kontextus- és evidence-panelek összecsukhatók, de egyetlen funkció sem tűnik el.

## Kötelező gráftartalom

Három terület: Első forrás, Folyamat, Rendszerhatás. Maradjon elérhető minden source node, minden rendezett process step, minden downstream target és kapcsolat. A productOrderId primary route legyen kiemelt. Nem kiválasztott kapcsolat halvány, de látható; candidate dashed; verified solid; blocked/rejected külön állapot.

## Fókuszmód kontrolljai

- breadcrumb és vissza a command view-hoz;
- Elsődleges / Alternatív / Mind path toggle;
- kontextuspanel megnyitása/collapse;
- Evidence Lens megnyitása/collapse;
- floating selected-field inspector;
- zoom, pan, fit, center, lock, filter, mini-map, legend;
- opcionális ordered path animation, kizárólag meglévő step-sorrendből;
- route comparison és pinned nodes.

## Kontextusmegőrzés

A fókuszmódba belépés és kilépés nem veszítheti el a field identityt, process scope-ot, kategóriát, zoomot, kiválasztott node-ot és panelállapotot. Browser back/forward és deep link is ugyanazt a nézetet állítsa vissza.

## Tiltott változtatás

A bal és jobb panel funkcióinak eltávolítása; csak három source/target demonstrációs node; a teljes topológia helyettesítése animációval; autoplay; edge-direction elhagyása; hover-only információ; képernyőszélen elérhetetlen collapse handle.

## Elfogadás

Teszteld command ↔ focus váltást, panel restore-t, mini-map navigációt, node search/focus-t, keyboard zoomot, resetet, primary/alternative összehasonlítást és 1280/1024 px használhatóságot.
