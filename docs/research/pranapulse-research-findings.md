# PranaPulse Research Findings: rPPG Scientific Plausibility & Competitive Landscape

This document summarizes the findings from the research phase addressing the scientific plausibility of our rPPG pipeline and the 2026 competitive landscape, aimed at informing the upcoming PRD on the "Nudge Architecture".

## Task 1: Scientific Plausibility

**Question:** Validate the plausibility of using our current 30 FPS POS/CHROM rPPG pipeline to capture reliable long-term trends for HR and HRV. Specifically, identify the 'Signal Decay' factors for non-contact sensors compared to clinical ECG.

### 30 FPS POS/CHROM Reliability
Using a 30 FPS pipeline with Plane-Orthogonal-to-Skin (POS) and Chrominance-based (CHROM) methods is **scientifically plausible and robust** for capturing reliable long-term HR and HRV trends, provided conditions are controlled. 

- **Sufficiency of 30 FPS:** 30 FPS is widely accepted as an adequate benchmark in literature for robust rPPG performance. While higher frame rates can map subtler waveforms, 30 FPS is enough for accurate HR and time-domain HRV estimations in stationary users.
- **Algorithm Performance:** Both POS and CHROM are highly effective at motion-induced noise suppression compared to older ICA approaches. POS, in particular, projects the skin signal onto a plane orthogonal to the skin tone, offering distinct advantages against lighting variations.

### Signal Decay Factors (rPPG vs. Clinical ECG)
Unlike clinical ECG, which measures direct electrical activity and relies on a high sampling rate (often >200 Hz), optical rPPG naturally suffers from environmental "signal decay". The primary factors include:

1. **Motion Artifacts:** The leading cause of decay. Minor head movements, facial expressions (talking, smiling), and body shifts disrupt Region of Interest (ROI) tracking and inject optical noise that masks the subtle pulse waveform.
2. **Illumination Variations:** rPPG relies on light reflection. Changes in ambient lighting, shadows, or screen glare directly cause baseline shifts or amplitude fluctuations in the RGB channels.
3. **Sampling Rate Aliasing:** At 30 FPS, the temporal distance between frames (~33ms) limits the ability to distinctly resolve complex high-frequency HRV features (like the exact dicrotic notch) compared to a continuous ECG electrical trace. 
4. **Skin Tone Variances:** Melanin concentration alters light reflection. Without robust auto-exposure and ROI tuning, darker skin tones can lead to a reduced Signal-to-Noise Ratio (SNR), causing signal decay.

> [!TIP]
> To strengthen the PranaPulse Action Engine, focus on robust **ROI tracking algorithms** and **motion-compensation/quality-flagging**. Rejecting highly artifacted windows (when a user is speaking or moving) is better for long-term HRV trending than trying to aggressively smooth corrupted data.

---

## Task 2: Competitive Market Audit (2026)

**Question:** Perform a market audit of 2026 competitors using rPPG. How do they handle the 'Social Wellness' aspect, and where is the white space for our 'Vitality Circles' and 'Glow' aesthetic?

### 2026 rPPG Competitor Landscape
The rPPG market has shifted from hardware to Software-as-a-Medical-Device (SaMD) embedded in apps. Key pure-play algorithms and platform competitors include:
- **Binah.ai & Shen.ai:** Leaders in B2B integrations, focusing on medical-grade vital extraction through smartphone scans.
- **FaceHeart & PanopticAI:** Specialists in compliance, telehealth workflow integrations, and clinical RPM (Remote Patient Monitoring).
- **IntelliProve & Veyetals:** Expanding beyond basic vitals into mental stress detection, fatigue, and general health assessments.

### Handling of "Social Wellness"
Currently, competitors handle the "wellness" aspect rigidly. Most apply it strictly via corporate wellness dashboards (e.g., HR portals tracking employee stress distribution) or sterile telehealth RPM portals. Health self-tracking is often presented as isolated, single-player "spot checks" (e.g., staring at the camera for 60 seconds to get a green checkmark). 

### The White Space: 'Vitality Circles' and 'Glow' Aesthetic
There is a massive market gap regarding emotional resonance, community, and aesthetic design in the contactless vitals space. 

> [!IMPORTANT]
> **The White Space:** Competitor clinical dashboards feel medical, sterile, and anxiety-inducing. They remind users of being a "patient."

- **Vitality Circles:** Competitors ignore intrinsic social motivation. Incorporating "Vitality Circles" introduces a multiplayer, community-driven focus on wellness. Rather than just checking an isolated heart rate, users can align on team/community vitality goals, share stress-reduction nudges, and participate in synchronized relaxation features. This transforms rPPG from a "medical measurement" into a "shared wellness experience."
- **'Glow' Aesthetic:** The "Glow" aesthetic counters the clinical UI of established RPMs. By leveraging rich, dynamic visualizations (e.g., glassmorphism, responsive ambient light, glowing auric rings mapped to HRV resonance), the application offers positive reinforcement. This aesthetic lowers monitor anxiety ("white coat syndrome") commonly found in current SaMD apps, encouraging more frequent, relaxed usage which ironically improves the 30 FPS rPPG signal quality by keeping users calmer and more still.

**Conclusion for Nudge Architecture:** PranaPulse should position itself not just as a medical measuring tool, but as a lifestyle vitality enhancer. Use the 30 FPS pipeline to map the user's 'Glow' natively, generating nudges that encourage engagement with their 'Vitality Circles' driven by the backend insights.
