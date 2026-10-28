"""Exact finite certificate scan and synthetic validation. No raw Eye input."""
import sys
sys.dont_write_bytecode=True
from affine_bombe_20261029 import *
import numpy as np
BIN=GEN/'affine_scan'

def stream(H):return '18\n'+''.join(str(len(h['arrows']))+'\n'+''.join(f'{x} {y}\n' for x,y in h['arrows']) for h in H)
def scan(H,mode=0):
 r=json.loads(subprocess.run([str(BIN),str(mode),'90'],input=stream(H),text=True,capture_output=True,check=True).stdout)
 assert r['complete_length']==6 and not r['timed'],r
 for c in r['certificates']:verify(H,c,mode)
 return r

def verify(H,c,mode):
 G=[]
 for h in H:
  a=dict(h['arrows']);G.extend([a,{v:k for k,v in a.items()}])
 action=[]
 for x in range(83):
  y=x
  for i in c['word']:
   y=G[i].get(y)
   if y is None:break
  if y is not None:action.append([x,y])
 assert action==c['action']
 f=sum(x==y for x,y in action);m=sum(x!=y for x,y in action)
 assert sum(1<<(j//2) for j in set(j//2*2 for j in c['word']))==c['mask']
 if c['type']=='affine_fixed2_moved1':assert f>=2 and m
 elif mode==1:assert f>=1 and m
 else:
  parity=0
  for j in c['word']:parity^=1<<(j//2)
  assert mode==2 and parity==0 and f>=1 and m
 return True

def maxima(certs):
 bad=np.zeros(1<<18,dtype=np.bool_)
 for c in certs:bad[c['mask']]=True
 for i in range(18):
  a=bad.reshape(-1,2,1<<i);a[:,1,:]|=a[:,0,:]
 sizes=np.fromiter((i.bit_count() for i in range(1<<18)),dtype=np.int8,count=1<<18)
 best=int(sizes[~bad].max());mm=np.flatnonzero((sizes==best)&~bad).tolist()
 # Lexicographic selected map tuple, without access to planted clean IDs.
 sets=[tuple(i for i in range(18) if m>>i&1) for m in mm];selected=min(sets)
 return dict(size=best,selected=list(selected),count=len(mm),masks=mm,intersection=[i for i in range(18) if all(m>>i&1 for m in mm)])

def plant(H,rng,kind):
 phi=rng.sample(range(83),83);inv=[phi.index(i) for i in range(83)];out=[]
 for i,h in enumerate(H):
  a=1 if kind=='translations' else rng.choice([1,82]) if kind=='dihedral' else [1,82,rng.randrange(1,83)][i%3]
  b=rng.randrange(1,83) if a==1 else rng.randrange(83)
  out.append({**h,'arrows':[[x,inv[(a*phi[x]+b)%83]] for x,y in h['arrows']]})
 corrupted=[]
 if kind=='corrupted':
  corrupted=rng.sample(range(18),3)
  for i in corrupted:out[i]['arrows']=[[x,y] for (x,_),y in zip(out[i]['arrows'],rng.sample(range(83),len(out[i]['arrows'])))]
 if kind=='random':
  out=[]
  for h in H:
   ys=[y for x,y in h['arrows']];rng.shuffle(ys);out.append({**h,'arrows':[[x,y] for (x,_),y in zip(h['arrows'],ys)]})
 return out,corrupted

def pilot():
 clock('stage1 A before pilot');H=read(ROOT/'results/passage_map_group_structure_20261029/MAPS.json');rng=random.Random(SEED);rows=[]
 for kind,n,mode in [('affine',32,0),('corrupted',32,0),('random',64,0),('translations',32,1),('dihedral',32,2)]:
  for j in range(n):
   P,cc=plant(H,rng,kind);r=scan(P,mode);row=dict(kind=kind,case=j,ncert=len(r['certificates']),nodes=r['nodes'],seconds=r['seconds'],complete_length=6)
   if kind=='corrupted':
    mm=maxima(r['certificates']);clean=set(range(18))-set(cc);row.update(corrupted=cc,maximum_size=mm['size'],selected=mm['selected'],contains_all_clean=clean<=set(mm['selected']),some_maximum_contains_clean=any(all(m>>i&1 for i in clean) for m in mm['masks']))
   elif kind!='random':assert not r['certificates'],('SOUNDNESS_FAIL',row)
   rows.append(row)
  print(kind,n,sum(x['ncert']>0 for x in rows if x['kind']==kind),flush=True);clock('stage1 A pilot '+kind+' checkpoint')
 put(OUT/'A_PILOT.json',dict(rows=rows,affine_false_certificates=sum(x['ncert'] for x in rows if x['kind']=='affine'),corrupted_clean_success=sum(x.get('contains_all_clean',False) for x in rows),random_refuted=sum(x['ncert']>0 for x in rows if x['kind']=='random'),random_n=64,translation_false_certificates=sum(x['ncert'] for x in rows if x['kind']=='translations'),dihedral_false_certificates=sum(x['ncert'] for x in rows if x['kind']=='dihedral'),all_traces_independently_verified=True,clock=clock('stage1 A pilot complete')))

def eye():
 pilot=read(OUT/'A_PILOT.json');assert pilot['affine_false_certificates']==pilot['translation_false_certificates']==pilot['dihedral_false_certificates']==0
 clock('stage1 A before sole eye map scan');H=read(ROOT/'results/passage_map_group_structure_20261029/MAPS.json');ae={8,17,14,2,11};cluster={1,2,3,4};summary={}
 for mode,name in enumerate(['affine','translation','dihedral']):
  r=scan(H,mode);put(GEN/f'A_{name}_ALL_CERTIFICATES.json',r);mm=maxima(r['certificates']);mm.pop('masks');mm['extras']=len(set(mm['selected'])-ae)
  def best(S):
   mask=sum(1<<i for i in S);cs=[c for c in r['certificates'] if c['mask']&mask==c['mask']]
   return min(cs,key=lambda c:(len(c['word']),c['word'])) if cs else None
  selected={k:best(s) for k,s in [('all18',set(range(18))),('A-E',ae),('W1-E2',cluster)]}
  minimal=[c for c in r['certificates'] if not any(d['mask']!=c['mask'] and d['mask']&c['mask']==d['mask'] for d in r['certificates'])]
  put(OUT/f'A_{name.upper()}.json',dict(mode=name,max_word_length=6,certificates=selected,minimal_hyperedges=minimal,maximum_certificate_free=mm,scan={k:v for k,v in r.items() if k!='certificates'},necessary_only=True))
  table=[['map']+list(range(18))]
  for i in range(18):table.append([i]+[len(c['word']) if (c:=best({i,j})) else '' for j in range(18)])
  (OUT/f'A_{name.upper()}_PAIRS.csv').write_text('\n'.join(','.join(map(str,row)) for row in table)+'\n')
  triples=[['i','j','k','certificate_length','word']]
  for s in itertools.combinations(range(18),3):
   c=best(s);triples.append([*s,len(c['word']) if c else '',','.join(map(str,c['word'])) if c else ''])
  import csv
  with (OUT/f'A_{name.upper()}_TRIPLES.csv').open('w') as f:csv.writer(f).writerows(triples)
  decider=None
  if mm['size']>=5 and mm['extras']>=2:
   from passage_map_group_structure_20261029 import solve
   decider=solve([H[i] for i in mm['selected']],60,allowed=None if mode==0 else [1] if mode==1 else [1,82]);decider['map_ids']=mm['selected'];put(OUT/f'A_{name.upper()}_DECIDER.json',decider)
  summary[name]=dict(refuted={k:v is not None for k,v in selected.items()},shortest=selected,max_certificate_free=mm,decider_status=decider['status'] if decider else 'NOT_TRIGGERED')
  print(name,json.dumps(summary[name]),flush=True);clock('stage1 A eye '+name+' checkpoint')
 put(OUT/'A_SUMMARY.json',dict(summary=summary,pilot_weak=pilot['random_refuted']<32,pilot_clean_requirement_passed=pilot['corrupted_clean_success']>=29,clock=clock('stage1 A complete')))
if __name__=='__main__':{'pilot':pilot,'eye':eye}[sys.argv[1]]()
