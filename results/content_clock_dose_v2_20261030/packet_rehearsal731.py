"""Full sized deterministic packet-level consumer sensitivity rehearsal."""
import sys,json,pathlib,copy,collections,itertools
from consumer731 import summarize,render,dump,derive
from independent731 import rebuild
from bootstrap731 import bootstrap
import analysis701 as A
D=pathlib.Path(__file__).resolve().parent
roles=['K0']+[f'{d}_SUM{m}' for d in ['UP','DOWN'] for m in [3,4,6,8,12]]
def calc(name):
 p=json.loads((D/'generated'/f'{name}.json').read_text());p.update(id=name,trial=0,stage='fixture',language='en',book={'id':0},control=False,guards=0,selected_guards=0,output_class_F=list(range(41)))
 r=A.score(p)
 # Independent pair-wise lag and graph traversal on physical label arrays.
 hit=[0]*64;opp=[0]*64
 for x,y in itertools.combinations(p['S'],2):
  d=next((i for i,(u,v) in enumerate(zip(x,y)) if u!=v),min(len(x),len(y)))
  for k in range(1,65):
   if d and d+k<min(len(x),len(y)):
    opp[k-1]+=1;hit[k-1]+=x[d+k]==y[d+k]
 assert hit==r['lag_counts'] and opp==r['opportunities']
 edges=collections.defaultdict(set)
 for h in p['H']:
  for i in range(h['length']):
   x=(h['i'],h['start']+i);y=(h['j'],h['other_start']+i);edges[x].add(y);edges[y].add(x)
 seen=set();sizes=[]
 for n in edges:
  if n in seen:continue
  stack=[n];seen.add(n);size=0
  while stack:
   x=stack.pop();size+=1
   for y in edges[x]-seen:seen.add(y);stack.append(y)
  sizes.append(size)
 assert (sum(sizes),len(sizes),sum(sizes)-len(sizes))==(r['R'],r['J'],r['M'])
 return r
base=calc('base');shift=calc('shift')
assert (base['S2'],base['R'],base['J'],base['M'],base['run13'])==(20,0,0,0,False)
assert (shift['S2'],shift['R'],shift['J'],shift['M'],shift['run13'])==(36,70,35,35,True)
alloc={i:dict(language='en' if i%2==0 else 'fi',book=i%9,null=i<128) for i in range(512)};rows=[]
for t,v in alloc.items():
 for arm in roles:
  r=copy.deepcopy(shift if arm==roles[1] else base);r.update(trial=t,id=arm,language=v['language'],book_id=v['book'],source_hash=f'fixture-{t}',corner=r['group_corner'],Q=r['point'],full_run13=r['run13'],cap=False)
  r['occupancy']=derive(r)['occupancy']
  assert all(r[k]==x for k,x in derive(r).items());rows.append(r)
  if v['null']:q=copy.deepcopy(r);q['id']=arm+'_NULL';rows.append(q)
z=summarize(rows,alloc,roles);assert z==rebuild(rows,alloc,roles)
assert (z['all'][roles[1]]['median_S2'],z['all'][roles[1]]['paired_delta_J'],z['all'][roles[1]]['run13']['count'])==(36,35,512)
assert (z['all'][roles[2]]['median_S2'],z['all'][roles[2]]['paired_delta_J'],z['all'][roles[2]]['run13']['count'])==(20,0,0)
assert json.loads(dump(z))==z and len(render(z).splitlines())==68
b=bootstrap(rows,alloc,roles);assert b['intervals']['all'][roles[1]]['S2']==[36,36] and b['intervals']['all'][roles[1]]['paired_delta_J']==[35,35] and b['intervals']['all'][roles[1]]['run13']==[1,1]
assert b['intervals']['all'][roles[2]]['paired_delta_J']==[0,0] and b['intervals']['all'][roles[2]]['run13']==[0,0]
(D/'PACKET_REHEARSAL.json').write_text(dump(dict(status='PASS',base=dict(S2=20,R=0,J=0,M=0,run13=False),shift=dict(S2=36,R=70,J=35,M=35,run13=True),blocks=512,originals=5632,nulls=1408,resamples=2000,independent_lag_and_graph=True,independent_numerical_reconstruction=True,meaning='Instrument sensitivity on duplicated artificial ciphertext packets; no source-law power or cipher evidence.')))
print('packet rehearsal PASS')
