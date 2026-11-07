"""Column-exact A27 trigram opening beam; no answer data is accepted."""
from cb1183_common import *
import numpy as np
from cb1183_tfilter import Prefilter
WIDTH=4096;MENU=1024;PARTIAL_TEST=128

def train():
 counts=np.full((28,28,27),.1,dtype=np.float64);uni=np.full(27,.1)
 src=[]
 for x in read(R/'SOURCES1183.json')['books']:
  if x['role']!='TRAIN':continue
  s=(ROOT/x['normalized']['path']).read_text();a=np.array([ABC.index(c)for c in s],dtype=np.int16)
  np.add.at(counts,(np.r_[27,27,a[:-2]],np.r_[27,a[:-1]],a),1);np.add.at(uni,a,1);src.append(x['normalized'])
 # Backoff for sparse contexts, fixed additive pseudocount .1 per trigram.
 tri=np.log(counts/counts.sum(axis=2,keepdims=True));ug=np.log(uni/uni.sum())
 np.savez(G/'trigram1183.npz',tri=tri,unigram=ug)
 write(R/'MODEL1183.json',dict(model=pin(G/'trigram1183.npz'),training=src,alphabet=ABC,width=WIDTH,output=MENU,scoring='Sum of log trigram conditional probabilities over all nine bodies, including repeated shared characters. Fixed .1 pseudocount; corpus stream context, two BOS sentinels at start.',partial_prefilter='At complete cells4 and8 run unchanged PREFILTER1172 on highest128 current partial cribs. Remove only UNSAT; retain all unresolved/untested. At12 run unchanged filter on all final candidates; expose full relation before projection.',beam_pruning='After each glyph class assignment within a column retain best4096 joint prefixes; all nine advance before next clock. Exact all-different across column glyph classes. Lexicographic tie break, no leading spaces.',train_plant_disjoint=True))
 return tri,ug

def column_signature(ct,t):
 groups=[]
 for b in range(9):
  q=next((q for q in groups if ct[q[0]][t]==ct[b][t]),None)
  if q is None:groups.append([b])
  else:q.append(b)
 return groups

def full_relation(rows,ct,n=12):
 return all((rows[i][t]==rows[j][t])==(ct[i][t]==ct[j][t])for t in range(n)for i in range(9)for j in range(i))
def crib_num(a,n=12):return [list(map(int,row[:min(n,OPEN[b])]))for b,row in enumerate(a)]
def prune_pf(pf,arr,n,tag):
 kept=[];stats=collections.Counter()
 for k,a in enumerate(arr):
  z=pf.run([list(map(int,row[:n]))for row in a]);stats[z['status']]+=1
  if z['status']!='UNSAT':kept.append(k)
 return kept,dict(stats)

