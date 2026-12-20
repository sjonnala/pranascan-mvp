/**
 * PranaScan API client.
 * Wraps all service-core calls with typed request/response shapes.
 */

import axios, { AxiosInstance } from 'axios';
import {
  ConsentRecord,
  ConsentStatus,
  CoreUserProfile,
  ScanHistoryPage,
  ScanFeedback,
  ScanFeedbackPayload,
  ScanResult,
  ScanResultPayload,
  ScanSession,
  ScanType,
  ScanSessionWithResult,
  SocialConnection,
  VitalityReport,
  VitalityStreak,
} from '../types';
import { DEV_BYPASS_AUTH as DEV_BYPASS } from '../config/devBypass';

const CORE_BASE_URL =
  process.env.EXPO_PUBLIC_CORE_API_URL ??
  process.env.EXPO_PUBLIC_API_URL ??
  'http://localhost:8080';

let coreAccessToken: string | null = null;

const DEV_USER_ID = 'dev-user-001';
const DEV_USER: CoreUserProfile = {
  id: DEV_USER_ID,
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
const DEV_CONNECTIONS: SocialConnection[] = [
  {
    id: 'dev-connection-1',
    requesterUserId: DEV_USER_ID,
    requesterDisplayName: DEV_USER.displayName,
    addresseeUserId: 'dev-friend-1',
    addresseeDisplayName: 'Maya',
    status: 'ACCEPTED',
    respondedAt: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
    createdAt: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000).toISOString(),
    updatedAt: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
  },
  {
    id: 'dev-connection-2',
    requesterUserId: 'dev-friend-2',
    requesterDisplayName: 'Aarav',
    addresseeUserId: DEV_USER_ID,
    addresseeDisplayName: DEV_USER.displayName,
    status: 'PENDING',
    respondedAt: null,
    createdAt: new Date(Date.now() - 18 * 60 * 60 * 1000).toISOString(),
    updatedAt: new Date(Date.now() - 18 * 60 * 60 * 1000).toISOString(),
  },
];

let devConsentGranted = true;
let devDeletionRequested = false;
let devSessionCounter = 0;
let devResultCounter = 0;
let devFeedbackCounter = 0;
const devSessions = new Map<string, ScanSession>();
const devResults = new Map<string, ScanResult>();
const devFeedbackBySession = new Map<string, ScanFeedback>();

function devIso(daysAgo = 0, minutesAgo = 0): string {
  return new Date(Date.now() - daysAgo * 24 * 60 * 60 * 1000 - minutesAgo * 60 * 1000).toISOString();
}

function nextDevSessionId(): string {
  devSessionCounter += 1;
  return `dev-session-${Date.now()}-${devSessionCounter}`;
}

function nextDevResultId(): string {
  devResultCounter += 1;
  return `dev-result-${Date.now()}-${devResultCounter}`;
}

function nextDevFeedbackId(): string {
  devFeedbackCounter += 1;
  return `dev-feedback-${Date.now()}-${devFeedbackCounter}`;
}

function storeDevCompletedSession(config: {
  id?: string;
  scanType: ScanType;
  createdAt: string;
  completedAt: string;
  hrBpm: number | null;
  hrvMs: number | null;
  spo2: number | null;
  stiffnessIndex: number | null;
  respiratoryRate: number | null;
  voiceJitterPct: number | null;
  voiceShimmerPct: number | null;
  qualityScore: number;
  flags?: ScanResult['flags'];
}): void {
  const sessionId = config.id ?? nextDevSessionId();
  devSessions.set(sessionId, {
    id: sessionId,
    user_id: DEV_USER_ID,
    status: 'completed',
    scan_type: config.scanType,
    device_model: 'iPhone Dev Device',
    app_version: '0.1.0-dev',
    created_at: config.createdAt,
    completed_at: config.completedAt,
  });
  devResults.set(sessionId, {
    id: nextDevResultId(),
    session_id: sessionId,
    user_id: DEV_USER_ID,
    hr_bpm: config.hrBpm,
    hrv_ms: config.hrvMs,
    spo2: config.spo2,
    stiffness_index: config.stiffnessIndex,
    respiratory_rate: config.respiratoryRate,
    voice_jitter_pct: config.voiceJitterPct,
    voice_shimmer_pct: config.voiceShimmerPct,
    quality_score: config.qualityScore,
    flags: config.flags ?? [],
    trend_alert: null,
    created_at: config.completedAt,
  });
}

