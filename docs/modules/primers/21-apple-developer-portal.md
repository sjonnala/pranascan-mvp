# Apple Developer Portal Primer

## Why It Matters

Once the app leaves local-only development, identifiers and signing data in Apple systems must line up with what the repo declares. This is where provisioning and App Store delivery start to matter.

## Learn First

- Bundle ID is the primary app identity and must stay consistent everywhere.
- Certificates, devices, and provisioning profiles are Apple-side signing objects.
- Capabilities in the portal need to match app entitlements and native configuration.

## Repo Examples

- [`../../../mobile/app.json`](../../../mobile/app.json) declares the iOS bundle identifier as `com.pranascan.app`.
- [`../../../mobile/ios/PranaScan/Info.plist`](../../../mobile/ios/PranaScan/Info.plist) uses the product bundle identifier and declares the URL schemes that auth redirects depend on.
- [`../../../mobile/ios/PranaScan/PranaScan.entitlements`](../../../mobile/ios/PranaScan/PranaScan.entitlements) is currently empty, which means there are no extra iOS capabilities checked into the app yet.
- [`../../../mobile/eas.json`](../../../mobile/eas.json) shows the build and submit profiles that will eventually consume Apple signing setup.

## First Pass

- Think of the portal as the remote control plane for values that the repo already hints at: bundle ID, signing, devices, and distribution.
- If a device build or TestFlight upload fails, verify that the Apple-side app identity matches `com.pranascan.app` before chasing code bugs.
- Learn enough to reason about signing and provisioning, not every portal screen at once.
