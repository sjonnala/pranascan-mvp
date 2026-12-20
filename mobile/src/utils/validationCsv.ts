import { evaluateQuality } from '../hooks/useQualityCheck';
import { FrameSample, QualityMetrics, ScanType } from '../types';
import { RppgOnDeviceResult } from './rppgProcessor';

export interface ValidationExportCameraResult {
  quality: QualityMetrics;
  quality_score: number;
  frame_data: FrameSample[];
  frame_r_mean: number | null;
  frame_g_mean: number | null;
  frame_b_mean: number | null;
  capture_started_at: string;
  capture_completed_at: string;
  capture_duration_ms: number;
}

export interface ValidationCsvInput {
  sessionId: string | null;
  scanType: ScanType;
  expectedScanDurationMs: number;
  cameraResult: ValidationExportCameraResult;
  rppgResult: RppgOnDeviceResult;
}

const VALIDATION_CSV_HEADERS = [
  't_ms',
  'r_mean',
  'g_mean',
  'b_mean',
  'frame_index',
  'captured_at_epoch_ms',
  'captured_at_iso',
  'session_id',
  'scan_type',
  'capture_mode',
  'exported_at',
  'capture_started_epoch_ms',
  'capture_started_at',
  'capture_completed_epoch_ms',
  'capture_completed_at',
  'capture_duration_ms',
  'expected_scan_duration_ms',
  'estimated_fps',
  'frame_count',
  'capture_quality_score',
  'lighting_score',
  'motion_score',
  'face_confidence',
  'audio_snr_db',
  'quality_gate_passed',
  'quality_gate_flags',
  'frame_r_mean_session',
  'frame_g_mean_session',
  'frame_b_mean_session',
  'rppg_hr_bpm',
  'rppg_hrv_ms',
  'rppg_respiratory_rate',
  'rppg_quality_score',
  'rppg_flags',
] as const;

function csvCell(value: string | number | boolean | null | undefined): string {
  if (value == null) {
    return '';
  }
  const text = String(value);
  if (!/[",\n]/.test(text)) {
    return text;
  }
  return `"${text.replace(/"/g, '""')}"`;
}

function toEpochMs(value: string): number | null {
  const epochMs = Date.parse(value);
  return Number.isFinite(epochMs) ? epochMs : null;
}

function toIsoFromEpochMs(value: number | null): string {
  return value == null ? '' : new Date(value).toISOString();
}

function formatTimestampForFile(value: string): string {
  const epochMs = toEpochMs(value);
  const date = epochMs == null ? new Date() : new Date(epochMs);
  const year = date.getUTCFullYear();
  const month = String(date.getUTCMonth() + 1).padStart(2, '0');
  const day = String(date.getUTCDate()).padStart(2, '0');
  const hours = String(date.getUTCHours()).padStart(2, '0');
  const minutes = String(date.getUTCMinutes()).padStart(2, '0');
  const seconds = String(date.getUTCSeconds()).padStart(2, '0');
  return `${year}${month}${day}T${hours}${minutes}${seconds}Z`;
}

function sanitiseSegment(value: string | null | undefined): string {
  if (!value) {
    return 'session';
  }
  const normalised = value.replace(/[^a-z0-9_-]+/gi, '-').replace(/^-+|-+$/g, '');
  return normalised.length > 0 ? normalised : 'session';
}

function captureModeLabel(scanType: ScanType): string {
  return scanType === 'deep_dive' ? 'thumb_contact' : 'face_scan';
}

export function buildValidationCsvFileName(input: ValidationCsvInput): string {
  const timestampPart = formatTimestampForFile(input.cameraResult.capture_started_at);
  const sessionPart = sanitiseSegment(input.sessionId).slice(0, 24);
  return `pranascan-${input.scanType}-${timestampPart}-${sessionPart}.csv`;
}

export function buildValidationCsv(input: ValidationCsvInput): string {
  const exportedAt = new Date().toISOString();
  const captureStartedEpochMs = toEpochMs(input.cameraResult.capture_started_at);
  const captureCompletedEpochMs = toEpochMs(input.cameraResult.capture_completed_at);
  const estimatedFps =
    input.cameraResult.capture_duration_ms > 0
      ? (input.cameraResult.frame_data.length * 1000) / input.cameraResult.capture_duration_ms
      : null;
  const qualityGate = evaluateQuality(input.cameraResult.quality, input.scanType);
  const rows = input.cameraResult.frame_data.map((frame, frameIndex) => {
    const capturedAtEpochMs = captureStartedEpochMs == null ? null : captureStartedEpochMs + frame.t_ms;

    return [
      frame.t_ms,
      frame.r_mean,
      frame.g_mean,
      frame.b_mean,
      frameIndex,
      capturedAtEpochMs,
      toIsoFromEpochMs(capturedAtEpochMs),
      input.sessionId,
      input.scanType,
      captureModeLabel(input.scanType),
      exportedAt,
      captureStartedEpochMs,
      input.cameraResult.capture_started_at,
      captureCompletedEpochMs,
      input.cameraResult.capture_completed_at,
      input.cameraResult.capture_duration_ms,
      input.expectedScanDurationMs,
      estimatedFps == null ? null : estimatedFps.toFixed(4),
      input.cameraResult.frame_data.length,
      input.cameraResult.quality_score,
      input.cameraResult.quality.lighting_score,
      input.cameraResult.quality.motion_score,
      input.cameraResult.quality.face_confidence,
      input.cameraResult.quality.audio_snr_db,
      qualityGate.passed,
      qualityGate.flags.join('|'),
      input.cameraResult.frame_r_mean,
      input.cameraResult.frame_g_mean,
      input.cameraResult.frame_b_mean,
      input.rppgResult.hr_bpm,
      input.rppgResult.hrv_ms,
      input.rppgResult.respiratory_rate,
      input.rppgResult.quality_score,
      input.rppgResult.flags.join('|'),
    ]
      .map(csvCell)
      .join(',');
  });

  return [VALIDATION_CSV_HEADERS.join(','), ...rows].join('\n');
}