function ensureDevSeedData(): void {
  if (devSessions.size > 0) {
    return;
  }

  storeDevCompletedSession({
    id: 'seed-standard-1',
    scanType: 'standard',
    createdAt: devIso(5, 15),
    completedAt: devIso(5, 14),
    hrBpm: 74,
    hrvMs: 39,
    spo2: 98,
    stiffnessIndex: null,
    respiratoryRate: 14,
    voiceJitterPct: 0.7,
    voiceShimmerPct: 2.0,
    qualityScore: 0.82,
  });
  storeDevCompletedSession({
    id: 'seed-deep-dive-1',
    scanType: 'deep_dive',
    createdAt: devIso(2, 25),
    completedAt: devIso(2, 23),
    hrBpm: 71,
    hrvMs: 44,
    spo2: 98,
    stiffnessIndex: 6.7,
    respiratoryRate: 13,
    voiceJitterPct: null,
    voiceShimmerPct: null,
    qualityScore: 0.88,
  });
  storeDevCompletedSession({
    id: 'seed-standard-2',
    scanType: 'standard',
    createdAt: devIso(0, 90),
    completedAt: devIso(0, 89),
    hrBpm: 69,
    hrvMs: 48,
    spo2: 99,
    stiffnessIndex: null,
    respiratoryRate: 12,
    voiceJitterPct: 0.5,
    voiceShimmerPct: 1.6,
    qualityScore: 0.91,
  });
}

function getCompletedDevEntries(): { session: ScanSession; result: ScanResult }[] {
  ensureDevSeedData();

  return Array.from(devSessions.values())
    .map((session) => {
      const result = devResults.get(session.id);
      return result ? { session, result } : null;
    })
    .filter((entry): entry is { session: ScanSession; result: ScanResult } => Boolean(entry))
    .sort((left, right) => {
      const leftTime = new Date(left.session.completed_at ?? left.session.created_at).getTime();
      const rightTime = new Date(right.session.completed_at ?? right.session.created_at).getTime();
      return rightTime - leftTime;
    });
}

function buildDevHistory(page: number, pageSize: number): ScanHistoryPage {
  const completed = getCompletedDevEntries();
  const items = completed.map((entry, index) => {
    const previous = completed[index + 1]?.result ?? null;
    return {
      session: entry.session,
      result: entry.result,
      hr_trend_delta:
        entry.result.hr_bpm != null && previous?.hr_bpm != null
          ? entry.result.hr_bpm - previous.hr_bpm
          : null,
      hrv_trend_delta:
        entry.result.hrv_ms != null && previous?.hrv_ms != null
          ? entry.result.hrv_ms - previous.hrv_ms
          : null,
    };
  });

  const start = Math.max(0, (page - 1) * pageSize);
  return {
    items: items.slice(start, start + pageSize),
    total: items.length,
    page,
    page_size: pageSize,
  };
}

function averageMetric(values: Array<number | null | undefined>): number | null {
  const present = values.filter((value): value is number => typeof value === 'number');
  if (present.length === 0) {
    return null;
  }
  return present.reduce((sum, value) => sum + value, 0) / present.length;
}

function buildDevVitalityReport(): VitalityReport | null {
  const completed = getCompletedDevEntries();
  if (completed.length === 0) {
    return null;
  }

  const latest = completed[0].result;
  const previous = completed[1]?.result ?? null;
  const periodEnd = completed[0].session.completed_at ?? completed[0].session.created_at;
  const periodStart =
    completed[completed.length - 1].session.completed_at ??
    completed[completed.length - 1].session.created_at;
  const latestDeepDive = completed.find((entry) => entry.session.scan_type === 'deep_dive')?.result ?? null;
  const deltaHrv =
    latest.hrv_ms != null && previous?.hrv_ms != null ? latest.hrv_ms - previous.hrv_ms : null;
  const deltaHr =
    latest.hr_bpm != null && previous?.hr_bpm != null ? latest.hr_bpm - previous.hr_bpm : null;

  return {
    id: 'dev-report-latest',
    user_id: DEV_USER_ID,
    period_start: periodStart,
    period_end: periodEnd,
    scan_count: completed.length,
    alert_count: 0,
    avg_hr_bpm: averageMetric(completed.map((entry) => entry.result.hr_bpm)),
    avg_hrv_ms: averageMetric(completed.map((entry) => entry.result.hrv_ms)),
    avg_respiratory_rate: averageMetric(completed.map((entry) => entry.result.respiratory_rate)),
    avg_voice_jitter_pct: averageMetric(completed.map((entry) => entry.result.voice_jitter_pct)),
    avg_voice_shimmer_pct: averageMetric(completed.map((entry) => entry.result.voice_shimmer_pct)),
    delta_hr_bpm: deltaHr,
    delta_hrv_ms: deltaHrv,
    latest_vascular_age_estimate: latestDeepDive ? 34 : null,
    latest_vascular_age_confidence: latestDeepDive ? 0.79 : null,
    latest_anemia_label: null,
    latest_anemia_confidence: null,
    summary_text:
      deltaHrv != null && deltaHrv > 0
        ? 'Your latest session shows a steadier recovery rhythm than the previous check-in.'
        : 'Your latest sessions are synced locally so you can test the full PranaPulse flow on-device.',
    generated_at: new Date().toISOString(),
  };
}

