# Complete requirement map

| Requirement | Prepared implementation/evidence | Hardware owner closes |
|---|---|---|
| M1 bytes/s predictions; UART overhead | mission record; payload and 13-byte framing formulas | validate observed rates |
| COM 115200/921600/2000000 + native USB; f32/i16/i8 | suite.py pipe | run both, repeat and plot |
| Real-time 16k all types, 8k i16/i8 | suite.py pipe speed1 combinations | interpret zero loss |
| spp 8/64/320/1024 | suite.py pipe speed0 | plot overhead effects |
| Feature return bytes/s | memo: 181 bytes per 40-mel frame; 9050 B/s | measure bottleneck |
| M2 quantise/pack/unpack, scales, SQNR | pipeline.py; offline measurements | defend setting |
| 48k/8k alias spectra and filter | offline.py aliasing.png | explain whine and alias |
| SRAM longest fit and PSRAM capacity | handoff capacity procedure | measure thresholds |
| SAVE, whole recording, unplug/dump CRC | firmware; run.py verify-flash | verify physically |
| M3 NumPy features and six-class plots | pipeline.py; offline plots | inspect/explain |
| Slow starter timing and lag, both ports | features_baseline.h; USE_BASELINE | compile baseline, capture 10s |
| Optimised <=0.05 dB and before/after timing | host check passed | physical same-quantised errors/timing |
| Fastest rates features off/on | suite.py features + refinement | measure bounds |
| 25ms/10ms + 13 MFCC | suite.py features | record times and 73 B/frame |
| M4 counts, skip 10/11/200, labels | timeline correction, run.py, tests | physical loss evidence |
| Fastest zero-loss COM/USB | feature sweep/refinement | observe limits |
| Board dataset + data card | run.py outputs dataset.npz | final board dataset; complete card |
| M5 per-band/class mean/max errors | comparison.npz + record.json | real captures and interpretation |
| int8 S1, smaller S, 8k no filter | suite.py domain | four full captures |
| Original-float-trained classifier | run.py; fixed stratified clip split | compare paired test accuracies |
| Shipping choice | commitment memo provisional | measured final choice |
| Five records, eight headings | docs/MISSION_RECORDS.md | fill measured evidence |
| LLM log + genuine role reflection | docs/LLM_LOG.md, TEAM_REFLECTION.md | append actual team input |
| PDF + repo + video replacing zip/live demo | make_report.py and handoff script | final report and form |
| All members, continuous 5-8 min, unplug timestamp | handoff video timeline | record/share/test link |
