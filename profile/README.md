# School OS

A School OS egy iskolai adminisztrációs rendszer. Egy helyen kezeli a munkatársak fiókjait és jogait, az órarendet és a
helyettesítéseket, a diákok kikérőit, az eseménynaptárt, a felvételit, valamint a diák- és a szülői portált. Az iskola a
saját gépén futtatja, a munkatársak az iskola meglévő fiókjával lépnek be.

## Licenc

A School OS proprietary szoftver, a használatát két licenc szabályozza. A teljes szövegük letöltés és telepítés előtt is
olvasható: https://github.com/digiszter/integration-contract/tree/main/school-os-license

- **Éles használat** (`LICENSE.md` 7. pont): ha munkatársak, tanulók vagy szülők valós feladatra használják, vagy
  valós személyes adat kerül bele. Ehhez a Production License (`LICENSE-PRODUCTION.md`) és szerződés kell, bármelyik
  image-dzsel vagy saját builddel.
- **Kipróbálás szintetikus adattal:** a fejlesztés, a teszt és az értékelés szintetikus vagy anonim adattal díjmentes,
  és nem kell hozzá szerződés: a Development License (`LICENSE-DEVELOPMENT.md`) szerint szabad.
- **Kipróbálás valós fiókokkal:** ha munkatársak a saját fiókjukkal, valós adattal próbálják ki, az már éles használat.
  Erre díjmentes, határozott idejű (3–6 hónapos) kísérleti szerződés kérhető, ugyanazzal a Production License-szel;
  utána rendes szerződéssel folytatható.
- **Szerződés nélkül:** technikai licencellenőrzés nincs, és a szerződés hiánya miatt nincs technikai lépés vagy
  leállítás. Aki szerződés nélkül használja élesben, annak a Jogtulajdonos szerződést ajánl; ez a lenti címen előre
  is kérhető.
- **Szabadon használható, szerződés nélkül, élesben is:** az Apache-2.0 licencű komponensek: a modul-API, a modulok
  tesztkészlete, az integrációs szerződés, a modul- és az adaptersablon, a `sos-adapter` és az általános gyártói
  adapterek (`LICENSE.md` 3. és 5. pont).
- **Kapcsolat** (kísérleti szerződés, ajánlat, kérdés a licencről): digiszter@proton.me

Éles intézményi működésre a `LICENSE-PRODUCTION.md`, fejlesztésre, tesztelésre és értékelésre a
`LICENSE-DEVELOPMENT.md` érvényes. A licencstruktúra, a külön licencű komponensek és a közreműködés feltételei:
`LICENSE.md`; a harmadik fél komponensei: `NOTICE`.

## Kísérleti példány

Egy kísérleti példánnyal az iskola a saját gépén próbálhatja ki a rendszert. Szintetikus (kitalált) adattal ez szabad,
szerződés nem kell hozzá. Ha munkatársak a saját, valós fiókjukkal próbálják ki, ahhoz díjmentes, határozott idejű
kísérleti szerződés kell; kérni a digiszter@proton.me címen lehet. A példány önálló, más iskolával nem oszt meg adatot. A `school-os` image nyilvános, bejelentkezés nélkül letölthető. Ez a lap a `0.1.0-fast.7` kiadást írja le.

## Ami előre kell

- **Gép:** Linux (x86_64), legalább 2 vCPU, 4 GB RAM, 20 GB szabad lemez, root-jog. A lépések Ubuntu 24.04-en
  kipróbáltak.
