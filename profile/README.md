# School OS

A School OS egy iskolai adminisztrációs rendszer: egy helyen kezeli a munkatársak fiókjait és jogait, az órarendet és a
helyettesítéseket, a diákok kikérőit, az eseménynaptárt, a felvételit, a diák- és a szülői portált és az iskolai
kioszkokat. Az iskola a saját gépén futtatja, és a meglévő fiókjaival (például Google Workspace) lépnek be. Ez a lap
egy kísérleti példány telepítését írja le. *English summary at the end of the page.*

## Kísérleti példány

Egy kísérleti példánnyal az iskola a saját gépén, a saját belépésével, néhány munkatárssal próbálja ki a rendszert,
mielőtt bármit élesben használna. A példány önálló: más iskolával és velünk nem oszt meg adatot. A `school-os` image a
pilot alatt privát: a letöltéséhez hozzáférést kell kérni, egy GitHub-fiók nevével.

## Gépigény

- Linux szerver vagy virtuális gép, x86_64, legalább 2 vCPU, 4 GiB RAM, 20 GiB szabad hely.
- Docker Engine és Docker Compose v2.35 vagy újabb; más szoftver nem kell. Egy felhasználó a `docker` csoportban
  (**ez a gépen gyakorlatilag root jog**). A napi mentés időzítőjét egyszer root teszi fel.
- Hostnevek a saját domain alatt (például `school-os.iskola.example`, `diak.iskola.example`), DNS-rekorddal a
  szerverre, és tanúsítvány rájuk: saját, vagy Let's Encrypt (ehhez a 80-as port kívülről elérhető).
- Kifelé 443-as port a Google és a GitHub felé, befelé 443.

## Telepítés

<!-- TODO(DGS-2820): the install steps from the single-image sosctl on sitya/digiszter main. -->

## A belépés beállítása (Google Workspace)

A példány előtt egy gateway áll (Traefik és OAuth2 Proxy): ez kezeli a HTTPS-t és a belépést az iskola saját
identitásszolgáltatójánál (IdP). Jelszót a School OS nem tárol. Google Workspace-szel:

1. A Google Cloud Console-ban egy projekt az iskola Workspace-szervezetében, az OAuth hozzájárulási képernyő
   **Internal** típussal: így csak az iskola fiókjai léphetnek be.
2. Egy „Web application” típusú OAuth-kliens. Átirányítási címe minden belépős hostnak: `https://<host>/oauth2/callback`
   (például `https://school-os.iskola.example/oauth2/callback`); csillagos cím nem lehet.
3. A kibocsátó (issuer) `https://accounts.google.com`. A kliens azonosítóját a telepítéskor adod meg, a titkát egy
   titokfájlba írod, szövegszerkesztővel, záró sortörés nélkül (soha nem parancssorba vagy a `.env`-be).

Csak ellenőrzött e-mail-című fiók léphet be, és csak akkor, ha a Google-azonosítója egy School OS-fiókhoz van kötve; az
e-mail-cím egyezése önmagában soha nem köt.

## Az első admin

<!-- TODO(DGS-2820): the first admin and its binding as sosctl install does it on main. -->

A többi munkatárs fiókját és jogait az első admin adja ki az Admin → Felhasználók lapon.

## Mentés és frissítés

<!-- TODO(DGS-2820): the backup and update commands as on main. -->

## Testreszabás és fejlesztés

A School OS a nyilvános komponensein át bővíthető, a mag módosítása nélkül:

- saját modul: a [module-template](https://github.com/digiszter/module-template) (példamodul, CI, fejlesztői útmutató),
  a [module-api](https://github.com/digiszter/module-api) és a [module-testkit](https://github.com/digiszter/module-testkit);
- külső rendszer bekötése adapterrel: az [adapter-template](https://github.com/digiszter/adapter-template), a
  [sos-adapter](https://github.com/digiszter/sos-adapter) CLI és a kész adapterek (például
  [Google Workspace-naptár](https://github.com/digiszter/adapter-google-workspace),
  [UniFi WiFi](https://github.com/digiszter/adapter-unifi));
- a szerződés, amelyhez ezek igazodnak: az [integration-contract](https://github.com/digiszter/integration-contract).

## Biztonsági hibák bejelentése

Biztonsági hibát ne issue-ban jelents, hanem privátan, a GitHub „Report a vulnerability” űrlapján (GitHub-fiók kell
hozzá): a mag és az image-ek esetén https://github.com/digiszter/.github/security/advisories/new, egy nyilvános
komponensnél a saját repójának Security fülén. Mit írj bele, és mikor válaszolunk:
https://github.com/digiszter/.github/blob/main/SECURITY.md.

## Forráskérés a School OS image-ekhez

A School OS image-ek (`school-os`, `school-os-dev`) `/usr/share/school-os/licenses/SOURCE-OFFER.md` fájljában lévő
írásbeli ajánlat szerint a GNU GPL vagy LGPL hatálya alá tartozó komponensek teljes, megfelelő forráskódja egy issue-ban
kérhető (GitHub-fiókkal): https://github.com/digiszter/.github/issues/new. Add meg az image nevét, verzióját
(`org.opencontainers.image.version`) és digestjét (`sha256:…`), és ha csak bizonyos komponensek forrása kell, azok nevét
(`THIRD-PARTY.md`). Az issue nyilvános: ne írj bele személyes adatot; az átadás módjáról ott egyeztetünk.

A forrást a Jogtulajdonos az image kiadásától számított legalább három évig, géppel olvasható formában, legfeljebb az
átadás tényleges költségéért adja át. Sok forrás kérés nélkül is elérhető: a PHP teljes forrása és a Composer-csomagok
az image-ben vannak, a Debian-forráscsomagok a `SOURCE-OFFER.md`-ben felsorolt `snapshot.debian.org` címeken.

## Licencek

A School OS Development License és a licencstruktúra nyilvános szövege, a kiadott release-ek harmadik fél
licencjegyzékének utólagos kiegészítéseivel (`supplements/`):
https://github.com/digiszter/integration-contract/tree/main/school-os-license

## In English

School OS is a school administration system (staff accounts and rights, timetable and substitutions, student requests,
events, admissions, student and parent portals, kiosks) that a school runs on its own server; people sign in with the
school's existing accounts. A trial instance lets a school try it on its own machine before any production use. The
`school-os` image is private during the pilot; pulling it needs granted access for a GitHub account. Requirements: Linux
x86_64, Docker Engine with Compose v2.35 or later, a user in the `docker` group (root-equivalent), host names under your
own domain with DNS and a certificate. <!-- TODO(DGS-2820): install summary. --> Sign-in goes through a gateway (Traefik
and OAuth2 Proxy) to the school's identity provider; for Google Workspace, an Internal OAuth consent screen and a "Web
application" client with `https://<host>/oauth2/callback` for each sign-in host, issuer `https://accounts.google.com`.
An account signs in only once its Google identity is bound to it. School OS is extended without changing its core
through the public module and adapter templates, packages and the integration contract listed above. Report
vulnerabilities privately, never in an issue: https://github.com/digiszter/.github/security/advisories/new (policy:
https://github.com/digiszter/.github/blob/main/SECURITY.md). Source for the images' GPL and LGPL components is requested
with an issue under the image's `SOURCE-OFFER.md`, whose Hungarian text governs. Licences: see above.
