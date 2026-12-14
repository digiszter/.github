# Belépés más OIDC-szolgáltatóval

A School OS bármely OpenID Connect-szolgáltatóval működik. Google Workspace-hez, Microsoft Entra ID-hoz és Keycloakhoz
külön leírás van: [google-workspace.md](google-workspace.md), [microsoft-entra-id.md](microsoft-entra-id.md),
[keycloak.md](keycloak.md).

## A kliens

A szolgáltatónál egy bizalmas (titokkal rendelkező) webes kliens kell:

- **Folyamat:** authorization code, PKCE-vel (S256).
- **Scope:** `openid email profile`.
- **Visszatérési címek:** az a lista, amelyet a `sosctl init` kiír, `https://<host>/oauth2/callback` alakban (az admin
  felület, a diákportál és a választott kioszkok hostjai).
- **A tokenben:** az `email` claim a felhasználó címével, és lehetőleg `email_verified: true`.

Az `init` ezt kéri: a szolgáltató kibocsátóját (issuer), a kliens azonosítóját és titkát. A kibocsátó az a cím, amelyhez
a `/.well-known/openid-configuration` hozzáfűzhető. Az `init` ezt a lapot elolvassa, és innen veszi a kijelentkezési
címet (`end_session_endpoint`), ha van.

## Ha a szolgáltató nem jelöli ellenőrzöttnek a címeket

Ha a tokenben nincs `email_verified`, a belépés megáll. Ha a címeket a szolgáltató adminja osztja ki (a felhasználó nem
írhatja át), az `init` kapcsolós formájában a `--trust-email-without-claim` engedi meg.
