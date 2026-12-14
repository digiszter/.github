# School OS

A School OS egy iskolai adminisztrációs rendszer. Egy helyen kezeli a munkatársak fiókjait és jogait, az órarendet és a
helyettesítéseket, a diákok kikérőit, az eseménynaptárt, a felvételit, valamint a diák- és a szülői portált. Az iskola a
saját gépén futtatja, a munkatársak az iskola meglévő fiókjával lépnek be.

## Kísérleti példány

Egy kísérleti példánnyal az iskola a saját gépén, néhány munkatárssal próbálhatja ki a rendszert. A példány önálló, más
iskolával nem oszt meg adatot. A `school-os` image a kísérleti időszakban nem nyilvános: az érdeklődő iskolák egy
GitHub-fiók számára kérhetnek hozzá hozzáférést. Ez a lap a `0.1.0-fast.3` kiadást írja le.

## Ami előre kell

- **Gép:** Linux (x86_64), legalább 2 vCPU, 4 GB RAM, 20 GB szabad lemez, root-jog. A lépések Ubuntu 24.04-en
  kipróbáltak.
- **Docker** Engine és Compose (2.35 vagy újabb), a Docker [saját csomagtárából](https://docs.docker.com/engine/install/ubuntu/).
- **Három hostnév,** mindegyik a gép címére mutat: az admin felület, a diákportál és a szülői portál. A neveket az
  iskola választja, például `admin.iskola.example`, `diakok.iskola.example`, `szulok.iskola.example`.
- **Tanúsítvány** a három névre (a lánccal és a kulccsal), vagy Let's Encrypt, ha a gép 80-as portja kívülről elérhető.
- **OIDC-kliens** az iskola belépési szolgáltatójánál (lent).
- **SMTP-fiók** a levélküldéshez.
- **Egy szabad privát /24** a példány belső hálójának (például `10.77.0.0/24`), amelyet sem a gép (`ip route`), sem
  más Docker-háló (`docker network ls`) nem használ.

## A belépés

A példány előtt egy gateway áll, ez kezeli a HTTPS-t és a belépést. Bármely OIDC-szolgáltató megfelel (Google Workspace,
Microsoft Entra ID, Keycloak vagy más). Az iskola szolgáltatójánál egy bizalmas (titokkal rendelkező) kliens kell:

- authorization code folyamat PKCE-vel (S256), scope: `openid email profile`;
- visszatérési cím az admin felület és a diákportál hostjára: `https://<host>/oauth2/callback`;
- a telepítéshez a kliens azonosítója és titka, és a szolgáltató issuer címe.

Az issuer a szolgáltató `<issuer>/.well-known/openid-configuration` lapján van. Két kapcsoló csak egyes
szolgáltatóknál kell a lenti `init` parancsba:

- ha ezen a lapon van `end_session_endpoint` (Entra ID, Keycloak; a Google-nél nincs):
  `--oidc-logout-url '<end_session_endpoint>?id_token_hint={id_token}'`, így a kilépés a szolgáltatónál is megtörténik;
- ha a szolgáltató nem jelöli ellenőrzöttnek a felhasználók e-mail-címét (Entra ID): `--trust-email-without-claim`.

## Telepítés

Minden parancs rootként fut (`sudo -i`). A `docker login` a hozzáférést kapott GitHub-fiókkal és egy `read:packages`
jogú tokennel történik.

```bash
image=ghcr.io/sitya/school-os:0.1.0-fast.3@sha256:54e19e29a6982d16017e883a8e29943a4e1e4b6842d78955d1f37bbcc1386d6f
docker login ghcr.io
docker pull "$image"
docker run --rm "$image" sosctl-export "$image" > /usr/local/bin/sosctl && chmod 0755 /usr/local/bin/sosctl

sosctl /srv/school-os/iskola init --name iskola --channel fast \
    --gateway reference --gateway-subnet 10.77.0.0/24 --tls certificate \
    --oidc-issuer <issuer> --oidc-client-id <kliens azonosító>
cd /srv/school-os/iskola && docker compose pull
```

Let's Encrypt esetén a `--tls certificate` helyett `--tls acme-http --acme-email it@iskola.example` kell, és a két
tanúsítványfájl elmarad. A titkok az első ellenőrzés előtt kerülnek a helyükre:

```bash
install -m 0640 -o root -g 33 fullchain.pem secrets/gateway_tls_cert
install -m 0640 -o root -g 33 privkey.pem secrets/gateway_tls_key
read -rsp 'Kliens titka: ' s && printf %s "$s" | install -m 0640 -o root -g 33 /dev/stdin secrets/gateway_oidc_client_secret
read -rsp 'SMTP jelszó: ' s && printf %s "$s" | install -m 0640 -o root -g 33 /dev/stdin secrets/smtp_password; unset s
```

A `config.yaml`-ban (`nano config.yaml`) ezeket kell kitölteni:

- `school`: az iskola adatai, a `staff_domain` (a munkatársak e-mail-domainje), és a `hosts` alatt a három név;
- `identity.provisioning: domain` (a `# provisioning: …` sor helyére): így a `staff_domain` címei az első belépéskor
  fiókot kapnak;
- `digiszter.school_networks`: az iskola kimenő IP-címe;
- `integrations.smtp`: a levélküldés adatai.

A belépés sorait az `init` már beírta. Ezután:

```bash
sosctl /srv/school-os/iskola validate && sosctl /srv/school-os/iskola preflight
sosctl /srv/school-os/iskola install
bash /srv/school-os/iskola/bundle/deploy/backup/setup.sh apply --compose /srv/school-os/iskola
sosctl /srv/school-os/iskola install
docker logout ghcr.io
```

Az első `install` elindítja a példányt, és `HIBA` sorral jelzi, hogy még nincs napi mentés. A `setup.sh` ezt
felteszi, a második `install` már hiba nélkül fut le.

## Az első admin

1. Az admin megnyitja az admin felület címét, és belép az iskolai fiókjával. A fiókja ekkor jön létre, még jogok nélkül.
2. A gépen megkapja az összes jogot:

   ```bash
   cd /srv/school-os/iskola && docker compose exec web php bin/first_admin.php admin@iskola.example
   ```

3. Újratölti a lapot, és megjelennek a menük. A többi munkatárs ugyanígy, az első belépésével kap fiókot, a jogait az
   admin adja az Admin → Felhasználók lapon.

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

School OS is a school administration system that a school runs on its own server. A trial instance lets a school try it
with a few staff members. The `school-os` image is private during the pilot; interested schools can request access for
a GitHub account. The install above (release `0.1.0-fast.3`) needs Linux x86_64, Docker with Compose 2.35+, three host
names (admin site, student portal, parent portal) with DNS and a certificate, and a confidential OIDC client at any
OIDC provider: pull by digest, extract `sosctl`, `init`, secrets and `config.yaml`, `install`, then grant the first
admin after their first login. Extend it through the public module and adapter templates. Report vulnerabilities
privately (link above), never in an issue; source requests follow the image's `SOURCE-OFFER.md`.
