#!/usr/bin/env python3
import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[x]='1'
import sys,json,hashlib,statistics
from pathlib import Path
from scipy.stats import beta
R=Path(__file__).resolve().parent; G=R/'generated'
def h(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def physical(p,k):
 n=p['n'];r=p['reads'];d0=k['deck'];ts=k['actions']
 assert r==list(range(0,2*len(r),2)) and p['shuffle']==[(i+1)%n for i in range(n)] and sorted(d0)==list(range(n)) and len(ts)==len(r)
 for a,t in enumerate(ts):
  assert sorted(t)==list(range(n));m=[i for i in range(n) if i!=t[i]];assert len(m) in (0,3)
  if m:assert t[t[t[m[0]]]]==m[0]
  assert all((t[x]+1)%n!=r[a] for x in r)
 assert len(p['words'])==len(p['cipher'])
 for word,cipher in zip(p['words'],p['cipher']):
  assert len(word)==len(cipher); deck=d0[:]
  for a,c in zip(word,cipher):
   assert deck[r[a]]==c and [j for j,x in enumerate(r) if deck[x]==c]==[a]
   deck=[deck[(ts[a][x]+1)%n] for x in range(n)]
def compare(audit):
 data=json.loads(audit.read_text());rows=data['rows'];assert len(rows)==12 and len({x['seed'] for x in rows})==12
 statuses=('SAT','UNKNOWN_SEARCH','BUILD_OR_LOAD_LIMIT','ERROR','UNSAT_UNCERTIFIED');cells=[]
 for r in rows:
  p=G/(r['tag']+'_packet.json');o=G/(r['tag']+'_output.json');assert h(p)==r['packet_hash'] and h(o)==r['output_hash']; out=json.loads(o.read_text())
  for k in ('status','build_s','load_s','solver_s','extract_s','variables','clauses','stats','process_s'):assert r.get(k)==out.get(k)
  if r['status']=='SAT':physical(json.loads(p.read_text()),out['key']);assert r['verification']=='VALID'
  assert r['status'] in statuses and r['process_s']>=0 and r['verify_s']>=0
  if r['status']=='UNKNOWN_SEARCH':assert r['stats'] is None
 for n in (16,20,24):
  group=[r for r in rows if r['n']==n];assert len(group)==4;x=sum(r['status']=='SAT' for r in group)
  cells.append({'n':n,'a':6,'counts':{s:sum(r['status']==s for r in group) for s in statuses},'interval':[0 if x==0 else float(beta.ppf(.025,x,5-x)),1 if x==4 else float(beta.ppf(.975,x+1,4-x))],'success_solver_median_s':statistics.median(r['solver_s'] for r in group if r['status']=='SAT') if x else None})
 assert cells==data['cells'];return {'cells_match':True,'rows':len(rows),'physical_witnesses':sum(r['status']=='SAT' for r in rows)}
if __name__=='__main__':
 audit=Path(sys.argv[1]); result=compare(audit);data=json.loads(audit.read_text()); text=Path(sys.argv[2]).read_text()
 assert data['verdict'] in text and '600 seconds' in text and '660 seconds' in text
 for c in result['cells_match'] and data['cells']:
  q=c['counts'];assert f"| {c['n']} / {c['a']} | {q['SAT']}/4 | {q['UNKNOWN_SEARCH']} | {q['BUILD_OR_LOAD_LIMIT']} | {q['ERROR']} / {q['UNSAT_UNCERTIFIED']} | [{c['interval'][0]:.4f}, {c['interval'][1]:.4f}] |" in text
 print(json.dumps(result,sort_keys=True))
