package com.pranapulse.core.scan.domain.contract;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.junit.jupiter.api.Assumptions.assumeTrue;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.junit.jupiter.api.Test;

class UserFacingFlagsTest {

    /** Flags intelligence emits today that must never reach users. */
    private static final List<String> INTERNAL = List.of(
            "skin_tone_fitzpatrick_type_6",
            "skin_tone_ita_-42.3",
            "skin_tone_metadata_only",
            "skin_tone_calibration_applied",
            "skin_tone_accuracy_note:reduced_pulse_amplitude_accuracy_may_vary",
            "mobile_quality_score:0.4100",
            "spectral_quality_score:0.3100",
            "spectral_snr_db:-1.20",
            "hr_abstained",
            "no_reliable_pulse",
            "abstain_reason:low_spectral_snr",
            "hrv_withheld_low_fps",
            "low_framerate_upsampled",
            "anemia_not_applicable",
            "anemia_not_applicable_reason:no_conjunctival_roi",
            "voice_clip_fraction:0.012",
            "voice_mains_hum_notched:2");

    @Test
    void dropsEveryInternalFlag() {
        assertEquals(List.of(), UserFacingFlags.filter(INTERNAL));
    }

    @Test
    void keepsAllowListedFlagsInOrderWithoutDuplicates() {
        List<String> mixed = List.of(
                "spectral_snr_db:3.10", "low_lighting", "skin_tone_fitzpatrick_type_5",
                "motion_detected", "low_lighting", "anemia_not_applicable", "partial_scan");
        assertEquals(List.of("low_lighting", "motion_detected", "partial_scan"), UserFacingFlags.filter(mixed));
    }

    @Test
    void toleratesNullsAndCase() {
        assertEquals(List.of(), UserFacingFlags.filter(null));
        assertEquals(List.of("borderline_noise"),
                UserFacingFlags.filter(Arrays.asList(null, " Borderline_Noise ")));
    }

    @Test
    void allowListMatchesTheFlagsIntelligenceAcceptsFromClients() throws IOException {
        Path schema = Path.of("..", "service-intelligence", "app", "schemas", "scan.py");
        assumeTrue(Files.exists(schema), "service-intelligence sources not checked out next to service-core");
        String source = Files.readString(schema, StandardCharsets.UTF_8);
        int start = source.indexOf("allowed = {");
        assertTrue(start >= 0, "allowed flag set not found in scan.py");
        String block = source.substring(start, source.indexOf('}', start));
        Matcher m = Pattern.compile("\"([a-z_]+)\"").matcher(block);
        Set<String> python = new HashSet<>();
        while (m.find()) {
            python.add(m.group(1));
        }
        assertEquals(python, UserFacingFlags.ALLOWED);
    }
}
