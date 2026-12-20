# expo-auth-session And expo-secure-store Primer

## Why It Matters

These two libraries are the mobile-side implementation of the login flow: `expo-auth-session` handles the browser-based OIDC handshake, and `expo-secure-store` persists tokens safely on the device.

## Learn First

- `expo-auth-session` covers discovery, auth requests, redirect handling, code exchange, and token refresh.
- `expo-secure-store` is for sensitive values such as access and refresh tokens.
- You should keep the responsibilities separate: auth flow logic in hooks, persistence in a dedicated storage helper.

## Repo Examples

- [`../../../mobile/src/hooks/useOidcAuth.ts`](../../../mobile/src/hooks/useOidcAuth.ts) is the main flow: discovery, redirect URI creation, PKCE auth request, code exchange, and refresh handling.
- [`../../../mobile/src/auth/coreAuthSession.ts`](../../../mobile/src/auth/coreAuthSession.ts) stores and restores the session and user profile through `SecureStore`.
- [`../../../mobile/src/api/client.ts`](../../../mobile/src/api/client.ts) consumes the access token and retries requests after a silent refresh.
- [`../../../mobile/src/screens/AuthScreen.tsx`](../../../mobile/src/screens/AuthScreen.tsx) is the UI surface that triggers the hook-driven auth flow.

## First Pass

- Read `useOidcAuth.ts` first, then `coreAuthSession.ts`.
- Notice how `SecureStore` is only used in one focused helper module, which keeps token storage from leaking across the app.
- If sign-in succeeds but sessions do not survive app restarts, inspect the `coreAuthSession.ts` path before touching the UI.
