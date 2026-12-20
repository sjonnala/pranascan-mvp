# Keycloak Primer

## Why It Matters

Keycloak is the identity provider for local development and the source of the tokens that `service-core` validates.

## Learn First

- Realm: top-level tenant and issuer boundary.
- Client: the app that requests tokens.
- Protocol mappers: how claims such as audience get added to tokens.
- Redirect URIs and PKCE settings are part of client configuration, not app code alone.

## Repo Examples

- [`../../../keycloak/pranapulse-realm.json`](../../../keycloak/pranapulse-realm.json) is the most important Keycloak file in the repo. It defines the `pranapulse` realm, the `pranapulse-mobile` client, redirect URIs, PKCE, and the `pranapulse-core` audience mapper.
- [`../../../docker-compose.yml`](../../../docker-compose.yml) auto-imports that realm on startup with `start-dev --import-realm`.
- [`../../../service-core/src/main/resources/application.yml`](../../../service-core/src/main/resources/application.yml) points Spring Security at the Keycloak issuer and JWK set.
- [`../../setup/local-oidc-keycloak-setup.md`](../../setup/local-oidc-keycloak-setup.md) explains the same concepts in a local setup workflow.

## First Pass

- Start with `pranapulse-realm.json` and identify the realm name, client ID, redirect URIs, and audience mapper.
- Keep one simple rule in mind: if the token Keycloak issues does not contain what `service-core` expects, auth is broken even if the login screen succeeds.
- Use the setup doc when you need a manual understanding of what the realm import automates.
