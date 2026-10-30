"""Literal audit and genuine seed replay of preassigned complete blocks."""
from runner731 import *
import audit611 as slow

def audit(stage,trials):
 clock(stage+'_literal_audit_before');g=G/stage;rs={(r['trial'],r['id']):r for r in rows(g/'rows.jsonl') if r['trial'] in trials};ps=[p for p in rows(g/'packets.jsonl') if p['trial'] in trials];start=time.monotonic()
 for idx,p in enumerate(ps):
  r=rs[p['trial'],p['id']];H=slow.slow_detect(p['S']);assert H==p['H'],(p['id'],'detect')
  f=slow.slow_floors(p['S'],H)
  for k,v in f.items():assert r[k]==v,(p['id'],k,r[k],v)
  hit,opp=slow.slow_lags(p['S']);assert hit==r['lag_counts'] and opp==r['opportunities']
  assert r['S2']==sum(hit[:32])
  # BFS graph independently of production union-find.
  adj=collections.defaultdict(set)
  for h in H:
   for i in range(h['length']):
    x=(h['i'],h['start']+i);y=(h['j'],h['other_start']+i);adj[x].add(y);adj[y].add(x)
  seen=set();sizes=[]
  for node0 in adj:
   if node0 in seen:continue
   stack=[node0];seen.add(node0);n=0
   while stack:
    u=stack.pop();n+=1
    for v in adj[u]-seen:seen.add(v);stack.append(v)
   sizes.append(n)
  assert (r['R'],r['J'],r['M'])==(sum(sizes),len(sizes),sum(sizes)-len(sizes))
  ev=[]
  for i,j in itertools.combinations(range(9),2):
   a,b=p['S'][i],p['S'][j];d=next((k for k,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
   bits=[a[k]==b[k] for k in range(d+1,min(len(a),len(b),d+65))]
   for yes,group in itertools.groupby(bits):
    if yes and len(list(group))>=13:ev.append((i,j))
  assert bool(ev)==r['run13'] and fullrun(p['S'])==r['full_run13']
  if (idx+1)%22==0:print(stage,'literal-audited',idx+1,flush=True)
 assert len(ps)==22*len(trials)
 clock(stage+'_literal_audit_checkpoint')
 return dict(trials=trials,packets=len(ps),seconds=time.monotonic()-start)

def replay(stage,trials):
 clock(stage+'_seed_replay_before');g=G/stage;dst=G/(stage+'_seed_replay');dst.mkdir(exist_ok=False);jobs=[j for j in load(g/'jobs.json') if j['trial'] in trials];save('jobs.json',jobs,dst);node('worker701.cjs',dst/'jobs.json',dst/'packets.jsonl',int(START.timestamp()+CAP-RESERVE),timeout=clock(stage+'_replay_worker_before'))
 expected={(p['trial'],p['id']):p for p in rows(g/'packets.jsonl') if p['trial'] in trials};actual={(p['trial'],p['id']):p for p in rows(dst/'packets.jsonl')};assert expected==actual and len(actual)==22*len(trials)
 clock(stage+'_seed_replay_checkpoint');return dict(trials=trials,objects=len(actual),pin=pin(dst/'packets.jsonl'))
if __name__=='__main__':
 stage=sys.argv[1];jobs=load(G/stage/'jobs.json');ids=list(dict.fromkeys(j['trial'] for j in jobs));trials=ids[:1] if stage=='pilot' else load(D/'MAIN_AUDIT_PLAN.json')['slow_ids'];seeds=ids[:1] if stage=='pilot' else load(D/'MAIN_AUDIT_PLAN.json')['replay_ids'];x=audit(stage,trials);y=replay(stage,seeds);save(stage.upper()+'_AUDIT.json',dict(status='PASS',literal=x,regeneration=y))
