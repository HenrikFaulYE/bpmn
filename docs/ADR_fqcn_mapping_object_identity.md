# ADR — FQCN- és metódushatókörű Java mapping object identity

## Státusz

Elfogadva a v1.21.0 release-ben, 2026-08-22.

## Kontextus

A Java fluent mapping szintaktikai receiver neve (`builder`, `source`, `target`) nem
üzleti DTO-identitás. Ha ezt globálisan használjuk, külön osztályok azonos nevű memberjei
összeolvadnak, és hamis típus- vagy provenance-evidence keletkezhet.

## Döntés

1. Elsődleges object identity az explicit importtal feloldott FQCN.
2. Ennek hiányában deklarált simple DTO type használható, de package certainty nem állítható.
3. Ismeretlen source változó csak `Class.method::variable` scope-ban maradhat.
4. Ismeretlen target receiver nem hozhat létre mapping edge-et.
5. Paraméter, explicit/`var` lokális változó, constructor, builder és pattern-variable
   egy közös lexikális type environmentből oldódik.
6. Source és target type lifecycle külön marad; membernév-egyezés nem típusbizonyíték.
7. Utility/collection/control-flow metódus nem payload mapping.

## Következmények

- Megszűnik a globális `builder.*` mezőösszemosás és a cross-DTO type leakage.
- A valós mező- és P1 backlog nőhet, mert korábbi hamis összevonások szétválnak.
- A field schema 2.9; renderer/verifier együtt verziózandó.
- Lexikális elemzés nem teljes Java compiler: reflection, generikus inference és
  framework-generated type esetén a rendszer abstainel vagy lokális scope-ot tart.

## Tiltott alternatívák

- first match / leaf-only / receiver-name global key;
- import nélküli package-kitalálás;
- target típus öröklése a source DTO azonos membernevéről;
- P1 csökkentése candidate vagy affected-system origin publikálásával.
