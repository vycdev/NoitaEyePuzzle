"""Independent delivery audit: complete physical replay and selected slow census."""
from analysis701 import *
from stage2_701 import fixture
from format701 import canonical_markdown
import audit611 as A

def bfs_graph(H):
 adj=[set() for _ in range(sum(L))]
 for h in H:
  for t in range(h['length']):
   x,y=OFF[h['i']]+h['start']+t,OFF[h['j']]+h['other_start']+t;adj[x].add(y);adj[y].add(x)
 seen=set();sizes=[]
 for x in range(len(adj)):
  if x in seen:continue
  stack=[x];seen.add(x);count=0
  while stack:
   y=stack.pop();count+=1
   for z in adj[y]:
    if z not in seen:seen.add(z);stack.append(z)
  sizes.append(count)
 hist=collections.Counter(sizes);R=sum(x for x in sizes if x>1);J=sum(x>1 for x in sizes)
 return dict(R=R,J=J,M=R-J,component_histogram={str(k):v for k,v in sorted(hist.items())})

def slow_routes(S):
 events=[];shape=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   equal=[a==b for a,b in zip(S[i],S[j])];d=next((t for t,x in enumerate(equal) if not x),len(equal));v=equal[d+1:min(len(equal),d+65)]
   at=d+1
   for yes,g in itertools.groupby(v):
    length=len(list(g))
    if yes and length>=13:events.append(dict(pair=[i,j],position=at,length=length,kind='post-fork',lag=at-d))
    at+=length
   for at in range(d,len(equal)-25+1):
    if equal[at:at+4]==[False]*4 and equal[at+4:at+8]==[True]*4 and equal[at+8:at+12]==[False]*4 and all(equal[at+12:at+25]):shape.append(dict(pair=[i,j],position=at))
 exact=all((S[0][t]==S[1][t])==(t<24 or 28<=t<32 or t>=36) for t in range(49))
 return dict(run_events=events,run13=bool(events),shape_events=shape,shape_mask=bool(shape),exact_mask=exact)

def source_signature(seq,A,direction,m):
 # Independent closed-frame decomposition and prefix sums, rather than the
 # production encoder's per-tick q recurrence.
 prefix=[0]
 for a in seq:prefix.append(prefix[-1]+a)
 start=0;acc=0;addresses=[];states=[]
 for t,a in enumerate(seq):
  h=seq[t-1] if t else 0;q=(A*t+acc)%83;z=(prefix[t]-prefix[start])%m
  states.append((q,h,z));addresses.append((q+h+a)%83)
  trigger=(a>=h if direction=='UP' else a<=h)
  if trigger:acc+=(prefix[t+1]-prefix[start])%m;start=t+1
 states.append(((A*len(seq)+acc)%83,seq[-1] if seq else 0,(prefix[-1]-prefix[start])%m))
 return addresses,states

def source_count(pt,A,id):
 direction=id.split('_')[0];m=24 if id.endswith('24') else 2;ss=[source_signature(w,A,direction,m) for w in pt];events=[]
 common=list(range(24))+list(range(28,32))+list(range(36,49));fork=list(range(24,28))+list(range(32,36))
 for i,j in itertools.combinations(range(9),2):
  for at in range(min(len(pt[i]),len(pt[j]))-48):
   if not all(pt[i][at+t]==pt[j][at+t] for t in common):continue
   if not all(ss[i][0][at+t]==ss[j][0][at+t] for t in common):continue
   if not all(ss[i][0][at+t]!=ss[j][0][at+t] for t in fork):continue
   closed=ss[i][1][at+32]==ss[j][1][at+32] and ss[i][1][at+49]==ss[j][1][at+49]
   events.append(dict(pair=[i,j],position=at,fully_closed=closed))
 return dict(primary=sum(e['pair']==[0,1] and e['position']==0 for e in events),any=len(events),closed=sum(e['fully_closed'] for e in events),events=events)

def exact_tail_receipts(rs,kept):
 out=[]
 for scope in ('all','en','fi'):
  by={(r['id'],r['trial']):r for r in rs if scope=='all' or r['language']==scope}
  for arm in kept:
   for field,other in [('exact_mask','K0'),('exact_mask',arm+'_NULL'),('run13','K0'),('group_corner','K0')]:
    ts=sorted(t for a,t in by if a==arm and (other,t) in by)
    w=sum(bool(by[arm,t][field]) and not by[other,t][field] for t in ts);l=sum(bool(by[other,t][field]) and not by[arm,t][field] for t in ts);n=w+l
    numerator=sum(math.comb(n,j) for j in range(w,n+1)) if n else 1;denominator=2**n
    result=paired([by[arm,t][field] for t in ts],[by[other,t][field] for t in ts]);assert result['wins']==w and result['losses']==l
    assert (40*numerator<=denominator)==(result['p']<=.025)
    out.append(dict(scope=scope,arm=arm,other=other,field=field,wins=w,losses=l,denominator_power2=n,exact_p_log10=math.log10(numerator)-n*math.log10(2),p_float=result['p'],float_underflow=result['p']==0 and numerator>0,exact_significance_025=40*numerator<=denominator))
 return out

