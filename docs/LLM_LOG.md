# LLM assistance log

User requested complete pre-hardware preparation and clarified that the Edge AI course permits LLM code if understood. An LLM generated the pipeline, firmware changes, automation and documentation, and inspected/tested them on a host. This is substantial code-generation assistance, not merely proofreading. Team members must review and explain it before submission.

M1 question: How many bytes/s reach the ESP32-S3 over USB? Prediction: bridge UART8N1 has ideal ceilings baud/10 (11,520;92,160;200,000 B/s), less application overhead. Native USB baud field is not its physical data rate; throughput must be measured. No asserted native USB benchmark.
M2 question: How should quantisation and persistence be implemented? Answer: explicit clipping/rounding and fixed scale; preserve PSRAM data to checked LittleFS writes; verify after power removal. Host SQNR evidence recorded; persistence untested.
M3 question: How long does a 512 FFT take on ESP32-S3? Answer: unknown without toolchain/implementation measurement. Working budget prediction: optimized pipeline should target <20,000 us per frame; this is a testable hypothesis, not a claimed timing. Radix-2 reduces transform work from quadratic to NlogN. Host accuracy checked, actual timing pending.
M4 question: How do missing packets affect labels? Answer: count originals via sequence*spp, reset overlapping windows on gaps, label by original first_sample. Simulated count tests passed; physical skip proof pending.
M5 question: How can classifier comparison avoid leakage? Answer: split by clip, train reference centroids and normalisation on train only, test identical held-out clips with laptop and board features. Actual board accuracy pending.

Append later prompts, proposed fixes, what was tested, whether the claim held and how you understood it. Do not remove this generation disclosure.
