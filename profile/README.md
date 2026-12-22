# School OS

A School OS egy iskolai adminisztrációs rendszer. Egy helyen kezeli a munkatársak fiókjait és jogait, az órarendet és a
helyettesítéseket, a diákok kikérőit, az eseménynaptárt, a felvételit, valamint a diák- és a szülői portált. Az iskola a
saját gépén futtatja, a munkatársak az iskola meglévő fiókjával lépnek be.

## Licenc

A teljes szöveg letöltés előtt is olvasható:
https://github.com/digiszter/integration-contract/tree/main/school-os-license

- **Kipróbálás, fejlesztés, bemutató:** mindig szabad, díjmentesen és szerződés nélkül.
- **Éles használat 2027. augusztus 31-ig:** bármely intézménynek szabad, díjmentesen és szerződés nélkül.
- **Utána:** az éles használathoz szerződés kell (egy iskolára, vagy a fenntartó több iskolájára). A megkapott verziók a
  szerződés megszűnése után is használhatók.
- **Nincs leállítás:** nincs aktiváció vagy licencszerver. A példány összesített használati jelentést küldhet, személyes
  adat nélkül.
- **Szabadon, élesben is használhatók** az Apache-2.0 licencű komponensek (a modul-API, a modulok tesztkészlete, az
  integrációs szerződés, a modul- és az adaptersablon, a `sos-adapter` és a gyártói adapterek).
- **Kapcsolat:** digiszter@proton.me

## Kísérleti példány

Egy kísérleti példánnyal az iskola a saját gépén próbálhatja ki a rendszert, szerződés nélkül. 2027. augusztus 31-ig a
munkatársak a saját, valós fiókjukkal is kipróbálhatják; utána ez éles használat, amelyhez szerződés kell (kérni a
digiszter@proton.me címen lehet). A példány önálló, más iskolával nem oszt meg adatot. A `school-os` image nyilvános, bejelentkezés nélkül letölthető.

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
image=ghcr.io/digiszter/school-os:0.1.0-fast.12@sha256:0195b97a01c2a55c60a50fa12a09a4c6418d6b0ffce9b540c7a5fde2956e0d6f
docker pull "$image"
docker run --rm "$image" sosctl-export "$image" > /usr/local/bin/sosctl && chmod 0755 /usr/local/bin/sosctl

sosctl /srv/school-os/iskola init
```

Az első sor mindig a legújabb kiadást nevezi meg. Minden kiadás jegyzete a
[releases](https://github.com/digiszter/.github/tree/main/releases) mappában van.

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

## Üzemeltetés

Az állapot, a frissítés, a modulok, a mentés másik helyre és a visszaállítás (új gépen is):
[Üzemeltetés](https://github.com/digiszter/.github/blob/main/guides/uzemeltetes.md). A napi teljes mentés éjjel készül,
és a gépen marad, ezért egy másik helyre is kell másolni.

## Testreszabás és fejlesztés

A School OS a mag módosítása nélkül bővíthető. Saját modul a [module-template](https://github.com/digiszter/module-template),
a [module-api](https://github.com/digiszter/module-api) és a [module-testkit](https://github.com/digiszter/module-testkit)
alapján készülhet. Külső rendszerhez adapter az [adapter-template](https://github.com/digiszter/adapter-template) és a
[sos-adapter](https://github.com/digiszter/sos-adapter) alapján írható; kész példák: [Google Workspace-naptár](https://github.com/digiszter/adapter-google-workspace),
[UniFi WiFi](https://github.com/digiszter/adapter-unifi). A közös szerződés: [integration-contract](https://github.com/digiszter/integration-contract).

## Biztonsági hibák, forráskérés, licencek

Biztonsági hibát ne issue-ban jelents, hanem privátan, a GitHub „Report a vulnerability” űrlapján (GitHub-fiók kell
hozzá): https://github.com/digiszter/.github/security/advisories/new. A részletek:
https://github.com/digiszter/.github/blob/main/SECURITY.md.

A School OS image-ek `/usr/share/school-os/licenses/SOURCE-OFFER.md` fájljának írásbeli ajánlata szerint a GNU GPL vagy
LGPL alá tartozó komponensek teljes forrása egy issue-ban kérhető (GitHub-fiókkal): https://github.com/digiszter/.github/issues/new.
Add meg az image nevét, verzióját és digestjét. Az issue nyilvános, ne írj bele személyes adatot. A licenc szövege:
https://github.com/digiszter/integration-contract/tree/main/school-os-license

## In English

School OS is a school administration system that a school runs on its own server. Trying, developing and demonstrating
it is always free and needs no contract; production use is free until 31 August 2027 and needs a contract after that
(digiszter@proton.me). The licence text is public (link above). The `school-os` image is public. The install above needs Linux x86_64, Docker with Compose 2.35+, three host
names with DNS and a certificate, and a client at the school's OIDC provider (guides above). Pull by digest, extract
`sosctl`, run `sosctl … init` (it asks for everything it needs), then `install`; the first admin gets every permission at
their first login. Updates, modules, off-host backup copies and restores: the Operations guide (Hungarian, above). Extend it through the public module and adapter templates. Report vulnerabilities privately (link
above), never in an issue; source requests follow the image's `SOURCE-OFFER.md`.