function buildDevStreak(): VitalityStreak {
  const completed = getCompletedDevEntries();
  const currentStreakDays = Math.max(1, Math.min(7, completed.length + 1));
  return {
    id: 'dev-streak-1',
    userId: DEV_USER_ID,
    currentStreakDays,
    longestStreakDays: currentStreakDays + 2,
    lastCheckInOn: completed[0]?.session.completed_at ?? null,
    streakStartedOn: completed[completed.length - 1]?.session.created_at ?? null,
    graceWindowEndsOn: new Date(Date.now() + 12 * 60 * 60 * 1000).toISOString(),
    status: 'ACTIVE',
    createdAt: devIso(14),
    updatedAt: new Date().toISOString(),
  };
}

function createDevSession(scanType: ScanType, deviceModel?: string, appVersion?: string): ScanSession {
  ensureDevSeedData();
  const createdAt = new Date().toISOString();
  const session: ScanSession = {
    id: nextDevSessionId(),
    user_id: DEV_USER_ID,
    status: 'initiated',
    scan_type: scanType,
    device_model: deviceModel ?? 'iPhone Dev Device',
    app_version: appVersion ?? '0.1.0-dev',
    created_at: createdAt,
    completed_at: null,
  };
  devSessions.set(session.id, session);
  return session;
}

function completeDevSession(sessionId: string, payload: ScanResultPayload): ScanResult {
  ensureDevSeedData();
  const session = devSessions.get(sessionId);
  if (!session) {
    throw new Error(`Unknown dev scan session: ${sessionId}`);
  }

  const completedAt = new Date().toISOString();
  const result: ScanResult = {
    id: nextDevResultId(),
    session_id: sessionId,
    user_id: DEV_USER_ID,
    hr_bpm: payload.hr_bpm ?? (session.scan_type === 'deep_dive' ? 67 : 70),
    hrv_ms: payload.hrv_ms ?? (session.scan_type === 'deep_dive' ? 52 : 46),
    spo2: session.scan_type === 'deep_dive' ? 98 : 99,
    stiffness_index: session.scan_type === 'deep_dive' ? 6.5 : null,
    respiratory_rate: payload.respiratory_rate ?? 12,
    voice_jitter_pct: session.scan_type === 'deep_dive' ? null : payload.voice_jitter_pct ?? 0.5,
    voice_shimmer_pct: session.scan_type === 'deep_dive' ? null : payload.voice_shimmer_pct ?? 1.5,
    quality_score: payload.quality_score,
    flags: payload.flags,
    trend_alert: null,
    created_at: completedAt,
  };

  devSessions.set(sessionId, {
    ...session,
    status: 'completed',
    completed_at: completedAt,
  });
  devResults.set(sessionId, result);

  return result;
}

const coreHttp: AxiosInstance = axios.create({
  baseURL: `${CORE_BASE_URL}/api/v1`,
  timeout: 15_000,
  headers: { 'Content-Type': 'application/json' },
});

type RequestConfig = {
  headers: {
    Authorization?: string;
  };
};

function authConfig(accessToken: string | null): RequestConfig {
  return accessToken ? { headers: { Authorization: `Bearer ${accessToken}` } } : { headers: {} };
}

function requireCoreAccessToken(): string {
  if (coreAccessToken) {
    return coreAccessToken;
  }
  throw new Error('You are not authenticated. Sign in before using service-core APIs.');
}

export function configureCoreAccessToken(accessToken: string | null): void {
  coreAccessToken = accessToken?.trim() ? accessToken.trim() : null;
}

