# Commitment memo — provisional, awaiting physical measurements

To the doorbell client: our candidate design uses 16 kHz filtered mono audio, int16 with a fixed full-scale S=1. The scale is fixed before hearing the recording; it is not selected by looking at future test audio. PCM payload is 32,000 B/s; 320-sample packets add 650 B/s. We propose native USB at speed1; the measured margin over real time is PENDING.

All 144 seconds use 4,608,000 bytes. PSRAM buffers the recording; explicit SAVE copies it into LittleFS flash. Requested N16R8 settings are 16 MiB flash, OPI PSRAM and supplied custom partition. Actual INFO capacity, headroom and post-power-cycle CRC are PENDING. Flash is not an interchangeable synonym for PSRAM.

Features: 30 ms symmetric Hann window, 20 ms hop, 512 FFT, 40 log-mel values. 50 frames/s nominal, 181 framed output bytes each including sample index and compute time: 9050 B/s. Compute budget=20,000 us/frame. At 25/10ms, 13 MFCCs yield 73 bytes/frame or7300 B/s. Measured average/max compute time and scheduling/transport margin are PENDING.

Host C++ mathematical agreement passed at <0.05 dB. Actual board agreement, original-float domain shift, classifier effect and zero-loss evidence are PENDING. No final deployment commitment is justified until these tests pass. The likely failure is configuring the wrong PSRAM/filesystem or overrunning a slow UART while features return; the hardware experiments distinguish these causes.
