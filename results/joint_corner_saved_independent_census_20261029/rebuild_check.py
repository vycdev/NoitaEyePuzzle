"""Clean rebuild of a sealed aggregate without modifying frozen outputs."""
import hashlib,json
from pathlib import Path
from aggregate import report
from aggregate_oracle import compare
from verify import load
root=Path(__file__).resolve().parent;gen=root/'generated';seal=json.loads((root/'SEAL.json').read_text());p=gen/'main_rows.jsonl'
assert hashlib.sha256(p.read_bytes()).hexdigest()==seal['main_rows_sha256']
pin=json.loads((gen/'SELECTION.json').read_text());expected={(x['trial'],x['cell'],x['control']) for x in pin['identities']};rows=load(p,expected);fresh=report(rows);assert not compare(fresh,rows)
assert fresh==json.loads((gen/'aggregate_clean.json').read_text());out=gen/'aggregate_rebuilt.json';out.write_text(json.dumps(fresh,sort_keys=True,indent=2,allow_nan=False)+'\n');assert hashlib.sha256(out.read_bytes()).hexdigest()==seal['aggregate_sha256']
print('PASS clean aggregate rebuild and independent cohort decisions')
