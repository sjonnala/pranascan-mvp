package com.pranapulse.core.scan.domain.contract;

import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;

/**
 * Allow-list of scan flags that may be shown to users (the app's "Scan notes").
 *
 * <p>Intelligence returns internal diagnostics in {@code flags} as well: skin-tone metadata,
 * spectral quality, abstention markers, anaemia applicability and voice DSP values. Those stay in
 * storage for fairness and quality analysis, but API responses carry only the capture-quality
 * flags below, which match the vocabulary service-intelligence accepts from clients
 * ({@code ScanResultSubmit.validate_flags}).
 */
public final class UserFacingFlags {

    public static final Set<String> ALLOWED = Set.of(
            "low_lighting",
            "borderline_lighting",
            "motion_detected",
            "face_not_detected",
            "partial_occlusion_suspected",
            "poor_thumb_contact",
            "borderline_thumb_contact",
            "high_noise",
            "borderline_noise",
            "accented_vowel_accommodated",
            "partial_scan");

    private UserFacingFlags() {
    }

    /** Returns only allow-listed flags, in their original order, without duplicates. */
    public static List<String> filter(List<String> flags) {
        if (flags == null || flags.isEmpty()) {
            return List.of();
        }
        Set<String> kept = new LinkedHashSet<>();
        for (String flag : flags) {
            if (flag == null) {
                continue;
            }
            String normalized = flag.trim().toLowerCase(Locale.ROOT);
            if (ALLOWED.contains(normalized)) {
                kept.add(normalized);
            }
        }
        return List.copyOf(kept);
    }
}
