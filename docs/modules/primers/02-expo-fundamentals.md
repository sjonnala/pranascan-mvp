# Expo Fundamentals Primer

## Why It Matters

Expo is the mobile framework wrapper that gives this app its runtime, config model, plugin system, and build workflow.

## Learn First

- The difference between `expo start`, `expo run:ios`, and EAS cloud builds.
- What lives in `app.json`, what lives in `eas.json`, and what comes from package scripts.
- How Expo plugins bridge JavaScript dependencies into native iOS and Android projects.

## Repo Examples

- [`../../../mobile/package.json`](../../../mobile/package.json) sets `expo-router/entry` as the app entrypoint and defines the usual `start`, `ios`, and `android` scripts.
- [`../../../mobile/app.json`](../../../mobile/app.json) declares the app name, scheme, bundle identifiers, permissions, and Expo plugins for Vision Camera, secure storage, web browser, and router support.
- [`../../../mobile/eas.json`](../../../mobile/eas.json) defines build profiles for development clients, simulator builds, preview builds, and production.
- [`../../../mobile/ios/Podfile`](../../../mobile/ios/Podfile) exists because Expo's config and plugins have already generated and aligned the native iOS project.

## First Pass

- Read `mobile/package.json`, `mobile/app.json`, and `mobile/eas.json` in that order.
- Map each Expo plugin in `app.json` to a matching dependency in `package.json`.
- Keep the mental model simple: Expo owns the app shell and native integration layer, while your screens and hooks live in `src/` and `app/`.
