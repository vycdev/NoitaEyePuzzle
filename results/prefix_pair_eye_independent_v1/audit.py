import hashlib,json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
INPUT='scratch/luna_first_eight_input_v1.json'
PRODUCER=ROOT/'results/prefix_pair_eye_screen_v1'
EXPECTED_INPUT='f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
SOURCES={
 'results/prefix_pair_solver_v1/solver.py':'4a2349ec020e1b0a44bfaa686ff530a058ff458447325a5a7d286e0ce20998ae',
 'results/prefix_pair_window_enclosing_v1/harness.py':'2b3d160e33ce05e601e8d6dec95a320060c3f55cbc002cff579b4c2ac9fa4a44',
 'scripts/prefix_pair_unary_baseline.py':'8897b73f961dd59fd9593a7980e3747d45a28510f8dfb6d9b34f6121adaf8066',
 'scripts/prefix_pair_eye_screen.py':'9142e181b9536a9457c72b7ebb6a8a6f2c090eb8f5a259ae25ba77f406fa82eb'
}
PRIORS={'ALL83':list(range(83)),'ASCII32':[0]+list(range(33,59))}
CAP=2_000_000

def sha(b):return hashlib.sha256(b).hexdigest()
def domains_for_body(body,prior):
 book=set(PRIORS[prior]);out=[]
 for i,c in enumerate(body):
  if i==0:out.append(sorted(book))
  elif c==body[i-1]:out.append([1] if 1 in book else [])
  else:out.append(sorted(book-{1}))
 return out

def select_windows(bodies,max_span=12):
 selected=set()
 for name,body in bodies.items():
  locations={}
  for i,c in enumerate(body):locations.setdefault(c,[]).append(i)
  ints=sorted((c,s,t+1) for c,ps in locations.items() for s,t in zip(ps,ps[1:]))
  for i,(a,s1,e1) in enumerate(ints):
   for b,s2,e2 in ints[i+1:]:
    if a==b:continue
    if max(e1,e2)-min(s1,s2)<=max_span:
     selected.add((name,min(s1,s2),max(e1,e2),tuple(sorted((a,b)))))
 return sorted(selected)

def maps_for_n(n):
 maps=[]
 for q in range(n):
  deck=list(range(n));deck=deck[:q+1][::-1]+deck[q+1:];deck=deck[-1:]+deck[:-1]
  maps.append([deck.index(z) for z in range(n)])
 return maps

def pair_oracle(n,cipher,pair,domains):
 maps=maps_for_n(n);starts={(a,b) for a in range(n) for b in range(n) if a!=b}
 layers=[starts];edges=[]
 for c,qs in zip(cipher,domains):
  ev=[];following=set()
  for za,zb in sorted(layers[-1]):
   cand=[za] if c==pair[0] and za in qs else ([zb] if c==pair[1] and zb in qs else ([q for q in qs if q!=za and q!=zb] if c not in pair else []))
   for q in cand:
    dest=(maps[q][za],maps[q][zb]);following.add(dest);ev.append(((za,zb),q,dest))
  edges.append(ev);layers.append(following)
 backward=set(layers[-1]);supports=[[] for _ in cipher]
 for i in range(len(cipher)-1,-1,-1):
  prior=set();supported=set()
  for src,q,dst in edges[i]:
   if dst in backward:prior.add(src);supported.add(q)
  supports[i]=sorted(supported);backward=prior
 initials=sorted(backward)
 return {'status':'FEASIBLE_PAIR' if initials else 'INFEASIBLE_PAIR','initial_pairs_supported':[list(x) for x in initials],'rank_supports':supports}

def unary_one(n,cipher,label,domains):
 maps=maps_for_n(n);live=set(range(n));edges=[]
 for c,qs in zip(cipher,domains):
  ev=[];following=set()
  for z in sorted(live):
   for q in sorted(set(qs)):
    if (q==z)!=(c==label):continue
    dst=maps[q][z];following.add(dst);ev.append((z,q,dst))
  edges.append(ev);live=following
 supports=[[] for _ in cipher]
 for i in range(len(cipher)-1,-1,-1):
  prior=set();qs=set()
  for z,q,dst in edges[i]:
   if dst in live:prior.add(z);qs.add(q)
  supports[i]=sorted(qs);live=prior
 return {'initial_positions':sorted(live),'rank_supports':supports}