def generate(ct,seed,mode='trigram',maxout=MENU,partial=True):
 model=np.load(G/'trigram1183.npz');tri=model['tri'];ug=model['unigram'];pf=Prefilter(ct)
 arr=np.zeros((1,9,12),dtype=np.uint8);scores=np.zeros(1);trace=[];partial_stats=[]
 for t in range(12):
  groups=column_signature(ct,t);previous=[]
  for bodies in groups:
   if not len(arr):break
   logits=np.zeros((len(arr),27),dtype=float)
   for b in bodies:
    if mode=='unigram':logits+=ug
    else:
     h1=arr[:,b,t-2]if t>1 else np.full(len(arr),27);h2=arr[:,b,t-1]if t>0 else np.full(len(arr),27);logits+=tri[h1,h2]
   for b in previous:logits[np.arange(len(arr)),arr[:,b,t]]=-np.inf
   if t==0:logits[:,26]=-np.inf
   flat=(logits+scores[:,None]).ravel();N=min(WIDTH,np.isfinite(flat).sum())
   if not N:arr=arr[:0];scores=scores[:0];break
   ix=np.argpartition(-flat,N-1)[:N];old=ix//27;letter=ix%27
   new=arr[old].copy();new[:,bodies,t]=letter[:,None]
   val=flat[ix]
   # Stable deterministic score, then lexicographic complete partial state.
   order=np.lexsort((ix,-val));arr=new[order];scores=val[order]
   previous.append(bodies[0])
  if not len(arr):break
  if mode=='trigram'and partial and t in (3,7):
   tested=min(PARTIAL_TEST,len(arr));good,stats=prune_pf(pf,arr[:tested],t+1,'partial')
   keep=good+list(range(tested,len(arr)));arr=arr[keep];scores=scores[keep];partial_stats.append(dict(cells=t+1,tested=tested,**stats))
  trace.append(dict(cell=t,width=len(arr),best_score=float(scores[0])if len(scores)else None,top1=[''.join(ABC[int(c)]for c in row[:t+1])for row in arr[0]]if len(arr)else None))
 # The complete candidate beam is sealed separately from later evaluation.
 raw=[dict(prefixes=[''.join(ABC[int(c)]for c in row)for row in a],score=float(s))for a,s in zip(arr,scores)]
 out=[];filters=[]
 for index,(a,s)in enumerate(zip(arr,scores)):
  assert full_relation(a,ct)
  z=pf.run([list(map(int,row))for row in a]);filters.append(dict(rank=index+1,**z))
  if z['status']!='UNSAT':out.append(dict(id=f'{mode}_{index+1:05d}',prefixes=raw[index]['prefixes'],score=float(s),beam_rank=index+1,partial_filter=z['status']))
  if len(out)>=maxout:break
 return dict(entries=out,raw_beam=raw,filters=filters,trace=trace,partial_stats=partial_stats,width=WIDTH,mode=mode,seed=seed,complete_column_relation=True)

def decoys(ct,count,seed):
 # Weighted unigram sampling under the complete column relation. Equal output
 # count, deterministic seed and stable generation order, no trigram selection.
 ug=np.exp(np.load(G/'trigram1183.npz')['unigram']);rng=random.Random(seed);out=[];seen=set()
 while len(out)<count:
  rows=[[]for _ in range(9)]
  for t in range(12):
   used=set()
   for bodies in column_signature(ct,t):
    allowed=[a for a in range(27)if a not in used and not(t==0 and a==26)];v=rng.choices(allowed,weights=[ug[a]for a in allowed],k=1)[0];used.add(v)
    for b in bodies:rows[b].append(v)
  sig=tuple(tuple(r)for r in rows)
  if sig in seen:continue
  seen.add(sig);assert full_relation(rows,ct);out.append(dict(id=f'U{len(out):05d}',prefixes=[''.join(ABC[a]for a in row)for row in rows],score=float(sum(np.log(ug[a])for row in rows for a in row)),source='unigram_exact_column'))
 return out

def authored_bank():
 # Unpadded forms: each branch controls its own ordinary word spacing.
 # A keeps a shared opening; the lower branches have independent clauses.
 out=[]
 subjects=['keeper','wanderer','reader','alchemist','guardian','spirit','maker','scribe']
 objects=['altar','ashes','ancient gate','silver eye','stone','sealed door','hidden path','open cave']
 for subject,obj in itertools.product(subjects,objects):
  A='the '+subject+' speaks to you';B='this '+obj+' remembers us';C='this is a '+obj+' of old';D='this is an ancient '+obj;E='this stone bears a mark'
  rows=[A]*3+[B,C,E]+[D]*3
  if all(len(s)>=12 for s in rows):out.append(dict(id=f'A{len(out):04d}',prefixes=[s[:12]for s in rows],source='authored unpadded independent branch spacing'))
 return out
if __name__=='__main__':
 if sys.argv[1]=='train':train()
 else:
  spec=read(sys.argv[1]);out=generate(spec['ct'],spec['seed'],spec.get('mode','trigram'),spec.get('maxout',MENU),spec.get('partial',True));write(sys.argv[2],out)
