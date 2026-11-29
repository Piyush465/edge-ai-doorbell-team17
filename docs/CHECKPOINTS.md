# Study checkpoints and engineering decisions

## 0 — Requirements and source audit
Predict: board measurements cannot be established without hardware. Verified: template has unimplemented SAVE, quadratic DFT, default antialias=False, compressed sample indices after losses, END counted as received frame, host bytes_sent includes skipped bytes. Fixes recorded in source. User clarified Edge AI permits generated code if understood. Submission update overrides README zip/live-run rules.
Study: distinguish given code, our additions, theoretical predictions, host checks, and physical measurements.

## 1 — Sampling and quantisation
Question: what changes when fs, dtype or scale changes? Bytes/s = fs*bytes/sample. Pack little-endian. Smaller scale gives finer quantisation but clips peaks. Filtering must precede decimation; aliased content cannot be removed afterward without also affecting real content at that frequency. Read pipeline.py then aliasing.png and SQNR measurements. Team audio remains unchanged.
Prediction: int16 should introduce less noise than int8; smaller S should help quiet content but risk clipping speech. Observed: word SQNR int16 81.67 dB; int8 S1 33.48 dB; int8 S.25 11.18 dB. Silence: 71.21, 22.98, 34.98 dB respectively. These are actual laptop measurements, not board results.

## 2 — Feature computation
Read pipeline.features, then features.h. Frame -> symmetric Hann -> zero padding -> FFT -> power/nfft -> mel triangles -> log floor -> optional orthonormal DCT. FFT computes the same transform more efficiently; it does not change the feature definition. Optimized transform uses stage twiddles computed once per stage position and reused across butterflies (not a persistent table). C++ host worst error 0.000142572 dB on all 7199 default frames; hardware target <=0.05 dB is pending. Do not use host elapsed time as ESP32 compute_us.
Viva: why overlap? why zero padding? why power rather than magnitude? why 10 log10? why a floor? what changes at 8 kHz or hop10?

## 3 — Transport, memory and persistence
Read board_link.frame, Board.stream, firmware runStream, pushSamples, cmdSave. CRC detects corruption; sequence numbers identify omissions. UART is 10 wire bits/byte; native USB CDC is not a UART baud pipe. PSRAM is volatile external RAM; flash persists. SAVE checks capacity and short writes; temporary file reduces partial replacement risk, but a power failure during replacement is not guaranteed safe. Explicit FORMAT avoids erasing recordings silently on mount failure.
Predictions: 4,608,000 bytes for 144 s at 16k int16, 9,216,000 at float32. int16 fits 8 MiB PSRAM but float32 does not. Physical allocation and filesystem checks pending.

## 4 — Loss and labels
Original sample index = packet sequence * fixed samples_per_packet + position within packet. Gaps reset the partial feature window. Wait until next global hop boundary, avoiding features containing absent samples. Samples count remains received samples; first_sample tracks the source timeline. Short packet permitted only as final data packet by sender. Do not use this fixed-packet protocol with arbitrary varying packet sizes.
Boundary rule: retain only frames whose start and end are in the same clip. 143 continuous frames cross boundaries; 7199-143=7056. Packet skips invalidate 5 overlapping windows, not just 3. Tests check indices and counts on a simulated timeline; actual loss injection proof is pending.

## 5 — Domain shift and model
Same-quantised comparison isolates implementation error. Original filtered float comparison includes quantisation/aliasing shifts. Nearest centroid takes per-clip mean+std; split by clip, standardise using training clips only. At 8k both board and reference use 8k; filtered reference is compared to unfiltered transmitted input. MFCC dimensions are not log-mel dB.

## 6 — Handover and remaining evidence
Start HARDWARE_HANDOFF.md, use MASTER_CONTINUITY_PROMPT.md. Every mission still needs its specified real board observations. Report templates are honest drafts, not fabricated completed submission. Fill actual team roles, failures and reflections. Run final demo only after experiments pass.

## 7 — Clean-checkout verification
GitHub Actions run https://github.com/Piyush465/edge-ai-doorbell-team17/actions/runs/46315188618 succeeded for host tests and full ESP32-S3 compilation with Espressif core 3.3.2. No physical runtime measurements are inferred. Audio reassembly matches original SHA256. Team 17 silence FFT peaks measured at 7001 Hz (48k input), alias999 Hz (8k unfiltered), matching abs(7001-8000)=999 Hz at 1 Hz FFT resolution.
