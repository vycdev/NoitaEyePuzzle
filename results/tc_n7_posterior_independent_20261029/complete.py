"""Amendment: complete unused ciphertext labels before named-ciphertext audit."""
import datetime,hashlib,json
from pathlib import Path
from finalize import strict,compare,keys_equal,sample_set
H=Path(__file__).resolve().parent;G=H/'generated'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
freeze=json.loads((H/'FREEZE.json').read_text());assert all(sha(H/k)==v for k,v in freeze['code'].items())
inputs=json.loads((G/'ciphertexts.json').read_text());named=json.loads((G/'named_ciphertexts.json').read_text());sample_set([x['index'] for x in inputs],list(range(0,64,8)))
compare(strict((G/'prefix7.json').read_text()),strict((G/'prefix7.replay.json').read_text()));results=[]
for x,y in zip(inputs,named):
 tag=x['tag'];assert tag==y['tag'];keys_equal((G/f'case{tag}.keys').read_text(),(G/f'case{tag}.replay.keys').read_text());o=strict((G/f'case{tag}.json').read_text());compare(o,strict((G/f'case{tag}.replay.json').read_text()))
 text=o['center'];read,shuffle,pairs=o['proofs'][text];R=list(map(int,read));S=list(map(int,shuffle));swaps=[tuple(map(int,pairs[i:i+2])) for i in range(0,6,2)];mapping={};pos=0
 for row in x['ciphertext']:
  d=list(range(7))
  for c in row:
   a=next(a for a in range(3) if d[R[a]]==c)
   if a not in mapping:mapping[a]=len(mapping)
   assert mapping[a]==int(text[pos]);pos+=1
   T=list(range(7));i,j=swaps[a];T[i],T[j]=T[j],T[i];U=[S[T[j]] for j in range(7)];d=[d[v] for v in U]
 inv={v:k for k,v in mapping.items()};lab=y['canonical_to_named'].copy();lab.extend(v for v in range(7) if v not in lab);assert sorted(lab)==list(range(7));pos=0
 for row in y['ciphertext']:
  deck=lab.copy()
  for c in row:
   a=inv[int(text[pos])];pos+=1;assert deck[R[a]]==c
   T=list(range(7));i,j=swaps[a];T[i],T[j]=T[j],T[i];U=[S[T[j]] for j in range(7)];new=[None]*7
   for old in range(7):new[U.index(old)]=deck[old]
   deck=new
 assert pos==468
 results.append({'tag':tag,'used_ciphertext_labels':len(y['canonical_to_named']),'completed_bijection':lab,'verdict':o['verdict'],'positive_classes':len(o['classes']),'zero_source_classes':o['zero_source_classes']})
files=[G/'prefix7.tsv',G/'prefix7.json']+[G/f"case{x['tag']}.{ext}" for x in inputs for ext in ('input','keys','json')]
seal={'status':'COMPLETE','files':{str(p.relative_to(H)):{'bytes':p.stat().st_size,'sha256':sha(p)} for p in files},'freeze_sha256':sha(H/'FREEZE.json'),'certificate_amendment_sha256':sha(H/'complete.py'),'certificates':results,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(H/'OUTPUT_SEAL.json').write_text(json.dumps(seal,indent=2,sort_keys=True)+'\n');print(json.dumps(results))
