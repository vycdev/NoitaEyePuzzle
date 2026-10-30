#!/usr/bin/env python3
"""Independent fixed audit: controls, two-book pilot, full seal, replay and rebuild."""
import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[x]='1'
import hashlib, importlib.util, itertools, json, math, random, re, sys, time, unicodedata
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
SRC=REPO/'results/language_prior_rung_c_n9_20261030'
OUT=Path(sys.argv[2]) if len(sys.argv)>2 else ROOT/'generated/main'
OUT.mkdir(parents=True,exist_ok=True)
def write(name,obj):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(b):return hashlib.sha256(b).hexdigest()
def checkpoint(stage):
 print(stage,time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),flush=True)
def norm(b):
 s=unicodedata.normalize('NFC',b.decode('utf-8-sig')).upper()
 m=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',s)
 if m:s=s[m.end():]
 m=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s)
 if m:s=s[:m.start()]
 s=re.sub('[^A-ZÄÖÅ]+',' ',s).strip()
 return bytes(2 if c==' ' else 0 if c in 'AEIOUYÄÖÅ' else 1 for c in s)
def counts(seqs):
 cs=[Counter() for _ in range(5)]
 for s in seqs:
  for n in range(1,6):cs[n-1].update(s[i:i+n] for i in range(len(s)-n+1))
 return cs
def prob(cs,ctx,x):
 c=cs[len(ctx)];return (c[ctx+bytes([x])]+.5)/(sum(c[ctx+bytes([y])] for y in range(3))+1.5)
def score(cs,s,order):
 return -sum(math.log2(prob(cs,s[max(0,i-order+1):i],x)) for i,x in enumerate(s))
def windows(s):return [s[i:i+52] for i in range(0,len(s)-51,52)]
def find(hay,needle):
 # KMP with no substring search primitive.
 if not needle:return 0
 pi=[0]*len(needle);j=0
 for i in range(1,len(needle)):
  while j and needle[i]!=needle[j]:j=pi[j-1]
  if needle[i]==needle[j]:j+=1
  pi[i]=j
 j=0
 for i,x in enumerate(hay):
  while j and x!=needle[j]:j=pi[j-1]
  if x==needle[j]:j+=1
  if j==len(needle):return i-len(needle)+1
 return -1
def calc(rows):
 cs=counts([r['train'] for r in rows]);table=[]
 for r in rows:
  w=windows(r['val']); bits=[sum(score(cs,b,n) for b in w) for n in range(1,6)]
  table.append(dict(book=r['book'],windows=len(w),tokens=52*len(w),bits=bits,bpc=[x/(52*len(w)) for x in bits],train_tokens=len(r['train']),validation_tokens=len(r['val'])))
 total=sum(x['tokens'] for x in table); pooled=[sum(x['bits'][n] for x in table)/total for n in range(5)]
 return cs,dict(books=table,pooled_bpc=pooled,windows=sum(x['windows'] for x in table),tokens=total,best_order=min(range(1,6),key=lambda n:(pooled[n-1],n)),baseline=math.log2(3))
