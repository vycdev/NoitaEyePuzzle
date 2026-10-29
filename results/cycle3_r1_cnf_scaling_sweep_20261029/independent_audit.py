#!/usr/bin/env python3
import json,hashlib,datetime,shutil
from pathlib import Path
from scipy.stats import beta
R=Path(__file__).resolve().parent; G=R/'generated'; D=G/'independent_rebuild'
def h(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def physical(p,k):
 n=p['n'];r=p['reads'];d0=k['deck'];actions=k['actions']
 assert r==[2*i for i in range(len(r))] and p['shuffle']==[(i+1)%n for i in range(n)]
 assert sorted(d0)==list(range(n)) and len(actions)==len(r)
 for a,t in enumerate(actions):
  assert sorted(t)==list(range(n));m=[i for i in range(n) if i!=t[i]];assert len(m) in (0,3)
  if m:assert t[t[t[m[0]]]]==m[0]
  assert all((t[x]+1)%n!=r[a] for x in r)
 for words,cs in zip(p['words'],p['cipher']):
  deck=d0[:]
  for a,c in zip(words,cs):
   assert deck[r[a]]==c and [x for x in range(len(r)) if deck[r[x]]==c]==[a]
   t=actions[a];deck=[deck[(t[x]+1)%n] for x in range(n)]
  assert len(words)==len(cs)
def main():
 if D.exists():shutil.rmtree(D)
 D.mkdir();seal=json.loads((R/'OUTPUT_SEAL.json').read_text());proto=json.loads((R/'PROTOCOL.json').read_text());rows=seal['rows'];assert [(r['n'],r['a'],r['seed']) for r in rows]==[tuple(x) for x in proto['order']]
 cells=[];count=0
 for r in rows:
  seed=r['seed'];pfile=G/f'{seed}_packet.json';ofile=G/f'{seed}_output.json';assert h(pfile)==r['packet_hash'] and h(ofile)==r['output_hash'];p=json.loads(pfile.read_text());o=json.loads(ofile.read_text())
  assert r['status']==o['status'] and r['process_s']==o['process_s'];assert set(p)=={'n','reads','shuffle','words','cipher'} and [len(w) for w in p['words']]==[40,48,56]
  if o['status']=='SAT':physical(p,o['key']);count+=1
  assert o['process_s']>=0
  if o['status'] in ('SAT','UNSAT_UNCERTIFIED'):assert sum(o[k] for k in ('build_s','load_s','solver_s','extract_s'))<=o['process_s']+0.05
  if o['status']=='UNKNOWN_SEARCH':assert o['stats'] is None and o['solver_s']<=120.5
  if o['status']=='BUILD_OR_LOAD_LIMIT':assert o['stats'] is None and o['solver_s'] is None
 for n in (24,28,32,40):
  for a in (6,8):
   group=[r for r in rows if r['n']==n and r['a']==a];assert len(group)==4
   counts={s:sum(r['status']==s for r in group) for s in ('SAT','BUILD_OR_LOAD_LIMIT','UNKNOWN_SEARCH','ERROR','UNSAT_UNCERTIFIED')};x=counts['SAT'];ci=[0 if x==0 else float(beta.ppf(.025,x,5-x)),1 if x==4 else float(beta.ppf(.975,x+1,4-x))];cells.append({'n':n,'a':a,'counts':counts,'sat_exact_95_interval':ci})
 assert cells==json.loads((R/'AUDIT.json').read_text())['cells']
 for n in (24,40):
  p=json.loads((G/f'supplied_{n}_packet.json').read_text());out=json.loads((G/f'supplied_{n}_output.json').read_text());physical(p,out['key']);bad=json.loads((G/f'corrupt_{n}_packet.json').read_text());assert bad['words'][0]==bad['words'][1] and bad['cipher'][0][0]!=bad['cipher'][1][0]
 result={'cells':cells,'valid_witnesses':count,'control_sample':'N24/N40 physical witness and contradictory first emission','timers':'component sum bounded by parent; capped search and unavailable statistics checked','discrepancies':[]};(D/'rebuild.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');(R/'INDEPENDENT_AUDIT.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
