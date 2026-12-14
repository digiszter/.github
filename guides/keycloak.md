# Belépés Keycloakkal

Ez a lap azt írja le, mit kell a Keycloakban beállítani, hogy a munkatársak és a diákok egy Keycloak-realm fiókjával
lépjenek be a School OS-be. Kb. 10 perc. A lépések Keycloak 26-tal kipróbáltak.

## 1. A realm

Használd az iskola meglévő realmjét, vagy hozz létre egyet (**Create realm**, például `iskola`). A School OS-nek a
realm címe kell: `https://login.iskola.example/realms/iskola`. Az `init` a Keycloak címét és a realm nevét kérdezi.

## 2. A kliens

1. **Clients → Create client.**
2. **Client type:** OpenID Connect. **Client ID:** `school-os`. **Next.**
3. **Client authentication:** On. **Authentication flow:** csak a **Standard flow** maradjon bejelölve. **Next.**
4. **Valid redirect URIs:** az a lista, amelyet a `sosctl init` kiír, soronként egy, például:

   ```text
   https://admin.iskola.example/oauth2/callback
   https://diak.iskola.example/oauth2/callback
   ```

   **Valid post logout redirect URIs:** `+` (ugyanazok a hostok). **Save.**
5. **Advanced → Advanced settings → Proof Key for Code Exchange Code Challenge Method:** S256. **Save.**
6. **Credentials** fül: a **Client Secret** értéke. Az `init` a kliens azonosítóját (`school-os`) és ezt kéri.

Az `init` a kijelentkezési címet a Keycloaktól kérdezi le.

## 3. A felhasználók

A School OS e-mail-cím alapján ismeri fel a felhasználót. Minden fióknál legyen kitöltve az **Email**, és legyen
bekapcsolva az **Email verified**. Egy LDAP- vagy Active Directory-szinkronnál a mapper töltse ki az e-mail-címet, és a
realm (vagy a mapper) jelölje ellenőrzöttnek.

## 4. HTTPS

A Keycloak HTTPS-en legyen elérhető. Sima HTTP-n a `preflight` figyelmeztet, és élesben ezt nem szabad használni.

## Ha nem sikerül a belépés

- **„Invalid parameter: redirect_uri”:** a böngésző címsorában látszó host nincs a 2. lépés listájában.
- **„Invalid client credentials”:** a titok nem egyezik a **Credentials** fül értékével.
- **Belépés után „nincs fiókod”:** a fióknak nincs e-mail-címe, nem ellenőrzött, vagy a cím nem a munkatársi domainen
  van.