def main():
 clock('validation_before',delivery=True);checkseal('PRE_PILOT_SEAL.json');checkseal('MAIN_FREEZE.json');checkseal('NUMERICAL_SEAL.json')
 kept=load(D/'ALLOCATION.json')['kept'];stage_receipts=[];totalchars=0;allE=[];allrun=[];nulls=0;originals=0
 for stage in ('physical','pilot','main'):
  rs=list(rows(G/stage/'rows.jsonl'));by={(r['id'],r['trial']):r for r in rs};ps=list(rows(G/stage/'packets.jsonl'));parents={}
  counts=collections.Counter();chars=0
  for i,p in enumerate(ps):
   r=by[p['id'],p['trial']]
   if p['control']:
    T.S.null_verify(p,parents[p['parent_id'],p['trial']]);nulls+=1
   else:
    parents[p['id'],p['trial']]=p;chars+=verify(p);counts[p['id']]+=1;originals+=1
    if r['E']:allE.append(dict(stage=stage,id=p['id'],trial=p['trial']))
    if r['run13'] or r['exact_mask']:allrun.append(dict(stage=stage,id=p['id'],trial=p['trial'],exact_mask=r['exact_mask'],run_events=r['run_events']))
   if (i+1)%512==0:clock(stage+'_physical_'+str(i+1),delivery=True)
  totalchars+=chars;stage_receipts.append(dict(stage=stage,originals=dict(counts),independent_physical_characters=chars,nulls=sum(p['control'] for p in ps)))
  del ps,parents
 assert originals>=512
 clock('all_physical_checkpoint',delivery=True)
 rs=list(rows(G/'main/rows.jsonl'));by={(r['id'],r['trial']):r for r in rs};ps=list(rows(G/'main/packets.jsonl'));jobs=load(G/'main/jobs.json');ts=list(dict.fromkeys(q['trial'] for q in jobs));slow=ts[:16];seeds=slow[:8];pb={(p['id'],p['trial']):p for p in ps if p['trial'] in slow};sr={r['trial']:r for r in rows(G/'main/source_rows.jsonl') if r['trial'] in slow}
 assert len(set(slow))==16 and collections.Counter(by['K0',t]['language'] for t in slow)=={'en':8,'fi':8}
 audits=[]
 for t in slow:
  for id in ORDER:
   if (id,t) not in pb:continue
   p=pb[id,t];r=by[id,t];H=A.slow_detect(p['S']);assert H==p['H'],('detector',id,t)
   f=A.slow_floors(p['S'],H)
   for name,val in f.items():assert r[name]==val,('floor',id,t,name,r[name],val)
   g=bfs_graph(H);assert all(r[k]==v for k,v in g.items()),('graph',id,t)
   hit,opp=A.slow_lags(p['S']);assert r['lag_counts']==hit and r['opportunities']==opp
   for name,(lo,hi) in zip(T.BINS,((0,4),(4,8),(8,16),(16,32),(32,64))):assert r['occupancy_'+name]==sum(hit[lo:hi])/sum(opp[lo:hi])
   corner=f['joint'] and 45<=sum(hit[:32])<=95 and sum(hit[:4])/sum(opp[:4])<=6/144 and sum(hit[4:8])/sum(opp[4:8])>=8/144
   assert r['group_corner']==corner and r['E']==(corner and all(g[k]>=v for k,v in TARGET.items()))
   for name,val in slow_routes(p['S']).items():assert r[name]==val,('route',id,t,name)
   if not p['control'] and id in ARMS:assert source_count(p['pt'],p['key']['A'],id)==sr[t]['A'][id]
   assert not any(x==y for s in p['S'] for x,y in zip(s,s[1:]))
   audits.append(dict(id=id,trial=t,language=p['language'],R=g['R'],J=g['J'],M=g['M'],passages=len(H),corner=corner,E=r['E']))
  clock('slow_block_'+str(t),delivery=True)
 # Source counter is positive on every declared constructive witness too.
 for x in load(D/'CONSTRUCTIVE_MASK.json')['rows']:
  pt=[x['left'],x['right']]+[[0]*49 for _ in range(7)]
  assert source_count(pt,x['A'],x['id'])['primary']==1
 g=G/'seed_replay';g.mkdir(exist_ok=False);save('jobs.json',[q for q in jobs if q['trial'] in seeds],g)
 node('worker701.cjs',g/'jobs.json',g/'packets.jsonl',START.timestamp()+CAP-300,timeout=clock('seed_replay_before',delivery=True))
 replay=list(rows(g/'packets.jsonl'));assert replay==[p for p in ps if p['trial'] in seeds]
 for p in replay:assert score(p)==by[p['id'],p['trial']]
 node('source701.cjs',G/'main/source_jobs.json',g/'source_all.jsonl',timeout=clock('source_regeneration_before',delivery=True))
 # The regenerated source pass also replays all4096 source-only covariates.
 assert (g/'source_all.jsonl').read_bytes()==(G/'main/source_rows.jsonl').read_bytes()
 clock('seed_replay_checkpoint',delivery=True)
 # Empty numerical tables, actual finalizer, actual Markdown renderer.
 g=G/'empty_rebuild';g.mkdir(exist_ok=False);compared=[]
 for stage,prefix,arms,dest in [('physical','CONTROL_',ARMS,G/'writer_rehearsal'),('pilot','PILOT_',ARMS,D),('main','MAIN_',kept,D)]:
  out=g/stage;out.mkdir();status='DESCRIPTIVE_ONLY' if stage=='main' and load(D/'POWER.json')['status']=='DESCRIPTIVE_ONLY' else None
  write_tables(list(rows(G/stage/'rows.jsonl')),arms,base=out,prefix=prefix,status=status,kills={} if stage=='main' else None)
  canonical_markdown(out/(prefix+'EXTENDED.md'))
  for p in out.iterdir():
   old=dest/p.name
   if p.suffix=='.json':assert load(p)==load(old),str(old)
   else:assert p.read_bytes()==old.read_bytes(),str(old)
   compared.append(str(old.relative_to(D)))
  renderer=load(D/'FINALIZER_CONTROLS.json')['renderer']
  if renderer=='markdown_it':
   from markdown_it import MarkdownIt
   render=lambda s:MarkdownIt('commonmark').enable('table').render(s)
  else:
   import markdown2
   render=lambda s:markdown2.markdown(s,extras=['tables'])
  text='\n\n'.join(p.read_text() for p in sorted(out.glob('*.md')));html=render(text);(out/'render.html').write_text(html)
  assert all(a in html for a in arms)
 for c in load(D/'FINALIZER_CONTROLS.json')['cases']:
  kind=c['case'];status=kind if kind in ('FAILED_CONTROL','NO_COVARIANT_ARM','DOUBLES_KILL','FLOOR_KILL','MAP_KILL','DESCRIPTIVE_ONLY') else None
  assert markdown(finalizer(fixture(c['arm'],kind),[c['arm']],status))==c['rendered']
 v=finalizer(rs,kept,'DESCRIPTIVE_ONLY' if load(D/'POWER.json')['status']=='DESCRIPTIVE_ONLY' else None,kills={});assert v==load(D/'VERDICT.json')['scopes']
 save('EXACT_PAIRED_TESTS.json',dict(status='PASS',tests=exact_tail_receipts(rs,kept),underflow_note='A displayed float0 is a positive exact tail below floating-point range, not probability zero. Exact integer comparisons certify the decision.'))
 save('RUN_REPLAY_INDEX.json',dict(groups=allrun),G)
 save('VALIDATION.json',dict(status='PASS',cohorts=stage_receipts,independent_physical_characters=totalchars,all_original_groups=originals,protected_null_groups=nulls,every_E_group=allE,all_exact_or_run_groups=len(allrun),run_index=pin(G/'RUN_REPLAY_INDEX.json'),slow_distinct_balanced_blocks=slow,slow_packets=len(audits),slow_audits=audits,seed_regenerated_distinct_blocks=seeds,seed_replayed_packets=len(replay),source_covariate_replayed_blocks=len(ts),source_counter_positive_fixtures=8,empty_tables_rebuilt=compared,all_finalizer_branches_rebuilt=True,all_scientific_seals_unchanged=True,opening_run_definition='All6 pairs in opening triples01/02/12 and67/68/78 contribute fixed24/20 opening runs per block. Binding run13 excludes these; all listed run_events are post-fork.'))
 checkseal('PRE_PILOT_SEAL.json');checkseal('MAIN_FREEZE.json');checkseal('NUMERICAL_SEAL.json');clock('validation_checkpoint',delivery=True)

if __name__=='__main__':main()
