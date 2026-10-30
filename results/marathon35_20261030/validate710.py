"""Independent delivery audit; no new research blocks or tuning."""
from analysis710 import *
from second710 import verify
from slow710 import slow_detect,slow_floors,slow_lags
import ast,shutil

def bfs(H):
 adj=[set() for _ in range(sum(L))]
 for h in H:
  for t in range(h['length']):
   a,b=OFF[h['i']]+h['start']+t,OFF[h['j']]+h['other_start']+t;adj[a].add(b);adj[b].add(a)
 seen=set();sizes=[]
 for x in range(len(adj)):
  if x in seen:continue
  stack=[x];seen.add(x);n=0
  while stack:
   y=stack.pop();n+=1
   for z in adj[y]:
    if z not in seen:seen.add(z);stack.append(z)
  sizes.append(n)
 R=sum(x for x in sizes if x>1);J=sum(x>1 for x in sizes);hist=collections.Counter(sizes)
 return dict(R=R,J=J,M=R-J,component_histogram={str(k):v for k,v in sorted(hist.items())})

def format_table(path):
 """Dictionary display ordering only; exact same keys and numerical values."""
 lines=[]
 for line in path.read_text().splitlines():
  cell=line.split('|')
  if len(cell)>2 and cell[-2].strip().startswith('{'):
   d=ast.literal_eval(cell[-2]);assert isinstance(d,dict);cell[-2]=str({k:d[k] for k in sorted(d)});line='|'.join(cell)
  lines.append(line)
 path.write_text('\n'.join(lines)+'\n')

def audit(stage):
 clock('validate_'+stage+'_before');rs=list(rows(G/stage/'rows.jsonl'));by={(r['id'],r['trial']):r for r in rs};jobs=load(G/stage/'jobs.json');trials=list(dict.fromkeys(q['trial'] for q in jobs));slow=trials[:16];seeds=trials[:8]
 assert len(set(slow))==16 and collections.Counter(by['K0',t]['language'] for t in slow)==dict(en=8,fi=8)
 samples={};chars=0;physical=collections.Counter();nulls=0;E=[];corners=0;last=None;parents={};packets=0
 for p in rows(G/stage/'packets.jsonl'):
  t=p['trial'];packets+=1
  if last!=t:parents={};last=t
  if t in slow:samples[p['id'],t]=p
  r=by[p['id'],t]
  if p['control']:S.null_verify(p,parents[p['parent_id']]);nulls+=1
  else:
   parents[p['id']]=p;chars+=verify(p);physical[p['id']]+=1;corners+=r['group_corner']
   if r['E']:E.append(dict(id=p['id'],trial=t))
  if packets%512==0:clock('physical_'+stage+'_'+str(packets))
 audits=[];actual=sorted({p['id'] for p in samples.values()})
 for t in slow:
  assert sorted(p['id'] for p in samples.values() if p['trial']==t)==actual
  for id in actual:
   p=samples[id,t];r=by[id,t];H=slow_detect(p['S']);assert H==p['H'],('detector',stage,id,t)
   f=slow_floors(p['S'],H)
   for name,val in f.items():assert r[name]==val,('floor',stage,id,t,name,r[name],val)
   g=bfs(H);assert all(r[k]==v for k,v in g.items()),('graph',stage,id,t)
   hit,opp=slow_lags(p['S']);assert r['lag_counts']==hit and r['opportunities']==opp
   s2=sum(hit[:32]);corner=f['joint'] and 45<=s2<=95 and sum(hit[:4])/sum(opp[:4])<=6/144 and sum(hit[4:8])/sum(opp[4:8])>=8/144
   assert r['group_corner']==corner and r['E']==(corner and all(g[k]>=v for k,v in TARGET.items()))
   assert r['E8']==(sum(hit[:8])/s2 if s2 else None)
   for b,(lo,hi) in zip(T.BINS,((0,4),(4,8),(8,16),(16,32),(32,64))):assert r['occupancy_'+b]==sum(hit[lo:hi])/sum(opp[lo:hi])
   run13=False
   for a,b in itertools.combinations(p['S'],2):
    d=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
    if not 0<d<min(len(a),len(b)):continue
    values=[a[i]==b[i] for i in range(d+1,min(d+65,len(a),len(b)))];run13|=any(yes and len(list(group))>=13 for yes,group in itertools.groupby(values))
   assert r['run13']==run13
   mask=[x==y for x,y in zip(p['S'][0][:49],p['S'][1][:49])];assert r['exact_mask']==(mask==[True]*24+[False]*4+[True]*4+[False]*4+[True]*13)
   audits.append(dict(id=id,trial=t,language=p['language'],R=g['R'],J=g['J'],M=g['M'],passages=len(H),corner=bool(corner),E=bool(r['E'])))
  clock('slow_'+stage+'_'+str(t))
 replay=G/(stage+'_seed_replay');replay.mkdir(exist_ok=False);save('jobs.json',[q for q in jobs if q['trial'] in seeds],replay)
 node('worker710.cjs',replay/'jobs.json',replay/'packets.jsonl',START.timestamp()+CAP-RESERVE,timeout=clock(stage+'_seed_before'))
 regenerated=list(rows(replay/'packets.jsonl'));original=[]
 for p in rows(G/stage/'packets.jsonl'):
  if p['trial'] in seeds:original.append(p)
 assert regenerated==original
 for p in regenerated:assert score(p)==by[p['id'],p['trial']],('seed score',stage,p['id'],p['trial'])
 result=dict(stage=stage,status='PASS',original_groups=dict(physical),originals=sum(physical.values()),independent_physical_characters=chars,protected_null_groups=nulls,all_original_corners_replayed=corners,all_E_groups=E,slow_distinct_balanced_blocks=slow,slow_balance=dict(en=8,fi=8),slow_packets=len(audits),all_actual_arms=actual,slow_audits=audits,seed_regenerated_distinct_blocks=seeds,seed_replayed_packets=len(regenerated))
 save('VALIDATION_'+stage.upper()+'.json',result);clock('validate_'+stage+'_checkpoint');return result

