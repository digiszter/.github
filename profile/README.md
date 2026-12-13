# School OS

A School OS egy iskolai adminisztrációs rendszer: egy helyen kezeli a munkatársak fiókjait és jogait, az órarendet és a
helyettesítéseket, a diákok kikérőit, az eseménynaptárt, a felvételit, a diák- és a szülői portált és az iskolai
kioszkokat. Az iskola a saját gépén futtatja, a munkatársak az iskola meglévő fiókjával lépnek be.

## Kísérleti példány

Egy kísérleti példánnyal az iskola a saját gépén, néhány munkatárssal próbálja ki a rendszert, mielőtt élesben
használná. A példány önálló: más iskolával és velünk nem oszt meg adatot. A `school-os` image a pilot alatt privát;
az érdeklődő iskolák egy GitHub-fiókra kérhetnek hozzá hozzáférést. Ez a lap a `0.1.0-fast.2` kiadást írja le.

## Ami előre kell

- **Gép:** Linux, x86_64, legalább 2 vCPU, 4 GB RAM, 20 GB szabad lemez, root-jog (kipróbálva: Ubuntu 24.04).
- **Docker** Engine és Compose v2.35 vagy újabb, a Docker saját csomagtárából
  ([útmutató](https://docs.docker.com/engine/install/ubuntu/)); az Ubuntu saját Compose-a ennél régebbi.
- **Hat hostnév** a gép címére mutató DNS-rekorddal: `digiszter.iskola.example` (admin felület), `diak.…`, `szulo.…`,
  `hibabejelento.…`, `helyettesites.…`, `teremellenorzes.…`; és egy tanúsítvány mind a hatra, vagy Let's Encrypt (ehhez
  a 80-as port kívülről elérhető).
- Egy OIDC-kliens az iskola belépési szolgáltatójánál (lent), egy SMTP-fiók a levélküldéshez, és **egy szabad
  privát /24** a belső hálónak (pl. `10.77.0.0/24`), amelyet a gép (`ip route`) és más Docker-háló
  (`docker network ls`) nem használ.

## A belépés

A példány előtt egy gateway áll (Traefik és OAuth2 Proxy): ez kezeli a HTTPS-t és a belépést az IdP-nél; jelszót a
School OS nem tárol. Az IdP-nél egy bizalmas kliens kell authorization code flow-val és PKCE-vel (S256), `openid email
profile` scope-pal, ellenőrzött e-mail-címmel (`email_verified`), és ezekkel a visszatérési címekkel:
`https://<host>/oauth2/callback` a `digiszter.`, a `diak.`, a `hibabejelento.` és a `teremellenorzes.` hostra. Kell még
az IdP kibocsátója (issuer) és a kijelentkezési (end-session) címe, amely az `id_token_hint`-et elfogadja.
Keycloakkal kipróbált; a kijelentkezési cím ott `<issuer>/protocol/openid-connect/logout?id_token_hint={id_token}`.

## Telepítés

Minden parancs rootként fut (`sudo -i`). Az image a digestje szerint jön, és ami belőle jön (a `sosctl` telepítő, a
Compose-fájlok, a mentés), azt ez a digest hitelesíti:

```bash
image=ghcr.io/sitya/school-os:0.1.0-fast.2@sha256:9d9afba8522ba41069040bb24d0e7b78c817f1a0763799a6cc2752e041b99c9d
docker login ghcr.io        # a hozzáférést kapott GitHub-fiók, egy read:packages jogú (classic) tokennel
docker pull "$image"
docker run --rm "$image" sosctl-export "$image" > /usr/local/bin/sosctl && chmod 0755 /usr/local/bin/sosctl

sosctl /srv/school-os/iskola init --name iskola --channel fast \
    --gateway reference --gateway-subnet 10.77.0.0/24 --tls certificate \
    --oidc-issuer https://idp.iskola.example/realms/iskola --oidc-client-id school-os \
    --oidc-logout-url 'https://idp.iskola.example/realms/iskola/protocol/openid-connect/logout?id_token_hint={id_token}'
cd /srv/school-os/iskola && docker compose pull
```

Let's Encrypttel `--tls acme-http --acme-email it@iskola.example`. A titkok **az első ellenőrzés előtt** kerüljenek a
helyükre (egy hiányzó titokfájl helyén a Docker könyvtárat hoz létre; ilyenkor `rm -r secrets/<név>`, és újra):

```bash
install -m 0640 -o root -g 33 fullchain.pem secrets/gateway_tls_cert    # Let's Encrypttel ez a kettő nem kell
install -m 0640 -o root -g 33 privkey.pem secrets/gateway_tls_key
read -rsp 'IdP kliens titka: ' s && printf %s "$s" | install -m 0640 -o root -g 33 /dev/stdin secrets/gateway_oidc_client_secret
read -rsp 'SMTP jelszó: ' s && printf %s "$s" | install -m 0640 -o root -g 33 /dev/stdin secrets/smtp_password; unset s
```

A `config.yaml`-ban (`nano config.yaml`): a `school` alatt az iskola adatai és a `hosts` alatt a hat név (a
teremellenőrzésé `room_inspection_kiosk`), a `digiszter.school_networks` az iskola kimenő címe, az `integrations.smtp` a
levélküldés, és minden más `integrations` blokk, amelyet nem használsz, `enabled: false`. A belépés sorait az `init`
már beírta. Utána:

```bash
sosctl /srv/school-os/iskola validate && sosctl /srv/school-os/iskola preflight
sosctl /srv/school-os/iskola install --admin-email admin@iskola.example --admin-name 'Minta Admin'
bash /srv/school-os/iskola/bundle/deploy/backup/setup.sh apply --compose /srv/school-os/iskola   # a napi mentés
d=/etc/systemd/system/school-os-backup-iskola.service.d
mkdir -p $d && printf '[Service]\nPrivateTmp=no\n' > $d/tmp.conf && systemctl daemon-reload
sosctl /srv/school-os/iskola install --admin-email admin@iskola.example --admin-name 'Minta Admin'
docker logout ghcr.io
```

Az első `install` elindítja a példányt és létrehozza az első admint, a napi mentés időzítőjére pedig `HIBA` sorral
jelez; a `setup.sh` felteszi (a `PrivateTmp=no` e kiadás időzítőjének hibáját kerüli meg), és a második `install` már
hiba nélkül végez. Egy másik `HIBA` sor a javítást is kiírja.

## Az első admin belépése

Csak az a fiók léphet be, amelyet az IdP-n lévő azonosítójához (`sub`) kötöttek; az e-mail-cím egyezése nem elég:

```bash
docker compose exec web php bin/identity.php list --unbound      # a fiók azonosítója az első oszlopban
docker compose exec web php bin/identity.php link --account=1 --subject=<a felhasználó sub-ja az IdP-n> --reason='első admin'
```

Utána `https://digiszter.iskola.example/`: az IdP belépő lapja, majd a School OS kezdőlapja. A többi munkatárs fiókját
és jogait az admin adja ki az Admin → Felhasználók lapon; a kötésük ugyanígy megy.

## Mentés és frissítés

`sosctl /srv/school-os/iskola status` mutatja, hogy minden fut-e, és mikor volt az utolsó mentés. A napi teljes mentés
a gépen marad (kézzel: `sosctl /srv/school-os/iskola backup create`, a lista: `backup list`), ezért egy másik helyre is
másold. Frissítéskor egy kézi mentés után a `.env` `DIGISZTER_IMAGE` sora az új kiadás image-ére kerül, utána
`docker pull` az új image-re, majd `sosctl … verify`, `sosctl … update plan --json` és a terv azonosítójával
`sosctl … update apply --plan <ID>`; a végén a `sosctl` is az új kiadásé.

## Testreszabás és fejlesztés

A School OS a mag módosítása nélkül bővíthető. Saját modul: [module-template](https://github.com/digiszter/module-template),
[module-api](https://github.com/digiszter/module-api), [module-testkit](https://github.com/digiszter/module-testkit).
Külső rendszer bekötése adapterrel: [adapter-template](https://github.com/digiszter/adapter-template),
[sos-adapter](https://github.com/digiszter/sos-adapter), kész adapterek (pl.
[Google Workspace-naptár](https://github.com/digiszter/adapter-google-workspace),
[UniFi WiFi](https://github.com/digiszter/adapter-unifi)). Amihez mind igazodik:
[integration-contract](https://github.com/digiszter/integration-contract).

## Biztonsági hibák bejelentése

Biztonsági hibát ne issue-ban jelents, hanem privátan, a GitHub „Report a vulnerability” űrlapján (GitHub-fiók kell
hozzá): https://github.com/digiszter/.github/security/advisories/new. Mit írj bele, és mikor válaszolunk:
https://github.com/digiszter/.github/blob/main/SECURITY.md.

## Forráskérés és licencek

A School OS image-ek `/usr/share/school-os/licenses/SOURCE-OFFER.md` fájljának írásbeli ajánlata szerint a GNU GPL vagy
LGPL alá tartozó komponensek teljes forrása egy issue-ban kérhető (GitHub-fiókkal):
https://github.com/digiszter/.github/issues/new. Add meg az image nevét, verzióját és digestjét; az issue nyilvános, ne
írj bele személyes adatot. A School OS licencei és a licencstruktúra nyilvános szövege:
https://github.com/digiszter/integration-contract/tree/main/school-os-license

## In English

School OS is a school administration system that a school runs on its own server. A trial instance lets a school try
it with a few staff members before production use; the `school-os` image is private during the pilot, and interested
schools can request access for a GitHub account. The install above (release `0.1.0-fast.2`) needs Linux x86_64, Docker
with Compose v2.35+, six host names with DNS and a certificate, and a confidential OIDC client with an end-session URL
(tested with Keycloak): pull by digest, extract `sosctl`, `init`, secrets and `config.yaml`, `install`, then bind the
first admin to their identity-provider subject. Extend it through the public module and adapter templates. Report
vulnerabilities privately (link above), never in an issue; source requests follow the image's `SOURCE-OFFER.md`.
