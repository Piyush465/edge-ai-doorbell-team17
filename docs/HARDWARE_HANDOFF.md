# Hardware owner: start here

You own continuation through final submission. Piyush does not need to receive the project back. Use MASTER_CONTINUITY_PROMPT.md with the repository in a new assistant session. Never relabel laptop reference data as board data.

## 1. Install and verify

Download/clone the repository. Keep the instructor's unchanged speech_pool.npz next to team_audio.py (included in handover archive if absent from GitHub). Run `python setup_data.py` to reconstruct and checksum the unchanged audio archive. Python 3.10+, then `python -m pip install -r requirements.txt`. Run `python -m unittest discover -s tests -v` and `python offline.py` (the latter needs g++; skip only its compiled check on Windows if g++ unavailable, retain supplied results).

Arduino IDE: install esp32 by Espressif Systems 3.x and record the exact version. Open doorbell_board_starter/doorbell_board_starter.ino. Board ESP32S3 Dev Module; USB CDC On Boot Enabled; PSRAM OPI; Flash Size 16MB; CPU 240MHz; USB Mode Hardware CDC and JTAG. Keep partitions.csv beside the .ino: it supplies a 3 MiB app and approximately 12.94 MiB filesystem, no OTA. Select a compatible custom partition option if required by the installed core. Confirm the build actually uses this CSV and verify INFO, not menu labels alone. Flash mode is independent of PSRAM mode; do not set octal flash just because PSRAM is OPI. Upload using COM/UART. Close Serial Monitor before Python.

These settings require verification against the physical N16R8 marking. Official references:
https://docs.espressif.com/projects/arduino-esp32/en/latest/guides/tools_menu.html
https://docs.espressif.com/projects/arduino-esp32/en/latest/tutorials/partition_table.html

`python board_link.py ports`
`python run.py info --port COM5`

Replace COM5 throughout with the actual native USB port; COM6 below means the bridge port. Identify by unplugging one cable at a time. Both usually appear as COM numbers on Windows. Reset restores UART baud to 921600. Native USB ignores baud selection. INFO must show PSRAM around 8 MiB, flash 16 MiB and enough filesystem space. First use of a fresh filesystem: run `python -c "from board_link import Board; b=Board('COM5'); print(b.cmd('FORMAT')); b.close()"`. FORMAT erases only the recording filesystem; never use it after SAVE or during persistence verification. Mounting does not silently format on failure.

## 2. Short smoke test

`python run.py capture --port COM5 --seconds 3 --out results/smoke`

Read record.json. Require why=end, zero_loss=true, same_quantised_max_error <=0.05 for log-mel, no UART errors. If compilation fails, save the complete error and fix it; firmware compiled successfully for ESP32-S3 using core 3.3.2 in GitHub Actions. This does not prove physical runtime behavior.

## 3. Required experiments (save every output)

Predict each result BEFORE executing; append observations and explanations afterward to docs/MISSION_RECORDS.md. Choose actual team roles; do not claim fabricated role rotation.

