# Üzemeltetés

A telepítés utáni teendők: állapot, frissítés, modulok, mentés és visszaállítás. A példák a
`/srv/school-os/iskola` könyvtárat használják, minden parancs rootként fut (`sudo -i`). A telepítés a
[szervezet nyitólapján](https://github.com/digiszter) van.

## Állapot

```bash
sosctl /srv/school-os/iskola status
```

Megmutatja, hogy fut-e minden, mikor volt az utolsó sikeres mentés, és mikor jön a következő. A 0-s kilépési kód azt
jelenti, hogy rendben van.

## Frissítés

Az új kiadás sora a nyitólap „Telepítés” részében van, a változásai a
[releases](https://github.com/digiszter/.github/tree/main/releases) mappában. A
`sosctl /srv/school-os/iskola update check --online` is szól, ha van újabb.

```bash
image=ghcr.io/digiszter/school-os:<verzió>@sha256:<digest>        # a nyitólap sora
sosctl /srv/school-os/iskola backup create
sed -i "s|^DIGISZTER_IMAGE=.*|DIGISZTER_IMAGE=$image|" /srv/school-os/iskola/.env
docker pull "$image"
sosctl /srv/school-os/iskola verify
sosctl /srv/school-os/iskola update plan
sosctl /srv/school-os/iskola update apply --plan <a terv azonosítója>
```

A `verify` ellenőrzi az új kiadás aláírását. Az `update plan` utolsó sora a terv azonosítója. Az `apply` előbb
mentést készít, leállítja a régi konténereket, lefuttatja a változásokat, és elindítja az újakat. A végén a `sosctl`
maga is az új kiadásé lesz.

Ha az `apply` hibával áll meg, a `sosctl /srv/school-os/iskola update rollback` megmondja, hol tart. Az adatbázis
átalakítása előtt visszavonja a frissítést, és a régi kiadás fut tovább. Utána a hiba javítása után az
`update resume` folytatja.

## Modulok

Egy modul a tárolójából, ezen a gépen kerül a példány mellé. Saját image-et építeni nem kell. Példa a nyilvános
[UniFi WiFi-adapterrel](https://github.com/digiszter/adapter-unifi):

```bash
sosctl /srv/school-os/iskola module add digiszter/adapter-unifi --repository https://github.com/digiszter/adapter-unifi.git
```

1. A `config.yaml` `modules:` része alá kerül a modul beállításblokkja, a modul leírása szerint, egyelőre kikapcsolva
   (`unifi_network: {enabled: false}`).
2. `sosctl /srv/school-os/iskola update plan`, utána `update apply --plan <azonosító>`: a példány a modullal indul újra.
3. A blokkban `enabled: true` és a modul többi beállítása, majd:

   ```bash
   sosctl /srv/school-os/iskola validate
   cd /srv/school-os/iskola && docker compose up -d --force-recreate web scheduler
   ```

A `module list` a felvett modulokat mutatja, a `module update` a legújabb illő verzióra emel, a `module remove` levesz
egyet (előtte `enabled: false`). Mindhárom után `update plan` és `update apply` kell.

**Egy modul titka** (például egy adapter API-kulcsa). A `config.yaml`-ban a `{secret: <név>}` hivatkozás a
`secrets/<név>` fájlt olvassa, ezt egy `compose.override.yaml` adja a konténereknek:

```bash
cd /srv/school-os/iskola
printf '%s\n' '<a kulcs>' > secrets/unifi_api_key
chown root:www-data secrets/unifi_api_key && chmod 640 secrets/unifi_api_key
cat > compose.override.yaml <<'EOF'
services:
  web:
    secrets: [unifi_api_key]
  scheduler:
    secrets: [unifi_api_key]
  backup:
    secrets: [unifi_api_key]
secrets:
  unifi_api_key:
    file: ./secrets/unifi_api_key
EOF
```

A `.env` `COMPOSE_FILE` sorának végére `:compose.override.yaml` kerül, utána `validate` és a konténerek újraindítása,
mint fent. A mentés és a visszaállítás a kulcsot és a fájlt is viszi.

**Privát modul.** Egy olvasási kulcs (GitHubon deploy key) a modul tárolójához: a titkos fele
`/srv/school-os/iskola/access/ssh/<gazda>/<név>` (`chmod 600`), a nyilvánosat a tároló gazdája veszi fel, írási jog
nélkül. Az `access` könyvtár csak a rooté lehet (`chmod 700`). A modul ekkor SSH-címmel kerül fel:
`--repository git@github.com:<gazda>/<név>.git`. Más SSH-tárolónál (például egy saját GitLabnál) a gép kulcsa is kell:
`ssh-keyscan <gép> >> /srv/school-os/iskola/access/known_hosts`.

## Mentés

A napi teljes mentés éjjel készül, és a gépen marad. Kézi mentés és a meglévők:

```bash
sosctl /srv/school-os/iskola backup create
sosctl /srv/school-os/iskola backup list
```

### Másolat egy másik helyre

Egy gép elvesztése ellen a mentés titkosított másolata egy másik helyre is kell: egy csatolt NAS-könyvtárba, vagy
rclone-nal Google Drive-ra, S3-ba, SFTP-re. Az eszköz a telepítéssel a gépre került
(`/srv/school-os/iskola/bundle/tools/offsite-backup`).

1. `apt install age` (rclone-célhoz `rclone` is).
2. **Kulcs, nem a szerveren:** a saját gépeden `age-keygen -o mentes-kulcs.txt`. Ezt elzárva, legalább két helyen
   őrzöd: nélküle a másolat nem fejthető vissza. A szerverre csak a nyilvános sora kerül:
   `age-keygen -y mentes-kulcs.txt`, a `/etc/offsite-backup/recipients.txt`-be.
3. `/etc/offsite-backup/full.conf`, `chmod 600`. Egy csatolt könyvtárba:

   ```ini
   OFFSITE_JOB=full
   OFFSITE_LABEL=iskola
   OFFSITE_SOURCE_DIR=/var/lib/docker/volumes/iskola_backup/_data/teljes
   OFFSITE_SOURCE_GLOB='sos-backup-*.tar.zst'
   OFFSITE_TARGET=dir
   OFFSITE_DIR=/mnt/mentes/iskola/full
   OFFSITE_AGE_RECIPIENTS=/etc/offsite-backup/recipients.txt
   OFFSITE_HOLD_PINS=1
   ```

   rclone-célnál `OFFSITE_TARGET=rclone`, `OFFSITE_RCLONE_CONFIG` és `OFFSITE_RCLONE_REMOTE`; minták:
   `bundle/tools/offsite-backup/examples/full.conf.example` és `rclone.conf.example`.
4. **Ritkítás:** `/etc/offsite-backup/full-prune.conf`, `chmod 600`; enélkül a célhely megtelik. A legutóbbi 14 nap és
   8 hét mentése marad, a védett (`backup pin`) mentés is:

   ```ini
   OFFSITE_JOB=full-prune
   OFFSITE_LABEL=iskola
   OFFSITE_TARGET=dir
   OFFSITE_DIR=/mnt/mentes/iskola/full
   OFFSITE_KEEP_DAILY=14
   OFFSITE_KEEP_WEEKLY=8
   OFFSITE_HOLD_RELEASED_DAYS=30
   OFFSITE_HOLD_DIR=/var/lib/docker/volumes/iskola_backup/_data/teljes
   ```

5. **A visszaállításhoz** egy `check.conf` kell: a `full.conf` az `OFFSITE_SOURCE_*` és az `OFFSITE_HOLD_PINS` sorok
   nélkül (rclone-célnál az `rclone.conf` és a hitelesítő fájl is). Ezeket a kulcs mellett őrzöd, mert a géppel együtt
   elvesznek.
6. Bekapcsolás:

   ```bash
   bash /srv/school-os/iskola/bundle/deploy/backup/setup.sh apply --compose /srv/school-os/iskola \
       --offsite-config /etc/offsite-backup/full.conf --first-backup
   ```

   Felteszi az eszközt (`/usr/local/bin/offsite-backup`) és a három időzítőt (napi kivitel, ellenőrzés és ritkítás),
   kiviszi a legújabb mentést, és kint is ellenőrzi. Egy második futás semmit nem ír. Az állapotát a `status` is
   mutatja.

## Visszaállítás

**Ugyanazon a gépen**, a gép egyik mentéséből (a nevét a `backup list` mutatja):

```bash
sosctl /srv/school-os/iskola restore <mentés>
```

Előbb mentést készít a mostani állapotról, megerősítést kér, majd a példányt a mentés állapotára állítja, a mentés
kiadásával és moduljaival.

**Egy új gépen**, a másik helyen lévő másolatból. Kell hozzá Docker, age, a célhely (a csatolt könyvtár vagy az
rclone), a kulcs és a `check.conf`. A `sosctl` és az eszköz a nyitólap image-éből jön:

```bash
image=ghcr.io/digiszter/school-os:<verzió>@sha256:<digest>        # a nyitólap sora
docker pull "$image"
docker run --rm "$image" sosctl-export "$image" > /usr/local/bin/sosctl && chmod 0755 /usr/local/bin/sosctl
docker run --rm --entrypoint cat "$image" /usr/share/school-os/sosctl/tools/offsite-backup/offsite-backup.sh \
    | install -m 0755 /dev/stdin /usr/local/bin/offsite-backup
offsite-backup --config check.conf list
offsite-backup --config check.conf restore <mentés>.tar.zst --identity mentes-kulcs.txt --output /root/<mentés>.tar.zst
sosctl /srv/school-os/iskola restore /root/<mentés>.tar.zst
```

Ha a mentés egy másik kiadásé, a `restore` semmit nem változtat, és kiírja azt a két parancsot, amely a mentés
kiadásának `sosctl`-jét teszi fel; utána ugyanez a `restore` újra. Egy privát modulhoz a hozzáférést előbb a gépre kell
tenni (fent, „Privát modul”). Végül az új gépen a másolat beállítása (fent, 1–6.) újra kell: a 6. lépés a napi mentés időzítőjét is visszateszi.
