# BPMN Lineage OS UI variant

Ez a könyvtár a BPMN Lineage **különálló, választható UI-carrierét** írja le.
Nem forkja az adat- vagy üzleti logikának: a Classic és az OS felület ugyanazt a
generált, tömörített dashboard modellt, ugyanazt a `field_export_index.json`
truth-csomagot, ugyanazokat a route-okat és ugyanazt a lokális export API-t
használja.

## Demó belépési pontok

- Classic 1.30.0: `_lineage_output/dashboard_pro.html`
- Lineage OS 2.0.0-preview.3 / core 1.30.0: `_lineage_output/dashboard_os.html`

A két fájl párhuzamosan megmarad. A Classic generált HTML-t az OS-builder nem
írja át; csak beolvassa, ellenőrzi a kötelező DOM- és funkciómarkereket, majd
külön kimenetbe injektálja az additív OS CSS/JavaScript réteget.

## Adat- és exportparitás

- A dashboard adatforrása mindkét carrierben ugyanaz a gzip/base64 payload.
- Az Excel export mindkét felületen azonos marad.
- A Classic felületről kért HTML export Classic shellt kap.
- Az OS felületről kért HTML export OS shellt kap, de ugyanazt a szűrt common
  package-et, sidecart, manifestet, payloadokat, Step/milestone-, endpoint- és
  Sankey-regisztert használja.
- A vizuális variáns nem módosíthat origin-, owner-, type-, length-, category-,
  step-, endpoint- vagy affected-system állítást.

## Preview.3 képernyőarchitektúra

A `preview.3` a prompt pack nyolc képét külön képernyőszerződésként valósítja
meg. A felület nem screenshot-adatokat másol: a vizuális kompozíciót követi,
miközben minden név, darabszám, útvonal és kapcsolat az aktuális közös
dashboard-payloadból származik.

- 64 px magas globális OS fejléc szöveges főnézetekkel és globális keresővel;
- a fejléc alatt 52 px széles, kizárólag alfunkciókat tartalmazó ikonrail;
- sötét category/context panel, világos elemzővászon és nézetfüggő Evidence Lens;
- 1360 px alatt overlay részletdrawer, hogy a gráf ne zsugorodjon használhatatlanná;
- Adatfolyam Command View: forrás–folyamat–rendszerhatás gráf, Lens és minimap;
- Data Mapping Workbench: filterbar, topológiai trace, mappingtábla és nyomvonal;
- Evidence Explorer: release-kapuk, evidence network és Resolution Lens;
- BPMN Story Map: milestone-ribbon, valódi integration-lane-ek és step evidence;
- Adatfolyam Focus Mode: teljes vászon, kiemelt útvonal és visszanyitható dockok;
- Field 360: ténykártyák és koncentrikus origin/folyamat/rendszer hatásgyűrűk;
- Data Loader Audit: snapshotlista, auditút, forrástábla és source Lens;
- Rendszerkatalógus: domaincsoportos landscape, kapcsolatok és System Lens;
- ugyanilyen shell- és Lens-logika a hordozható HTML-ben.

Az OS-carrier egy read-only hidat kap a már dekódolt Classic `DATA` és `STATE`
objektumokhoz. Ez kizárólag a prezentációs kompozíció adatvezérelt felépítésére
szolgál; új origin-, owner-, típus-, hossz-, step- vagy rendszerállítást nem
számolhat és nem írhat vissza.

## Újraépítés

```powershell
python tools/build_os_ui_variant.py
```

A normál `pom_lineage_dashboard.py` generálás a Classic carrier elkészülte után
ugyanezt a buildert hívja, így a két nézet egy snapshotból frissül.

## Visszagörgetés

Az OS változat eltávolításához elég a `dashboard_os.html` generálását kikapcsolni,
illetve az export `uiVariant=os` paraméterét elhagyni. A Classic HTML, a truth
index és az Excel/HTML common package ettől változatlanul működik.
