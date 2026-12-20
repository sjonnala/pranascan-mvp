# PranaScan MVP — Complete Technology Skills Audit

> **Goal**: Every technology used across the project, grouped by layer, with your current skill level and how critical it is for you to learn it.

**Your baseline**: Spring Boot ✅ | Python ✅ | Next.js ✅  
**Needs work**: Mobile/Expo, OIDC Auth, iOS native tooling, gRPC, DevOps layers

---

## Skill Rating Key

| Icon | Meaning |
|------|---------|
| ✅ | You already know this |
| 🟡 | You know adjacent skills — moderate gap |
| 🔴 | Net-new for you — must learn |
| ⭐ Critical | Core to day-to-day work on PranaScan |
| 🔹 Supporting | Important but can defer briefly |
| 🔸 Peripheral | Only needed for specific tasks |

---

## Layer 1 — Mobile App (`/mobile`)

> **Stack**: React Native + Expo + TypeScript, deployed to iOS via Xcode/CocoaPods

### Core Framework

| Technology | Your Level | Priority | What it does in this project |
|---|---|---|---|
| **React Native** | 🟡 (know React from Next.js) | ⭐ Critical | Builds native iOS/Android UI using React syntax — replaces HTML with `<View>`, `<Text>`, `<TouchableOpacity>` etc. |
| **TypeScript** | 🟡 (if you're doing Next.js) | ⭐ Critical | Strongly typed JS — all `.tsx` files in the app; types defined in `src/types/` |
| **Expo SDK (v54)** | 🔴 New | ⭐ Critical | Meta-framework on top of React Native. Manages native modules, build configs, dev server. The `app.json` and `eas.json` are its config. |
| **Expo Router (v6)** | 🔴 New | ⭐ Critical | File-based routing for React Native (like Next.js `app/` dir, but for mobile). The `app/` folder defines screens/routes. |
| **StyleSheet API** | 🔴 New | ⭐ Critical | React Native's built-in CSS replacement — no HTML/CSS, just JS objects via `StyleSheet.create({})`. The "flex" model is the same as CSS Flexbox. |

### Authentication

| Technology | Your Level | Priority | What it does in this project |
|---|---|---|---|
| **expo-auth-session** | 🔴 New | ⭐ Critical | Implements OAuth 2.0 / OIDC login flow inside a React Native app (in-app browser redirect). Used in `src/auth/coreAuthSession.ts`. |
| **expo-secure-store** | 🔴 New | ⭐ Critical | Encrypted on-device keychain storage (like `localStorage` but secure). Stores the JWT access token and user profile after login. |
| **expo-web-browser** | 🔴 New | 🔹 Supporting | Opens an in-app browser to show the Keycloak login page (the OAuth redirect target). |
| **expo-crypto** | 🔴 New | 🔹 Supporting | Generates the PKCE code verifier/challenge for secure OIDC flows. |
| **OIDC / OAuth 2.0 PKCE flow** | 🔴 New | ⭐ Critical | The *protocol* concept behind the auth: Authorization Code + PKCE. Must understand this to debug login issues. |

### Camera & Signal Processing

| Technology | Your Level | Priority | What it does in this project |
|---|---|---|---|
| **react-native-vision-camera (v4)** | 🔴 New | ⭐ Critical | Accesses the device camera at 30 FPS for rPPG scanning. Core to the entire app's purpose. |
| **react-native-worklets-core** | 🔴 New | ⭐ Critical | Runs JavaScript frame processing logic on a separate high-priority thread (so camera frames don't drop). Used with Vision Camera's `useFrameProcessor`. |
| **rPPG (remote Photoplethysmography)** | 🔴 New | ⭐ Critical | The *science*: extracting heart rate from subtle skin color changes captured by the camera. Not a library — a signal processing concept you'll need to understand. |

### UI & Navigation

| Technology | Your Level | Priority | What it does in this project |
|---|---|---|---|
| **@expo/vector-icons (MaterialIcons)** | 🔴 New | 🔹 Supporting | Icon library — used extensively in HomeScreen, CircleScreen etc. |
| **@expo-google-fonts/plus-jakarta-sans** | 🔴 New | 🔸 Peripheral | Custom font loading via Expo's font system. |
| **expo-font** | 🔴 New | 🔸 Peripheral | Loads custom fonts before the app renders. |
| **react-native-safe-area-context** | 🔴 New | 🔹 Supporting | Pads content away from iPhone notches/dynamic islands. |
| **react-native-screens** | 🔴 New | 🔹 Supporting | Native-level screen management used under the hood by Expo Router. |
| **expo-status-bar** | 🔴 New | 🔸 Peripheral | Controls the iOS/Android status bar appearance (time, battery bar). |
| **expo-av** | 🔴 New | 🔸 Peripheral | Audio/video playback & recording — likely used for the voice analysis scan mode. |
| **expo-asset** | 🔴 New | 🔸 Peripheral | Loads static assets (images, fonts). |

### State & Networking

| Technology | Your Level | Priority | What it does in this project |
|---|---|---|---|
| **React Hooks (`useState`, `useEffect`, `useMemo`)** | 🟡 (know from Next.js) | ⭐ Critical | Same as React on web — manages component state and side effects. Used in every screen. |
| **@react-native-async-storage/async-storage** | 🔴 New | 🔹 Supporting | Async non-encrypted key-value storage (like `localStorage`). |
| **axios** | ✅ Know it | ⭐ Critical | HTTP client for calling the Spring Boot `service-core` REST API. Same library as web. |

### iOS Native Tooling

| Technology | Your Level | Priority | What it does in this project |
|---|---|---|---|
| **Xcode** | 🔴 New | ⭐ Critical | Apple's IDE — required to build, sign, and deploy to a real iPhone. `ios/PranaScan.xcworkspace` is the Xcode project. |
| **CocoaPods (Podfile + Pods/)** | 🔴 New | ⭐ Critical | iOS package manager (like npm but for native Swift/Obj-C libraries). React Native uses it to install native iOS modules (camera, secure store, etc.). You run `cd ios && pod install`. |
| **`Podfile.lock`** | 🔴 New | 🔸 Peripheral | Lock file for CocoaPods dependency versions (like `package-lock.json`). |
| **EAS (Expo Application Services)** | 🔴 New | 🔹 Supporting | Expo's cloud build & submission service. `eas.json` defines build profiles (dev, simulator, production). Replaces needing to fully know Xcode for CI builds. |
| **`.xcode.env` / `.xcode.env.local`** | 🔴 New | 🔸 Peripheral | Sets the Node.js path for Xcode build scripts. Usually only touched once at setup. |
| **Apple Developer Account / Provisioning Profiles** | 🔴 New | 🔹 Supporting | Required to sign apps for real-device testing and App Store. EAS handles this for you in cloud builds. |

### Testing & Dev Tools

| Technology | Your Level | Priority | What it does in this project |
|---|---|---|---|
| **Jest + jest-expo** | 🟡 | ⭐ Critical | Unit testing. `jest-expo` preset configures Jest for React Native's environment. |
| **@testing-library/react-native** | 🔴 New | ⭐ Critical | Testing utility to render components and query them by `testID` — like `@testing-library/react` but for RN. |
| **ESLint + TypeScript ESLint** | 🟡 | 🔹 Supporting | Linting — same concept as web, but with React Native-specific rules. |
| **Babel (babel-preset-expo)** | 🟡 | 🔸 Peripheral | Transpiles TypeScript/JSX for React Native. Expo manages the config. |

---

## Layer 2 — Backend Core (`/service-core`)

> **Stack**: Spring Boot 3.3 + Java 21 + PostgreSQL + Keycloak OAuth2 + gRPC server

### You Already Know (Spring Boot)

| Technology | Your Level | What it does in this project |
|---|---|---|
| **Spring Boot (3.3.5)** | ✅ | Main framework — REST API, dependency injection, auto-config |
| **spring-boot-starter-web** | ✅ | REST endpoints for mobile → backend API |
| **spring-boot-starter-data-jpa** | ✅ | ORM layer for PostgreSQL — entities and repositories |
| **spring-boot-starter-validation** | ✅ | Bean validation on request DTOs |
| **spring-boot-starter-actuator** | ✅ | Health/metrics endpoints |
| **spring-boot-starter-test** | ✅ | JUnit 5 + Mockito testing |
| **Maven (pom.xml + mvnw)** | ✅ | Build tool |
| **Java 21** | ✅ (if you know modern Spring) | Uses records, sealed classes, virtual threads features |

### Needs Learning (New to you)

| Technology | Your Level | Priority | What it does in this project |
|---|---|---|---|
| **spring-boot-starter-security** | 🟡 | ⭐ Critical | Security filter chain — you likely know the concept but the Spring Security 6 lambda DSL is new. |
| **spring-boot-starter-oauth2-resource-server** | 🔴 New | ⭐ Critical | Validates JWTs issued by Keycloak. The service trusts Keycloak as the auth server and validates the `Authorization: Bearer <token>` on every request. |
| **Keycloak (as OAuth2 Identity Provider)** | 🔴 New | ⭐ Critical | Open-source identity provider running in Docker. Issues OIDC tokens to the mobile app, which the backend then validates. You configure it via `keycloak/pranapulse-realm.json`. |
| **gRPC Server (`grpc-server-spring-boot-starter`)** | 🔴 New | ⭐ Critical | Adds gRPC server capability to Spring Boot so service-core can make RPC calls to service-intelligence. Runs on port 9090. |
| **io.grpc (`grpc-stub`, `grpc-protobuf`, `grpc-netty-shaded`)** | 🔴 New | ⭐ Critical | The gRPC runtime libraries — client stubs, protobuf serialization, Netty networking. |
| **Protocol Buffers (`.proto` files)** | 🔴 New | ⭐ Critical | Google's binary serialization format and IDL. `scan_intelligence.proto` defines the contract between service-core and service-intelligence. The `protobuf-maven-plugin` compiles `.proto` → Java classes at build time. |
| **Flyway** | 🟡 | ⭐ Critical | Database migration tool — runs SQL migration scripts on startup to create/evolve the schema. Like Liquibase but simpler. |
| **PostgreSQL** | 🟡 | 🔹 Supporting | You know SQL; just need to know it uses schema-per-service separation (`?currentSchema=core`). |
| **H2 (in-memory DB)** | 🟡 | 🔸 Peripheral | Used in tests only — swaps out PostgreSQL for a fast in-memory database. |
| **Bucket4j** | 🔴 New | 🔹 Supporting | Rate-limiting library — limits how often users can call scan endpoints. Token bucket algorithm. |

---

## Layer 3 — AI/ML Service (`/service-intelligence`)

> **Stack**: Python + FastAPI + gRPC server + SQLAlchemy async + NumPy/SciPy

### You Already Know (Python)

| Technology | Your Level | What it does in this project |
|---|---|---|
| **Python 3.11** | ✅ | Service language |
| **numpy** | ✅ | Array operations for rPPG signal data |
| **scipy** | ✅ | Signal processing (detrending, bandpass filters, FFT for HR extraction) |
| **pytest + pytest-asyncio** | ✅ | Unit + integration testing |
| **ruff + black** | ✅ (or easy to learn) | Linting + formatting |

### Needs Learning (New to you)

| Technology | Your Level | Priority | What it does in this project |
|---|---|---|---|
| **FastAPI** | 🟡 (know Flask? know async?) | ⭐ Critical | Modern async Python web framework. Used for the REST API layer of service-intelligence. Very similar to Flask but with automatic OpenAPI docs and Pydantic validation. |
| **Uvicorn** | 🟡 | 🔹 Supporting | ASGI server that runs FastAPI (like Gunicorn but async-native). You typically just run `uvicorn app.main:app`. |
| **Pydantic v2** | 🔴 New | ⭐ Critical | Data validation and settings management via Python type hints. Defines all request/response schemas. `pydantic-settings` manages config from `.env` files. |
| **SQLAlchemy 2.0 (async)** | 🟡 | ⭐ Critical | ORM — async version with `asyncpg` driver. The async session pattern (`async with session:`) is different from synchronous SQLAlchemy. |
| **Alembic** | 🟡 | 🔹 Supporting | DB migration tool for SQLAlchemy (like Flyway but for Python). Generates migration scripts from model changes. |
| **asyncpg** | 🔴 New | 🔸 Peripheral | Fast async PostgreSQL driver — used under SQLAlchemy's async engine. You rarely touch it directly. |
| **aiosqlite** | 🔴 New | 🔸 Peripheral | Async SQLite driver — used in tests to avoid needing a real PostgreSQL instance. |
| **grpcio (Python)** | 🔴 New | ⭐ Critical | Python gRPC runtime. The service runs a gRPC *server* (`app/grpc_runtime.py`) that listens on port 50051 for calls from service-core. |
| **grpcio-tools** | 🔴 New | 🔹 Supporting | Dev tool that compiles `.proto` files → Python classes (`scan_intelligence_pb2.py`, `scan_intelligence_pb2_grpc.py`). Run it when the proto schema changes. |
| **httpx** | 🟡 | 🔸 Peripheral | Async HTTP client (like `requests` but async). Used in tests to call the FastAPI test client. |
| **greenlet** | 🔴 New | 🔸 Peripheral | Lower-level concurrency primitive required by SQLAlchemy async. You never touch it directly. |
| **anyio** | 🔴 New | 🔸 Peripheral | Async compatibility layer — required by pytest-asyncio. Mostly invisible. |

### Domain Algorithms (Service-Specific)

| Algorithm/Module | File | What it computes |
|---|---|---|
| **rPPG Processor** | `services/rppg_processor.py` | Extracts HR/HRV from RGB frame time series — CHROM/POS algorithm area |
| **POS Processor** | `services/pos_processor.py` | Plane-of-Skin projection method for color-to-pulse signal |
| **Morphology Processor** | `services/morphology_processor.py` | Pulse wave shape analysis — stiffness index |
| **Voice Processor** | `services/voice_processor.py` | Jitter/shimmer from audio samples |
| **Anemia Screen** | `services/anemia_screen.py` | Hemoglobin proxy from skin tone |
| **Skin Tone** | `services/skin_tone.py` | Fitzpatrick scale detection for rPPG correction |
| **Vascular Age** | `services/vascular_age.py` | Vascular age estimate from pulse metrics |
| **Quality Gate** | `services/quality_gate.py` | Signal quality validation before accepting scan results |

---

## Layer 4 — Infrastructure & DevOps

> **Stack**: Docker Compose + PostgreSQL + Keycloak + GitHub Actions

### Docker & Containerization

| Technology | Your Level | Priority | What it does in this project |
|---|---|---|---|
| **Docker** | 🟡 | ⭐ Critical | Both services (Spring Boot + FastAPI) have `Dockerfile`s. You need to understand how to build images and read the Dockerfiles. |
| **Docker Compose** | 🟡 | ⭐ Critical | `docker-compose.yml` orchestrates 4 containers: PostgreSQL, Keycloak, service-intelligence, service-core. This is your local dev environment. |
| **PostgreSQL 16** | 🟡 | 🔹 Supporting | Shared database — both services use it with schema isolation. `postgres_data` volume persists data. |

### Auth Infrastructure

| Technology | Your Level | Priority | What it does in this project |
|---|---|---|---|
| **Keycloak (v24)** | 🔴 New | ⭐ Critical | Open-source IAM. Runs on port 8083. Manages users, issues JWTs, defines the `pranapulse` realm. `keycloak/pranapulse-realm.json` is the realm config exported and imported automatically on startup. |
| **Realm / Client / Scope (Keycloak concepts)** | 🔴 New | ⭐ Critical | Keycloak organizes auth into *realms* (tenants), *clients* (apps), and *scopes* (permissions). You need to understand these to configure auth correctly. |
| **JWT (JSON Web Token)** | 🟡 | ⭐ Critical | The token format. You need to understand the structure: header, payload (claims like `sub`, `aud`, `exp`), signature. Spring Boot validates these. |

### CI/CD

| Technology | Your Level | Priority | What it does in this project |
|---|---|---|---|
| **GitHub Actions** | 🟡 | ⭐ Critical | `.github/workflows/ci.yml` runs 4 parallel jobs: Python lint, Python pytest, mobile lint/typecheck, mobile Jest, Java Maven verify — on every push/PR. |
| **Codecov** | 🔴 New | 🔸 Peripheral | Code coverage reporting — uploads `coverage.xml` from pytest to codecov.io. |

### Protocol & Communication

| Technology | Your Level | Priority | What it does in this project |
|---|---|---|---|
| **gRPC** | 🔴 New | ⭐ Critical | RPC framework for service-core → service-intelligence calls. Binary (fast), typed (proto), bi-directional. Core-to-intelligence port is 50051, REST is on 8000. |
| **Protocol Buffers (.proto)** | 🔴 New | ⭐ Critical | The schema/IDL for gRPC. `scan_intelligence.proto` defines `ScanEvaluationRequest` and `ScanEvaluationResponse`. Compiled to Java and Python stubs. |

---

## Learning Priority Roadmap

Here's a suggested order based on what blocks you soonest:

### Phase 1 — Unblock yourself in the first week

1. **React Native basics** — `View`, `Text`, `StyleSheet`, Flexbox (30min → amazing [official docs](https://reactnative.dev/docs/components-and-apis))
2. **Expo fundamentals** — what Expo adds, `app.json`, running `expo start` vs `expo run:ios`
3. **Expo Router** — file-based routing (nearly identical mental model to Next.js `app/` dir)
4. **CocoaPods basics** — what `pod install` does and why you need it

### Phase 2 — Auth & Security (Week 2)

5. **OIDC / OAuth 2.0 PKCE** — the actual protocol flow (authorization code → token exchange)
6. **Keycloak** — create a realm, create a client, export config
7. **Spring Security + OAuth2 Resource Server** — how the JWT is validated in service-core
8. **expo-auth-session + expo-secure-store** — the mobile side of the OIDC flow

### Phase 3 — gRPC & Protocol Buffers (Week 2-3)

9. **Protocol Buffers** — writing `.proto`, scalar types, optional fields, oneof
10. **gRPC concepts** — unary vs streaming, channels, stubs, interceptors
11. **grpcio (Python)** — reading `grpc_runtime.py` in context
12. **grpc-server-spring-boot-starter** — how service-core acts as a gRPC client

### Phase 4 — Python service internals (Week 3-4)

13. **FastAPI** — routes, dependency injection, lifespan, middleware
14. **Pydantic v2** — `BaseModel`, `model_validator`, `Field`, `Settings`
15. **SQLAlchemy 2.0 async** — `async_session`, `select()` ORM syntax, `AsyncEngine`
16. **Alembic** — generating and running migrations

### Phase 5 — Mobile Camera & Worklets (Ongoing)

17. **react-native-vision-camera** — `Camera` component, `useFrameProcessor`, frame processors
18. **react-native-worklets-core** — Reanimated worklets / JS thread isolation
19. **rPPG algorithm concepts** — CHROM/POS methods, bandpass filtering, FFT

### Phase 6 — iOS Deployment (When doing App Store)

20. **Xcode basics** — scheme, target, signing & capabilities
21. **Apple Developer portal** — certificates, provisioning profiles, bundle IDs
22. **EAS Build & Submit** — `eas build`, `eas submit` for App Store delivery

---

## Quick Reference: Which port does what?

| Port | Service | Protocol |
|------|---------|---------|
| 5433 | PostgreSQL | TCP (JDBC / asyncpg) |
| 8083 | Keycloak | HTTP (OIDC token endpoint) |
| 8000 | service-intelligence | HTTP REST (FastAPI) |
| 8080 | service-core | HTTP REST (Spring Boot) |
| 9090 | service-core | gRPC server port (for potential future external callers) |
| 50051 | service-intelligence | gRPC server (called by service-core) |
