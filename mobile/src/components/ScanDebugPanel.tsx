/**
 * ScanDebugPanel — on-device vitals validation overlay.
 *
 * Visible ONLY in dev builds (__DEV__) with EXPO_PUBLIC_DEV_BYPASS_AUTH=true.
 * Shows all raw signal-processing outputs so you can compare against
 * a reference device (Apple Watch / pulse oximeter) and tune constants
 * in rppgProcessor.ts without leaving the scan screen.
 *
 * One-tap clipboard copy lets you paste results into a spreadsheet
 * for tracking accuracy across iterations.
 */

import * as React from 'react';
import { useCallback, useState } from 'react';
import {
  Alert,
  ScrollView,
  Share,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from 'react-native';
import { CameraResult } from './CameraCapture';
import { pranaPulseTheme, withAlpha } from '../theme/pranaPulse';
import { RppgOnDeviceResult } from '../utils/rppgProcessor';
import { exportValidationCsv } from '../utils/validationExport';

interface ScanDebugPanelProps {
  sessionId: string | null;
  cameraResult: CameraResult;
  rppgResult: RppgOnDeviceResult;
  scanType: 'standard' | 'deep_dive';
  scanDurationMs: number;
  onRescan: () => void;
}

function MetricRow({ label, value, highlight }: { label: string; value: string; highlight?: boolean }) {
  return (
    <View style={styles.metricRow}>
      <Text style={styles.metricLabel}>{label}</Text>
      <Text style={[styles.metricValue, highlight && styles.metricValueHighlight]}>{value}</Text>
    </View>
  );
}

function SectionHeader({ title }: { title: string }) {
  return (
    <View style={styles.sectionHeaderRow}>
      <View style={styles.sectionHeaderLine} />
      <Text style={styles.sectionHeaderText}>{title}</Text>
      <View style={styles.sectionHeaderLine} />
    </View>
  );
}

export function ScanDebugPanel({
  sessionId,
  cameraResult,
  rppgResult,
  scanType,
  scanDurationMs,
  onRescan,
}: ScanDebugPanelProps) {
  const [copied, setCopied] = useState(false);
  const [csvExported, setCsvExported] = useState(false);
  const [exportingCsv, setExportingCsv] = useState(false);

  const buildCopyText = useCallback((): string => {
    const estimatedFps =
      cameraResult.capture_duration_ms > 0
        ? (cameraResult.frame_data.length * 1000) / cameraResult.capture_duration_ms
        : null;
    const lines = [
      '=== PranaScan Debug Report ===',
      `Session ID     : ${sessionId ?? '--'}`,
      `Scan Type     : ${scanType}`,
      `Duration      : ${(scanDurationMs / 1000).toFixed(0)}s`,
      `Captured      : ${cameraResult.capture_started_at}`,
      `Completed     : ${cameraResult.capture_completed_at}`,
      `Actual Span   : ${(cameraResult.capture_duration_ms / 1000).toFixed(2)}s`,
      `Est. FPS      : ${estimatedFps?.toFixed(2) ?? '--'}`,
      '',
      '--- Signal Quality ---',
      `Frames        : ${cameraResult.frame_data.length}`,
      `Quality Score : ${(cameraResult.quality_score * 100).toFixed(1)}%`,
      `Lighting      : ${(cameraResult.quality.lighting_score * 100).toFixed(1)}%`,
      `Motion        : ${(cameraResult.quality.motion_score * 100).toFixed(1)}%`,
      `Face Conf     : ${(cameraResult.quality.face_confidence * 100).toFixed(1)}%`,
      '',
      '--- Mean Channels ---',
      `R mean        : ${cameraResult.frame_r_mean?.toFixed(2) ?? '--'}`,
      `G mean        : ${cameraResult.frame_g_mean?.toFixed(2) ?? '--'}`,
      `B mean        : ${cameraResult.frame_b_mean?.toFixed(2) ?? '--'}`,
      '',
      '--- rPPG Vitals ---',
      `HR            : ${rppgResult.hr_bpm?.toFixed(1) ?? '--'} bpm`,
      `HRV (RMSSD)   : ${rppgResult.hrv_ms?.toFixed(1) ?? '--'} ms`,
      `Resp Rate     : ${rppgResult.respiratory_rate?.toFixed(1) ?? '--'} rpm`,
      `Signal Score  : ${(rppgResult.quality_score * 100).toFixed(1)}%`,
      '',
      '--- Flags ---',
      rppgResult.flags.join(', ') || 'none',
      '',
      `Exported At   : ${new Date().toISOString()}`,
    ];
    return lines.join('\n');
  }, [cameraResult, rppgResult, scanType, scanDurationMs, sessionId]);

  const handleCopy = useCallback(async () => {
    try {
      await Share.share({ message: buildCopyText(), title: 'PranaScan Debug Report' });
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // User dismissed — no-op
    }
  }, [buildCopyText]);

  const handleExportCsv = useCallback(async () => {
    setExportingCsv(true);
    try {
      await exportValidationCsv({
        sessionId,
        scanType,
        expectedScanDurationMs: scanDurationMs,
        cameraResult,
        rppgResult,
      });
      setCsvExported(true);
      setTimeout(() => setCsvExported(false), 2000);
    } catch (error) {
      const message =
        error instanceof Error
          ? error.message
          : 'Could not prepare the validation CSV. Please try again.';
      Alert.alert('Export failed', message);
    } finally {
      setExportingCsv(false);
    }
  }, [cameraResult, rppgResult, scanDurationMs, scanType, sessionId]);

  const qualityPct = (cameraResult.quality_score * 100).toFixed(1);
  const signalPct = (rppgResult.quality_score * 100).toFixed(1);

  return (
    <View style={styles.container} testID="scan-debug-panel">
      {/* Header */}
      <View style={styles.header}>
        <View style={styles.devBadge}>
          <Text style={styles.devBadgeText}>DEV</Text>
        </View>
        <Text style={styles.title}>Vitals Debug</Text>
        <Text style={styles.subtitle}>
          {scanType === 'deep_dive' ? 'Contact-PPG Thumb' : 'rPPG Face Scan'} ·{' '}
          {(scanDurationMs / 1000).toFixed(0)}s
        </Text>
      </View>

      <ScrollView showsVerticalScrollIndicator={false} style={styles.scroll}>

        {/* Primary vitals — large display */}
        <View style={styles.vitalsRow}>
          <View style={styles.vitalCard}>
            <Text style={styles.vitalValue}>
              {rppgResult.hr_bpm?.toFixed(0) ?? '--'}
            </Text>
            <Text style={styles.vitalUnit}>bpm</Text>
            <Text style={styles.vitalLabel}>Heart Rate</Text>
          </View>
          <View style={styles.vitalCard}>
            <Text style={styles.vitalValue}>
              {rppgResult.hrv_ms?.toFixed(0) ?? '--'}
            </Text>
            <Text style={styles.vitalUnit}>ms</Text>
            <Text style={styles.vitalLabel}>HRV (RMSSD)</Text>
          </View>
          <View style={styles.vitalCard}>
            <Text style={styles.vitalValue}>
              {rppgResult.respiratory_rate?.toFixed(0) ?? '--'}
            </Text>
            <Text style={styles.vitalUnit}>rpm</Text>
            <Text style={styles.vitalLabel}>Resp Rate</Text>
          </View>
        </View>

        {/* Signal Quality */}
        <SectionHeader title="SIGNAL QUALITY" />
        <MetricRow label="Frames captured" value={String(cameraResult.frame_data.length)} />
        <MetricRow
          label="Capture quality"
          value={`${qualityPct}%`}
          highlight={cameraResult.quality_score > 0.6}
        />
        <MetricRow
          label="Signal quality (rPPG)"
          value={`${signalPct}%`}
          highlight={rppgResult.quality_score > 0.2}
        />
        <MetricRow
          label="Lighting"
          value={`${(cameraResult.quality.lighting_score * 100).toFixed(1)}%`}
        />
        <MetricRow
          label="Motion score"
          value={`${(cameraResult.quality.motion_score * 100).toFixed(1)}%`}
        />
        <MetricRow
          label="Face confidence"
          value={`${(cameraResult.quality.face_confidence * 100).toFixed(1)}%`}
        />

        {/* Channel means */}
        <SectionHeader title="MEAN RGB (ROI 100×100)" />
        <MetricRow label="R channel mean" value={cameraResult.frame_r_mean?.toFixed(3) ?? '--'} />
        <MetricRow label="G channel mean" value={cameraResult.frame_g_mean?.toFixed(3) ?? '--'} />
        <MetricRow label="B channel mean" value={cameraResult.frame_b_mean?.toFixed(3) ?? '--'} />

        {/* Processing flags */}
        <SectionHeader title="PROCESSING FLAGS" />
        {rppgResult.flags.length > 0 ? (
          rppgResult.flags.map((flag) => (
            <View key={flag} style={styles.flagChip}>
              <Text style={styles.flagText}>{flag}</Text>
            </View>
          ))
        ) : (
          <Text style={styles.noFlagsText}>✓ No flags — clean signal</Text>
        )}

        {/* Tuning hints */}
        {rppgResult.hr_bpm == null && (
          <View style={styles.hintBox}>
            <Text style={styles.hintTitle}>Null HR — common causes:</Text>
            <Text style={styles.hintText}>
              • frames &lt; 30 → scan must complete fully{'\n'}
              • flat_signal → ensure skin covers the ROI{'\n'}
              • insufficient_peaks → try lowering MIN_PEAK_PROMINENCE in rppgProcessor.ts
            </Text>
          </View>
        )}

        <View style={styles.bottomPad} />
      </ScrollView>

      {/* Actions */}
      <View style={styles.actions}>
        <TouchableOpacity
          onPress={handleCopy}
          style={styles.secondaryButton}
          testID="debug-copy-btn"
        >
          <Text style={styles.secondaryButtonText}>{copied ? '✓ Shared!' : 'Share Report'}</Text>
        </TouchableOpacity>
        <TouchableOpacity
          onPress={handleExportCsv}
          style={styles.secondaryButton}
          disabled={exportingCsv}
          testID="debug-export-csv-btn"
        >
          <Text style={styles.secondaryButtonText}>
            {exportingCsv ? 'Preparing…' : csvExported ? '✓ CSV Ready' : 'Export CSV'}
          </Text>
        </TouchableOpacity>
        <TouchableOpacity
          onPress={onRescan}
          style={styles.primaryButton}
          testID="debug-rescan-btn"
        >
          <Text style={styles.primaryButtonText}>Re-scan</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0D1510',
    borderRadius: 20,
    overflow: 'hidden',
  },
  header: {
    padding: 18,
    paddingBottom: 14,
    borderBottomWidth: 1,
    borderBottomColor: withAlpha('#FFFFFF', 0.06),
    gap: 4,
  },
  devBadge: {
    alignSelf: 'flex-start',
    backgroundColor: '#F97316',
    borderRadius: 6,
    paddingHorizontal: 8,
    paddingVertical: 3,
    marginBottom: 6,
  },
  devBadgeText: {
    color: '#FFFFFF',
    fontSize: 10,
    fontFamily: pranaPulseTheme.fonts.bold,
    letterSpacing: 1.4,
  },
  title: {
    color: '#FFFFFF',
    fontSize: 20,
    fontFamily: pranaPulseTheme.fonts.extraBold,
    letterSpacing: -0.3,
  },
  subtitle: {
    color: withAlpha('#FFFFFF', 0.5),
    fontSize: 12,
    fontFamily: pranaPulseTheme.fonts.medium,
  },
  scroll: {
    flex: 1,
    paddingHorizontal: 16,
  },

  // Vitals
  vitalsRow: {
    flexDirection: 'row',
    gap: 10,
    marginTop: 18,
    marginBottom: 6,
  },
  vitalCard: {
    flex: 1,
    backgroundColor: withAlpha(pranaPulseTheme.colors.primaryContainer, 0.14),
    borderRadius: 14,
    padding: 14,
    alignItems: 'center',
    gap: 2,
  },
  vitalValue: {
    color: pranaPulseTheme.colors.primary,
    fontSize: 28,
    fontFamily: pranaPulseTheme.fonts.extraBold,
    letterSpacing: -0.5,
  },
  vitalUnit: {
    color: withAlpha(pranaPulseTheme.colors.primary, 0.7),
    fontSize: 11,
    fontFamily: pranaPulseTheme.fonts.bold,
    letterSpacing: 0.5,
  },
  vitalLabel: {
    color: withAlpha('#FFFFFF', 0.55),
    fontSize: 10,
    fontFamily: pranaPulseTheme.fonts.medium,
    textAlign: 'center',
    marginTop: 2,
  },

  // Section headers
  sectionHeaderRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
    marginTop: 20,
    marginBottom: 10,
  },
  sectionHeaderLine: {
    flex: 1,
    height: 1,
    backgroundColor: withAlpha('#FFFFFF', 0.08),
  },
  sectionHeaderText: {
    color: withAlpha('#FFFFFF', 0.35),
    fontSize: 10,
    fontFamily: pranaPulseTheme.fonts.bold,
    letterSpacing: 1.4,
  },

  // Metric rows
  metricRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: 7,
    borderBottomWidth: 1,
    borderBottomColor: withAlpha('#FFFFFF', 0.04),
  },
  metricLabel: {
    color: withAlpha('#FFFFFF', 0.55),
    fontSize: 13,
    fontFamily: pranaPulseTheme.fonts.medium,
  },
  metricValue: {
    color: withAlpha('#FFFFFF', 0.85),
    fontSize: 13,
    fontFamily: pranaPulseTheme.fonts.bold,
    fontVariant: ['tabular-nums'],
  },
  metricValueHighlight: {
    color: pranaPulseTheme.colors.primary,
  },

  // Flags
  flagChip: {
    alignSelf: 'flex-start',
    backgroundColor: withAlpha('#F97316', 0.15),
    borderRadius: 8,
    paddingHorizontal: 10,
    paddingVertical: 5,
    marginBottom: 6,
  },
  flagText: {
    color: '#F97316',
    fontSize: 12,
    fontFamily: pranaPulseTheme.fonts.bold,
    fontVariant: ['tabular-nums'],
  },
  noFlagsText: {
    color: pranaPulseTheme.colors.primary,
    fontSize: 13,
    fontFamily: pranaPulseTheme.fonts.medium,
    paddingVertical: 6,
  },

  // Hint box
  hintBox: {
    backgroundColor: withAlpha('#FFFFFF', 0.04),
    borderRadius: 12,
    padding: 14,
    marginTop: 14,
    gap: 6,
  },
  hintTitle: {
    color: '#F97316',
    fontSize: 13,
    fontFamily: pranaPulseTheme.fonts.bold,
  },
  hintText: {
    color: withAlpha('#FFFFFF', 0.6),
    fontSize: 12,
    fontFamily: pranaPulseTheme.fonts.medium,
    lineHeight: 20,
  },

  // Actions
  actions: {
    padding: 16,
    paddingTop: 12,
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 10,
    borderTopWidth: 1,
    borderTopColor: withAlpha('#FFFFFF', 0.06),
  },
  secondaryButton: {
    flexGrow: 1,
    minWidth: 96,
    borderRadius: pranaPulseTheme.radius.full,
    paddingVertical: 14,
    alignItems: 'center',
    backgroundColor: withAlpha('#FFFFFF', 0.1),
  },
  secondaryButtonText: {
    color: '#FFFFFF',
    fontSize: 14,
    fontFamily: pranaPulseTheme.fonts.bold,
  },
  primaryButton: {
    flexGrow: 1,
    minWidth: 96,
    borderRadius: pranaPulseTheme.radius.full,
    paddingVertical: 14,
    alignItems: 'center',
    backgroundColor: pranaPulseTheme.colors.primary,
  },
  primaryButtonText: {
    color: pranaPulseTheme.colors.onPrimary,
    fontSize: 14,
    fontFamily: pranaPulseTheme.fonts.bold,
  },
  bottomPad: {
    height: 16,
  },
});
