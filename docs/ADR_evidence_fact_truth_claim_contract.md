# ADR — Evidence fact, kanonikus kontextus és truth claim szétválasztása

## Státusz

Elfogadva, BPMN Lineage SaaS 1.19.0, 2026-08-20.

## Kontextus

A rendszer BPMN-, Java/config-, OpenAPI/Swagger- és értékmentes ProductOrder-megfigyelést
egyesít. Ugyanaz a mezőnév több DTO-ban, directionben, operationben, order categoryban
vagy response státuszban eltérő jelentéssel szerepelhet. A korábbi, sorba ágyazott
evidence-szöveg nem adott stabil, géppel ellenőrizhető határt a megfigyelés, a jelölt és
a feloldott állítás között.

## Döntés

Három külön kontraktust tartunk fenn:

1. `canonical_context`: a teljes array-aware field path, DTO, mapping oldal, kategória,
   step, milestone, integration, operation, direction és response státusz hash-elt kontextusa.
2. `evidence_fact`: változatlan megfigyelés, evidence family, forrásútvonal, állítás,
   grade és confidence; nyers orderértéket soha nem tartalmaz.
3. `truth_claim`: csak fact ID-kre hivatkozó, determinisztikusan feloldott állítás.
   Konfliktus vagy hiány esetén státusza `ABSTAINED_CONFLICT` vagy `ABSTAINED_GAP`,
   a feloldott `object` üres, a jelöltek külön `candidate_summary` mezőben maradnak.

A truth scope mindig `CURRENT_STATIC_MULTI_SOURCE_SNAPSHOT_NOT_RUNTIME_CERTAINTY`.
Az ID-k stabil, normalizált JSON-ból képzett SHA-256 azonosítók. A rendezés és a
konfliktushalmaz sorrendje determinisztikus.

## Következmények

- A dashboard, Excel és portable HTML ugyanarra a claim/fact/context gráfra épül.
- Az audit egy claimtől a pontos inputfájlig visszakövethető.
- A hiány látható marad; a rendszer nem kényszerít hamis egyértelműséget.
- A field export schema 2.7-re emelkedik; a package schema 1.2 marad.
- A verifier megtiltja a nyers értékeket, a hibás referenciát és az abstain claimben
  szereplő feloldott értéket.

## Elutasított alternatívák

- „A kód mindig nyer”: a kód direction/operation kontextus nélkül szintén lehet túl tág.
- „A legmagasabb confidence nyer”: azonos kontextusú, autoritatív konfliktust elrejtene.
- „A minta maximuma legyen szerződéses hossz”: a megfigyelés nem deklarált korlát.

## Rollback

A 2.7 mezőket olvasó új rendererek visszavonása csak a teljes 1.19.0 körrel együtt
engedélyezett. A package 1.2 kompatibilitás miatt a korábbi csomagok olvashatók, de a
claim/fact auditlapok elvesznének; ezért rollback után a 1.18.0 verifier-készletet kell futtatni.
