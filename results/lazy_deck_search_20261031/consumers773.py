"""Frozen verdict reducers and renderer. Ledger is mandatory and authenticated."""
import json,hashlib,statistics
from pathlib import Path
LABELS=['FAILED_CONTROL','INCOMPLETE','INSTRUMENT_WEAK','WALL_BROKEN','LAZY_GAIN','LAZY_EVEN','SLOPE_ONLY','FLAT']
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def found(row,require_plant=False):
 return row.get('status')=='FOUND' and row.get('physical') is True and row.get('tree') is True and row.get('source_positive') is True and (not require_plant or row.get('plant') is True)
def exact(row,wrong=False):return wrong or (not row['capped'] or row['DL']==row['L'])
def instrument(rows,random_rows):
 n7=[r for r in rows if r['n']==7];n6=[r for r in rows if r['n']==6]
 good=sum(found(r) for r in n7)>=3 and sum(found(r) for r in n6)>=6
 ours=[r['evaluations'] for r in rows if found(r)];base=[r['evaluations'] for r in random_rows if found(r)]
 better=sum(found(r) for r in rows)>sum(found(r) for r in random_rows) or bool(ours and base and statistics.median(ours)<statistics.median(base))
 return good and better

def finalize(root):
 root=Path(root);ledger_path=root/'LEDGER.json';seal=json.loads((root/'LEDGER_SEAL.json').read_text());assert digest(ledger_path)==seal['sha256']
 l=json.loads(ledger_path.read_text());r=l['repairs'];counts={k:sum(e['kind']==k for e in r) for k in ['logic','no_value','formatting']}
 failed=not l['controls_pass'] or counts['logic']>2 or counts['no_value']>2 or counts['formatting']>3 or any(x.get('status')=='FAILED_CONTROL' for x in l['search_rows'])
 if failed:label='FAILED_CONTROL'
 elif not l['mandatory_complete']:label='INCOMPLETE'
 elif not l['instrument_pass']:label='INSTRUMENT_WEAK'
 else:
  a4=[x for x in l['search_rows'] if x['n']==11 and x['a']==4 and x['phase']=='ladder'];a3=[x for x in l['search_rows'] if x['n']==11 and x['a']==3 and x['phase']=='ladder'];hits=[x for x in a3 if found(x)]
  if sum(found(x) for x in a4)>=2 and any(found(x) and 753500000<=x['tag']<=753500005 for x in a4):label='WALL_BROKEN'
  elif len(hits)>=4:label='LAZY_GAIN' if statistics.median(x['first_cpu'] for x in hits)<=7 else 'LAZY_EVEN'
  elif l['rstar']>=4:label='SLOPE_ONLY'
  else:label='FLAT'
 return dict(label=label,repairs=counts,startup_stalls=l['startup_stalls'],weights=0,eye_run_authorized=False)
def render(root):
 r=finalize(root);return f"Label: {r['label']}\n\nSTARTUP_STALL count: {r['startup_stalls']}. No family weight moves; no Eye run authorization.\n"
def validate(root):
 r=finalize(root);assert r['label'] in LABELS and not r['eye_run_authorized'] and r['weights']==0;assert r['label'] in render(root);return r
