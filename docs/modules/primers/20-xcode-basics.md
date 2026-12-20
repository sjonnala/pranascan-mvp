# Xcode Basics Primer

## Why It Matters

Even with Expo, real iOS builds eventually force you into Xcode. When local iPhone builds, signing, or native modules fail, this is the tool you debug in.

## Learn First

- Project versus workspace: open the workspace when CocoaPods is involved.
- Scheme and build configuration: Debug versus Release.
- App metadata lives in plist files and native source files, not only in Expo config.
- Xcode script phases depend on the correct Node path and local environment.

## Repo Examples

- [`../../../mobile/ios/PranaScan.xcworkspace/contents.xcworkspacedata`](../../../mobile/ios/PranaScan.xcworkspace/contents.xcworkspacedata) is the workspace you should think of as the iOS entrypoint after pods are installed.
- [`../../../mobile/ios/PranaScan.xcodeproj/xcshareddata/xcschemes/PranaScan.xcscheme`](../../../mobile/ios/PranaScan.xcodeproj/xcshareddata/xcschemes/PranaScan.xcscheme) shows the shared scheme and which actions use Debug or Release.
- [`../../../mobile/ios/PranaScan/Info.plist`](../../../mobile/ios/PranaScan/Info.plist) carries URL schemes, permission strings, versioning, and other iOS-level metadata.
- [`../../../mobile/ios/PranaScan/AppDelegate.swift`](../../../mobile/ios/PranaScan/AppDelegate.swift) shows the native app bootstrap path created by Expo and React Native.
- [`../../../mobile/ios/.xcode.env`](../../../mobile/ios/.xcode.env) and [`../../../mobile/ios/.xcode.env.local`](../../../mobile/ios/.xcode.env.local) feed the Node binary and local project root into Xcode build phases.

## First Pass

- Know where to look before you open Xcode: workspace, scheme, plist, AppDelegate, env files.
- If a build works in Expo but fails in Xcode, suspect native dependency or environment setup rather than screen code.
- You do not need to become an iOS native engineer first. You do need to recognize the key Xcode files in this repo.
