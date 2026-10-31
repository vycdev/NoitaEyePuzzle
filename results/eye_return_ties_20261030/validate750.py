from study750 import *
from analysis750 import *
from slow747 import slow_detect,slow_floors,slow_lags
import numpy as np,copy

def bfs_shape(H):
 adj=collections.defaultdict(set)
 for h in H:
  for k in range(h['length']):
   a=OFF[h['i']]+h['start']+k;b=OFF[h['j']]+h['other_start']+k;adj[a].add(b);adj[b].add(a)
 seen=set();sizes=[]
 for p in adj:
  if p in seen:continue
  stack=[p];seen.add(p);n=0
  while stack:
   a=stack.pop();n+=1
   for b in adj[a]:
    if b not in seen:seen.add(b);stack.append(b)
  if n>1:sizes.append(n)
 return sorted(sizes)

def slow_transfer(S,sites):
 # Separate lookup over every physical pair/clock; never calls production transfer.
 wanted=set(map(tuple,sites));groups={'all':None,'E1W1':(0,1),'E4E5':(6,8),'rest':'rest'};out={}
 for group,pair in groups.items():
  a=[[0,0] for _ in range(5)]
  for i in range(9):
   for j in range(i+1,9):
    if pair=='rest' and (i,j) in ((0,1),(6,8)):continue
    if isinstance(pair,tuple) and (i,j)!=pair:continue
    first=next(k for k in range(min(len(S[i]),len(S[j]))) if S[i][k]!=S[j][k])
    for t in range(first+1,min(len(S[i]),len(S[j]))):
     if (i,j,t) not in wanted:continue
     lag=t-first
     z=0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3 if lag<=32 else 4 if lag<=64 else None
     if z is None:continue
     a[z][1]+=1;a[z][0]+=int(S[i][t]==S[j][t])
  out[group]=a
 return out

def slow_audit(stage):
 clock(stage+'_slow_before');dest=G/stage;jobs=load(dest/'jobs.json');trials=list(dict.fromkeys(q['trial'] for q in jobs));selected=trials[:16];audit=[]
 for p in stream(dest/'packets.jsonl'):
  if p['trial'] not in selected:continue
  H=slow_detect(p['S']);canon=lambda hh:sorted(hh,key=lambda h:(h['i'],h['j'],h['start'],h['other_start'],h['length']))
  assert canon(H)==canon(p['H']);r=score(p);sizes=bfs_shape(H);assert sizes==sorted(r['component_sizes']);assert (sum(sizes),len(sizes),sum(sizes)-len(sizes))==(r['R'],r['J'],r['M'])
  l,o=slow_lags(p['S']);assert (l,o)==(r['lag'],r['opportunities']);fl=slow_floors(p['S'],H)
  for f in FLOORS:assert fl[f]==r[f],f
  assert slow_transfer(p['S'],p['sites'])==r['transfer'];assert slow_transfer(p['S'],load(P/'SITES.json')['surviving'])==r['site83'];audit.append(dict(trial=p['trial'],id=p['id'],R=r['R'],J=r['J'],M=r['M']))
 save(stage.upper()+'_SLOW_AUDIT.json',dict(status='PASS',balanced_blocks=16,rows=len(audit),checks=['separate slow detector','separate floors/lags','BFS components/RJM','separate transfer'],audited=audit));clock(stage+'_slow_checkpoint')

def regeneration(stage):
 clock(stage+'_regeneration_before');d=G/stage;jobs=load(d/'jobs.json');ts=list(dict.fromkeys(q['trial'] for q in jobs))[:8];chosen=[q for q in jobs if q['trial'] in ts];dest=G/(stage+'_seed_replay');dest.mkdir(exist_ok=False)
 with (dest/'sources.jsonl').open('w') as f:
  for q in chosen:f.write(json.dumps(dict(**q,source=generate(q['trial'],q['w'],q['placement'])),separators=(',',':'))+'\n')
 with (dest/'worker.log').open('w') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker750.cjs'),str(dest/'sources.jsonl'),str(dest/'packets.jsonl'),str(time.time()+600)],env=env(),check=True,stdout=log,stderr=log,timeout=600)
 old={(p['trial'],p['id']):objsha(p) for p in stream(d/'packets.jsonl') if p['trial'] in ts};new={(p['trial'],p['id']):objsha(p) for p in stream(dest/'packets.jsonl')};assert old==new
 save(stage.upper()+'_SEED_REPLAY.json',dict(status='PASS',balanced_blocks=8,objects=len(old),all_object_hashes_equal=True,originals_hash=objsha(old) if False else objsha(sorted((str(k),v) for k,v in old.items())),regenerated=pin(dest/'packets.jsonl')));clock(stage+'_regeneration_checkpoint')

def replay_tables(stage,name):
 clock(stage+'_rebuild_before');dest=G/(stage+'_empty_rebuild');dest.mkdir(exist_ok=False);rows=[];stored={(r['trial'],r['id']):r for r in stream(G/stage/'rows.jsonl')}
 for p in stream(G/stage/'packets.jsonl'):
  r=score(p);assert r==stored[p['trial'],p['id']];rows.append(r)
 expected=load(G/stage/'expected.json');z=write_tables(rows,name,base=dest,ledger_path=G/stage/'table_ledger.json',expected=expected);assert objsha(json.loads(json.dumps(z)))==objsha(load(P/(name+'.json')));assert (dest/(name+'.md')).read_bytes()==(P/(name+'.md')).read_bytes()
 save(stage.upper()+'_REBUILD.json',dict(status='PASS',every_score_recomputed=len(rows),empty_directory=str(dest.relative_to(ROOT)),canonical_JSON_equal=True,Markdown_equal=True,whole_block_resamples=2000,bootstrap_seed=750090000));clock(stage+'_rebuild_checkpoint')

def main():
 stages=[('screen','SCREEN_TABLES')]
 for stage,name in [('pilot','PILOT_TABLES'),('main','MAIN_TABLES'),('frame_report','FRAME_REPORT_TABLES')]:
  if (G/stage/'rows.jsonl').exists():stages.append((stage,name))
 # Rebuilds require each table's sealed contemporaneous state, saved before later label changes.
 for stage,name in stages:
  slow_audit(stage);regeneration(stage);replay_tables(stage,name)
 save('VALIDATION.json',dict(status='PASS',stages=[s for s,n in stages],every_block_independent_physical='*_CHECKPOINT.json',balanced_slow_blocks_per_stage=16,balanced_seed_replay_blocks_per_stage=8,canonical_rebuild_and2000_resamples=True,readable_unknown_text=False))
 clock('validation_checkpoint')
if __name__=='__main__':main()