- **Docker** Engine és Compose (2.35 vagy újabb), a Docker [saját csomagtárából](https://docs.docker.com/engine/install/ubuntu/).
- **Három hostnév** a gép címére: az admin felület, a diákportál és a szülői portál, például `admin.iskola.example`,
  `diak.iskola.example`, `szulo.iskola.example`. A hibabejelentő, a helyettesítési és a teremellenőrző kioszk
  választható, mindegyik egy-egy további név.
- **Tanúsítvány** a nevekre (a lánc és a kulcs), vagy Let's Encrypt, ha a gép 80-as portja kívülről elérhető.
- **Egy kliens az iskola belépési szolgáltatójánál.** Lépésről lépésre: [Google Workspace](https://github.com/digiszter/.github/blob/main/guides/google-workspace.md),
  [Microsoft 365 (Entra ID)](https://github.com/digiszter/.github/blob/main/guides/microsoft-entra-id.md),
  [Keycloak](https://github.com/digiszter/.github/blob/main/guides/keycloak.md), [más OIDC-szolgáltató](https://github.com/digiszter/.github/blob/main/guides/oidc.md).
  A visszatérési címeket a telepítő kiírja, ezért a kliens a telepítés közben is elkészíthető.
- **Egy levelező fiók** a levélküldéshez (a szolgáltatói leírások ezt is leírják).

## Telepítés

Minden parancs rootként fut (`sudo -i`).

```bash
image=ghcr.io/digiszter/school-os:0.1.0-fast.7@sha256:9a73368578c5f05086424c9047dc21e9d4b3d5ab03c32156f05d460cbd6fa11d
docker pull "$image"
docker run --rm "$image" sosctl-export "$image" > /usr/local/bin/sosctl && chmod 0755 /usr/local/bin/sosctl

sosctl /srv/school-os/iskola init
```

Az `init` végigkérdez: az iskola neve és e-mail-domainje, a hostnevek és a kioszkok, a tanúsítvány, a belépési
szolgáltató (a levelezés alapján javasolja), a kliens azonosítója és titka, a levelezés és az első admin címe. Saját
tanúsítványnál a végén kiírja a két parancsot, amely a helyére teszi.

A `/srv/school-os/iskola/config.yaml` `school` részében az iskola többi adatát (cím, település, telefon,
OM-azonosító, honlap) írd át. Ezután:

```bash
cd /srv/school-os/iskola && docker compose pull
sosctl /srv/school-os/iskola install
```

Az `install` elindítja a példányt, és felteszi a napi mentést.

## Az első belépés

Az első admin megnyitja az admin felület címét, és az `init`-ben megadott fiókkal belép: minden jogot megkap. A többi
munkatárs ugyanígy, az első belépésével kap fiókot, a jogait az admin adja az Admin → Felhasználók lapon.

## Mentés és frissítés

A `sosctl /srv/school-os/iskola status` megmutatja, hogy minden fut-e. A napi teljes mentés éjjel készül, és a gépen
marad, ezért érdemes egy másik helyre is másolni. Kézi mentés: `sosctl /srv/school-os/iskola backup create`. A
frissítés lépéseit a következő kiadással együtt ezen a lapon közöljük.

## Testreszabás és fejlesztés

A School OS a mag módosítása nélkül bővíthető. Saját modul a [module-template](https://github.com/digiszter/module-template),
a [module-api](https://github.com/digiszter/module-api) és a [module-testkit](https://github.com/digiszter/module-testkit)
alapján készülhet. Külső rendszerhez adapter az [adapter-template](https://github.com/digiszter/adapter-template) és a
[sos-adapter](https://github.com/digiszter/sos-adapter) alapján írható; kész példák: [Google Workspace-naptár](https://github.com/digiszter/adapter-google-workspace),
[UniFi WiFi](https://github.com/digiszter/adapter-unifi). A közös szerződés: [integration-contract](https://github.com/digiszter/integration-contract).

## Biztonsági hibák, forráskérés, licencek

Biztonsági hibát ne issue-ban jelents, hanem privátan, a GitHub „Report a vulnerability” űrlapján (GitHub-fiók kell
hozzá): https://github.com/digiszter/.github/security/advisories/new. A részletek és a határidők:
https://github.com/digiszter/.github/blob/main/SECURITY.md.

A School OS image-ek `/usr/share/school-os/licenses/SOURCE-OFFER.md` fájljának írásbeli ajánlata szerint a GNU GPL vagy
LGPL alá tartozó komponensek teljes forrása egy issue-ban kérhető (GitHub-fiókkal): https://github.com/digiszter/.github/issues/new.
Add meg az image nevét, verzióját és digestjét. Az issue nyilvános, ne írj bele személyes adatot. A licencek szövege:
https://github.com/digiszter/integration-contract/tree/main/school-os-license

## In English

School OS is a school administration system that a school runs on its own server. A trial instance lets a school try it:
with synthetic data freely, with staff members' real accounts under a free, fixed-term trial agreement
(digiszter@proton.me); production use needs the Production License and an agreement (licence summary above). The `school-os` image is public. The install above (release `0.1.0-fast.7`) needs Linux x86_64, Docker with Compose 2.35+, three host
names with DNS and a certificate, and a client at the school's OIDC provider (guides above). Pull by digest, extract
`sosctl`, run `sosctl … init` (it asks for everything it needs), then `install`; the first admin gets every permission at
their first login. Extend it through the public module and adapter templates. Report vulnerabilities privately (link
above), never in an issue; source requests follow the image's `SOURCE-OFFER.md`.
