"""Independent physical-card verification of every returned puzzle key."""
from kb1185_common import *
def physical(m,pt,naming,h):
 n=m['n'];assert sorted(naming)==list(range(n));assert len(h)==m['A'] and all(0<=c<m['K'] for c in h)
 inverses=[]
 for u in m['actions']:
  assert sorted(u)==list(range(n));iv=[0]*n
  for dest,src in enumerate(u):iv[src]=dest
  inverses.append(iv)
 out=[]
 for row in pt:
  deck=naming.copy();cy=[]
  for a in row:
   assert 0<=a<m['A'];cy.append(deck[m['bank'][a]]);new=[-1]*n;iv=inverses[h[a]]
   for oldsite,card in enumerate(deck):new[iv[oldsite]]=card
   deck=new
  out.append(cy)
 return out

def engine_input(p):
 toks=Path(p).read_text().split();ix=0
 def take(k,kind=int):
  nonlocal ix
  z=list(map(kind,toks[ix:ix+k]));ix+=k;return z
 head=take(10,float);n,A,K,nb,N=map(int,head[:5]);m=dict(n=n,A=A,K=K,bank=take(A),actions=[take(n) for _ in range(K)]);fh=take(A);sig=take(n);ev=[take(5) for _ in range(N)];assert ix==len(toks)
 ct=[[] for _ in range(nb)]
 for mask,d,g,truth,forced in ev:
  for b in range(nb):
   if mask>>b&1:assert len(ct[b])==d-1;ct[b].append(g)
 return m,ct,ev,nb,fh,sig