def rebuild():
 clock('empty_rebuild_before');sel=load(D/'SELECTION.json');alloc=load(D/'ALLOCATION.json');dest=G/'empty_rebuild';dest.mkdir(exist_ok=False);compared=[];format_changes=[]
 for stage,prefix,kept,status in [('pilot','PILOT_',ARMS,None),('main','',alloc['chosen'],None if alloc['power']=='POWERED' else 'UNPOWERED_COHORT')]:
  out=dest/stage;out.mkdir();rr=list(rows(G/stage/'rows.jsonl'));write_tables(rr,kept,base=out,prefix=prefix,status=status,kills=sel['kills'],instrument=sel['instrument_gate'])
  for p in sorted(out.iterdir()):
   old=D/p.name
   if p.suffix=='.json':assert load(p)==load(old),p.name
   else:
    if p.name.endswith('EXTENDED.md'):
     # Historical representation order is preserved below; no values change.
     before=old.read_bytes();format_table(p);format_table(old)
     if old.read_bytes()!=before:
      saved=G/'original_displays'/old.name;saved.parent.mkdir(exist_ok=True);saved.write_bytes(before);format_changes.append(old.name)
    assert p.read_bytes()==old.read_bytes(),p.name
   compared.append(stage+'/'+p.name)
 from controls710 import fixture
 for c in load(D/'FINALIZER_CONTROLS.json')['cases']:
  status=c['case'] if c['case'] in ('FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','UNPOWERED_COHORT') else None
  v=finalizer(json.loads(json.dumps(fixture(c['case'],c['arm']),sort_keys=True)),[c['arm']],status,instrument=True);assert markdown(v)==c['rendered']
 save('FORMATTING_REPAIR.json',dict(formatting_repairs_used=int(bool(format_changes)),maximum=3,files=format_changes,change='Canonical dictionary display order in passage histogram Markdown only; exact JSON and all values identical; original displays retained in ignored generated/original_displays.'))
 save('EMPTY_REBUILD.json',dict(status='PASS',all_tables=compared,all_finalizer_branches_rebuilt=True,canonical_JSON_comparison=True,all_numerical_values_identical=True,empty_directory=str(dest.relative_to(ROOT))))
 clock('empty_rebuild_checkpoint')

def main():
 clock('delivery_validation_before');checkseal('MAIN_LAUNCH_SEAL.json');out=[audit(s) for s in ('pilot','main')];rebuild();checkseal('MAIN_LAUNCH_SEAL.json')
 save('VALIDATION.json',dict(status='PASS',cohorts=[dict(stage=x['stage'],originals=x['originals'],independent_physical_characters=x['independent_physical_characters'],protected_null_groups=x['protected_null_groups'],slow_distinct_balanced_blocks=x['slow_distinct_balanced_blocks'],slow_packets=x['slow_packets'],seed_regenerated_distinct_blocks=x['seed_regenerated_distinct_blocks'],seed_replayed_packets=x['seed_replayed_packets']) for x in out],total_independent_physical_characters=sum(x['independent_physical_characters'] for x in out),total_originals=sum(x['originals'] for x in out),all_originals_physically_reencrypted_and_decoded=True,all_nulls_checked=True,all_tables_empty_rebuilt=True,scientific_frozen_files_unchanged=True))
 clock('delivery_validation_checkpoint')
if __name__=='__main__':main()
