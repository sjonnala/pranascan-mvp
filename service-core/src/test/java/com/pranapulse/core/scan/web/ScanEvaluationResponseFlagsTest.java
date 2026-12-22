package com.pranapulse.core.scan.web;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.pranapulse.core.scan.application.ScanEvaluationOutcome;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;

class ScanEvaluationResponseFlagsTest {

    @Test
    void evaluationResponseCarriesOnlyUserFacingFlags() {
        List<String> mixed = List.of(
                "borderline_noise",
                "skin_tone_fitzpatrick_type_6",
                "skin_tone_accuracy_note:reduced_pulse_amplitude_accuracy_may_vary",
                "spectral_snr_db:2.40",
                "anemia_not_applicable",
                "motion_detected");
        ScanEvaluationOutcome outcome = new ScanEvaluationOutcome(72.0, 40.0, null, null, 15.0, null, null,
                0.9, 0.8, 0.97, 0.94, 22.0, mixed, List.of(), true, null, null, null, null, null, null);

        ScanEvaluationResponse response = ScanEvaluationResponse.from(UUID.randomUUID(), outcome);

        assertEquals(List.of("borderline_noise", "motion_detected"), response.flags());
    }
}
