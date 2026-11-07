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
    assert physical(m,w['plaintext'],w['naming'],w['h'])==ct;returned+=1;characters+=sum(map(len,ct))
  files.append(dict(output=pin(op),input=pin(ip),witnesses=len(o['witnesses'])))
 # Public source/key replay from committed task code and explicit seeds.
 from kb1185_source import plaintext
 replayed=[];books={b['book']:b for b in read(R/'SOURCES1185.json')['books']}
 for r in read(R/'DEV_INPUT_SEAL1185.json')['rows']:
  a=read(ROOT/r['answer']['path']);seed=a['seed'];rng=random.Random(seed);h=[rng.randrange(3) for _ in range(27)];sig=list(range(83));random.Random(seed+3000).shuffle(sig);pt,prov=plaintext(seed,(ROOT/books[a['book']]['normalized']['path']).read_text());assert h==a['h'] and sig==a['naming'] and pt==a['plaintext'] and prov==a['provenance'];assert physical(a['model'],pt,sig,h)==a['ciphertext']==read(ROOT/r['input']['path'])['ciphertext'];replayed.append(seed)
 pins=[];amend=read(R/'PREPILOT_AMENDMENT1185.json')
 for p in read(R/'PINS1185.json')['files']:
  actual=pin(p['path']);ok=actual==p
  if not ok:assert p['path']=='scripts/kb1185_limit.py' and actual in amend['code']
  pins.append(dict(path=p['path'],original_preserved=ok,documented_prepilot_amendment=not ok))
 # All local generated inputs remain byte-identical to committed input seals.
 for doc in ('DEV_INPUT_SEAL1185.json','LEGALITY_INPUT_SEAL1185.json'):
  for r in read(R/doc)['rows']:assert pin(r['input']['path'])==r['input']
 # Null generator replay, including all original copy/border locks.
 from kb1185_nulls import random_packet,parent_null
 eye=read(G/'inputs/EYE_INPUT1185.json')['ciphertext'];null_replay=[]
 for r in read(R/'LEGALITY_INPUT_SEAL1185.json')['rows']:
  if r['kind']=='Eye':continue
  old=read(ROOT/r['input']['path'])
  if r['kind']=='parent':assert parent_null(eye,r['seed'])==old
  else:assert random_packet(r['seed'],r['kind']=='opening')==old['ciphertext']
  null_replay.append(dict(kind=r['kind'],case=r['case'],seed=r['seed']))
 write(R/'REPLAY1185.json',dict(status='PASS',returned_keys=returned,emitted_characters=characters,key_files=files,dev_seed_replay=replayed,null_seed_replay=null_replay,historical_pins=pins,method='Independent inverse-action card movement; no call into beam or CP encrypter.',no_new_Eye_decode=True));clock('stage4_replay_complete',returned_keys=returned,emitted_characters=characters)
if __name__=='__main__':main()
