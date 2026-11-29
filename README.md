# The Doorbell's Ears — Team 17

Edge AI Assignment 2. **Pre-hardware preparation complete; actual board validation and final submission remain pending.**

Start with [Hardware handover](docs/HARDWARE_HANDOFF.md). For a new assistant session paste [Master continuity prompt](docs/MASTER_CONTINUITY_PROMPT.md). The hardware owner continues through submission; the project need not return to Piyush.

## Files
- pipeline.py: quantisation, NumPy log-mel/MFCC, labels and classifier.
- board_link.py: framed serial transport and corrected sent-byte counts.
- doorbell_board_starter/: optimized firmware, retained slow baseline and custom partition.
- run.py: board capture, loss audit, dataset, comparisons, SAVE and persistence verification.
- suite.py: required experiment sweeps.
- offline.py: reproducible laptop evidence and compiled C++ feature agreement.
- make_report.py: creates PDF from honest mission records and current evidence.
- docs/: full requirement map, checkpoints, report text, memo, reflection and LLM disclosure.

`python -m pip install -r requirements.txt`

`python -m unittest discover -s tests -v`

`python offline.py`

`python run.py capture --port COM5 --seconds 3 --out results/smoke`

Run `python setup_data.py` once after downloading the repository; it reconstructs and checks the unchanged instructor speech_pool.npz beside team_audio.py. No team roster is published. The instructor template remains attributed in docs/ORIGINAL_ASSIGNMENT_README.md; its zip/live-demo rules are superseded by the submitted brief.

## Evidence boundary
Host C++ math has been compiled and checked against NumPy. Full Arduino compilation passed in GitHub Actions with Espressif core 3.3.2. Actual timing, USB throughput, post-unplug CRC and board classifier accuracy remain pending. results/offline/laptop_reference.npz is explicitly a laptop reference, not the submission's board dataset. Reports retain PENDING until hardware evidence is collected. Generated code must be understood and LLM assistance disclosed.

Deadline: Monday 30 November2026. Submit GitHub repository, one final PDF and a continuous5-8 minute Drive video through the form linked in the handover. Do not submit the handover archive instead.
