# React Native Basics Primer

## Why It Matters

PranaScan's mobile app is a React Native app under `mobile/`, so every screen you touch is built from native primitives instead of HTML.

## Learn First

- Core primitives: `View`, `Text`, `TouchableOpacity`, `TextInput`, `ActivityIndicator`.
- Layout with Flexbox and styling with `StyleSheet.create`.
- Props, state, and component composition in a mobile context.
- Platform differences such as permissions, safe areas, and camera access.

## Repo Examples

- [`../../../mobile/app/index.tsx`](../../../mobile/app/index.tsx) is the root route that decides whether to show auth, consent, or the home screen.
- [`../../../mobile/src/screens/AuthScreen.tsx`](../../../mobile/src/screens/AuthScreen.tsx) is a straightforward UI screen built from `View`, `Text`, `TouchableOpacity`, and `StyleSheet`.
- [`../../../mobile/src/screens/HomeScreen.tsx`](../../../mobile/src/screens/HomeScreen.tsx) shows a larger production screen with hooks, cards, icons, loading state, and API-driven content.
- [`../../../mobile/src/components/CameraCapture.tsx`](../../../mobile/src/components/CameraCapture.tsx) shows where React Native UI meets device hardware and animation.

## First Pass

- Trace the render path from `mobile/app/index.tsx` into `AuthScreen.tsx` and `HomeScreen.tsx`.
- Compare how `AuthScreen.tsx` and `CameraCapture.tsx` use the same React model but very different native capabilities.
- Make one small style change in a screen file and confirm you can explain where the change comes from in `StyleSheet.create`.