- Mission 1: `python suite.py pipe --port COM6 --kind com`; reset afterward. `python suite.py pipe --port COM5 --kind usb`. If a sweep stops due to timeout, preserve failure, reset and resume the remaining combinations from console commands. At slow UART baud, congestion can fail runs; that is evidence, not permission to drop combinations. Warm up once and repeat representative measurements three times. The 3-second throughput estimate has startup bias; repeat chosen settings for 10 seconds. Plot received_payload_Bps by baud and format. Use board received samples and elapsed time, not only pyserial write duration.
- Mission 2: inspect offline aliasing plot and SQNR. SRAM capacity: with features off, try increasing --seconds with --store sram and binary-search around failure; full seconds give one-second resolution. For finer precision, directly call Board.stream with a shorter packed payload/max_bytes. Record largest allocation and measured bytes, then repeat with --store psram. A 144-second float32 payload exceeds 8 MiB; int16 uses 4,608,000 bytes. Use final SAVE and unplug test below.
- Mission 3 baseline: add `#define USE_BASELINE` before includes in the .ino, upload, run 10 seconds at speed=1 on both ports, save under results/baseline/usb and results/baseline/com. Preserve any failure or lag. Remove define, upload optimized version. Run `python suite.py features --port COM5 --kind usb` and bridge counterpart. Find fastest zero-loss rate by refining between last passing and first failing speed. Default compute budget is 20,000 us/frame, alternative hop 10 ms is 10,000 us. Host timing is not ESP32 timing.
- Mission 4: `python run.py capture --port COM5 --skip 10,11,200 --out results/injected_loss`. Expect 7197 DATA packets, 3 sequence gaps, 2,303,040 received samples, 7194 features (5 windows intersect missing samples), no label shift. Bad CRC remains 0 because skipping is not corruption. Repeat speed sweeps on both ports until actual loss or a documented tested upper bound. Never claim an unobserved maximum.
- Mission 5: `python suite.py domain --port COM5 --kind usb`. Four complete 144-second runs: int16, int8 S=1, int8 S=.25, 8k without filtering. Each produces raw board capture, labelled dataset, paired errors, heatmap, and fixed-split nearest-centroid test results. Train only on original filtered float laptop features; quantised reference isolates implementation error. Read comparison.npz for per-band differences and record.json for per-class differences.

## 4. Final demonstration (one continuous 5-8 minute recording)

First rehearse. All four members must appear and each explain a part. Use the validated setting; default below is provisional. Connect only native USB during unplug test so the other cable cannot keep the board powered. If both cables are connected, remove both.

0:00-0:45 member 1: board, both port types and `python run.py info --port COM5`.
0:45-3:30 member 2: `python run.py capture --port COM5 --save --out results/final`. This streams all 144 clips at real time; narrate dtype, scale, filter and features. Summary and SAVE are printed.
3:30-4:15 member 3: explain PSRAM vs flash. Unplug all power, pause visibly, replug, update port if needed. Note exact video timestamp.
4:15-5:15 run `python run.py verify-flash --port COM5 --out results/final`. It calls dump('flash'), compares every byte and CRC to payload.bin, and saves persistence.json. PSRAM should now report empty.
5:15-6:30 member 4: display record.json loss counts; open dataset.npz with NumPy and print shape/frames per class. Explain the loss injection run and boundary exclusion.
6:30-7:30 explain laptop vs board difference, measured compute time and classifier result.

`python -c "import numpy as np; d=np.load('results/final/dataset.npz'); print(d['features'].shape); print(np.unique(d['label'],return_counts=True))"`

SAVE needs space for both old and new recordings plus 8 KiB, intentionally retaining the old recording if there is insufficient room. The supplied partition is large enough for two default int16 recordings. The rename step is not a promise of transactional recovery if power fails DURING SAVE; the assignment cuts power after SAVE succeeds.

## 5. Complete and submit without returning to Piyush

Fill mission records, memo, reflection and data_card.md from actual record.json files. Run `python make_report.py`. Review the generated PDF, ensure no PENDING statements remain for completed requirements and no invented results. Commit code, board dataset and evidence to the same GitHub repo; upload final PDF and 5-8 minute video to the submission form. Video must be Anyone with link can view; test incognito. Sign in using college Google account. Form: https://forms.gle/UTSCCgQUQ5FMHdqT6 . One response per team, editable until deadline Monday 30 November 2026. No zip submission and no live run. Keep unplug timestamp and key numbers ready.

## Repository access for final submission
The repository is public for instructor viewing. Public visibility does not grant push access. The hardware owner can fork it to their own GitHub account, push completed results there and submit that fork, or receive collaborator access from the owner. A fork avoids needing Piyush to take the work back. Update the final repository URL in the report/form if using a fork. Run `python plot_results.py` after captures to produce the summary CSV and available pipe plots.