def main():
 clock('stage4_replay_before');returned=characters=0;files=[]
 for op in sorted((G/'outputs').glob('*.json')):
  o=read(op)
  if not isinstance(o,dict) or not o.get('witnesses'):continue
  ip=G/f'inputs/{op.stem}.txt'
  if ip.exists():
   m,ct,ev,nb,fh,sig=engine_input(ip)
   for w in o['witnesses']:
    pt=[[] for _ in range(nb)]
    for a,(mask,d,g,truth,forced) in zip(w['letters'],ev):
     assert forced<0 or a==forced
     for b in range(nb):
      if mask>>b&1:pt[b].append(a)
    assert all(c<0 or w['h'][a]==c for a,c in enumerate(fh));assert all(g<0 or w['naming'][x]==g for x,g in enumerate(sig))
    assert physical(m,pt,w['naming'],w['h'])==ct;returned+=1;characters+=sum(map(len,ct))
  else:
   ip=G/f'inputs/{op.stem}.json';x=read(ip);m=x['model'];ct=x['ciphertext']
   for w in o['witnesses']:
    assert x.get('supplied') is None or w['naming']==x['supplied']
    assert x.get('fixed_h') is None or w['h']==x['fixed_h']
    assert physical(m,w['plaintext'],w['naming'],w['h'])==ct;returned+=1;characters+=sum(map(len,ct))
  files.append(dict(output=pin(op),input=pin(ip),witnesses=len(o['witnesses'])))
 # Public source/key replay from committed task code and explicit seeds.
 from kb1185_source import plaintext
 replayed=[];books={b['book']:b for b in read(R/'SOURCES1185.json')['books']}
 for r in read(R/'DEV_INPUT_SEAL1185.json')['rows']:
  a=read(ROOT/r['answer']['path']);seed=a['seed'];rng=random.Random(seed);h=[rng.randrange(3) for _ in range(27)];sig=list(range(83));random.Random(seed+3000).shuffle(sig);pt,prov=plaintext(seed,(ROOT/books[a['book']]['normalized']['path']).read_text());assert h==a['h'] and sig==a['naming'] and pt==a['plaintext'] and prov==a['provenance'];assert physical(a['model'],pt,sig,h)==a['ciphertext']==read(ROOT/r['input']['path'])['ciphertext'];replayed.append(seed)
 # Rebuild the public actions independently from their written coordinate rule.
 model_checks=[]
 for m in read(R/'FREEZE1185.json')['hosts']:
  b=0 if m['name']=='TOPDECK' else 1;expected=[]
  for k in range(3):
   row=[]
   for x in range(83):
    y=(x+1)%83
    if k==1:y=4 if y==1 else 1 if y==4 else y
    if k==2:y=3 if y==2 else 2 if y==3 else y
    row.append(y)
   expected.append(row)
  assert m['actions']==expected and m['bank']==[3*a+b for a in range(27)]
  model_checks.append(dict(host=m['name'],actions=3,bank_sites=27,status='PASS'))
 # Independent finite-score and context-index bookkeeping check.
 import numpy as np
 tables=[];offset=0;norm_error=0.;minimum=0.
 for order in range(1,6):
  z=np.memmap(G/'lm.bin',dtype='<f4',mode='r',offset=offset,shape=(27**order,));offset+=4*27**order;assert np.isfinite(z).all();minimum=min(minimum,float(z.min()));norm_error=max(norm_error,float(np.max(np.abs(np.exp(z.astype(np.float64)).reshape(-1,27).sum(axis=1)-1))));tables.append(z)
 assert norm_error<1e-6
 mm,cc,ee,nb,fh,sig=engine_input(G/'inputs/supplied_key.txt');w=read(G/'outputs/supplied_key.json')['witnesses'][0];ctx=[0]*nb;ln=[0]*nb;score=0.
 for a,(mask,d,g,tr,forced) in zip(w['letters'],ee):
  b=next(b for b in range(nb) if mask>>b&1);score+=float(tables[ln[b]][ctx[b]*27+a]);assert math.isfinite(score)
  for b in range(nb):
   if mask>>b&1:ctx[b]=(ctx[b]*27+a)%(27**4);ln[b]=min(4,ln[b]+1)
 assert abs(score-w['score'])<.02
 write(R/'LM_AUDIT1185.json',dict(status='PASS',all_tables_finite=True,max_conditional_normalization_error=norm_error,minimum_log_probability=minimum,independent_score=score,engine_printed_score=w['score'],printed_score_tolerance=.02,partial_sums_finite=True,events=len(ee)))
 pins=[];amend=read(R/'PREPILOT_AMENDMENT1185.json')
 for p in read(R/'PINS1185.json')['files']:
  actual=pin(p['path']);ok=actual==p
  if not ok:assert p['path']=='scripts/kb1185_limit.py' and actual in amend['code']
  pins.append(dict(path=p['path'],original_preserved=ok,documented_prepilot_amendment=not ok))
 for p in read(R/'FREEZE1185.json')['code']:assert pin(p['path'])==p
 assert pin(read(R/'REPLAY_FREEZE1185.json')['code']['path'])==read(R/'REPLAY_FREEZE1185.json')['code']
 assert pin(read(R/'LM_FREEZE1185.json')['table']['path'])==read(R/'LM_FREEZE1185.json')['table']
 # All local generated inputs remain byte-identical to committed input seals.
 for doc in ('DEV_INPUT_SEAL1185.json','LEGALITY_INPUT_SEAL1185.json'):
  for r in read(R/doc)['rows']:assert pin(r['input']['path'])==r['input']
 # Null generator replay, including all original copy/border locks.
 from kb1185_nulls import random_packet,parent_null
 eye=read(G/'inputs/EYE_INPUT1185.json')['ciphertext'];null_replay=[]
 for r in read(R/'LEGALITY_INPUT_SEAL1185.json')['rows']:
  if r['kind']=='Eye':continue
  old=read(ROOT/r['input']['path'])
  if r['kind']=='parent':assert (json.dumps(parent_null(eye,r['seed']),sort_keys=True,indent=2,allow_nan=False)+'\n').encode()==(ROOT/r['input']['path']).read_bytes()
  else:assert random_packet(r['seed'],r['kind']=='opening')==old['ciphertext']
  null_replay.append(dict(kind=r['kind'],case=r['case'],seed=r['seed']))
 write(R/'REPLAY1185.json',dict(status='PASS',returned_keys=returned,emitted_characters=characters,key_files=files,dev_seed_replay=replayed,null_seed_replay=null_replay,historical_pins=pins,method='Independent inverse-action card movement; no call into beam or CP encrypter.',public_model_checks=model_checks,no_new_Eye_decode=True));clock('stage4_replay_complete',returned_keys=returned,emitted_characters=characters)
if __name__=='__main__':main()
