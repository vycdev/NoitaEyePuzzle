print('764_VALIDATE',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from study764 import *
from consumers764 import *
from slow747 import slow_detect,slow_floors,slow_lags
from slow760 import recount

def bfs(H):
 adj=collections.defaultdict(set)
 for h in H:
  for k in range(h['length']):
   x=OFF[h['i']]+h['start']+k;y=OFF[h['j']]+h['other_start']+k;adj[x].add(y);adj[y].add(x)
 seen=set();sizes=[]
 for root in adj:
  if root in seen:continue
  todo=collections.deque([root]);seen.add(root);n=0
  while todo:
   x=todo.popleft();n+=1
   for y in adj[x]:
    if y not in seen:seen.add(y);todo.append(y)
  sizes.append(n)
 return sorted(sizes)

def audit_stage(stage,slow_n=16,seed_n=8,rebuild=True):
 native();folder=G/stage;old={(r['trial'],r['id']):r for r in stream(folder/'rows.jsonl')};count=len(old);assert count==sum(1 for _ in stream(folder/'rows.jsonl')),'row count before reconstruction';sources={s['trial']:s for s in stream(folder/'sources.jsonl')};trials=list(sources);slowts=set(trials[:slow_n]);seedts=set(trials[:seed_n]);ks={q['trial']:q for q in stream(folder/'keys.jsonl')};recomputed=[];curr={};norig=nnull=physical=0;slow=[];replay=[]
 for p in stream(folder/'packets.jsonl'):
  k=p['trial'],p['id'];r=measure(p);assert canon(r)==canon(old[k]),k;recomputed.append(r)
  if not p['control']:
   S.hard_check(p['pt'],S.plan(2));physical+=sum(independent(p['key'],a,b)for a,b in zip(p['pt'],p['S']));norig+=1;curr[p['id']]=p
  else:
   parent=curr[p['parent_id']];assert parent['packet_hash']==p['parent_hash'];assert canon(W.null_packet(parent))==canon(p);nnull+=1
  if p['trial']in slowts:
   H=slow_detect(p['S']);key=lambda h:(h['i'],h['j'],h['start'],h['other_start'],h['length']);assert sorted(map(key,H))==sorted(map(key,hits(p['S']))),k
   sizes=bfs(H);assert sizes==r['component_sizes'];assert(sum(sizes),len(sizes),sum(sizes)-len(sizes))==(r['R'],r['J'],r['M']);ll,oo=slow_lags(p['S']);assert(ll,oo)==(r['lag'],r['opportunities']);fl=slow_floors(p['S'],H)
   for f in FLOORS:assert fl[f]==r[f],(k,f,fl[f],r[f])
   zz=recount(p['S'],H);assert all(zz[tag][f]==r['surface'][tag][f]for tag in zz for f in ('C','Op'));slowz=copy.deepcopy(r['surface']);slowz.update({tag:dict(slowz[tag],**zz[tag])for tag in zz});assert abs(surfmetrics(slowz)['Lc']-r['Lc'])<1e-12
   slow.append(dict(trial=p['trial'],id=p['id'],R=r['R'],J=r['J'],M=r['M'],Lc=r['Lc']))
  if p['trial']in seedts:
   s=sources[p['trial']];snew=S.generate(s['trial'],s['index'],2);assert digest(snew)==digest(s)
   if not p['control']:
    key=ks[s['trial']]['keys'][p['id']]if p['id']in ('K0','R_6_3')else make_key(p['id'],ks[s['trial']]['keys']['K0'],s['trial'],A=s['A']);pn=packet(snew,key,p['id'],stage);assert digest(pn)==digest(p)
   else:pn=W.null_packet(curr[p['parent_id']]);assert digest(pn)==digest(p)
   replay.append(dict(trial=p['trial'],id=p['id'],object_sha256=digest(pn)))
 assert len(recomputed)==count;validate(recomputed,stage,old.keys());receipt=dict(status='PASS',stage=stage,input_row_count_asserted_first=count,originals=norig,nulls=nnull,independent_physical_characters=physical,balanced_slow_blocks=min(slow_n,len(trials)),slow_packets=len(slow),slow=slow,balanced_seed_blocks=min(seed_n,len(trials)),regenerated_objects=len(replay),seed_objects=replay)
 if rebuild:
  empty=G/(stage+'_empty_rebuild');empty.mkdir(exist_ok=False);z=tables(recomputed);save_tables(stage.upper(),z,empty);assert digest(z)==digest(load(P/(stage.upper()+'_TABLES.json')));assert(empty/(stage.upper()+'_TABLES.md')).read_bytes()==(P/(stage.upper()+'_TABLES.md')).read_bytes();receipt.update(canonical_JSON_equal=True,Markdown_equal=True,empty=str(empty.relative_to(ROOT)))
 save(stage.upper()+'_VALIDATION.json',receipt);return receipt

def main():
 t=time.monotonic();clock('validation_before')
 stages=[x for x in ('menu','pilot','main')if(G/x/'rows.jsonl').exists()];rec=[]
 for stage in stages:
  if(P/(stage.upper()+'_VALIDATION.json')).exists():rec.append(load(P/(stage.upper()+'_VALIDATION.json')));continue
  rec.append(audit_stage(stage));clock('validation_'+stage+'_checkpoint')
 save('VALIDATION.json',dict(status='PASS',stages=[r['stage']for r in rec],originals=sum(r['originals']for r in rec),nulls=sum(r['nulls']for r in rec),physical_characters=sum(r['independent_physical_characters']for r in rec),all_originals_reencrypt_decode_independently=True,every_null_checked=True,all_VERDICT_tables_rebuilt=True,repairs=load(P/'REPAIRS.json'),startup_stalls=list(stream(P/'STARTUP_STALL.jsonl'))if(P/'STARTUP_STALL.jsonl').exists()else[]));checkpoint('validation',t,status='PASS')
if __name__=='__main__':main()
