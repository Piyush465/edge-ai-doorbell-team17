# Mission records — PRE-HARDWARE DRAFT

Replace pending observations using actual hardware evidence. Record new numerical predictions before each run.

## Mission 1: The pipe

### Aim
Measure board-received throughput on both ports and distinguish payload, framing and UART overhead.

### Background
UART8N1 carries 10 bits per byte. Native USB CDC is packet-based USB. Returning features consumes bandwidth in the opposite direction and may block compute.

### Prediction
16k f32/i16/i8 payload=64000/32000/16000 B/s;8k i16/i8=16000/8000. UART ideal ceilings=11520/92160/200000. A 13-byte overhead per packet adds fs*13/spp B/s. At 16k, spp8/64/320/1024 adds26000/3250/650/203.125 B/s.

### Method
Run both pipe sweeps; use board samples and board ms for received rates; plot rates by baud and dtype and packet size. Repeat warm measurements and include failures.

### Observations
No physical throughput measurements yet.

### Analysis
Prediction: 115200 cannot carry16k audio in any listed dtype;8k int8 may fit input but feature return can fail. Faster COM must still be measured.

### What we learnt
Understand why host write time is not board receive time.

### LLM log
See docs/LLM_LOG.md; append actual hardware debugging prompts and validation.

## Mission 2: Sampling, quantisation and storage

### Aim
Select representation and preserve all audio through power removal.

### Background
Nyquist limit, aliasing, clipping vs quantisation and volatile/nonvolatile memory.

### Prediction
144s16k int16=4608000 bytes;float32=9216000;int8=2304000. Int16 should give lower quantisation noise.

### Method
offline.py; capacity search; capture --save; unplug all power; verify-flash. Find whine peak at48k and its distance to nearest8k multiple, then compare unfiltered8k peak.

### Observations
Measured laptop SQNR: word int16 81.67 dB, int8 S1 33.48, S.25 11.18; silence71.21,22.98,34.98. Storage and persistence PENDING.

### Analysis
Smaller scale improved silence but clipped speech. Anti-alias plot is supplied; board persistence remains unverified.

### What we learnt
A small scale is not automatically a better format.

### LLM log
See docs/LLM_LOG.md; append actual hardware debugging prompts and validation.

## Mission 3: Board features

### Aim
Implement matching features and sustain arrival rate.

### Background
Symmetric Hann, zero-padding, power spectrum, HTK mel triangles, log floor and optional DCT.

### Prediction
Budget20000us at20ms hop and10000us at10ms. Hypothesis optimized code meets budget; unmeasured.

### Method
Compare original slow baseline vs optimized on each port,10s atspeed1; run feature sweeps and MFCC alternative.

### Observations
Host actual C++ vs NumPy all7199 frames: maximum0.000142572dB, mean0.000002611dB. ESP32 compile passed in GitHub Actions (core 3.3.2). Before/after board timing and actual tolerance PENDING.

### Analysis
Host agreement supports mathematics, not target timing or memory performance.

### What we learnt
FFT changes computational cost while preserving transform definition.

### LLM log
See docs/LLM_LOG.md; append actual hardware debugging prompts and validation.

## Mission 4: Nothing lost

### Aim
Account for every packet/sample/feature and preserve labels.

### Background
Sequence gaps locate omission; CRC detects corruption; frame windows overlap.

### Prediction
7200 DATA packets,2304000 samples,7199 features;7056 labelled frames after boundary exclusion,1176/class. Skips10/11/200:7197 packets,2303040 samples,7194 features.

### Method
Capture full stream, injected skips and speed limits; inspect all counters and first_sample. Dataset created only from returned board features.

### Observations
Host label/quantisation/count tests pass. Physical injected loss and zero-loss dataset PENDING.

### Analysis
Fixed source timeline prevents gaps from relabelling later clips. Five affected windows arise from three omitted packets because windows overlap.

### What we learnt
Data receipt and correct labelling are distinct requirements.

### LLM log
See docs/LLM_LOG.md; append actual hardware debugging prompts and validation.

## Mission 5: Laptop vs board

### Aim
Quantify domain shift and whether it changes held-out predictions.

### Background
Compare same-quantised inputs to isolate implementation, original floats to include representation loss.

### Prediction
Expect int16 to have smaller shift than int8; S.25 may clip speech,8k without filtering aliases whine. Accuracy direction is not guaranteed.

### Method
Four domain captures; per-band/class errors, heatmaps, train-only normalisation, fixed16/8 per-class clip split and nearest centroid.

### Observations
Board comparisons PENDING. Laptop reference classifier result is in measurements.json; no board accuracy claimed.

### Analysis
Small synthetic dataset accuracy has limited generalisation. Never choose split or scale using held-out outcomes.

### What we learnt
Numerical differences need not cause classification differences, and vice versa.

### LLM log
See docs/LLM_LOG.md; append actual hardware debugging prompts and validation.
