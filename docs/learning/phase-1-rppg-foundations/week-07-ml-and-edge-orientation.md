# Week 7 — ML And Edge Orientation

Week 7 is intentionally a positioning week, not a model-training week.

## Product Positioning For PranaScan

- `MediaPipe`
  - best current fit for face ROI detection and tracking in a phone-first
    prototype because it already solves the perception step efficiently
- `OpenCV`
  - best fit for saved-video experimentation, frame handling, masking, and
    patch extraction
- `PyTorch`
  - best fit for future research work once classical baselines and dataset
    hygiene are in place
- `Core ML`, `LiteRT`, `ExecuTorch`, `ONNX Runtime Mobile`
  - deployment candidates when PranaScan wants on-device inference for a model
    that is heavier than the current classical DSP path
- `Jetson + TensorRT`
  - relevant only if the product expands into a dedicated camera, kiosk, or
    appliance form factor; not a primary Phase 1 need for a smartphone app

## What To Read

- MediaPipe face detector and face landmarker docs:
  - [Google AI Edge Face Detector](https://ai.google.dev/edge/mediapipe/solutions/vision/face_detector)
  - [Google AI Edge Face Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker)
- On-device runtimes:
  - [LiteRT](https://ai.google.dev/edge/litert)
  - [ExecuTorch](https://docs.pytorch.org/executorch/stable/index.html)
  - [ONNX Runtime Mobile](https://onnxruntime.ai/docs/get-started/with-mobile.html)
  - [Core ML](https://developer.apple.com/machine-learning/core-ml/)
- Dedicated edge stack:
  - [JetPack](https://docs.nvidia.com/jetson/jetpack/)
  - [TensorRT](https://docs.nvidia.com/deeplearning/tensorrt/10.14.1/installing-tensorrt/overview.html)

## Decision Rule

Do not start model training until you can already answer these:

- what trace quality looks like on clean vs degraded RGB signals
- which ROI patches are the most stable for PranaScan's selfie flow
- how you will benchmark generalization across datasets instead of one test clip

## Output

Write one page that answers:

- when should PranaScan stay classical
- when should it add a learned ROI stage
- when should it add an end-to-end learned rPPG model
- which runtime would you choose first for a smartphone deployment
