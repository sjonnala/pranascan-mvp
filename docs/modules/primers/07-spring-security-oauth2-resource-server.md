# Spring Security OAuth2 Resource Server Primer

## Why It Matters

`service-core` is the public API boundary. It accepts bearer tokens from the mobile app, validates them, turns them into authenticated principals, and provisions local users from JWT claims.

## Learn First

- What `spring-boot-starter-security` and `spring-boot-starter-oauth2-resource-server` do together.
- How issuer, JWK set URI, and audience validation fit into JWT verification.
- How authenticated JWT claims get converted into Spring authorities and application users.

## Repo Examples

- [`../../../service-core/pom.xml`](../../../service-core/pom.xml) adds both Spring Security and the OAuth2 resource server starter.
- [`../../../service-core/src/main/java/com/pranapulse/core/infrastructure/security/SecurityConfig.java`](../../../service-core/src/main/java/com/pranapulse/core/infrastructure/security/SecurityConfig.java) defines the stateless security filter chain and JWT decoder.
- [`../../../service-core/src/main/java/com/pranapulse/core/infrastructure/security/AudienceValidator.java`](../../../service-core/src/main/java/com/pranapulse/core/infrastructure/security/AudienceValidator.java) enforces the required audience claim.
- [`../../../service-core/src/main/java/com/pranapulse/core/auth/application/AuthenticatedUserService.java`](../../../service-core/src/main/java/com/pranapulse/core/auth/application/AuthenticatedUserService.java) provisions or updates the local `User` from token claims like `sub`, `email`, and `preferred_username`.
- [`../../../service-core/src/main/java/com/pranapulse/core/scan/web/ScanEvaluationController.java`](../../../service-core/src/main/java/com/pranapulse/core/scan/web/ScanEvaluationController.java) shows a real protected endpoint using `@AuthenticationPrincipal Jwt`.

## First Pass

- Read `SecurityConfig.java` top to bottom before chasing smaller classes.
- Then read `AudienceValidator.java` and `AuthenticatedUserService.java` to understand what is validated versus what is projected into domain data.
- When debugging auth, separate three concerns: token validity, authority mapping, and user provisioning.
