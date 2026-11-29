# Team 17 dataset data card — PRE-HARDWARE DRAFT

Source: instructor-supplied synthesised speech pool, deterministic Team 17 room noise, hum and whine. 144 one-second clips, 24 each of on/off/stop/go/_unknown/_silence. These are synthetic examples, not representative recordings of real doorbell users.

Provisional acquisition: 16 kHz, anti-alias filter enabled, int16 little-endian S=1, native USB at real time, 320 samples/packet. Features: symmetric Hann 480 samples, hop320, FFT512, 40 HTK mel triangles from20 Hz to8 kHz, power/nfft, 10log10 floor1e-10. Frames crossing clip boundaries excluded.

The supplied results/offline/laptop_reference.npz is a NUMPY REFERENCE ONLY. The submission dataset must be results/final/dataset.npz generated from actual board features. Fields: features, label, clip_id, first_sample, source, settings. Expected valid frames=7056, 1176 per class if no loss. Actual board counts: PENDING.

Loss evidence: sequence gaps, bad CRC, packet/sample balance, feature frame indices and returned feature count. Physical zero-loss and deliberate-drop checks: PENDING. File persistence CRC after power removal: PENDING. Save actual outcomes including failures; do not assume success from these predictions.

Model evaluation: fixed stratified 16 train / 8 test clips per class, same test clips across domains; standardisation learned only on train. Possible shared synthetic voices/source properties limit independence and generalisation. Do not use for safety/security decisions, real access control, speaker identification or claims about real human recognition. Small synthetic dataset, noise, clipping and aliasing limit performance. No consent or real-world deployment validation is established here.
