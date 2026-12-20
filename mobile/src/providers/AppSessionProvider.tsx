import React, { createContext, ReactNode, useContext, useMemo } from 'react';
import { useConsent, UseConsentReturn } from '../hooks/useConsent';
import { useOidcAuth, UseOidcAuthReturn } from '../hooks/useOidcAuth';
import { CoreUserProfile } from '../types';
import { DEV_BYPASS_AUTH } from '../config/devBypass';

// ── Dev bypass ──────────────────────────────────────────────────────────────
// In a dev build (__DEV__) with EXPO_PUBLIC_DEV_BYPASS_AUTH=true the provider returns a synthetic
// signed-in session so the app boots directly to HomeScreen on a physical
// device without needing a running Keycloak or service-core backend.
// This flag must NEVER be set in production.

const DEV_MOCK_USER: CoreUserProfile = {
  id: 'dev-user-001',
  oidcSubject: 'dev-bypass',
  email: 'dev@pranascan.local',
  displayName: 'Dev Tester',
  phoneE164: null,
  avatarUrl: null,
  active: true,
  lastLoginAt: null,
  createdAt: new Date().toISOString(),
  updatedAt: new Date().toISOString(),
};

const DEV_MOCK_AUTH: UseOidcAuthReturn = {
  status: 'signed_in',
  user: DEV_MOCK_USER,
  error: null,
  isAuthenticating: false,
  isReady: true,
  signIn: async () => {},
};

const DEV_MOCK_CONSENT: UseConsentReturn = {
  consentStatus: {
    user_id: 'dev-user-001',
    has_active_consent: true,
    consent_version: null,
    granted_at: null,
    revoked_at: null,
    deletion_requested: false,
    deletion_scheduled_at: null,
  },
  hasActiveConsent: true,
  isLoading: false,
  error: null,
  grantUserConsent: async () => {},
};

// ── Context ─────────────────────────────────────────────────────────────────

interface AppSessionContextValue {
  auth: UseOidcAuthReturn;
  consent: UseConsentReturn;
  isBootstrapping: boolean;
  hasAccess: boolean;
}

const AppSessionContext = createContext<AppSessionContextValue | null>(null);

// ── Provider ─────────────────────────────────────────────────────────────────

function LiveAppSessionProvider({ children }: { children: ReactNode }) {
  const auth = useOidcAuth();
  const consent = useConsent(auth.status === 'signed_in');
  const isBootstrapping = auth.status === 'loading' || (auth.status === 'signed_in' && consent.isLoading);
  const hasAccess = auth.status === 'signed_in' && consent.hasActiveConsent;

  const value = useMemo(
    () => ({
      auth,
      consent,
      isBootstrapping,
      hasAccess,
    }),
    [auth, consent, hasAccess, isBootstrapping]
  );

  return <AppSessionContext.Provider value={value}>{children}</AppSessionContext.Provider>;
}

function DevBypassAppSessionProvider({ children }: { children: ReactNode }) {
  const value = useMemo<AppSessionContextValue>(
    () => ({
      auth: DEV_MOCK_AUTH,
      consent: DEV_MOCK_CONSENT,
      isBootstrapping: false,
      hasAccess: true,
    }),
    []
  );

  return <AppSessionContext.Provider value={value}>{children}</AppSessionContext.Provider>;
}

export function AppSessionProvider({ children }: { children: ReactNode }) {
  if (DEV_BYPASS_AUTH) {
    return <DevBypassAppSessionProvider>{children}</DevBypassAppSessionProvider>;
  }
  return <LiveAppSessionProvider>{children}</LiveAppSessionProvider>;
}

export function useAppSession(): AppSessionContextValue {
  const context = useContext(AppSessionContext);
  if (!context) {
    throw new Error('useAppSession must be used within AppSessionProvider.');
  }
  return context;
}
