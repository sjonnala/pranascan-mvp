/**
 * useScan hook — orchestrates the full scan flow.
 */

import { useCallback, useState } from 'react';
import { completeScanSession, createScanSession, getScanSession } from '../api/client';
import { ScanResult, ScanResultPayload, ScanSessionWithResult, ScanType } from '../types';
import { DEV_BYPASS_AUTH as DEV_BYPASS } from '../config/devBypass';

// ── Dev bypass ──────────────────────────────────────────────────────────────
// In a dev build (__DEV__) with EXPO_PUBLIC_DEV_BYPASS_AUTH=true, the API client serves mock responses
// so the full scan flow completes on-device without a running backend. Keep
// the console logs here for quick payload inspection during local testing.

// ────────────────────────────────────────────────────────────────────────────

interface ScanErrorDetail {
  message?: string;
  rejection_reason?: string;
}

export type ScanPhase =
  | 'idle'
  | 'creating_session'
  | 'camera'
  | 'voice'
  | 'submitting'
  | 'complete'
  | 'error';

export interface UseScanReturn {
  phase: ScanPhase;
  sessionId: string | null;
  result: ScanResult | null;
  error: string | null;
  startScan: (scanType: ScanType) => Promise<string>;
  submitResults: (payload: ScanResultPayload) => Promise<ScanResult>;
  fetchResult: (sessionId: string) => Promise<ScanSessionWithResult>;
  setPhase: (phase: ScanPhase) => void;
  reset: () => void;
}

export function useScan(): UseScanReturn {
  const [phase, setPhase] = useState<ScanPhase>('idle');
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [result, setResult] = useState<ScanResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const startScan = useCallback(async (scanType: ScanType): Promise<string> => {
    setPhase('creating_session');
    setError(null);

    try {
      if (DEV_BYPASS) {
        console.log(`[DEV] startScan(${scanType})`);
      }
      const session = await createScanSession(scanType);
      setSessionId(session.id);
      setPhase('camera');
      return session.id;
    } catch {
      const message = 'Could not start scan session. Please check your connection.';
      setError(message);
      setPhase('error');
      throw new Error(message);
    }
  }, []);

  const submitResults = useCallback(
    async (payload: ScanResultPayload): Promise<ScanResult> => {
      if (!sessionId) {
        throw new Error('No active session');
      }

      setPhase('submitting');
      setError(null);

      try {
        if (DEV_BYPASS) {
          console.log('[DEV] submitResults payload:', JSON.stringify(payload, null, 2));
        }
        const scanResult = await completeScanSession(sessionId, payload);
        if (DEV_BYPASS) {
          console.log('[DEV] synthetic result:', JSON.stringify(scanResult, null, 2));
        }
        setResult(scanResult);
        setPhase('complete');
        return scanResult;
      } catch (error: unknown) {
        const axiosError = error as { response?: { data?: { detail?: string | ScanErrorDetail } } };
        const detail = axiosError?.response?.data?.detail;
        const message =
          typeof detail === 'object' && detail?.rejection_reason
            ? detail.rejection_reason
            : typeof detail === 'object' && detail?.message
              ? detail.message
              : typeof detail === 'string'
                ? detail
                : 'Scan could not be processed. Please ensure good lighting and minimal movement.';
        setError(message);
        setPhase('error');
        throw new Error(message);
      }
    },
    [sessionId]
  );

  const fetchResult = useCallback(async (sid: string): Promise<ScanSessionWithResult> => {
    return getScanSession(sid);
  }, []);

  const reset = useCallback(() => {
    setPhase('idle');
    setSessionId(null);
    setResult(null);
    setError(null);
  }, []);

  return {
    phase,
    sessionId,
    result,
    error,
    startScan,
    submitResults,
    fetchResult,
    setPhase,
    reset,
  };
}
