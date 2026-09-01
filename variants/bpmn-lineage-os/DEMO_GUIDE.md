# BPMN Lineage OS — demó- és üzemeltetési útmutató

## A két párhuzamos termékvariáns

| Variáns | Belépési pont | Verzió | Szerep |
|---|---|---|---|
| Classic | `_lineage_output/dashboard_pro.html` | core 1.30.0 | meglévő, változatlan referencia és visszaállási pont |
| Lineage OS | `_lineage_output/dashboard_os.html` | UI 2.0.0-preview.3 / core 1.30.0 | a nyolc referenciaképet külön képernyőszerződésként megvalósító vizuális carrier |

Mindkét belépési pont ugyanazt a generált adatpayloadot, truth-indexet és lokális
export API-t használja. Nem két adatvilágot, hanem ugyanannak a snapshotnak két
megjelenítési módját kell demózni.

## Indítás

```powershell
powershell -ExecutionPolicy Bypass -File tools/start_dashboard_export.ps1 -Variant Classic
powershell -ExecutionPolicy Bypass -File tools/start_dashboard_export.ps1 -Variant OS
```

Ha a Classic snapshot már elkészült, az OS-carrier önállóan is újraépíthető:

```powershell
python tools/build_os_ui_variant.py
```

Az OS-builder először ellenőrzi a Classic DOM- és funkciómarkereket, majd külön
fájlba injektálja a prezentációs réteget. Hiányos szerződésnél fail-closed módon
megáll; a Classic fájlt soha nem módosítja.

## Javasolt demóforgatókönyv

1. Nyisd meg ugyanazzal a category/field deep linkkel a Classic és az OS felületet.
2. Mutasd meg a 64 px magas felső terméknavigáció öt fő nézetét: Folyamat,
   Adatfolyam, Endpoint térkép, Field lineage, Tervező.
3. Az OS bal oldali ikonrailjéről nyisd meg a Mapping, Loader, Repository-k,
   Dataflow, Export, Evidence, Rendszerek és Kézikönyv alfunkciókat.
4. Bizonyítsd a közös állapotot ugyanazzal a field/category szűréssel, detaillel,
   Mező-életúttal és böngésző hash-sel.
5. Az Export ablakban készíts HTML vagy BOTH csomagot. Az OS-ből indított HTML az
   OS megjelenést, a Classicból indított HTML a Classic megjelenést kapja; a
   manifestben az `ui_variant` auditmező rögzíti ezt.
6. Mutasd meg a nyolc referencia-kompozíciót: Adatfolyam Command View, Mapping
   Workbench, Evidence Explorer, BPMN Story Map, Adatfolyam Focus Mode, Field 360,
   Loader Audit és Rendszerkatalógus. Hangsúlyozd, hogy az értékek az aktuális
   snapshottól függnek, nem a referenciaképekből hardcode-olt demóadatok.
7. A portable OS HTML-ben mutasd meg mind a 13 nézetet, különösen az Adatfolyam,
   Endpoint térkép és Step/milestone kattintható drill-downt, valamint a
   nézetfüggő light/dark Evidence Lenst.

## Preview.3 ellenőrzött demó deep linkek

- Adatfolyam:
  `dashboard_os.html#view=sankey&category=B2C-NewAcquisition-WSI&field=productOrderId`
- Folyamat Story Map:
  `dashboard_os.html#view=bpmn&category=B2C-NewAcquisition-WSI&field=productOrderId`
- Field 360:
  `dashboard_os.html#view=tracer&category=B2C-NewAcquisition-WSI&field=productOrderId`
- Portable Adatfolyam: `index.html#tab=dataflow`
- Portable Endpoint térkép: `index.html#tab=integrations`
- Portable Step/milestone: `index.html#tab=steps`

## Visszaállítás

Az OS nem migrál adatot és nem módosít külső API-t. Visszaállításhoz a Classic
belépési pontot kell indítani; az OS-carrier és az `uiVariant=os` prezentációs ág
elhagyható anélkül, hogy a snapshotot vagy az exportmodellt újra kellene építeni.
