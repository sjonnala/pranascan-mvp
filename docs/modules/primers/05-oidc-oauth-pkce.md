# OIDC And OAuth 2.0 PKCE Primer

## Why It Matters

The mobile app signs users in through a public-client Authorization Code flow with PKCE, and `service-core` only accepts JWTs from the configured issuer and audience.

## Learn First

- OIDC adds identity on top of OAuth 2.0.
- PKCE protects public clients that cannot safely keep a client secret.
- The high-level flow is: discovery, authorize, redirect back, exchange code, store tokens, call APIs with bearer token.
- Audience and issuer must match what the backend expects.

## Repo Examples

- [`../../../mobile/src/hooks/useOidcAuth.ts`](../../../mobile/src/hooks/useOidcAuth.ts) builds the auth request, uses PKCE, handles the redirect, exchanges the code, and refreshes tokens.
- [`../../../mobile/app.json`](../../../mobile/app.json) defines the OIDC issuer, client ID, audience, and custom URL scheme used in redirects.
- [`../../../service-core/src/main/java/com/pranapulse/core/infrastructure/security/SecurityConfig.java`](../../../service-core/src/main/java/com/pranapulse/core/infrastructure/security/SecurityConfig.java) configures JWT validation on the server side.
- [`../../setup/local-oidc-keycloak-setup.md`](../../setup/local-oidc-keycloak-setup.md) documents the local issuer, audience mapper, and redirect URI contract.

## First Pass

- Read `useOidcAuth.ts` once only for flow, not for implementation details.
- Match the mobile config values in `app.json` with the server values in [`../../../service-core/src/main/resources/application.yml`](../../../service-core/src/main/resources/application.yml).
- If login works but API calls fail, suspect issuer, audience, redirect URI, or token freshness before anything else.