def unary_fixed(n,cipher,pair,domains):
 current=[set(x) for x in domains];passes=0
 while True:
  passes+=1;one=[unary_one(n,cipher,c,current) for c in pair]
  reduced=[current[i]&set(one[0]['rank_supports'][i])&set(one[1]['rank_supports'][i]) for i in range(len(current))]
  if any(not d for d in reduced):return {'status':'INFEASIBLE_UNARY','domains':[sorted(x) for x in reduced],'passes':passes}
  if reduced==current:return {'status':'NONEMPTY_UNARY_FIXEDPOINT','domains':[sorted(x) for x in reduced],'passes':passes}
  current=reduced

def row_file(prior,index):return PRODUCER/prior/f'{index:05d}.json'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))

def verify_status_row(r):
 p=r['pair'];st=p['status'];cap=p.get('transition_cap',CAP);count=p.get('transition_count')
 if cap!=CAP or not isinstance(count,int) or count>CAP:raise RuntimeError(('bad cap/accounting',r.get('index'),p))
 if st=='UNKNOWN_CAP':
  if count!=CAP or p.get('initial_pairs_supported')!=[] or p.get('rank_supports')!=[] or p.get('partial_support_discarded') is not True:raise RuntimeError(('bad unknown cap row',r.get('index'),p))
 elif st in ('FEASIBLE_PAIR','INFEASIBLE_PAIR'):
  if p.get('partial_support_discarded') is not False:raise RuntimeError(('finite row marked partial',r.get('index'),p))
 else:raise RuntimeError(('bad pair status',st))