def serial_counts(cs):return [{k.hex():v for k,v in sorted(c.items())} for c in cs]
def controls():
 assert norm(b'\xef\xbb\xbf*** START OF THE PROJECT GUTENBERG X\nA\tB\n*** END OF THE PROJECT GUTENBERG X')==bytes([0,2,1])
 assert norm('ß  ä\nÖ Å'.encode())==bytes([1,1,2,0,2,0,2,0])
 assert [len(x) for x in windows(bytes(105))]==[52,52]
 cs=counts([bytes([0,1,0]),bytes([2,2])]);assert cs[1][bytes([0,2])]==0
 for n in range(1,6):
  for ctx in itertools.product(range(3),repeat=n-1):assert abs(sum(prob(cs,bytes(ctx),x) for x in range(3))-1)<1e-14
 # Independent short brute force counts and probability.
 seqs=[bytes([0,1,0,2]),bytes([1,1,2])];c=counts(seqs)
 for n in range(1,6):
  for gram in itertools.product(range(3),repeat=n):
   brute=sum(sum(tuple(s[i:i+n])==gram for i in range(len(s)-n+1)) for s in seqs)
   assert c[n-1][bytes(gram)]==brute
 assert abs(score(c,bytes([0,1]),5)-score(c,bytes([0]),5)-score(c,bytes([1]),5))>1e-6
 predictable=counts([bytes([0])*500]);assert score(predictable,bytes([0])*52,5)<52*math.log2(3)
 h=bytes([2])*20+bytes([0,1])*30+bytes([2])*20
 for length in (52,60):assert find(h,bytes([0,1])*(length//2))==20
 assert find(h,bytes([0,1])*31)==-1 and find(h,bytes([0,1])*2)>=0
 # Hash/payload binding catches semantically changed counts, split, book ID, prose even if separately rehashed.
 expected={'counts':serial_counts(c),'splits':[[0,4]],'books':[1],'prose':'frozen'}
 signature=sha(json.dumps(expected,sort_keys=True).encode())
 for key,value in [('counts',[]),('splits',[[0,3]]),('books',[2]),('prose','changed')]:
  bad=dict(expected);bad[key]=value;assert sha(json.dumps(bad,sort_keys=True).encode())!=signature
 return {'status':'PASS','checks':['wrappers BOM NFC uppercase expansion whitespace','boundaries cross-book counts','brute-force n-grams','smoothing mass absent contexts','context reset','predictable beats uniform','injected 52/60 whole bodies and short coincidence','semantic payload hash mutations']}
def read_books():
 design=json.loads((SRC/'SOURCE_DESIGN.json').read_text());manifest=json.loads((REPO/'results/idea_marathon_5_20261028/PROTOCOL.json').read_text())['source']['books'];assert design['books']==manifest
 rows=[]
 for b in design['books']:
  p=REPO/b['path']
  if not p.exists():p=REPO.parent/'NoitaEyePuzzle'/b['path']
  raw=p.read_bytes();assert len(raw)==b['bytes'] and sha(raw)==b['sha256']
  s=norm(raw);n=len(s);a=int(.6*n);v=int(.75*n);q=int(.8*n)
  rows.append(dict(book=b['book'],language=b['language'],pin=b['sha256'],n=n,split=[a,v,q],train=s[:a],val=s[a:v],plant=s[q:]))
 return rows,design

def prefix():
 perms=list(itertools.permutations(range(5)));banks=list(itertools.permutations(range(5),3));cases=0
 # exhaustive one-step pairs, using inverse scatter vs direct gather
 for d in perms:
  inv=[0]*5
  for site,label in enumerate(d):inv[label]=site
  for bank in banks:
   for a,b in itertools.product(range(3),repeat=2):
    x,y=d[bank[a]],d[bank[b]]
    assert (x==y)==(a==b) and bank.index(inv[x])==a and bank.index(inv[y])==b
    cases+=1
 # Any common permutation maps equal states to equal states, independently of banks.
 transitions=0
 for d in perms:
  for u in perms:
   gather=tuple(d[u[i]] for i in range(5));scatter=[0]*5
   for i,j in enumerate(u):scatter[i]=d[j]
   assert tuple(scatter)==gather;transitions+=1
 return {'n5_v4_region':2,'readers':3,'support':'empty in floor(N/2) constructor; explicit enlargement is a different model','physical_read_cases':cases,'common_transition_cases':transitions,'proof':'Common reset plus injective readout makes equal emissions identify equal inputs; deterministic input-indexed actions preserve equal states. First unequal emissions imply unequal inputs. Fixed key only; no cross-key conclusion.'}
def load_model():
 p=REPO/'results/differential_crib_solver_20261029/model.py';pins=json.loads((SRC/'V4_PINS.json').read_text());assert sha(p.read_bytes())==pins['../differential_crib_solver_20261029/model.py']['sha256']
 spec=importlib.util.spec_from_file_location('model445',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def feasible(m):
 p=m.params(6,3);p['f']=3;words=[w for n in range(5) for w in itertools.product(range(3),repeat=n)]
 checked=0
 for seed in range(445100000,445100032):
  k=m.make_key(p,random.Random(seed));cts=m.encode(k,[list(w) for w in words])
  for i in range(len(words)):
   for j in range(i):assert m.lcp(words[i],words[j])==m.lcp(cts[i],cts[j]);checked+=1
 return {'keys':32,'seeds':[445100000,445100031],'words_per_key':len(words),'word_pairs':checked,'scope':'feasible N6 v4 diagnostic'}
def synth(rows,design,m):
 p=design['packet_parameters'];res=[]
 for tag in [436100000,436100001]:
  r=random.Random(tag);row=r.choice(rows);book=list(row['plant']);key=m.make_key(p,r)
  opens=[];z=0;mat=[[0]*9 for _ in range(9)]
  for i in range(9):
   for j in range(i+1,9):mat[i][j]=mat[j][i]=p['prefix'][z];z+=1
  opens=list(map(max,mat))
  def stream(n):
   start=r.randrange(len(book)-n+1);return book[start:start+n],start
  for attempt in range(10000):
   base,start=stream(max(p['lengths']));text=[base[:n] for n in p['lengths']]
   for t,g,ch in p['forks']:
    for child,v in zip(ch,r.sample(range(p['a']),len(ch))):
     for b in child:text[b][t]=v
   for b in range(9):
    for t in range(opens[b]+1,len(text[b])):
     if r.random()<.12:
      v=r.randrange(p['a']-1);text[b][t]=v+(v>=text[b][t])
   length=r.randint(p['motif_min'],p['motif_max']);motif,mi=stream(length)
   for b,offset in zip((1,2),p['motif_offsets']):
    at=r.randint(opens[b]+1,len(text[b])-length-offset)
    for s in (at,at+offset):text[b][s:s+length]=motif
   for t,g,ch in p['forks']:
    child=r.randrange(len(ch));tokens,ti=stream(p['block_length'])
    for b in ch[child]:text[b][t+1:t+1+len(tokens)]=tokens
   if m.tree(text)==p['prefix']:break
  else:raise RuntimeError('source rejection cap')
  packet=dict(tag=tag,params=p,ciphertext=m.encode(key,text));raw=(json.dumps(packet,indent=2,sort_keys=True)+'\n').encode();write('packet%d.json'%tag,packet)
  res.append(dict(tag=tag,book=row['book'],attempts=attempt+1,packet_sha256=sha(raw),plaintext=text,base_window=start))
 return res

def main():
 mode=sys.argv[1];checkpoint(mode+'_start')
 if mode=='controls':write('controls.json',controls());write('prefix.json',prefix());write('feasible.json',feasible(load_model()))
 elif mode=='pilot':
  rows,_=read_books();t=time.monotonic();c,table=calc([rows[0],rows[3]]);elapsed=time.monotonic()-t
  write('pilot.json',dict(elapsed_seconds=elapsed,forecast_doubled_full_and_rebuild_seconds=2*elapsed*9/2*2,table=table))
 elif mode in ('full','rebuild'):
  rows,design=read_books();cs,table=calc(rows)
  write('counts.json',serial_counts(cs));write('table.json',table);write('splits.json',[{k:r[k] for k in ('book','language','pin','n','split')} for r in rows]);write('prefix.json',prefix());write('feasible.json',feasible(load_model()))
  write('source.json',synth(rows,design,load_model()))
 elif mode=='compare':
  rows,_=read_books();table=json.loads((OUT/'table.json').read_text());old=json.loads((SRC/'LM_ENTROPY.json').read_text());sources=json.loads((OUT/'source.json').read_text());seal=json.loads((SRC/'PILOT_INPUT_SEAL.json').read_text())['files']
  diffs=[table['pooled_bpc'][i]-old['orders'][str(i+1)] for i in range(5)]
  assert max(map(abs,diffs))<1e-9 and table['windows']==old['heldout_windows'] and table['tokens']==old['heldout_symbols']
  for r,oldrow in zip(rows,old['source_splits']):
   assert r['book']==oldrow['book'] and r['n']==oldrow['normalized_symbols'] and [0,r['split'][0]]==oldrow['training'] and r['split'][:2]==oldrow['heldout'] and [r['split'][2],r['n']]==oldrow['plants']
  modelpath=REPO.parent/'NoitaEyePuzzle-lane3/results/language_prior_rung_c_n9_20261030/generated/language_model.json'
  reference=json.loads(modelpath.read_text());assert sha(modelpath.read_bytes())==json.loads((SRC/'FREEZE.json').read_text())['files']['generated/language_model.json']
  cs=counts([r['train'] for r in rows]);max_log_delta=0.
  for n in range(1,6):
   for code in range(3**n):
    v=code;gram=[0]*n
    for j in range(n-1,-1,-1):gram[j]=v%3;v//=3
    max_log_delta=max(max_log_delta,abs(math.log2(prob(cs,bytes(gram[:-1]),gram[-1]))-reference['log2_tables'][n-1][code]))
  assert max_log_delta<1e-12
  for s in sources:assert s['packet_sha256']==seal[f'generated/solver/packet{s["tag"]}.input.json']
  matches=[]
  for s in sources:
   for bi,body in enumerate(s['plaintext']):
    for r in rows:
     for part in ('train','val'):
      pos=find(r[part],bytes(body))
      if pos>=0:matches.append(dict(tag=s['tag'],body=bi,book=r['book'],part=part,position=pos))
  splitcheck=[dict(book=r['book'],train_validation_overlap=False,train_plant_overlap=False,validation_plant_overlap=False) for r in rows if 0<=r['split'][0]<=r['split'][1]<=r['split'][2]<=r['n']];assert len(splitcheck)==9
  write('comparison.json',dict(bpc_differences=diffs,max_log_probability_difference=max_log_delta,seal_match=True,queries=18*9*2,matches=matches,split_coordinates=splitcheck,limitation='whole-body exact match only; short coincidences, copied motifs and shared book ancestry persist'))
 elif mode=='verify':
  other=Path(sys.argv[3]);names=['counts.json','table.json','splits.json','source.json','packet436100000.json','packet436100001.json','prefix.json','feasible.json','comparison.json','prose.txt']
  differences=[name for name in names if (OUT/name).read_bytes()!=(other/name).read_bytes()]
  write('rebuild_verification.json',dict(files=names,differences=differences,status='PASS' if not differences else 'FAIL'));assert not differences
 elif mode=='prose':
  t=json.loads((OUT/'table.json').read_text());c=json.loads((OUT/'comparison.json').read_text());p=json.loads((OUT/'prefix.json').read_text())
  (OUT/'prose.txt').write_text('Pooled BPC orders 1–5: '+', '.join(f'{x:.9f}' for x in t['pooled_bpc'])+'. Uniform marginal: '+f"{t['baseline']:.9f}"+'. Full-body exact matches: '+str(len(c['matches']))+'/'+str(c['queries'])+'. N5 support: '+p['support']+'.\n')
 else:raise ValueError(mode)
 checkpoint(mode+'_done')
if __name__=='__main__':main()
