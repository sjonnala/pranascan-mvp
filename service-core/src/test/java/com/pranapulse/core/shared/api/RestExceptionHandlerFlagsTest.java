package com.pranapulse.core.shared.api;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;

import com.pranapulse.core.scan.application.ScanQualityRejectedException;
import com.pranapulse.core.scan.web.ScanQualityRejectedResponse;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.springframework.mock.web.MockHttpServletRequest;

class RestExceptionHandlerFlagsTest {

    @Test
    void qualityRejectionResponseCarriesOnlyUserFacingFlags() {
        ScanQualityRejectedException exception = new ScanQualityRejectedException(
                List.of("low_lighting", "mobile_quality_score:0.1200", "skin_tone_ita_12.0"), "low_lighting");

        ScanQualityRejectedResponse body = new RestExceptionHandler()
                .handleScanQualityRejected(exception, new MockHttpServletRequest("POST", "/api/v1/scans"))
                .getBody();

        assertNotNull(body);
        assertEquals(List.of("low_lighting"), body.flags());
        assertEquals("low_lighting", body.rejectionReason());
    }
}
