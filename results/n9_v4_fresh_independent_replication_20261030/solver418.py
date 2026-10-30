"""Input-only launcher; hashes checked before every solver invocation.

Paths separate procedures, not OS-level access: this is not technical blinding.
The controller must impose the whole-case 420 second deadline on this process
group. This launcher is preparation only until the pre-pilot checks are complete.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
pins = json.loads((root / 'SOURCE_MANIFEST.json').read_text())
for relative, expected in pins['source_sha256'].items():
    actual = hashlib.sha256((root / relative).read_bytes()).hexdigest()
    if actual != expected:
        raise RuntimeError('source mismatch: ' + relative)
if hashlib.sha256((root / 'generated/search349').read_bytes()).hexdigest() != pins['binary_sha256']:
    raise RuntimeError('compiled search binary mismatch')
if len(sys.argv) != 4:
    raise SystemExit('usage: solver418.py INPUT_RELATIVE STEM SEED')
packet, stem, seed = sys.argv[1:]
if not packet.startswith('generated/solver/') or '..' in Path(packet).parts or '/' in stem:
    raise ValueError('input/stem outside permitted solver path')
sys.path.insert(0, str(root / 'source'))
from solver349 import solve
solve(json.loads((root / packet).read_text()), stem, 60, int(seed))
