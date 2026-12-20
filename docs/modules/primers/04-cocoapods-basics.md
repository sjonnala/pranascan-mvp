# CocoaPods Basics Primer

## Why It Matters

React Native dependencies that need native iOS code are installed through CocoaPods. You do not work only in npm once the app touches camera, secure storage, or native browser modules.

## Learn First

- `Podfile` is the dependency install recipe for iOS native modules.
- `Podfile.lock` pins the resolved native dependency graph.
- Xcode builds the workspace, not just the project, after pods are installed.
- `.xcode.env` files feed Node and project path information into Xcode build phases.

## Repo Examples

- [`../../../mobile/ios/Podfile`](../../../mobile/ios/Podfile) wires Expo modules, React Native pods, Hermes, and post-install fixes for this workspace.
- [`../../../mobile/ios/Podfile.lock`](../../../mobile/ios/Podfile.lock) records the resolved pod versions, including native modules such as AsyncStorage.
- [`../../../mobile/ios/.xcode.env`](../../../mobile/ios/.xcode.env) and [`../../../mobile/ios/.xcode.env.local`](../../../mobile/ios/.xcode.env.local) define the Node binary and local project root used by Xcode scripts.
- [`../../../mobile/ios/PranaScan.xcworkspace/contents.xcworkspacedata`](../../../mobile/ios/PranaScan.xcworkspace/contents.xcworkspacedata) is the workspace CocoaPods expects Xcode to open.

## First Pass

- Read the `target 'PranaScan' do` section in the Podfile and identify where Expo and React Native pods are attached.
- Skim `Podfile.lock` only to understand that it is the native equivalent of a JavaScript lockfile.
- When builds fail after dependency changes, think in this order: `package.json`, Expo config, Podfile, Xcode workspace.
