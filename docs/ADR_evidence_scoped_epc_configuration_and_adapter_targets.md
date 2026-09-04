# ADR — Evidence-scope-olt EPC/config origin és adapter target

**Státusz:** Elfogadva

**Dátum:** 2026-08-22

**Érintett verzió:** 1.22.0

## Kontextus

Az external enrichment és rendszerhatás könnyen túlbecsülhető statikus kódból. Ha egy
Java fájl EPC klienst használ, attól még a fájl minden getterével olvasott mező nem EPC-
eredetű. Ha egy mapper target DTO-t tölt, az sem bizonyít önmagában külső target rendszert.
Ugyanakkor a verziózott Spring konfiguráció valódi technikai producer lehet, ha a binding
teljes lánca bizonyítható.

## Döntés

### EPC origin

EPC enrichment fact csak akkor jön létre, ha:

1. a receiver deklarált típusa explicit EPC generated-model importtal azonosítható; vagy
2. a receiver egy ilyen típusú változóból metóduson belüli assignmenttel származik; és
3. a konkrét getter ezen a tainted receiveren fut.

Az identity typed receivernél FQCN, derived receivernél class+method scoped. Fájlszintű
EPC-jelenlét, azonos leaf vagy ProductOrder getter nem elegendő.

### Verziózott konfigurációs origin

Publikált belső config originhez egyszerre kell:

- `@ConfigurationProperties(prefix=...)`;
- a holderből elérhető Java property member;
- a prefixet és property-pathot tartalmazó verziózott YAML key.

A resulting rendszer `POM internal service`, role `INTERNAL_CONFIGURATION_FIELD`,
evidence `SPRING_CONFIGURATION_BINDING`, owner státusz
`INTERNAL_VERSIONED_CONFIGURATION_ORIGIN`. Mappinggel továbbadott célmező owner státusza
`PROPAGATED_ORIGIN` marad, de eredete nem válik külső rendszerré.

### Adapter target

Mapping target rendszer csak akkor publikálható, ha:

- a kód repositoryja outbound `st-*` adapter;
- az aktuális component-katalógus legalább egy nem generikus üzleti ownert rendel hozzá;
- egy owner egyértelmű, vagy a mapping aktuális integration/context értéke pontosan egy
  ownerre szűkít.

Többértelműség esetén nincs target. A lifecycle row megtarthat több targetet, a faceta
azonban egyedi rendszerenként képződik.

## Következmények

- Kevesebb, de auditálhatóbb EPC claim.
- A belső konfigurációs értékek nem maradnak névtelenek és nem lesznek külső originnek
  álcázva.
- A target faceta a tényleges adapterhatást mutatja hardcoded lista nélkül.
- Az unresolved státuszok száma nem kezelhető KPI-optimalizációval; új evidence kell.

## Elutasított alternatívák

- Minden getter EPC-origin egy EPC-aware fájlban — túl széles, false positive.
- Package/repository név alapján config vagy target rendszer — nem mezőszintű evidence.
- Első vagy leggyakoribb owner automatikus kiválasztása — ambiguous truth hamis feloldása.
- Target rendszerlista hardcode-olása — inputfrissítéskor elavul és regressziót rejt.

## Verifikáció

A v1.22.0 unit tesztek külön negatív és pozitív fixture-rel védik mindhárom döntést.
A truth convergence, portable verifier és Excel/HTML parity ugyanazt a generált indexet
ellenőrzi; a release csak mindegyik PASS eredményével fogadható el.
