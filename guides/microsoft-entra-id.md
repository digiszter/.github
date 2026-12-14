# Belépés Microsoft 365 (Entra ID) fiókkal

Ez a lap azt írja le, mit kell a Microsoft oldalán beállítani, hogy a munkatársak és a diákok az iskolai Microsoft
365-fiókjukkal lépjenek be a School OS-be. A beállításhoz az iskola Entra ID-adminja (Application Administrator vagy
Global Administrator) kell. Kb. 15 perc.

> Ezt a leírást a Microsoft dokumentációja alapján írtuk, valódi iskolai tenanttal még nem jártuk végig. Ha valami
> máshogy néz ki, jelezd egy issue-ban: https://github.com/digiszter/.github/issues/new

## 1. Az alkalmazás

1. Nyisd meg a https://entra.microsoft.com lapot az admin fiókkal.
2. **Entra ID → App registrations → New registration.**
3. **Name:** `School OS`.
4. **Supported account types:** *Accounts in this organizational directory only* (egyetlen tenant).
5. **Redirect URI:** platform **Web**, és az első cím abból a listából, amelyet a `sosctl init` kiír, például
   `https://admin.iskola.example/oauth2/callback`. **Register.**
6. Az **Overview** lapon két érték kell az `init`-nek: **Application (client) ID** és **Directory (tenant) ID**.

## 2. A többi visszatérési cím

**Authentication → Web → Add URI:** az `init` listájának többi sora, például
`https://diak.iskola.example/oauth2/callback`. **Save.** A szülői portál nincs köztük: ott a szülők e-mailben kapott
kóddal lépnek be.

## 3. A titok

1. **Certificates & secrets → Client secrets → New client secret.** Leírás: `School OS`, lejárat: 24 hónap.
2. Másold ki a **Value** oszlop értékét (nem a *Secret ID*-t). Ez csak most látszik, az `init` ezt kéri.
3. Írd fel a lejárat napját. Előtte új titkot kell készíteni, és a gépen kicserélni:
   `/srv/school-os/iskola/secrets/gateway_oidc_client_secret`.

## 4. Az e-mail-cím a tokenben

**Token configuration → Add optional claim → ID → `email` → Add.** Ha a felület a Microsoft Graph `email` jogát is kéri,
fogadd el. A School OS e-mail-cím alapján ismeri fel a felhasználót.

Az `init` a többit tudja: a kibocsátót a tenant azonosítójából írja be, a kijelentkezési címet a Microsofttól kérdezi le.
Mivel a Microsoft nem jelöli ellenőrzöttnek a címeket, az `init` beállítja, hogy a tenant címeit elfogadja.

## 5. Ki léphet be (választható)

Alapból a tenant minden felhasználója beléphet. Ha csak bizonyos csoportoknak szabad: **Enterprise applications →
School OS → Properties → Assignment required: Yes**, utána **Users and groups → Add user/group**.

## 6. A levélküldés

A School OS egy iskolai postafiókkal küld levelet (értesítők, a szülők belépési kódjai). Javasolt egy külön fiók,
például `noreply@iskola.example`, licenccel vagy megosztott postafiókként jelszóval.

1. A fióknál engedélyezd az SMTP AUTH-ot: **Microsoft 365 admin center → Users → Active users → a fiók → Mail → Manage
   email apps → Authenticated SMTP**. Ha a tenantban ki van kapcsolva (**Exchange admin center → Settings → Mail flow**),
   ott is engedélyezni kell, vagy csak erre a fiókra:

   ```powershell
   Set-CASMailbox -Identity noreply@iskola.example -SmtpClientAuthenticationDisabled $false
   ```

2. Az `init` alapértéke: `smtp.office365.com`, 587-es port, a fiók címe és jelszava.

A Microsoft a jelszavas SMTP AUTH-ot 2026 végétől alapból kikapcsolja, a végleges megszüntetés dátumát később
közli. Ha a tenantban a Security defaults be van kapcsolva, a jelszavas SMTP nem működik. Ilyenkor más SMTP-szolgáltató
kell (például az iskola tárhelyszolgáltatójáé).

## Ha nem sikerül a belépés

- **`AADSTS50011` (redirect URI mismatch):** a böngésző címsorában látszó host nincs a 2. lépés listájában.
- **`AADSTS7000215` (invalid client secret):** a *Secret ID*-t másoltad a *Value* helyett, vagy lejárt a titok.
- **Belépés után „nincs fiókod”:** a cím nem a munkatársi domainen van, a 4. lépés `email` claimje hiányzik, vagy a
  `config.yaml`-ban nincs `identity.provisioning: domain`.
