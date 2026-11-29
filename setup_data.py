"""Reassemble the unchanged instructor audio archive and verify its SHA256."""
from pathlib import Path
import hashlib
root=Path(__file__).resolve().parent
expected="d27b59fa8004c83b3567a58e38ec5a15268ab26007d6b2f22134d19c258b17b3"
p=root/'speech_pool.npz'
if not p.exists():
    p.write_bytes(b''.join((root/'data'/('speech_pool.part'+str(i))).read_bytes() for i in (1,2)))
if hashlib.sha256(p.read_bytes()).hexdigest()!=expected:
    raise SystemExit('Audio checksum mismatch. Restore the instructor archive; do not edit it.')
print('speech_pool.npz ready; SHA256 verified')