let onTokenRefresh: (() => Promise<string | null>) | null = null;
let isRefreshing = false;
let failedQueue: { resolve: (value: string | null) => void; reject: (reason?: unknown) => void }[] = [];

const processQueue = (error: Error | null, token: string | null = null) => {
  failedQueue.forEach((prom) => {
    if (error) {
      prom.reject(error);
    } else {
      prom.resolve(token);
    }
  });
  failedQueue = [];
};

export function setupAuthInterceptor(refreshCallback: () => Promise<string | null>) {
  onTokenRefresh = refreshCallback;
}

coreHttp.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    if (error.response?.status === 401 && originalRequest && !originalRequest._retry) {
      if (isRefreshing) {
        return new Promise<string | null>((resolve, reject) => {
          failedQueue.push({ resolve, reject });
        })
          .then((token) => {
            if (token) {
              originalRequest.headers.Authorization = `Bearer ${token}`;
            }
            return coreHttp(originalRequest);
          })
          .catch((err) => Promise.reject(err));
      }

      originalRequest._retry = true;
      isRefreshing = true;

      if (!onTokenRefresh) {
        isRefreshing = false;
        return Promise.reject(error);
      }

      try {
        const token = await onTokenRefresh();
        if (token) {
          processQueue(null, token);
          originalRequest.headers.Authorization = `Bearer ${token}`;
          return coreHttp(originalRequest);
        } else {
          processQueue(new Error('Refresh failed'));
          return Promise.reject(error);
        }
      } catch (err) {
        processQueue(err as Error);
        return Promise.reject(err);
      } finally {
        isRefreshing = false;
      }
    }
    return Promise.reject(error);
  }
);

// ─── Auth ────────────────────────────────────────────────────────────────────

export async function getCurrentUserProfile(): Promise<CoreUserProfile> {
  if (DEV_BYPASS) {
    return DEV_USER;
  }
  const { data } = await coreHttp.get<CoreUserProfile>(
    '/auth/me',
    authConfig(requireCoreAccessToken())
  );
  return data;
}

// ─── Consent ─────────────────────────────────────────────────────────────────

export async function grantConsent(
  consentVersion = '1.0',
  purpose = 'wellness_screening'
): Promise<ConsentRecord> {
  if (DEV_BYPASS) {
    devConsentGranted = true;
    return {
      id: nextDevFeedbackId(),
      user_id: DEV_USER_ID,
      action: 'granted',
      consent_version: consentVersion,
      purpose,
      created_at: new Date().toISOString(),
      deletion_scheduled_at: null,
    };
  }
  const { data } = await coreHttp.post<ConsentRecord>(
    '/consent',
    {
      consent_version: consentVersion,
      purpose,
    },
    authConfig(requireCoreAccessToken())
  );
  return data;
}

export async function revokeConsent(): Promise<ConsentRecord> {
  if (DEV_BYPASS) {
    devConsentGranted = false;
    return {
      id: nextDevFeedbackId(),
      user_id: DEV_USER_ID,
      action: 'revoked',
      consent_version: '1.0',
      purpose: 'wellness_screening',
      created_at: new Date().toISOString(),
      deletion_scheduled_at: null,
    };
  }
  const { data } = await coreHttp.post<ConsentRecord>(
    '/consent/revoke',
    {},
    authConfig(requireCoreAccessToken())
  );
  return data;
}

export async function requestDeletion(): Promise<ConsentRecord> {
  if (DEV_BYPASS) {
    devDeletionRequested = true;
    return {
      id: nextDevFeedbackId(),
      user_id: DEV_USER_ID,
      action: 'deletion_requested',
      consent_version: '1.0',
      purpose: 'wellness_screening',
      created_at: new Date().toISOString(),
      deletion_scheduled_at: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString(),
    };
  }
  const { data } = await coreHttp.post<ConsentRecord>(
    '/consent/deletion-request',
    {},
    authConfig(requireCoreAccessToken())
  );
  return data;
}

export async function getConsentStatus(): Promise<ConsentStatus> {
  if (DEV_BYPASS) {
    return {
      user_id: DEV_USER_ID,
      has_active_consent: devConsentGranted,
      consent_version: devConsentGranted ? '1.0' : null,
      granted_at: devConsentGranted ? devIso(6) : null,
      revoked_at: devConsentGranted ? null : new Date().toISOString(),
      deletion_requested: devDeletionRequested,
      deletion_scheduled_at: devDeletionRequested
        ? new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString()
        : null,
    };
  }
  const { data } = await coreHttp.get<ConsentStatus>(
    '/consent/status',
    authConfig(requireCoreAccessToken())
  );
  return data;
}

