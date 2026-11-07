"""Literal same-ciphertext naming alternatives for the synthetic PORT models."""
from m102_1181_models import *

def one(name,obj):
 raw=raw_encode(name,obj['key'],obj['plaintext']);order=PORT[name];banks={};anchored=collections.defaultdict(set);observed=collections.defaultdict(set);contexts=[]
 for b,row in enumerate(raw):
  ctx=();cc=[]
  for t,x in enumerate(row):
   if reset(b,t):ctx=()
   k=','.join(map(str,ctx));banks[k]=list(bank(obj['key']['bank_seed'],ctx));observed[k].add(obj['plaintext'][b][t]);cc.append(k)
   if t<24:anchored[k].add(obj['plaintext'][b][t])
   ctx=(ctx+(x,))[-order:]
  contexts.append(cc)
 alternative={};bits=0
 for k,T in banks.items():
  available=[a for a in range(27) if a not in anchored[k]];d=len(observed[k]-anchored[k]);bits+=(math.lgamma(len(available)+1)-math.lgamma(len(available)-d+1))/math.log(2);a=T.copy()
  for i,x in enumerate(available):a[x]=T[available[(i+1)%len(available)]]
  alternative[k]=a
 key=dict(sigma=obj['key']['sigma'],charts=obj['key']['charts'],banks=alternative);pt=[[alternative[k].index(x) for k,x in zip(cc,row)] for cc,row in zip(contexts,raw)];assert explicit_encode(name,key,pt)==obj['ciphertext'];assert all(pt[b][:24]==row[:24] for b,row in enumerate(obj['plaintext']));changed=sum(a!=b for a,b in zip(sum(pt,[]),sum(obj['plaintext'],[])))
 op=G/f'outputs/alternative_{name}.json';write(op,dict(name=name,key=key,plaintext=pt,ct=obj['ciphertext'],status='SAT',exact_reencryption=True))
 return dict(name=name,changed_of1027=changed,authorized_NH24_preserved=True,exact_reencryption=True,log2_distinct_named_text_lower_bound=bits,output=pin(op),scope='Cipher model permits arbitrary source. The equality/coloring source-builder law is not imposed on decoder legality. This exact legal ambiguity does not prove a language-prior impossibility or change the owner98%requirement.')

def main():
 rows=[]
 for name in read(R/'DECODER_FREEZE1181.json')['designs']:
  if name not in PORT:continue
  ad=next(x for x in read(R/'A1_FINAL1181.json') if x['name']==name);rows.append(one(name,read(ROOT/ad['artifact']['path'])))
 write(R/'IDENTIFIABILITY1181.json',dict(rows=rows,interpretation='Per-context unanchored letter permutations preserve every output and every NH24 crib. Large flexibility alone does not identify letter names. Canonical-decoder failure is not a family exclusion.'))
if __name__=='__main__':main()
