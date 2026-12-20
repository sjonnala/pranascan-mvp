# Expo Router Primer

## Why It Matters

Navigation in the mobile app is file-based. If you know Next.js routing, Expo Router is the closest mental model in this repo.

## Learn First

- Routes come from files in `mobile/app/`.
- `_layout.tsx` defines shared layout and navigator behavior.
- `useRouter`, `Redirect`, and `useLocalSearchParams` drive navigation and route params.

## Repo Examples

- [`../../../mobile/package.json`](../../../mobile/package.json) uses `expo-router/entry` as the app entrypoint.
- [`../../../mobile/app/_layout.tsx`](../../../mobile/app/_layout.tsx) creates the root `Stack`, loads fonts, wraps the app in providers, and hides native headers.
- [`../../../mobile/app/index.tsx`](../../../mobile/app/index.tsx) is the `/` route and branches into auth, consent, or home.
- [`../../../mobile/app/scan.tsx`](../../../mobile/app/scan.tsx) and [`../../../mobile/app/results.tsx`](../../../mobile/app/results.tsx) show route guards, redirects, and param parsing.

## First Pass

- Read `_layout.tsx` first, then `index.tsx`, then `scan.tsx`.
- Follow one navigation path such as `router.push('/scan')` from [`../../../mobile/src/screens/HomeScreen.tsx`](../../../mobile/src/screens/HomeScreen.tsx) into the matching route file.
- Treat the `app/` directory as navigation glue and `src/screens/` as the screen implementations.
