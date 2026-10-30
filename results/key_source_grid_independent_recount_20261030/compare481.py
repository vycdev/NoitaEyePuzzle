#!/usr/bin/env python3
"""Post-seal comparison with selected producer results; no input generation."""
import hashlib,json,pathlib
P=pathlib.Path(__file__).resolve().parent
B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/key_source_two_lever_corner_20261030')
f=P/'generated/measurements.json'; raw=f.read_bytes(); seal=json.loads((P/'SEAL.json').read_text()); assert hashlib.sha256(raw).hexdigest()==seal['sha256']
x=json.loads(raw)
for filename in ('COARSE.json','CALIBRATION_S2_ONLY.json','PILOT_CONTROL.json','PILOT_FINALIZED.json','VERDICT.json'):
    z=json.loads((B/filename).read_text()); print(filename, 'type',type(z).__name__,'keys',list(z) if isinstance(z,dict) else len(z))
print('ours',x['retained'],x['authoritative_stop'])
