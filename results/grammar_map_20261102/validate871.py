"""Saved-packet recount and rows-only verdict/table reconstruction."""
from common871 import *
from pipeline871 import recount_packet
from study871 import reduce_rows,compact
from decision871 import render
import census871 as CS
from law871 import generate,SETTINGS,structural_null
def map_bfs(H):
 adjacency=collections.defaultdict(set)
 for h in H:
  for t in range(h['n']):
   a=OFF[h['i']]+h['s']+t;b=OFF[h['j']]+h['u']+t;adjacency[a].add(b);adjacency[b].add(a)
 seen=set();components=[]
 for root in adjacency:
  if root in seen:continue
  todo=[root];seen.add(root);group=[]
  while todo:
   p=todo.pop();group.append(p)
   for q in adjacency[p]:
    if q not in seen:seen.add(q);todo.append(q)
  components.append(group)
 body=lambda p:next(i for i in range(8,-1,-1)if p>=OFF[i]);confined=0;used=set()
 for c in components:
  bodies={body(p)for p in c};used|=bodies
  # Derive the allowed proper opening nodes independently from pair forks.
  confined+=all(min(a,b)<3 for a in bodies for b in bodies)or all(a in (4,6,7,8)for a in bodies)
 ss=sorted(len(g)for g in components)
 return dict(R=sum(ss),J=len(ss),largest=max(ss,default=0),component_sizes=ss,class_histogram={str(k):v for k,v in collections.Counter(ss).items()},confinement=confined/len(ss)if ss else None,bodies_in_no_class=[i for i in range(9)if i not in used])
def run():
 clock('validation_before');checked=collections.Counter();fields=0;rebuilt={}
 stages=[s for s in ['rehearsal','pilot','main']if(G/s/'rows.jsonl').exists()]
 for stage in stages:
  folder=G/stage;saved=[json.loads(s)for s in(folder/'rows.jsonl').open()];frompack=[]
  for filename in ['packets.jsonl','null_packets.jsonl']:
   path=folder/filename
   if not path.exists():continue
   for line in path.open():
    p=json.loads(line);r=p['row'];frompack.append(r)
    assert list(map(len,p['S']))==L and r['doubles']==0
    assert r['R']==sum(r['component_sizes'])and r['J']==len(r['component_sizes'])and r['largest']==max(r['component_sizes'],default=0)
    assert r['S2']==sum(r['lag'][:32])and r['bins']==[sum(r['lag'][a:b])for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
    b=r['bins'];nf=45<=r['S2']<=95 and b[0]<=6 and b[1]>=8 and 327<=r['R']<=399 and 100<=r['J']<=122
    mf=r['M']>=12 and r['closures_m']>=7 and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0
    assert r['MF']==mf and r['CMm']==(mf and nf)and r['CMm5']==(mf and nf and r['largest']<=5)
    assert r['LATE4']==(b[3]>=28 and b[2]<=24)and r['LATE5']==(45<=r['S2']<=95 and b[0]<=6 and b[1]>=8 and b[2]<=24 and b[3]>=28 and b[4]<=24)
    if r['index']<16 or r['CMm5']:
     fields+=recount_packet(p);ind=map_bfs(p['H'])
     for k,v in ind.items():assert v==r[k],(stage,r['cell'],r['index'],k,v,r[k])
     checked[stage+'/'+r['cell']]+=1
  assert saved==frompack
  for cell in {r['cell']for r in saved}:
   rr=[r for r in saved if r['cell']==cell];assert sum(r['language']=='en'for r in rr)==sum(r['language']=='fi'for r in rr)
  rebuilt_z=reduce_rows(saved,stage);assert compact(rebuilt_z)==read(D/(stage.upper()+'.json'));assert render(rebuilt_z)==(D/(stage.upper()+'.md')).read_text();rebuilt[stage]=dict(rows=len(saved),verdict=rebuilt_z['label'],report_equal=True)
 # Literal native runs and slow Python runs, separately BFS-reduced, for16
 # balanced source blocks from each selected law and each prose/form anchor.
 sourcechecked=collections.Counter()
 selected=read(D/'SELECTION.json')
 for ident in [*selected.values(),'PROSE','RECORD_LEMMA_FIELDS','CIRCULATION_URN']:
  stored_nulls={r['index']:r for r in map(json.loads,(G/'census'/(ident+'.jsonl')).open())if r['setting'].endswith('_STRUCTURAL_NULL')}
  for n,line in enumerate((G/'census'/(ident+'.sources.jsonl')).open()):
   if n>=16:break
   s=json.loads(line);a=CS.measure(s['pt']);b=CS.measure(s['pt'],True);assert a==b
   if ident in selected.values():
    law=next(l for l,v in selected.items()if v==ident);spec=next(p for p in SETTINGS[law]if p['id']==ident);fresh=generate(spec,s['trial'],s['index']);assert fresh['pt']==s['pt'],'metadata repair changed a source value'
   hh=[dict(i=i,j=j,d=d,s=s,t=t,u=s+d,n=t-s)for i,j,d,s,t in b['windows']]
   for k,v in map_bfs(hh).items():assert a[k]==v,(ident,n,k)
   sourcechecked[ident]+=1
   if ident in selected.values():
    nu=structural_null(s,s['trial']);nr=CS.measure(nu['pt'],True);fast=CS.measure(nu['pt']);assert nr==fast
    saved_nr=stored_nulls[s['index']]
    assert all(canon(v)==canon(saved_nr[k])for k,v in nr.items())and nu['atom_multiset_hash']==saved_nr['atom_multiset_hash']
    sourcechecked[ident+'_STRUCTURAL_NULL']+=1
 write(D/'VALIDATION.json',dict(status='PASS',cipher_packets=dict(checked),recount_fields=fields,source_blocks=dict(sourcechecked),rows_only_rebuild=rebuilt,all_fresh_CMm5=True,balanced='first16 index parity8EN8FI percell; rehearsal8=4EN4FI',observers='784 maximal-window vs868 previous-occurrence; UF vs independent BFS; canonical-edge cycles vs oriented recursion; separately written inverse-location decoder866'))
 checkpoint('validation_complete',packets=sum(checked.values()),fields=fields)
if __name__=='__main__':run()
