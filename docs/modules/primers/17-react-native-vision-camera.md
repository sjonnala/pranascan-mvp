# react-native-vision-camera Primer

## Why It Matters

Vision Camera is the mobile app's hardware access layer for the scan flows. If camera capture breaks, scan collection breaks.

## Learn First

- Device selection and permission hooks.
- Camera format and frame rate selection.
- Frame processors for per-frame analysis without recording full video.
- The difference between the standard selfie scan and the deep-dive contact scan.

## Repo Examples

- [`../../../mobile/package.json`](../../../mobile/package.json) includes `react-native-vision-camera` as a core runtime dependency.
- [`../../../mobile/app.json`](../../../mobile/app.json) enables the Vision Camera Expo plugin and frame processors.
- [`../../../mobile/src/components/CameraCapture.tsx`](../../../mobile/src/components/CameraCapture.tsx) is the main learning file: it requests permission, selects front or back camera, chooses formats, and runs a frame processor during active scans.
- [`../../../mobile/__tests__/CameraCapture.test.tsx`](../../../mobile/__tests__/CameraCapture.test.tsx) mocks Vision Camera hooks and is useful for understanding the component without needing a real device.

## First Pass

- Read `CameraCapture.tsx` from the imports down to the `useCameraDevice`, `useCameraFormat`, and `useFrameProcessor` setup.
- Notice how the component switches camera and target FPS depending on `scanType`.
- Keep the privacy model in mind: this app extracts ROI statistics, not full video uploads, for the normal path.
