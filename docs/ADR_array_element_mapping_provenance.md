# ADR — Array-elem mapping provenance feloldása

**Státusz:** elfogadott

**Dátum:** 2026-08-21

**Érintett verzió:** 1.20.1 / field schema 2.8

## Kontextus

A Java mapperek gyakran egy kollekció egyetlen elemének DTO-ját kezelik, ezért a kódban
`productOrderItem.id` vagy `consent.name` jelenik meg. Ugyanez a request payloadban
`productOrderItem[].id` és `consent[].name`. Az array-határ a mezőidentity része, ezért
általánosan nem hagyható el; a leaf-only egyezés viszont `id` és `name` esetén sok
független mezőt összemosna.

## Döntés

1. A mapping source teljes identityje a source object + member.
2. Egyetlen alternatíva engedett: pontosan két pathszegmensű `object.field` esetén
   `object[].field`.
3. A lookup ugyanabban az order categoryban történik.
4. A variáns csak létező, source candidate-et hordozó lifecycle esetén használható.
5. Nested, unscoped, már array-aware vagy hiányzó identity nem kap variánst.
6. A resolution kind `EXACT_ARRAY_ELEMENT_SCOPED_MAPPING_IDENTITY`.
7. Az evidence megőrzi az eredeti és a feloldott source keyt, a mapper file:line helyét
   és a target identityt; confidence maximum 0,95.
8. Sikertelenség esetén a resolver a meglévő fail-closed szabályok szerint abstainel.

## Következmény

- Két bizonyítható WSI target originje/technikai ownerje Cart2Order lett.
- A P1 backlog 87-ről 85-re csökkent, a 10 origin rendszer változatlan.
- Nincs schema- vagy API-törés; a feloldási mód a meglévő evidence mezőkben jelenik meg.
- A konkrét example field-path és a source marker külön tárolása javítja az auditot,
  de több value-free evidence factet eredményez.

## Elutasított alternatívák

- Array-határ globális törlése: különböző struktúrákat mosna össze.
- Leaf-only nyertes: több `id`/`name` esetén önkényes.
- Mapper integration mint origin: a feldolgozó rendszert összekeverné az adat eredetével.
- Candidate rendszer publikálása: evidence gapet bizonyított truthnak mutatna.

## Verifikáció

- Ambiguous-leaf unit két külön `id` source-szal.
- Teljes snapshoton pontosan két array-bridge row.
- 82/82 unit, 45/45 self-test, truth/portable/workbook/security PASS.
- 10 origin, 2 P0, 85 P1, raw orderérték 0.
