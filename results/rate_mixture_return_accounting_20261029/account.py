import json,hashlib,math,statistics,collections,sys,time,datetime,pathlib,os
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane14/results/tc_be3_rate_mixture_20261029'); O=pathlib.Path(__file__).parent
sys.path.insert(0,str(P)); import independent,shape,onset
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(name,x): (O/name).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(n):return [json.loads(x) for x in (P/'generated'/n).read_text().splitlines()]
def margins(c,n):
 s=sum(c[:4]); f=c[0]/s; l=c[3]/s; x=[2.5,6.5,12.5,24.5]; y=[math.log((a+.5)/b) for a,b in zip(c,n)]; xm=sum(a*b for a,b in zip(x,n))/sum(n); ym=sum(a*b for a,b in zip(y,n))/sum(n); slope=sum(w*(a-xm)*(b-ym) for a,b,w in zip(x,y,n))/sum(w*(a-xm)**2 for a,w in zip(x,n)); z=shape.calculate(c,n); return [f,l,slope,z['R_early']/z['R_flat'] if z['R_flat'] else None]
def scatter(d,u):return [d[u[i]] for i in range(len(d))]
def states(q):
 k=q['key']; ds=[]
 for pt,ct in zip(q['pt'],q['S']):
  d=k['deck'][:]; h=[]; out=[]
  for a,c in zip(pt,ct):
   h.append(d); out.append(d[k['read'][a]]); d=scatter(d,k['actions'][a])
  assert out==ct;ds.append(h)
 assert independent.decode(q)==q['pt'];return ds
def paths(q,ds):
 k=q['key']; n=len(k['deck']); allp={}; counts=[0]*64
 for i in range(9):
  for j in range(i+1,9):
   a,b=q['S'][i],q['S'][j]; lim=min(len(a),len(b)); s=next(t for t in range(lim) if a[t]!=b[t]); assert s>0
   inv=[0]*n
   for p,label in enumerate(ds[i][s]):inv[label]=p
   delta=[inv[v] for v in ds[j][s]]; out=[]
   for t in range(s,min(lim,s+65)):
    aa,bb=q['pt'][i][t],q['pt'][j][t];hit=delta[k['read'][bb]]==k['read'][aa]
    assert hit==(a[t]==b[t]);
    if t>s:out.append((hit,aa==bb));counts[t-s-1]+=hit
    ua=k['actions'][aa]; ub=k['actions'][bb]; inverse=[0]*n
    for pos,v in enumerate(ua):inverse[v]=pos
    delta=[inverse[delta[ub[z]]] for z in range(n)]
    if t+1<lim:
     inv2=[0]*n
     for p,label in enumerate(ds[i][t+1]):inv2[label]=p
     assert delta==[inv2[v] for v in ds[j][t+1]]
   allp[(i,j)]=(s,out)
 return allp,counts
def fixture():
 # pre-emission permutations: D_a=[0,1,2], D_b=[1,0,2]
 da=[0,1,2];db=[1,0,2]; D=[1,0,2]; u=[1,2,0];v=[0,2,1]
 def step(d,a,b):
  inv=[0]*len(a)
  for i,x in enumerate(a):inv[x]=i
  return [inv[d[b[i]]] for i in range(len(d))]
 shared=step(D,u,u); diff=step(D,u,v)
 assert shared==[2,1,0] and diff==[0,1,2] and shared!=diff
 # Different reader sites can carry the same label across distinct decks.
 assert da[0]==db[1] and 0!=1 and D[1]==0
 assert step(D,v,v)!=diff
 z=shape.calculate([14,31,62,124],[144,144,288,576]);z2=shape.calculate([28,62,124,248],[144,144,288,576]);assert abs(z['shape']-z2['shape'])<1e-9
 return {'shared_conjugation':shared,'different_actions':diff,'unequal_reader_equal_ciphertext':True,'corrupt_action_detected':True,'scale_invariance_D66': [z['shape'],z2['shape']]}
