/**
 * Dev auth bypass gate.
 *
 * The bypass (mock auth, mock consent, in-memory API, scan debug panel) is
 * enabled only when BOTH are true:
 *   - the bundle is a development build (`__DEV__`), and
 *   - EXPO_PUBLIC_DEV_BYPASS_AUTH === 'true'.
 *
 * Release builds have `__DEV__ === false`, so they can never skip auth even
 * if the env flag leaks into a production .env or EAS profile.
 */
export function resolveDevBypass(isDevBuild: boolean, flag: string | undefined): boolean {
  return isDevBuild === true && flag === 'true';
}

export const DEV_BYPASS_AUTH: boolean = resolveDevBypass(
  typeof __DEV__ !== 'undefined' && __DEV__,
  process.env.EXPO_PUBLIC_DEV_BYPASS_AUTH
);
