# Belépés Google Workspace-fiókkal

Ez a lap azt írja le, mit kell a Google oldalán beállítani, hogy a munkatársak és a diákok az iskolai Google-fiókjukkal
lépjenek be a School OS-be. A beállításhoz az iskola Google Workspace-adminja kell. Kb. 15 perc.

> Ezt a leírást a Google dokumentációja alapján írtuk, valódi iskolai fiókkal még nem jártuk végig. Ha valami máshogy
> néz ki, jelezd egy issue-ban: https://github.com/digiszter/.github/issues/new

## 1. Projekt

1. Nyisd meg a https://console.cloud.google.com lapot az iskolai admin fiókkal.
2. Fent a projektválasztóban **New project**. Név: `School OS`, a szervezet az iskola domainje. **Create**.

## 2. A belépési képernyő

1. Bal oldalt **APIs & Services → OAuth consent screen** (újabb felületen: **Google Auth Platform**). **Get started**.
2. **App name:** az iskola neve és `School OS`. **User support email:** az admin címe.
3. **Audience:** **Internal**. Így csak az iskola domainjének fiókjai léphetnek be, és a Google nem kér ellenőrzést.
4. **Contact information:** az admin címe. Elfogadod a feltételeket, **Create**.

## 3. A kliens

1. **Clients → Create client** (régebbi felületen: **Credentials → Create credentials → OAuth client ID**).
2. **Application type:** Web application. **Name:** `School OS`.
3. **Authorized redirect URIs:** az a lista, amelyet a `sosctl init` kiír, soronként egy, például:

   ```text
   https://admin.iskola.example/oauth2/callback
   https://diak.iskola.example/oauth2/callback
   ```

   A szülői portál nincs köztük: ott a szülők e-mailben kapott kóddal lépnek be.
4. **Create**. A felugró ablakból másold ki a **Client ID**-t és a **Client secret**-et. Az `init` ezt a kettőt kéri.
   A titkot később is látod a kliens lapján, de csak itt egyben.

Az `init` a többit tudja: a Google kibocsátója `https://accounts.google.com`, kijelentkezési cím nincs.

## 4. Diákok másik domainen

Ha a diákok címe más domainen van (például `diak.iskola.example`), az is ugyanabban a Workspace-ben legyen. Az `init`
külön kérdezi a diákok domainjét.

## 5. A levélküldés

A School OS egy iskolai fiókkal küld levelet (értesítők, a szülők belépési kódjai). Javasolt egy külön fiók, például
`noreply@iskola.example`.

1. Ennél a fióknál kapcsold be a kétlépcsős azonosítást: https://myaccount.google.com/signinoptions/two-step-verification
2. Készíts alkalmazásjelszót: https://myaccount.google.com/apppasswords (név: `School OS`). A 16 betűs jelszót az `init`
   a levelezésnél kéri, szóközök nélkül.
3. Az `init` alapértéke: `smtp.gmail.com`, 587-es port. Ezen nem kell változtatni.

Ha az admin konzolban az alkalmazásjelszó le van tiltva, a másik út az SMTP-relay (**Apps → Google Workspace → Gmail →
Routing → SMTP relay service**), a gép kimenő IP-címére engedélyezve, `smtp-relay.gmail.com` szerverrel.

## Ha nem sikerül a belépés

- **`redirect_uri_mismatch`:** a böngésző címsorában látszó host nincs a 3. lépés listájában. Add hozzá pontosan,
  `https://`-sel és `/oauth2/callback` végződéssel.
- **„Ez az alkalmazás csak a szervezeten belüli felhasználóknak érhető el”:** nem iskolai fiókkal léptél be.
- **Belépés után „nincs fiókod”:** a cím nem a munkatársi domainen van, vagy a `config.yaml`-ban nincs
  `identity.provisioning: domain`.