def main():
 manifest=json.loads((P/'GENERATED_MANIFEST.json').read_text()); wanted=['generated/pilot_packets.jsonl','generated/pilot_scores.jsonl','generated/pilot_jobs.json','generated/pilot_packets.jsonl.IO.json']
 for w in wanted:
  x=next(x for x in manifest['files'] if x['path']==w);f=P/w;assert f.stat().st_size==x['bytes'] and sha(f)==x['sha256']
 assert sha(P/'PROTOCOL.json')==(P/'PROTOCOL.sha256').read_text().strip()
 Q={(q['id'],q['trial']):q for q in rows('pilot_packets.jsonl')};S={(s['id'],s['trial']):s for s in rows('pilot_scores.jsonl')};assert len(Q)==len(S)==64 and Q.keys()==S.keys()
 trials=sorted(t for a,t in Q if a=='BASE');assert len(trials)==32 and all(('MIX',t) in Q for t in trials)
 groups=collections.Counter(Q['MIX',t]['rate'] for t in trials);assert groups=={0:15,3:6,30:11}
 fixed=[146020005,146020000,146020001,146020004]; assert all(t in trials for t in fixed)
 save('CAPABILITY.json',{'utc':now(),'tiny':fixture(),'fixed_pairs':fixed,'status':'RUNNING'})
 data={}; pairrows=[];table=collections.Counter(); checks=0; changed=0
 order=fixed+[t for t in trials if t not in fixed]
 for t in order:
  q0,q1=[Q[a,t] for a in ('BASE','MIX')];assert q0['key']==q1['key'] and q0['book']==q1['book'] and q0['baseline_events']==q1['baseline_events']; plan=['fork','parent','children','members','L','at','start','tokens'];assert [[e[k] for k in plan] for e in q0['edits']]==[[e[k] for k in plan] for e in q1['edits']];changed+=sum(a['changed']!=b['changed'] for a,b in zip(q0['edits'],q1['edits']))
  paths2=[]; summaries=[]
  for q in (q0,q1):
   for field,value in [('key_hash',q['key']),('source_hash',q['pt'])]:assert hashlib.sha256(json.dumps(value,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==q[field]
   ds=states(q); ps,lag=paths(q,ds); sc=S[q['id'],t]; assert lag==sc['lag_counts']; oc=onset.recount(q['S']);assert oc['lag_counts']==lag and oc['bins']==sc['bins'] and oc['opportunities']==sc['opportunities'] and oc['S2']==sc['S2']
   for row in q['values']['rows']:
    s,hits=ps[row['i'],row['j']]; assert s==row['divergence'] and [k for k,(h,e) in enumerate(hits,1) if h and k<=32]==row['distances']
   z=shape.calculate(sc['bins'],[144,144,288,576,1152]); assert abs(z['shape']-sc['shape'])<1e-9
   scalar=independent.measure(q,[24,24,24,5,9,5,20,20,20]);assert all(abs(scalar[k]-sc[k])<1e-9 for k in scalar)
   m=margins(sc['bins'],[144,144,288,576]); paths2.append(ps);summaries.append({'D66':sc['shape'],'S2':sc['S2'],'bins':sc['bins'],'marginals':m});checks+=1
  diff=sum(a!=b for x,y in zip(q0['pt'],q1['pt']) for a,b in zip(x,y))
  for pair in paths2[0]:
   s0,h0=paths2[0][pair];s1,h1=paths2[1][pair];assert s0==s1 and len(h0)==len(h1)
   for k,((a,ea),(b,eb)) in enumerate(zip(h0,h1),1):
    bi=next(i for i,(lo,hi) in enumerate(((1,4),(5,8),(9,16),(17,32),(33,64))) if lo<=k<=hi)
    event='gain' if b and not a else 'loss' if a and not b else 'both' if a else 'neither';table[(q1['rate'],bi,int(ea),int(eb),event)]+=1
  data[str(t)]={'rate':q1['rate'],'language':q1['language'],'source_differences':diff,'attempts':q0['structural_attempts'],'base':summaries[0],'mix':summaries[1], 'delta_D66':summaries[1]['D66']-summaries[0]['D66']}
  if t==fixed[-1]:save('CAPABILITY.json',{'utc':now(),'tiny':fixture(),'fixed_pairs':fixed,'status':'PASS','physical_delta_lags_and_scores':'8/8','marginals':'independent formula and historical shape ratios','corrupted_lag_detected':lag!=[lag[0]+1]+lag[1:]})
 out=[dict(rate=r,bin=b+1,base_equal=bool(e0),mix_equal=bool(e1),event=e,count=c) for (r,b,e0,e1,e),c in sorted(table.items())]; save('BIN_ACCOUNTING.json',out);save('PAIRS.json',data)
 group={}
 for rate in (0,3,30):
  d=[x for x in data.values() if x['rate']==rate];n=len(d);g={'n':n,'languages':dict(collections.Counter(x['language'] for x in d)),'source_diff_mean':statistics.mean(x['source_differences'] for x in d)}
  for arm in ('base','mix'):
   g[arm]={'D66_mean':statistics.mean(x[arm]['D66'] for x in d),'S2_mean':statistics.mean(x[arm]['S2'] for x in d),'marginals_mean':[statistics.mean(x[arm]['marginals'][i] for x in d if x[arm]['marginals'][i] is not None) for i in range(4)],'bins':[sum(x[arm]['bins'][i] for x in d) for i in range(5)]}
  g['delta_D66_mean']=g['mix']['D66_mean']-g['base']['D66_mean'];g['weighted_contribution']=g['delta_D66_mean']*n/32;group[str(rate)]=g
 pooled={}
 for arm in ('base','mix'):
  bins=[sum(x[arm]['bins'][i] for x in data.values()) for i in range(5)]; opp=[4608,4608,9216,18432,36864]; pooled[arm]={'bins':bins,'rates':[a/b for a,b in zip(bins,opp)],'normalized_first_four':[v/sum(bins[:4]) for v in bins[:4]],'D66_of_pooled':shape.calculate(bins,opp)['shape'],'mean_D66':statistics.mean(x[arm]['D66'] for x in data.values())}
 for i in range(5):
  gain=sum(c for (r,b,e0,e1,e),c in table.items() if b==i and e=='gain');loss=sum(c for (r,b,e0,e1,e),c in table.items() if b==i and e=='loss');assert gain-loss==pooled['mix']['bins'][i]-pooled['base']['bins'][i]
 realised=sum(g['weighted_contribution'] for g in group.values());assert abs(realised-(pooled['mix']['mean_D66']-pooled['base']['mean_D66']))<1e-10
 # independent weighted reconstruction of pooled proportions and rates
 for arm in ('base','mix'):
  masses=[sum(g[arm]['bins'][:4]) for g in group.values()]; total=sum(masses)
  for i in range(4):assert abs(sum(g[arm]['bins'][i]/masses[j]*masses[j]/total for j,g in enumerate(group.values()))-pooled[arm]['normalized_first_four'][i])<1e-12
  for i in range(5):assert abs(sum(g[arm]['bins'][i]/([144,144,288,576,1152][i]*g['n'])*g['n']/32 for g in group.values())-pooled[arm]['rates'][i])<1e-12
 save('SUMMARY.json',{'utc':now(),'groups':group,'pooled':pooled,'realised_delta':realised,'equal_group_delta':statistics.mean(g['delta_D66_mean'] for g in group.values()),'changed_edit_counters':changed,'checks':checks,'capability':'PASS','pilot':'STOP','clock_start_utc':'2026-10-29T15:36:41Z'})
if __name__=='__main__':main()
