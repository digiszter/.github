# Biztonsági szabályzat / Security policy

## Mire vonatkozik

A School OS iskolai adminisztrációs rendszer minden részére: a magra és az image-eire (`school-os`, és a nyilvános
fejlesztői image, `school-os-dev`), valamint a `digiszter` szervezet nyilvános komponenseire (a modul-API, a
tesztkészlet, az integrációs szerződés, a sablonok és az adapterek).

## Hova jelents

Biztonsági hibát **soha ne** nyilvános issue-ban, pull requestben vagy vitában jelents. A bejelentés a GitHub privát
sérülékenység-bejelentésével megy („Report a vulnerability”): csak a karbantartók és a bejelentő látják. GitHub-fiók
kell hozzá.

- **A School OS mag vagy image-ei** hibája (a mag forrásrepója nem nyilvános), vagy ha nem tudod, melyik részé:
  https://github.com/digiszter/.github/security/advisories/new
- **Egy nyilvános komponens** hibája: az adott repó Security fülén a „Report a vulnerability” gomb, közvetlenül
  `https://github.com/digiszter/<repó>/security/advisories/new` (például
  https://github.com/digiszter/module-api/security/advisories/new).

## Mit írj bele

- Az érintett részt és verziót: image-nél a nevét, a verzióját (`org.opencontainers.image.version`) és a digestjét
  (`sha256:…`); csomagnál a nevét és a verzióját; repónál a commitot.
- Mi a hiba, és mit tesz lehetővé (például jogosulatlan hozzáférés, adatszivárgás, kódfuttatás).
- A lépéseket, amelyekkel előjön; ha van, egy minimális bizonyító példát.
- Személyes adatot ne. A School OS tanulók, szülők és dolgozók adatait kezeli: ha a vizsgálat közben valós adatot
  láttál, ne másold be, csak írd le, milyen adat volt elérhető.

Csak a saját példányodon vizsgálódj (például a fejlesztői image-en, a mintaiskola adataival). Egy iskola éles
rendszerét ne támadd, ne terheld és ne próbáld ki rajta a hibát.

## Mennyi idő alatt

A School OS-t egy kis, önkéntes csapat tartja karban; a határidők munkanapban értendők.

| Lépés | Határidő |
|---|---|
| A bejelentés visszaigazolása | 5 munkanapon belül |
| Első értékelés: valódi hiba-e, mennyire súlyos, mi a terv | 10 munkanapon belül |
| Javított kiadás kritikus vagy magas súlyosságú hibára | a lehető leghamarabb, legfeljebb 30 napon belül |
| Javított kiadás közepes vagy alacsony súlyosságú hibára | legfeljebb 90 napon belül |

A javításig legalább kéthetente a bejelentésben (a privát advisoryban) jelezzük, hol tart. A hiba nyilvánosságra
hozatala összehangolt: a javított kiadás után GitHub Security Advisoryt adunk ki (ha indokolt, CVE-azonosítóval), és
ha a bejelentő kéri, név szerint megköszönjük. Kérjük, addig ne hozd nyilvánosságra, legfeljebb 90 napig a
bejelentéstől; ezt közösen meghosszabbíthatjuk, ha a javítás tovább tart.

## Támogatott verziók

Biztonsági javítást a legutóbbi kiadás kap: a School OS-nél csatornánként (fast és stable) a legutóbbi, egy
komponensnél a legutóbbi kiadott verzió. Régebbi verzió a javított kiadásra frissítéssel kapja meg a javítást.

## Jóhiszemű kutatás

Az e szabályzat szerint végzett, jóhiszemű vizsgálatot és bejelentést a School OS jogtulajdonosa nem tekinti
visszaélésnek, és nem tesz miatta jogi lépést. Ez a jogtulajdonos saját jogaira vonatkozik; egy iskola vagy más
üzemeltető rendszerére nem ad engedélyt.

---

## Security policy (English)

**Scope.** Every part of School OS, a school administration system: its core and images (`school-os` and the public
development image `school-os-dev`), and the public components of the `digiszter` organisation (the module API, the
test kit, the integration contract, the templates and the adapters).

**Where to report.** Never in a public issue, pull request or discussion. Use GitHub's private vulnerability reporting
("Report a vulnerability"), visible only to the maintainers and to you; it needs a GitHub account.

- The School OS core or its images (the core's source repository is not public), or when you are unsure which part:
  https://github.com/digiszter/.github/security/advisories/new
- A public component: "Report a vulnerability" on that repository's Security tab,
  `https://github.com/digiszter/<repository>/security/advisories/new`.

**What to include.** The affected part and version (for an image its name, `org.opencontainers.image.version` and
digest; for a package its name and version; for a repository the commit), what the flaw allows, the steps to reproduce
it and, if you have one, a minimal proof of concept. No personal data: School OS handles data of students, parents and
staff; if you saw real data, describe what was reachable instead of copying it. Test only on your own instance (for
example the development image with the sample school), never on a school's production system.

**Timelines** (working days; School OS is maintained by a small volunteer team): acknowledgement within 5 working
days; first assessment (is it a vulnerability, how severe, what is the plan) within 10 working days; a fixed release
for a critical or high severity issue as soon as possible and within 30 days, for a medium or low one within 90 days.
Until the fix we post an update in the private advisory at least every two weeks. Disclosure is coordinated: after the
fixed release we publish a GitHub Security Advisory (with a CVE id where warranted) and credit the reporter if they
wish. Please keep the issue private until then, for at most 90 days from the report unless we agree on more time.

**Supported versions.** The latest release receives security fixes: for School OS the latest release of each channel
(fast and stable), for a component its latest released version. Older versions get the fix by updating.

**Good-faith research.** The School OS rights holder does not treat good-faith research and reporting under this
policy as misuse and takes no legal action over it. This covers the rights holder's own rights only; it grants no
permission over a system run by a school or another operator.

The Hungarian text above governs.
