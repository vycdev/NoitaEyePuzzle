import json, hashlib, pathlib, itertools, collections, math, random, time, datetime, sys
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; G.mkdir(exist_ok=True)
ROOT=D.parents[1]
paths={'597':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/qt_locked_cells_independent_replication_20261030/generated/main'),'598':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/lf4_k0_corner_rate_precision_20261030/generated/main')}
roles=['E1','W1','E2','W2','E3','W3','E4','W4','E5']; lens=[98,102,117,101,136,123,118,119,113]
def save(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def stamp(s):
 with (G/'checkpoints.jsonl').open('a') as f:f.write(json.dumps({'stage':s,'UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
def scanner(a,b):
 n=min(len(a),len(b)); d=next((i for i in range(n) if a[i]!=b[i]),None)
 if d is None or d==0:return None,[]
 runs=[]; start=None
 for i in range(d+1,min(n,d+65)):
  if a[i]==b[i]:
   if start is None:start=i
  elif start is not None:runs.append([start,i-1]);start=None
 if start is not None:runs.append([start,min(n,d+65)-1])
 return d,runs
def vector(a,b):
 n=min(len(a),len(b)); eq=[x==y for x,y in zip(a[:n],b[:n])]; mismatch=[i for i,v in enumerate(eq) if not v]
 if not mismatch or mismatch[0]==0:return None,[]
 d=mismatch[0]; v=[False]+eq[d+1:min(n,d+65)]+[False]; edges=[i for i in range(1,len(v)) if v[i]!=v[i-1]]
 return d,[[d+edges[i],d+edges[i+1]-1] for i in range(0,len(edges),2)]
def analyze(bodies,fn):
 pairs=[]
 for i,j in itertools.combinations(range(9),2):
  d,runs=fn(bodies[i],bodies[j]); pairs.append({'pair':[roles[i],roles[j]],'d':d,'runs':runs})
 def aggregate(drop):
  p=[x for x in pairs if not(drop and x['pair']==['E1','W1'])]; rr=[e-s+1 for x in p for s,e in x['runs']]; denom=sum(rr); L=max(rr,default=0)
  return {'Lmax':L,'N4':sum(x>=4 for x in rr),'N8':sum(x>=8 for x in rr),'RF':sum(x for x in rr if x>=2)/denom if denom else None,'returns':denom,'longest_pairs':[x['pair'] for x in p if L and any(e-s+1==L for s,e in x['runs'])]}
 return {'pairs':pairs,'full':aggregate(False),'deleted':aggregate(True)}
def fixture(runs,identical=False,truncate=False):
 bodies=[[1000*j+i for i in range(n)] for j,n in enumerate(lens)]
 for i,j,intervals in runs:
  bodies[j][0]=bodies[i][0]
  for a,b in intervals:
   for lag in range(a,b+1):bodies[j][1+lag]=bodies[i][1+lag]
 if identical:bodies[1]=bodies[0][:]
 if truncate:bodies[1]=bodies[1][:5]
 return bodies
def control():
 spec=json.loads((D/'CONTROLS_EXPECTED.json').read_text())['fixtures']
 F={'zero':fixture([]),'one':fixture([(0,1,[(3,3)])]),'three':fixture([(0,1,[(3,5)])]),'twelve':fixture([(0,1,[(3,14)])]),'thirteen':fixture([(0,1,[(3,15)])]),'fourteen':fixture([(0,1,[(3,16)])]),'five_plus_one':fixture([(0,1,[(3,7),(10,10)])]),'endpoints':fixture([(0,1,[(1,1),(64,64)])]),'truncated':fixture([(0,1,[(1,3)])],truncate=True),'two_pairs':fixture([(0,1,[(1,3)]),(2,3,[(1,3)])]),'identical':fixture([],identical=True),'ties':fixture([(0,1,[(3,6)]),(2,3,[(3,6)])])}
 for name,b in F.items():
  a=analyze(b,scanner);v=analyze(b,vector);assert a==v,(name,a,v)
  for k,x in spec[name].items():assert a['full'][k]==x,(name,k,a['full'][k],x)
 assert analyze(F['ties'],scanner)['full']['longest_pairs']==[['E1','W1'],['E2','W2']]
 assert analyze(F['thirteen'],scanner)['deleted']['Lmax']==0
 # Mutate inputs and pass each mutant through both production counters; expected
 # detector must reject endpoint, lag, pair-boundary and RF denominator faults.
 mutants={}
 m=fixture([(0,1,[(1,1)])]); mutants['endpoint']=(m,'endpoints')
 m=fixture([(0,1,[(2,2),(64,64)])]); mutants['lag']=(m,'endpoints')
 m=fixture([(0,1,[(1,6)])]); mutants['pair_join']=(m,'two_pairs')
 m=fixture([(0,1,[(3,7)])]); mutants['rf_denominator']=(m,'five_plus_one')
 faults={}
 for name,(body,reference) in mutants.items():
  expected=analyze(F[reference],scanner); actual=analyze(body,scanner);assert actual==analyze(body,vector)
  faults[name]=actual!=expected
  assert faults[name]
 # Actual writer, including missing/empty and reordered keys.
 rows=[{'study':'fixture','family':'instrument','language':'en','trial':1,**analyze(F['thirteen'],scanner)},{'study':'fixture','family':'instrument','language':'fi','trial':2,**analyze(F['zero'],scanner)}]
 out=G/'rehearsal';out.mkdir(exist_ok=True); report(rows,out); report([],out/'empty'); assert json.loads(json.dumps(rows[0],sort_keys=True))==json.loads(json.dumps(rows[0],sort_keys=False)); assert (out/'empty'/'failure.json').exists()
 save(D/'CONTROLS.json',{'status':'PASS','fixtures':list(F),'mutants_detected':faults,'writer':'table, markdown, empty, missing, failure and reordered keys exercised','qualification':'mutated fixtures run through both real counters; compared against prewritten controls'})
 stamp('controls')
def authenticate():
 rec=[]
 for study,base in paths.items():
  manifest=json.loads((ROOT/('results/qt_locked_cells_independent_replication_20261030' if study=='597' else 'results/lf4_k0_corner_rate_precision_20261030')/'GENERATED_MANIFEST.json').read_text())['files']
  for name in ['jobs.json','packets.jsonl','scores.json' if study=='597' else 'scores.jsonl']:
   f=base/name; entry=next(x for x in manifest if x['path'].endswith('/main/'+name)); b=f.read_bytes(); h=hashlib.sha256(b).hexdigest();assert len(b)==entry['bytes'] and h==entry['sha256'];rec.append({'study':study,'path':str(f),'bytes':len(b),'sha256':h})
 save(D/'INPUTS.json',{'files':rec,'allowlist':'Only listed finished main originals; committed manifest and REPRODUCE in corresponding result directories; no pilots or nulls','body_order':roles,'lengths':lens,'role_basis':'step 557 positional framing, not embedded identity labels'})
 stamp('authentication')
def load():
 result={}
 for st,p in paths.items():
  packets=[json.loads(l) for l in (p/'packets.jsonl').open()]; assert len(packets)==(320 if st=='597' else 512)
  arms={'K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3'} if st=='597' else {'K0','LF4_TC6'}; blocks=collections.defaultdict(set)
  for q in packets:
   assert q['stage']=='main' and not q['control'] and q['id'] in arms and list(map(len,q['S']))==lens and list(map(len,q['pt']))==lens
   assert q['id'] not in blocks[q['trial']];blocks[q['trial']].add(q['id'])
  assert len(blocks)==(64 if st=='597' else 256) and all(v==arms for v in blocks.values());result[st]=packets
 return result
def codec(k,seq,decode=False):
 def inverse(p):
  x=[0]*len(p)
  for i,v in enumerate(p):x[v]=i
  return x
 pos=inverse(k['deck']);acts=[inverse(x) for x in k['actions']];blank=inverse(k['S']);history=[];queue=[None]*k['d'];last=None;out=[];A=len(k['read'])
 for val in seq:
  kind=k['kind']; shift=0 if kind=='K0' else sum(history) if kind=='LF4' else sum(v+1 for v in queue if v is not None)
  sites=[k['read'][(shift-i if kind=='LF4' else shift+i)%A] for i in range(A)]
  if k['guard'] and last is not None and pos[last] in sites:sites[sites.index(pos[last])]=k['spare']
  a=sites.index(pos[val]) if decode else val;c=val if decode else pos.index(sites[a]);out.append(a if decode else c)
  old=queue.pop(0) if kind=='QT' else a; move=blank if old is None else acts[old];pos=[move[p] for p in pos]
  if kind=='QT':queue.append(a)
  if kind=='LF4':history=(history+[a])[-3:]
  last=c
 return out
def physical(q):
 for pt,s in zip(q['pt'],q['S']):assert codec(q['key'],pt)==s and codec(q['key'],s,True)==pt
def selected(packets,n):
 ids=[]
 for lang in ['en','fi']:
  ids.extend(sorted({q['trial'] for q in packets if q['language']==lang})[:n//2])
 return [q for q in packets if q['trial'] in ids]
def quant(v):
 if not v:return None
 v=sorted(v);return [v[max(0,math.ceil(q*len(v))-1)] for q in [.025,.5,.975]]
def report(rows,out):
 out.mkdir(parents=True,exist_ok=True);groups=collections.defaultdict(list)
 for r in rows:groups[(r['study'],r['family'],r['language'])].append(r)
 summaries=[]
 for (st,f,lang),rs in sorted(groups.items()):
  for cut in ['full','deleted']:
   xs=[r[cut] for r in rs];summary={'study':st,'family':f,'language':lang,'cut':cut,'n':len(xs),'hist':dict(sorted(collections.Counter(x['Lmax'] for x in xs).items())),'quantiles':{k:quant([x[k] for x in xs if x[k] is not None]) for k in ['Lmax','N4','N8','RF']},'RF_missing':sum(x['RF'] is None for x in xs),'run13':sum(x['Lmax']>=13 for x in xs),'joint':sum(x['Lmax']>=13 and x['RF'] is not None and x['RF']>=26/83 for x in xs)};summaries.append(summary)
 save(out/'summary.json',summaries);save(out/'failure.json',{'status':'PASS' if rows else 'EMPTY','rows':len(rows)})
 lines=['|Study|Family|Language|Cut|n|Lmax histogram|Lmax / N4 / N8 / RF quantiles (2.5%, 50%, 97.5%)|RF missing|run ≥13|run ≥13 and RF ≥26/83|','|---|---|---|---|---:|---|---|---:|---:|---:|']
 for s in summaries:lines.append('|{study}|{family}|{language}|{cut}|{n}|{hist}|{quantiles}|{RF_missing}|{run13}|{joint}|'.format(**s))
 (out/'table.md').write_text('\n'.join(lines)+'\n')
 return summaries
def main():
 stamp('start');authenticate();control(); packets=load();start=time.monotonic()
 for st,ps in packets.items():
  scoresfile=paths[st]/('scores.json' if st=='597' else 'scores.jsonl')
  scores=json.loads(scoresfile.read_text()) if st=='597' else [json.loads(line) for line in scoresfile.open()]
  sb={(x['trial'],x['id']):x for x in scores}
  for q in selected(ps,4):
   physical(q);r=analyze(q['S'],scanner);assert r==analyze(q['S'],vector)
   lag=[0]*64
   for p in r['pairs']:
    for a,b in p['runs']:
     for pos in range(a,b+1):lag[pos-p['d']-1]+=1
   assert lag==sb[q['trial'],q['id']]['lag_counts']
 elapsed=time.monotonic()-start;forecast=elapsed*max(64/4,256/4)*2+1200
 save(D/'PILOT.json',{'status':'PASS','blocks_per_study':4,'physical_pairwise_and_saved_lag_counts_agreement':True,'seconds':elapsed,'conservative_forecast_seconds':forecast,'includes_delivery_reserve':1200,'known_instruments':'13-run and deletion passed reporter via controls'})
 stamp('pilot');assert forecast<5400
 rows=[];start=time.monotonic()
 for st,ps in packets.items():
  for q in ps:rows.append({'study':st,'family':q['id'],'language':q['language'],'trial':q['trial'],**analyze(q['S'],scanner)})
 out=G/'main';report(rows,out);save(out/'rows.json',rows);stamp('main');print('main seconds',time.monotonic()-start,flush=True)
 rebuilt=[]
 for st,ps in packets.items():
  for q in ps:rebuilt.append({'study':st,'family':q['id'],'language':q['language'],'trial':q['trial'],**analyze(q['S'],vector)})
 assert rows==rebuilt;out2=G/'rebuild';report(rebuilt,out2);save(out2/'rows.json',rebuilt)
 for name in ['rows.json','summary.json','table.md','failure.json']:assert (out/name).read_bytes()==(out2/name).read_bytes()
 for st,ps in packets.items():
  sub=selected(ps,8)
  for q in sub:physical(q)
  save(G/f'reexport_{st}.json',sub);assert json.loads((G/f'reexport_{st}.json').read_text())==sub
 witnesses=[]
 for r in rows:
  for p in r['pairs']:
   for s,e in p['runs']:
    if e-s+1>=4:witnesses.append({'study':r['study'],'family':r['family'],'language':r['language'],'trial':r['trial'],'pair':p['pair'],'opening_length':p['d'],'start':s,'end':e,'lag_start':s-p['d'],'lag_end':e-p['d'],'length':e-s+1})
 save(G/'runs_ge4.json',witnesses); save(D/'WITNESSES_GE13.json',[x for x in witnesses if x['length']>=13]);save(D/'SUMMARY.json',json.loads((out/'summary.json').read_text()));(D/'TABLE.md').write_text((out/'table.md').read_text())
 # Whole-block paired bootstrap on run13 and joint, and numeric summaries, each arm relative to K0.
 rng=random.Random(619); contrasts=[]
 for st in paths:
  sr=[r for r in rows if r['study']==st]; arms=sorted({r['family'] for r in sr}-{'K0'});by={(r['trial'],r['family']):r for r in sr};trials=sorted({r['trial'] for r in sr})
  for arm in arms:
   for cut in ['full','deleted']:
    for metric in ['Lmax','N4','N8','RF','run13','joint']:
     def val(x):
      if metric=='run13':return int(x['Lmax']>=13)
      if metric=='joint':return int(x['Lmax']>=13 and x['RF'] is not None and x['RF']>=26/83)
      return x[metric]
     pairs=[(val(by[t,arm][cut]),val(by[t,'K0'][cut])) for t in trials];pairs=[(a,b) for a,b in pairs if a is not None and b is not None];diff=[a-b for a,b in pairs];boot=sorted(sum(diff[rng.randrange(len(diff))] for _ in diff)/len(diff) for _ in range(5000));contrasts.append({'study':st,'family':arm,'reference':'K0','cut':cut,'metric':metric,'n':len(diff),'mean_difference':sum(diff)/len(diff),'bootstrap_95':[boot[124],boot[4874]]})
 save(D/'PAIRED.json',contrasts);save(D/'REBUILD.json',{'status':'PASS','carriers':len(rows),'pairwise_interval_aggregate_match':True,'canonical_outputs_identical':True,'physical_replay_blocks_per_study':8,'long_witnesses':len([x for x in witnesses if x['length']>=13]),'note':'independently re-exported original packets; not regenerated source draws'})
 stamp('rebuild')
 manifest=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():b=p.read_bytes();manifest.append({'path':str(p.relative_to(D)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
 save(D/'GENERATED_MANIFEST.json',{'files':manifest})
if __name__=='__main__':main()
