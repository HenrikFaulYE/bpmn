# ADR — Verziózott Java szabálytábla mint belső origin

**Státusz:** Elfogadva

**Dátum:** 2026-08-23

**Érintett verzió:** 1.23.0

## Kontextus

Az outbound adapterek több mezőt nem külső response-ból vagy bejövő orderből vesznek,
hanem a repositoryban verziózott Java mapping-szabályból képeznek. Ezt pusztán a class
neve vagy a konstans jelenléte nem bizonyítja: ugyanaz a builder request gettert, lokális
változót vagy runtime hívást is fogadhat. A rendszernek a valódi belső rule origint fel
kell ismernie, de dinamikus adatot tilos belső konstansnak minősítenie.

## Döntés

Egy builder member csak akkor `INTERNAL_VERSIONED_RULE_FIELD`, ha:

1. a model production `src/main/java` forrásban található és `@Builder` annotált;
2. a mező class-depth deklarációja egyértelmű;
3. minden aktuális production builder/default assignment determinisztikus;
4. elfogadott expression csak literál, enum/static constant vagy azok `getValue()`
   kompozíciója;
5. `new`, lambda, method reference, lower-case receiver/variable vagy nem allowlistelt
   dinamikus hívás esetén a teljes member abstain;
6. lineage fact csak exact current mapping-source identity esetén jön létre.

A feloldott rendszer `POM internal service`, a státusz
`RESOLVED_EXACT_INTERNAL_CODE_RULE`, az evidence `JAVA_VERSIONED_RULE_ASSIGNMENT`, a
technikai owner kind `INTERNAL_VERSIONED_CODE_RULE_ORIGIN`. A mapping target ugyanezt az
origint explicit mapping-chainnel örökölheti.

## Következmények

- A Java szabálytábla ugyanúgy auditálható origin, mint a teljes Spring binding-lánc, de
  külön source family és státusz alatt marad.
- Egy dinamikus assignment konzervatívan kizárja a membert; nincs többségi vagy első
  érték alapú döntés.
- Nem mappingelt szabálymező nem szennyezi a dashboardot vagy facettákat.
- Conditional inbound-or-generated mezőt ez a scanner nem old fel egyetlen originre.

## Elutasított alternatívák

- Minden `@Builder` mező POM-internal — request/runtime adatot hamisítana konstansnak.
- Csak az első assignment vizsgálata — elrejtené a későbbi dinamikus használatot.
- Class/field leaf egyezés — cross-DTO provenance-keveredést okozna.
- Ismert üzleti értékek hardcode-olása — inputfrissítéskor elavulna.

## Verifikáció

A pozitív/negatív fixture bizonyítja a literal/enum/default elfogadást és a request getter
kizárását. A teljes snapshotban 12 determinisztikus factből csak 2 exact mapping-source
identity kapott lifecycle-t; 8 rekord internal code-rule státuszú. A truth, portable,
workbook, browser és 7 release gate PASS.
