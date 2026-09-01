# BPMN Lineage OS — implementációs és regresszióvédelmi terv

## 1. Kiinduló baseline

- Core carrier: `1.30.0`.
- Classic fájl: `_lineage_output/dashboard_pro.html`.
- Classic SHA-256 az átalakítás előtt:
  `FCF17EB5259DCD31B75DB0CD5473E7C2972A6797F1627931E93E8E273FE993F7`.
- Közös exportindex SHA-256:
  `07CCB951E6C1B45222FDFFFEB87D8E4A273D3FEBCC4D51270A183F13E2F77207`.
- Git baseline: `427485d581899149d8447e5edf6b4d4afa051703`.
- Branch: `codex/field-truth-precision-1.27.0`.
- Aktív adatkör: 11 category, 307 step, 125 milestone, 81 integration edge,
  221 Sankey link; package schema 1.5.

## 2. Autoritatív vizuális input

Az UI irányt a `BPMN-Lineage-OS-UI-Prompt-Pack` nyolc képe és kilenc promptja
adja. Kötelező közös minták: dark precision shell, világos vizsgálati workspace,
cobalt/cyan/mint/violet szemantikus akcentusok, keskeny ikonrail, progresszív
detail/evidence lens, közvetlen gráfcímkék, 8 px térközrendszer, 44 px interakciós
célméret és reduced-motion támogatás.

## 3. Megoldási architektúra

1. A Classic carrier generálása változatlan marad.
2. Egy determinisztikus builder marker-ellenőrzés után byte-for-byte bemásolja a
   Classic teljes tartalmát egy új fájlba, és csak két additív assetet injektál:
   `ui/os-ui-theme.css`, `ui/os-ui-runtime.js`.
3. Az OS runtime proxy ikonrailje a meglévő `[data-view]` és `[data-modal]`
   vezérlőket kattintja; nem duplikál route-, modal- vagy adatlogikát.
4. Az OS exportkérés `uiVariant=os` jelölést kap. A szerver ezt allowlisteli, és
   kizárólag a portable renderer megjelenési rétegének adja át.
5. Classic kérés esetén a portable renderer byte-kompatibilis Classic ága fut.
6. Az export adat-, Excel-, sidecar- és manifest-szerződés közös marad.

## 4. Végrehajtási iterációk

### Iteráció A — Carrier separation

- OS assetek és builder.
- Kötelező marker/funkciókapu.
- Külön `dashboard_os.html`.
- Classic hash-védelem.

### Iteráció B — OS application shell

- Keskeny, billentyűzettel elérhető proxy ikonrail.
- Dark shell és navigáció, világos központi workspace.
- Aktív route és modal állapot szinkronizálása.
- Classic/OS összehasonlító link, hash és kiválasztási állapot megőrzésével.

### Iteráció C — View-specific UX

- BPMN Story Map, Adatfolyam Command View, endpoint map, Field 360.
- Mapping/Evidence/Loader/System Catalog modalok nézetspecifikus sűrűsége.
- Jobb oldali Evidence Lens és alsó mező-életút megmaradó collapse/restore.
- Mobilon a proxy rail visszaadja a helyet az eredeti, teljes navigációnak.

### Iteráció D — Portable OS export

- `uiVariant` allowlist és manifest-metadata.
- OS portable shell, változatlan common package és deep linkek.
- Classic és OS export egymástól függetlenül létrehozható.

### Iteráció E — QA és release evidence

- Unit/contract/generator/export teszt.
- Classic hash és model-carrier paritás.
- Élő browser ellenőrzés 1920/1600/1280/768/390 nézeten.
- Minden fő nézet, modal, collapse/restore, deep link, export és keyboard útvonal.

## 5. Elfogadási kritériumok

- A Classic fájl változatlanul elérhető és működőképes.
- Az OS fájl külön URL-en betölt, és ugyanazt a dashboard payloadot hordozza.
- Nincs külön truth-, category-, step-, endpoint- vagy exportadat-resolver.
- Mind az 5 fő nézet és mind a 8 alfunkció elérhető mindkét carrierben.
- A részletek, category, timeline és footer collapse/restore megmarad.
- A repository/PAT/Swagger műveletek nem kerülnek átírva vagy újraimplementálva.
- Az OS HTML export offline, sidecaros, hash-manifestes és kattintható marad.
- Classic export továbbra is Classic, OS export OS shellt kap.
- Nincs konzolhiba, oldal-szintű vízszintes overflow vagy 44 px alatti kritikus
  mobil touch target.

## 6. Rollback trigger

Azonnali rollback szükséges, ha bármelyik kötelező DOM-marker hiányzik, a Classic
hash a builder futásától megváltozik, a két carrier embedded payloadja eltér, egy
route/modal nem nyitható, az export common package fingerprintje eltér, vagy az
OS runtime hibája az alap dashboard futását blokkolja.
