# ADR — Contract-deklaráció és minta-megfigyelés szétválasztása

**Státusz:** Accepted

**Dátum:** 2026-08-21

**Érintett verzió:** 1.20.0 / field schema 2.8

## Kontextus

Két mezőnél az aktuális OpenAPI contract egyértelmű `string` típust deklarál, miközben
egy OpenAPI request/example megfigyelés `integer` shape-et tartalmaz. A korábbi motor
mindkettőt egyenrangú type evidence-ként konvergáltatta, ezért `STATIC_EVIDENCE_CONFLICT`
állapotot adott és kiürítette a feloldott típust. Ez összemosta a normatív szerződést a
nem normatív megfigyeléssel.

## Döntés

1. A type evidence kötelezően declaration és observation osztályra bomlik.
2. Valódi deklarációs konfliktus csak összevethető, autoritatív deklarációk ellentéte.
3. Egy deklaráció és eltérő megfigyelés esetén a deklarált típus megmarad.
4. Az eltérés külön `OBSERVED_VALUE_SCHEMA_NONCONFORMANCE` státusz és
   `sample_contract_nonconforming_types` auditérték.
5. Az összesített truth claim fail-closed gap, P0 quality gate és maximum 19 reliability,
   amíg az inputot autoritatív módon nem korrigálják.
6. A sample nem írhatja át a contractot, a contract pedig nem rejtheti el a sample hibáját.

## Provenance-kiegészítés

Unresolved originhez a rendszer auditált candidate rendszert és basis evidence-et adhat.
Ez javítási útmutató, nem truth. A published origin/owner mező üres marad exact producer,
response-read vagy mapping bizonyítékig.

## Következmények

- A két korábbi konfliktus 0 declaration conflict + 2 sample nonconformance formában jelenik meg.
- A `detected_data_type` mindkét sorban `string`; az eltérő megfigyelés `integer`.
- A vezetői KPI „szerződés / minta” megnevezést használ.
- Producer, dashboard, Excel, portable HTML, verifierek és tesztek együtt változnak.
- A field schema 2.8, a package schema 1.2 marad.

## Elvetett alternatívák

- „A magasabb confidence nyer”: elfedné a valódi inputhibát.
- „Minden eltérés conflict”: elveszítené a normatív contract értékét.
- „A sample felülírja a contractot”: example/order adatból új szerződést találna ki.
- „Ne mutassuk az eltérést”: megszüntetné a javíthatóságot és a vezetői láthatóságot.

## Verifikáció

- célzott nonconformance unit teszt;
- truth verifier: contract-type, eltérőtípus, P0 gate/cap;
- portable verifier: conformance metadata és parity;
- 25 lapos Excel render QA és portable offline QA;
- teljes 81/81 unit, 45/45 self-test, 7/7 release gate.