// ─── Scans ────────────────────────────────────────────────────────────────────

export async function createScanSession(
  scanType: ScanType,
  deviceModel?: string,
  appVersion?: string
): Promise<ScanSession> {
  if (DEV_BYPASS) {
    return createDevSession(scanType, deviceModel, appVersion);
  }
  const { data } = await coreHttp.post<ScanSession>(
    '/scans/sessions',
    {
      scan_type: scanType,
      device_model: deviceModel,
      app_version: appVersion,
    },
    authConfig(requireCoreAccessToken())
  );
  return data;
}

export async function completeScanSession(
  sessionId: string,
  payload: ScanResultPayload
): Promise<ScanResult> {
  if (DEV_BYPASS) {
    return completeDevSession(sessionId, payload);
  }
  const { data } = await coreHttp.put<ScanResult>(
    `/scans/sessions/${sessionId}/complete`,
    payload,
    authConfig(requireCoreAccessToken())
  );
  return data;
}

export async function getScanSession(sessionId: string): Promise<ScanSessionWithResult> {
  if (DEV_BYPASS) {
    ensureDevSeedData();
    const session = devSessions.get(sessionId);
    if (!session) {
      throw new Error(`Unknown dev scan session: ${sessionId}`);
    }
    return {
      session,
      result: devResults.get(sessionId) ?? null,
    };
  }
  const { data } = await coreHttp.get<ScanSessionWithResult>(
    `/scans/sessions/${sessionId}`,
    authConfig(requireCoreAccessToken())
  );
  return data;
}

export async function getScanHistory(
  page = 1,
  pageSize = 20
): Promise<ScanHistoryPage> {
  if (DEV_BYPASS) {
    return buildDevHistory(page, pageSize);
  }
  const { data } = await coreHttp.get<ScanHistoryPage>('/scans/sessions/history', {
    ...authConfig(requireCoreAccessToken()),
    params: {
      page,
      page_size: pageSize,
    },
  });
  return data;
}

export async function getCurrentVitalityStreak(): Promise<VitalityStreak> {
  if (DEV_BYPASS) {
    return buildDevStreak();
  }
  const { data } = await coreHttp.get<VitalityStreak>(
    '/business/vitality-streak',
    authConfig(requireCoreAccessToken())
  );
  return data;
}

export async function getLatestVitalityReport(): Promise<VitalityReport | null> {
  if (DEV_BYPASS) {
    return buildDevVitalityReport();
  }
  try {
    const { data } = await coreHttp.get<VitalityReport>(
      '/reports/latest',
      authConfig(requireCoreAccessToken())
    );
    return data;
  } catch (error) {
    if (axios.isAxiosError(error) && error.response?.status === 404) {
      return null;
    }
    throw error;
  }
}

export async function listSocialConnections(): Promise<SocialConnection[]> {
  if (DEV_BYPASS) {
    return DEV_CONNECTIONS;
  }
  const { data } = await coreHttp.get<SocialConnection[]>(
    '/social/connections',
    authConfig(requireCoreAccessToken())
  );
  return data;
}

// ─── Feedback ────────────────────────────────────────────────────────────────

export async function submitScanFeedback(payload: ScanFeedbackPayload): Promise<ScanFeedback> {
  if (DEV_BYPASS) {
    const feedback: ScanFeedback = {
      id: nextDevFeedbackId(),
      session_id: payload.session_id,
      user_id: DEV_USER_ID,
      useful_response: payload.useful_response,
      nps_score: payload.nps_score ?? null,
      comment: payload.comment ?? null,
      created_at: new Date().toISOString(),
    };
    devFeedbackBySession.set(payload.session_id, feedback);
    return feedback;
  }
  const { data } = await coreHttp.post<ScanFeedback>(
    '/feedback',
    payload,
    authConfig(requireCoreAccessToken())
  );
  return data;
}

export async function getFeedbackForSession(sessionId: string): Promise<ScanFeedback | null> {
  if (DEV_BYPASS) {
    return devFeedbackBySession.get(sessionId) ?? null;
  }
  try {
    const { data } = await coreHttp.get<ScanFeedback>(
      `/feedback/sessions/${sessionId}`,
      authConfig(requireCoreAccessToken())
    );
    return data;
  } catch (error) {
    if (axios.isAxiosError(error) && error.response?.status === 404) {
      return null;
    }
    throw error;
  }
}
