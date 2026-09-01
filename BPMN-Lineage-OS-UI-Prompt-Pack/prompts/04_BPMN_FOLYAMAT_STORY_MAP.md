# 04 — BPMN folyamat / Story Map

Használd a master promptot és az `images/04-bpmn-folyamat-story-map.png` referenciát. A cél a teljes BPMN szemantika megőrzése mellett sokkal könnyebben bejárható folyamatnézet.

## Megőrzendő elemek

- Bal WSI process navigator kereséssel, kategóriákkal, confidence badge-ekkel, step/milestone/system számmal.
- Breadcrumb és selected step.
- Nézet: Swimlane / Eredeti BPMN.
- Granularity: Milestone / Business action / Subprocess / Task.
- Ágvezérlés: pozitív ág / minden ág.
- 21 milestone ribbon Capture, Validate, Orchestrate, Activate, Fulfil, Close szakaszokkal.
- Teljes swimlane diagram: lane ownerek, start/end, service task, manual/user task, exclusive/parallel gateway, yes/no branch, sequence/message/data flow.
- Zoom, fit, mini-map, lock, legend.
- Jobb Step Evidence: operation, service/system, request/response schema, code binding, completeness/confidence, excluded candidates, full evidence chain.

## Story-map viselkedés

A milestone ribbon navigáció: kiválasztása zoomoljon a releváns diagramterületre, de ne szűrje ki végleg a folyamat többi részét. A breadcrumb mindig mutassa a teljes scope → phase → step hierarchiát. A happy path lehet erősebb, de az alternatív és hibakezelő ágak hozzáférhetők maradnak.

## Evidence-szabály

A Step Evidence KPI csak exact method/path és aktuális OpenAPI binding esetén mutathat bizonyított operationt. Candidate vagy széles scanner találat auditként látható, KPI-ból kizárt. Evidence hiány esetén „—” és magyarázat jelenjen meg, ne hamis nulla.

## Tilos

Task/gateway elhagyása; lane-ek összevonása; alternatív ág elrejtése; BPMN szimbólumok önkényes új jelentése; kézzel hardcode-olt 21/307/99; bizonyítatlan candidate verifiedként; diagram helyett lineáris timeline.

## Elfogadás

Ellenőrizd milestone-to-step zoomot, branch togglet, swimlane/original váltást, selected step deep linket, schema tabokat, excluded candidate listát, keyboard node/edge activationt, 1280 px drawert és diagram containmentet.
