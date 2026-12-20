# EAS Build And Submit Primer

## Why It Matters

EAS is the practical path from this Expo app to distributable iOS builds. It reduces the amount of manual Xcode work you need for CI and delivery.

## Learn First

- `eas build` uses named build profiles from `eas.json`.
- `eas submit` is the handoff from a built artifact to App Store Connect.
- The app config, bundle ID, and EAS project metadata all need to stay aligned.

## Repo Examples

- [`../../../mobile/eas.json`](../../../mobile/eas.json) defines development client, simulator, preview, and production build profiles plus a production submit section.
- [`../../../mobile/app.json`](../../../mobile/app.json) includes the Expo project ID under `extra.eas.projectId` and the iOS bundle identifier that EAS will build against.
- [`../../../mobile/package.json`](../../../mobile/package.json) shows the local Expo commands that sit alongside EAS workflows.
- [`../../../mobile/ios/PranaScan/Info.plist`](../../../mobile/ios/PranaScan/Info.plist) and [`../../../mobile/ios/PranaScan.xcodeproj/xcshareddata/xcschemes/PranaScan.xcscheme`](../../../mobile/ios/PranaScan.xcodeproj/xcshareddata/xcschemes/PranaScan.xcscheme) are still relevant because EAS ultimately builds the native app that those files describe.

## First Pass

- Read `eas.json` profile by profile and map each one to a concrete use case.
- Keep local development and distribution as separate concerns: `expo run:ios` is for local native iteration, EAS is for managed build and delivery workflows.
- When EAS fails, verify config alignment first: project ID, bundle ID, profile selection, and Apple credentials.
