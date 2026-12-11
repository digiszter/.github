# School OS

A School OS iskolai adminisztrációs rendszer nyilvános komponensei: a modul-API, a tesztkészlet, az integrációs
szerződés, a sablonok és az adapterek. / The public components of School OS, a school administration system.

## Biztonsági hibák bejelentése

Biztonsági hibát ne issue-ban jelents, hanem privátan, a GitHub „Report a vulnerability” űrlapján: a School OS mag és
image-ei esetén itt: https://github.com/digiszter/.github/security/advisories/new, egy nyilvános komponensnél a saját
repójának Security fülén. Hogy mit írj bele, és mennyi idő alatt válaszolunk: https://github.com/digiszter/.github/blob/main/SECURITY.md.

### Reporting vulnerabilities (English)

Do not report a vulnerability in an issue. Report it privately with GitHub's "Report a vulnerability" form: for the
School OS core and images at https://github.com/digiszter/.github/security/advisories/new, for a public component on
its own repository's Security tab. What to include and our timelines: https://github.com/digiszter/.github/blob/main/SECURITY.md.

## Forráskérés a School OS image-ekhez

A School OS image-ek (`school-os`, `school-os-dev`) `/usr/share/school-os/licenses/SOURCE-OFFER.md` fájljában lévő
írásbeli ajánlat szerint a GNU General Public License vagy a GNU Lesser General Public License hatálya alá tartozó
komponensek teljes, megfelelő forráskódja itt kérhető:

1. Nyiss egy issue-t: https://github.com/digiszter/.github/issues/new
2. Add meg az image nevét, verzióját (`org.opencontainers.image.version`) és digestjét (`sha256:…`), és ha csak
   bizonyos komponensek forrása kell, azok nevét (`THIRD-PARTY.md`).
3. Az issue nyilvános: ne írj bele személyes adatot. Az átadás módjáról (letöltési hely vagy adathordozó) az issue-ban
   egyeztetünk.

A forrást a Jogtulajdonos az image kiadásától számított legalább három évig, géppel olvasható formában, legfeljebb az
átadás tényleges költségéért adja át. Sok forrás kérés nélkül is elérhető: a PHP teljes forrása és a Composer-csomagok
az image-ben vannak, a Debian-forráscsomagok a `SOURCE-OFFER.md`-ben felsorolt `snapshot.debian.org` címeken.

### Source requests (English)

Under the written offer in `/usr/share/school-os/licenses/SOURCE-OFFER.md` of the School OS images, request the
complete corresponding source of their GPL and LGPL components by opening an issue here
(https://github.com/digiszter/.github/issues/new) with the image's name, version (`org.opencontainers.image.version`)
and digest. Issues are public: include no personal data. The offer and its terms are those of the image's
`SOURCE-OFFER.md`; its Hungarian text governs.

## Licencek / Licences

- A School OS Development License és a licencstruktúra nyilvános szövege:
  https://github.com/digiszter/integration-contract/tree/main/school-os-license
- Egy már kiadott release harmadik fél licencjegyzékének utólagos kiegészítései: a fenti könyvtár `supplements/`
  alkönyvtára.
