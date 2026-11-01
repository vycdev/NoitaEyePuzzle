"""Pre-outcome literal reference extraction only; no residual computations."""
import json, pathlib, hashlib
D = pathlib.Path(__file__).resolve().parent
p = D.parent/'observable_erasure_redteam_20261101/TABLES.json'
raw = p.read_bytes()
x = json.loads(raw)
refs = [m for m in x if m['law'] != 'stress']
assert len(refs) == 10
(D/'REFERENCES.json').write_text(json.dumps(refs, sort_keys=True, separators=(',', ':'))+'\n')
(D/'INPUT_PIN.json').write_text(json.dumps({'path':str(p.relative_to(D.parents[1])), 'sha256':hashlib.sha256(raw).hexdigest(), 'purpose':'ten literal reference tables only'}, sort_keys=True)+'\n')
print('Prepared ten literal tables; no scientific outcomes computed.')
