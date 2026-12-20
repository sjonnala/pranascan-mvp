# react-native-worklets-core Primer

## Why It Matters

Frame processing has to stay off the normal JavaScript UI thread or scan quality collapses. Worklets are the isolation mechanism that makes per-frame computation feasible.

## Learn First

- A worklet is JavaScript that runs in a special runtime close to native execution.
- `useFrameProcessor` bodies and helper functions marked with `'worklet';` cannot behave like normal React code.
- `Worklets.createRunOnJS(...)` is the bridge back to the regular JS thread when you need to update state.

## Repo Examples

- [`../../../mobile/src/components/CameraCapture.tsx`](../../../mobile/src/components/CameraCapture.tsx) marks `extractCenterRoiAverage(...)` and the frame processor body as worklets.
- [`../../../mobile/src/components/CameraCapture.tsx`](../../../mobile/src/components/CameraCapture.tsx) uses `Worklets.createRunOnJS(handleTraceSample)` to send derived ROI samples back to normal React state handling.
- [`../../../mobile/src/components/CameraCapture.tsx`](../../../mobile/src/components/CameraCapture.tsx) also uses `runAtTargetFps(...)` to throttle frame processing work.
- [`../../../mobile/babel.config.js`](../../../mobile/babel.config.js) enables the `react-native-worklets-core/plugin` outside test mode.

## First Pass

- Read the frame processing block around `emitTraceSample` in `CameraCapture.tsx`.
- Keep one rule in mind: heavy pixel work belongs in the worklet runtime, state updates belong back on the JS side.
- If a frame processor change behaves strangely, inspect Babel plugin setup and worklet-safe code patterns before blaming the camera library.
