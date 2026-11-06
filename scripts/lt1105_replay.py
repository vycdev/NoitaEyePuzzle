"""Deterministic synthetic input regeneration; no Eye access or clock reset."""
from lt1105_model import *
from lt1105_independent import physical_word,prepare_prefix,brute

def regenerate():
 dest=G/'replay';dest.mkdir(parents=True,exist_ok=True);rng=random.Random(1105010000);reduced=[];full=[]
 for i in range(12):
  m=member((0,1),(i%2,),7,2);m['switch']=2+i%2;pt=[[rng.randrange(2) for _ in range(4)] for _ in range(2)];sig=list(range(7));rng.shuffle(sig);ct=encode(m,pt,sig)
  if i%3==2:ct[0][1]=ct[0][0]
  for b,row in enumerate(ct):prepare_prefix(m,b,len(row))
  expected,counts=brute(m,ct);o=census(m,ct,10,65536);assert o['status']=='COMPLETE' and {tuple(map(tuple,w['text'])) for w in o['witnesses']}==expected
  reduced.append(dict(i=i,classes=len(expected),all_namings=counts['namings'],binary_source_words=counts['source_words']));write(dest/f'reduced{i}.json',dict(member=m,plaintext=pt,naming=sig,ciphertext=ct))
 for i in range(4):
  m=member([(0,13),(1,8),(2,20),(4,15)][i],(0,) if i%2==0 else (0,1));pt=[[rng.randrange(27) for _ in range(length)] for length in L];sig=list(range(83));rng.shuffle(sig);ct=encode(m,pt,sig);word,tr=physical_word(m,pt);assert ct==[[sig[x] for x in row] for row in word] and inverse(m,ct,sig)['text']==pt
  p=dest/f'full{i}.json';write(p,dict(member=m,plaintext=pt,naming=sig,ciphertext=ct,tick_counts=tr));expected=read(R/'CONTROLS1105.json')['full_size'][i]['artifact'];assert sha(p)==expected['sha256'];full.append(dict(i=i,byte_exact_original_input=True,artifact=pin(p)))
 ms=all_members();assert ms==read(R/'CATALOGUE_FREEZE1105.json')['members'];write(dest/'catalogue.json',ms)
 result=dict(status='PASS',reduced=reduced,full=full,catalogue=702,Eye_access=False,original_receipts_overwritten=False,timing='Inputs byte-exact; capped search timing/branch receipts are historical, not byte-deterministic.')
 write(dest/'REPLAY.json',result);return result
if __name__=='__main__':
 if sys.argv[1:] not in [[],['--synthetic']]:raise SystemExit('Only --synthetic is supported; no Eye access.')
 o=regenerate();print(canon(dict(status=o['status'],reduced=12,full=4,catalogue=702,Eye_access=False)))
