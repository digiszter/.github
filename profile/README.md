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
- **Docker** Engine és Compose v2.35+, a Docker [saját csomagtárából](https://docs.docker.com/engine/install/ubuntu/) (az Ubuntué régebbi).
- **Hat hostnév** a gép címére mutató DNS-rekorddal: `digiszter.iskola.example` (admin felület), `diak.…`, `szulo.…`,
  `hibabejelento.…`, `helyettesites.…`, `teremellenorzes.…`; és egy tanúsítvány mind a hatra, vagy Let's Encrypt (ehhez
  a 80-as port kívülről elérhető).
- Egy Google Workspace OAuth-kliens (lent), egy SMTP-fiók a levélküldéshez, és **egy szabad
  privát /24** a belső hálónak (pl. `10.77.0.0/24`), amelyet a gép (`ip route`) és más Docker-háló
  (`docker network ls`) nem használ.

## A belépés (Google Workspace)

A példány előtt egy gateway áll (Traefik és OAuth2 Proxy): ez kezeli a HTTPS-t és a belépést az iskola fiókjaival;
jelszót a School OS nem tárol. A Google Cloud Console-ban, az iskola Workspace-szervezetében:

1. Egy projekt, benne az OAuth hozzájárulási képernyő **Internal** típussal (így csak az iskola fiókjai léphetnek be).
2. Egy „Web application” típusú OAuth-kliens, átirányítási címekkel a `digiszter.`, a `diak.`, a `hibabejelento.` és a
   `teremellenorzes.` hostra: `https://digiszter.iskola.example/oauth2/callback` és így tovább.
3. A kliens azonosítója és titka kell a telepítéshez; a kibocsátó (issuer) `https://accounts.google.com`.

A telepítő egy `{id_token}`-es kijelentkezési címet is kér. A Google-nak ilyen nincs, ezért lent a Google tokenvisszavonó
címe áll: kilépéskor a School OS-ből és a gatewayből is kilép a felhasználó, a böngészőben a Google-fiókja belépve
marad. Más OIDC-szolgáltatónál (pl. Keycloak) a saját issuere és end-session címe kerül a helyükre.

## Telepítés

Minden parancs rootként fut (`sudo -i`). Az image a digestje szerint jön; a `sosctl` telepítő is belőle:

```bash
image=ghcr.io/sitya/school-os:0.1.0-fast.2@sha256:9d9afba8522ba41069040bb24d0e7b78c817f1a0763799a6cc2752e041b99c9d
docker login ghcr.io        # a hozzáférést kapott GitHub-fiók, egy read:packages jogú (classic) tokennel
docker pull "$image"
docker run --rm "$image" sosctl-export "$image" > /usr/local/bin/sosctl && chmod 0755 /usr/local/bin/sosctl

sosctl /srv/school-os/iskola init --name iskola --channel fast \
    --gateway reference --gateway-subnet 10.77.0.0/24 --tls certificate \
    --oidc-issuer https://accounts.google.com --oidc-client-id <a kliens azonosítója> \
    --oidc-logout-url 'https://oauth2.googleapis.com/revoke?token={id_token}'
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

Az első `install` elindítja a példányt és létrehozza az első admint; a hiányzó mentésidőzítőre `HIBA` sorral jelez. A
`setup.sh` felteszi (a `PrivateTmp=no` e kiadás időzítőhibáját kerüli meg), és a második `install` már hibátlan.

## Az első admin belépése

Csak az a fiók léphet be, amelyet a Google-azonosítójához (`sub`) kötöttek; az e-mail-cím egyezése nem elég. Az admin
először megnyitja a `https://digiszter.iskola.example/` címet, és belép a Google-fiókjával; a School OS ezt még
elutasítja, de a naplóba írja a Google-azonosítóját (`subject`) és a fiók számát (`felhasznaloid`). Utána a gépen:

```bash
docker compose exec web sh -c 'grep -h subject /var/www/digiszter_etc/naplok/security-*.jsonl | tail -1'
docker compose exec web php bin/identity.php link --account=<felhasznaloid> --subject=<subject> --reason='első admin'
```

Ezután a belépés sikerül. A többi munkatárs fiókját és jogait az admin adja ki az Admin → Felhasználók lapon, a
kötésük ugyanígy megy.

## Mentés és frissítés

`sosctl /srv/school-os/iskola status` mutatja, hogy minden fut-e, és mikor volt az utolsó mentés. A napi teljes mentés
a gépen marad (kézzel: `sosctl /srv/school-os/iskola backup create`, a lista: `backup list`), ezért egy másik helyre is
másold. Frissítéskor egy kézi mentés után a `.env` `DIGISZTER_IMAGE` sora az új kiadás image-ére kerül, utána
`docker pull` az új image-re, majd `sosctl … verify`, `sosctl … update plan --json` és a terv azonosítójával
`sosctl … update apply --plan <ID>`; a végén a `sosctl` is az új kiadásé.

## Testreszabás és fejlesztés

A School OS a mag módosítása nélkül bővíthető: saját modul a [module-template](https://github.com/digiszter/module-template),
a [module-api](https://github.com/digiszter/module-api) és a [module-testkit](https://github.com/digiszter/module-testkit)
alapján, külső rendszer adapterrel az [adapter-template](https://github.com/digiszter/adapter-template) és a
[sos-adapter](https://github.com/digiszter/sos-adapter) alapján (kész példák: [Google Workspace-naptár](https://github.com/digiszter/adapter-google-workspace),
[UniFi WiFi](https://github.com/digiszter/adapter-unifi)); a közös szerződés: [integration-contract](https://github.com/digiszter/integration-contract).

## Biztonsági hibák, forráskérés, licencek

Biztonsági hibát ne issue-ban jelents, hanem privátan, a GitHub „Report a vulnerability” űrlapján (GitHub-fiók kell
hozzá): https://github.com/digiszter/.github/security/advisories/new; a részletek és a határidők:
https://github.com/digiszter/.github/blob/main/SECURITY.md.

A School OS image-ek `/usr/share/school-os/licenses/SOURCE-OFFER.md` fájljának írásbeli ajánlata szerint a GNU GPL vagy
LGPL alá tartozó komponensek teljes forrása egy issue-ban kérhető (GitHub-fiókkal): https://github.com/digiszter/.github/issues/new.
Add meg az image nevét, verzióját és digestjét; az issue nyilvános, ne írj bele személyes adatot. A licencek nyilvános
szövege: https://github.com/digiszter/integration-contract/tree/main/school-os-license

## In English

School OS is a school administration system that a school runs on its own server. A trial instance lets a school try
it with a few staff members before production use; the `school-os` image is private during the pilot, and interested
schools can request access for a GitHub account. The install above (release `0.1.0-fast.2`) needs Linux x86_64, Docker
with Compose v2.35+, six host names with DNS and a certificate, and an Internal Google Workspace OAuth client: pull by
digest, extract `sosctl`, `init`, secrets and `config.yaml`, `install`, then bind the first admin to their Google
subject. Extend it through the public module and adapter templates. Report vulnerabilities privately (link above),
never in an issue; source requests follow the image's `SOURCE-OFFER.md`.