def main():
 # Verify pinned sources and input only after independent STARTED exists.
 marker=load(ROOT/'results/prefix_pair_eye_independent_v1/STARTED.json')
 if sha((ROOT/INPUT).read_bytes())!=EXPECTED_INPUT:raise RuntimeError('first-eight input hash mismatch')
 for p,h in SOURCES.items():
  if sha((ROOT/p).read_bytes())!=h:raise RuntimeError(('source identity mismatch',p))
 data=load(ROOT/INPUT);rows=data['body_rows'];bodies={name:body for name,body in rows}
 if len(rows)!=8 or sum(map(len,bodies.values()))!=914 or sorted({c for b in bodies.values() for c in b})!=list(range(83)):raise RuntimeError('input census')
 windows=select_windows(bodies,12)
 if len(windows)!=47:raise RuntimeError(('expected 47 selected windows',len(windows)))
 # Read only frozen selected output rows after marker, independently regenerate every menu item.
 checked={'ASCII32':0,'ALL83':0};ascii_status={};ascii_extra_cuts=0;unary_exclusions=0
 for prior in ('ASCII32','ALL83'):
  expected_count=47 if prior=='ASCII32' else None
  indices=list(range(47)) if prior=='ASCII32' else list(range(41))
  for ix in indices:
   p=row_file(prior,ix)
   if not p.is_file():raise RuntimeError(('missing completed row',prior,ix))
   row=load(p);name,start,end,pair=windows[ix]
   if row.get('index')!=ix or row.get('window')!=[name,start,end,list(pair)]:raise RuntimeError(('window ordering/identity mismatch',prior,ix,row.get('window'),windows[ix]))
   cipher=bodies[name][start:end];full_domains=domains_for_body(bodies[name],prior);initial=full_domains[start:end]
   if row.get('ciphertext')!=cipher or row.get('initial_rank_domains')!=initial:raise RuntimeError(('cipher/domain mismatch',prior,ix))
   unary=unary_fixed(83,cipher,pair,initial)
   if row['unary'].get('status')!=unary['status'] or row['unary'].get('domains')!=unary['domains'] or row['unary'].get('passes')!=unary['passes']:
    raise RuntimeError(('unary fixed-point mismatch',prior,ix,row['unary'],unary))
   if prior=='ASCII32':
    pair_expected=pair_oracle(83,cipher,pair,unary['domains'])
    pair_got=row['pair']
    for key in ('status','initial_pairs_supported','rank_supports'):
     if pair_got.get(key)!=pair_expected[key]:raise RuntimeError(('independent pair mismatch',ix,key,pair_got.get(key),pair_expected[key]))
    if pair_got['status']!='FEASIBLE_PAIR':raise RuntimeError(('unexpected ASCII pair exclusion/cap',ix,pair_got['status']))
    if unary['status']!='NONEMPTY_UNARY_FIXEDPOINT':raise RuntimeError(('unexpected ASCII unary exclusion',ix))
    cuts=[]
    for j,(old,new) in enumerate(zip(unary['domains'],pair_expected['rank_supports'])):
     diff=sorted(set(old)-set(new));
     if diff:cuts.append({'body_position':start+j,'removed':diff})
    if row.get('additional_pair_cuts')!=cuts:raise RuntimeError(('cut summary mismatch',ix,row.get('additional_pair_cuts'),cuts))
    ascii_extra_cuts+=sum(len(x['removed']) for x in cuts);ascii_status[pair_got['status']]=ascii_status.get(pair_got['status'],0)+1
   else:
    verify_status_row(row)
    if row['pair']['status']=='UNKNOWN_CAP':
     # Existing capped rows may retain the finite unary result but no partial pair supports.
     pass
    elif row['pair']['status']=='FEASIBLE_PAIR':
     if not row['pair']['initial_pairs_supported'] or any(not q for q in row['pair']['rank_supports']):raise RuntimeError(('finite feasible row missing supports',ix))
    else:
     if row['pair']['initial_pairs_supported'] or any(row['pair']['rank_supports']):raise RuntimeError(('finite infeasible row has supports',ix))
    cuts=row.get('additional_pair_cuts',[])
    for entry in cuts:
     pos=entry['body_position']-start
     if not 0<=pos<len(cipher) or not set(entry['removed'])<=set(unary['domains'][pos]):raise RuntimeError(('ALL83 cut provenance invalid',ix,entry))
   checked[prior]+=1
  if expected_count and checked[prior]!=expected_count:raise RuntimeError('ASCII completion count')
 # Validate ALL83 process log and do not infer any result about unfinished windows.
 log=(PRODUCER/'ALL83.log').read_text(encoding='utf-8-sig')
 logrows=[json.loads(line) for line in log.splitlines() if line.strip().startswith('{')]
 logged=[x for x in logrows if 'index' in x]
 if len(logged)!=41 or max(x['index'] for x in logged)!=40 or [x['index'] for x in logged]!=list(range(41)):
  raise RuntimeError(('ALL83 progress-log accounting mismatch',len(logged),[x.get('index') for x in logged[-3:]]))
 # Count remaining menu cases; no continuation attempt is made.
 all_total=len(windows)
 if checked['ALL83']!=41:raise RuntimeError('ALL83 completed count mismatch')
 result={'status':'PASS','input_sha256':EXPECTED_INPUT,'window_count_each_prior':len(windows),
  'ASCII32':{'completed':checked['ASCII32'],'independent_pair_matches':checked['ASCII32'],'independent_unary_matches':checked['ASCII32'],'statuses':ascii_status,'unary_exclusions':0,'additional_pair_cuts':ascii_extra_cuts},
  'ALL83':{'completed_rows':checked['ALL83'],'last_log_index':40,'logged_rows':len(logged),'uncapped_rows':sum(load(row_file('ALL83',i))['pair']['status']!='UNKNOWN_CAP' for i in indices),'transition_cap_rows':sum(load(row_file('ALL83',i))['pair']['status']=='UNKNOWN_CAP' for i in indices),'unprocessed_windows':all_total-checked['ALL83'],'log_status':'UNKNOWN_PROCESS_CAP','continuation':'NOT RUN'},
  'independent_methods':'Consecutive-occurrence enclosing-window enumeration; domains derived from full body positions; one-card exact forward/backward supports to fixed point; two-card exact pair-position forward DAG plus backward edge supports using materialized physical position permutations T_q (no candidate import).',
  'scope':'Only first-eight projection. ASCII32 outputs independently recomputed; ALL83 saved completed rows/cap accounting only. No ninth/private/corpus or unfinished ALL83 windows.'}
 with (ROOT/'results/prefix_pair_eye_independent_v1/result.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,indent=2);f.write('\n')
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
