import { buildValidationCsv, buildValidationCsvFileName } from '../src/utils/validationCsv';

describe('validationCsv', () => {
  const input = {
    sessionId: 'session-123',
    scanType: 'standard' as const,
    expectedScanDurationMs: 30_000,
    cameraResult: {
      quality: {
        lighting_score: 0.91,
        motion_score: 0.98,
        face_confidence: 0.93,
        audio_snr_db: 20,
      },
      quality_score: 0.88,
      frame_data: [
        { t_ms: 0, r_mean: 100.1, g_mean: 110.2, b_mean: 90.3 },
        { t_ms: 33.3, r_mean: 100.4, g_mean: 110.5, b_mean: 90.6 },
      ],
      frame_r_mean: 100.25,
      frame_g_mean: 110.35,
      frame_b_mean: 90.45,
      capture_started_at: '2026-04-10T16:00:00.000Z',
      capture_completed_at: '2026-04-10T16:00:30.000Z',
      capture_duration_ms: 30_000,
    },
    rppgResult: {
      hr_bpm: 71.2,
      hrv_ms: 41.8,
      respiratory_rate: 15.3,
      quality_score: 0.42,
      flags: ['low_framerate_upsampled'],
    },
  };

  it('preserves the raw trace columns needed by the offline validator', () => {
    const csv = buildValidationCsv(input);
    const [header, firstRow] = csv.split('\n');

    expect(header.startsWith('t_ms,r_mean,g_mean,b_mean,')).toBe(true);
    expect(firstRow.startsWith('0,100.1,110.2,90.3,')).toBe(true);
  });

  it('includes session metadata and derived outputs on every frame row', () => {
    const csv = buildValidationCsv(input);
    const lines = csv.split('\n');

    expect(lines).toHaveLength(3);
    expect(lines[1]).toContain('session-123');
    expect(lines[1]).toContain('2026-04-10T16:00:00.000Z');
    expect(lines[1]).toContain('71.2');
    expect(lines[1]).toContain('low_framerate_upsampled');
  });

  it('builds a stable file name with scan type and capture timestamp', () => {
    expect(buildValidationCsvFileName(input)).toBe(
      'pranascan-standard-20260410T160000Z-session-123.csv'
    );
  });
});
