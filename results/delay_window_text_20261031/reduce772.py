"""Frozen counters, exact joins, decision order and renderer. No Eye input fit."""
from base772 import *
from functools import lru_cache
@lru_cache(None)
def expected_plan_hash(w,d,short,mode):return digest(plan(w,d,short,mode))
EVENTS=['CM','NOBIN','CM5','NOBIN5','CM5F','NOBIN5F','RUN5','FS5','joint','MF','CMm5']
EYE_RAW=read(ROOT/'results/eye_return_ties_20261030/SITES.json')['bins']
def eye_events_rank():
 events=[set()for _ in range(5)];rank=[0]*5;by=collections.defaultdict(list)
 for i,j,t in S.BASE:
  lag=t-S.FORK[i,j];b=0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3 if lag<=32 else 4
  gi=min(k for k in range(9)if k==i or S.FORK.get(tuple(sorted((i,k))),-1)>t);gj=min(k for k in range(9)if k==j or S.FORK.get(tuple(sorted((j,k))),-1)>t);events[b].add((t,min(gi,gj),max(gi,gj)));by[b,t].append((i,j))
 for(b,t),edges in by.items():
  u=R.UF(9);vs=set()
  for i,j in edges:u.union(i,j);vs.update([i,j])
  rank[b]+=len(vs)-len({u.root(i)for i in vs})
 return list(map(len,events)),rank
EYE_EVENT,EYE_RANK=eye_events_rank()
def augment(r):
 z=dict(r);ss=z['component_sizes'];z.update(largest=max(ss,default=0),n5=ss.count(5))
 z.update(R.gates(z));z['CM5']=z['CM']and z['largest']<=5;z['RUN5']=z['largest']<=5 and z['n5']>=12
 z['CM5F']=z['CM5']and z['RUN5'];z['NOBIN5']=z['NOBIN']and z['largest']<=5;z['NOBIN5F']=z['NOBIN']and z['RUN5'];z['FS5']=z['RUN5']and z['joint']and z['gates']['S2_band']
 z['MF']=z.get('merged_windows',0)>=12 and z.get('closures_m',0)>=7 and z['hits']['triangle_agreements']and z['hits']['noncommuting']
 z['CMm5']=z['MF']and all(v for k,v in z['gates'].items()if k not in FLOORS)and z['largest']<=5
 z['histogram_distance']=sum(abs(ss.count(k)-v)for k,v in[(2,41),(3,17),(4,35),(5,18)])+sum(x>5 for x in ss)
 return z
def cycles(windows):
 # Independent exact DFS: one undirected edge per merged pair/signed-offset window.
 edges=[];adj=collections.defaultdict(list)
 for i,j,d,s,e in windows:
  for a,b,delta,lo,hi in[(i,j,d,s,e),(j,i,-d,s+d,e+d)]:
   adj[a].append(len(edges));edges.append((a,b,delta,lo,hi))
 count=0
 def dfs(root,at,seen,d,lo,hi,first,last,depth):
  nonlocal count
  for ei in adj[at]:
   if ei==(last^1):continue
   a,b,dd,s,e=edges[ei];x,y=max(lo,s-d),min(hi,e-d)
   if x>=y:continue
   if b==root:
    if depth+1<=8 and d+dd==0 and first<(ei^1):count+=1
   elif depth+1<8 and b>root and b not in seen:dfs(root,b,seen|{b},d+dd,x,y,first,ei,depth+1)
 for root in range(9):
  for ei in adj[root]:
   a,b,d,s,e=edges[ei]
   if b>root:dfs(root,b,{root,b},d,s,e,ei,ei,1)
 return count
def detector_details(ct,hs,n):
 dat=collections.defaultdict(list)
 for h in hs[:n]:dat[h.i,h.j,h.d].append((h.s,h.t))
 merged=merge_intervals(dat)
 survives=[]
 for i,j,d,s,e in SHORT:survives.append(any(h.i==i and h.j==j and h.d==d and min(h.t,e)-max(h.s,s)>=24 for h in hs[:n]))
 return dict(merged_windows=len(merged),X=n-len(merged),closures_m=cycles(merged),short_survival=survives)
def rank_bins(ct):
 out=[0]*5
 for b,(lo,hi)in enumerate([(1,4),(5,8),(9,16),(17,32),(33,64)]):
  for t in range(max(L)):
   uf=R.UF(9);vertices=set()
   for i,j,f in S.TREE:
    if lo<=t-f<=hi and t<min(L[i],L[j])and ct[i][t]==ct[j][t]:uf.union(i,j);vertices.update([i,j])
   out[b]+=len(vertices)-len({uf.root(x)for x in vertices})
 return out
def measured(q):
 a,hs,n=R.detect(q['S']);out=(C.c_int64*8)();R.lib.algebra(a,hs,n,out);r=dict(zip(['passages','extras','closures','closure_code','noncommuting','triangle_agreements','triangle_failures','closure_nodes'],map(int,out)))
 r['closure_status']=['EXACT','AT_LEAST','UNKNOWN'][r.pop('closure_code')];r.update(R.graph(hs,n));r.update(R.returns(q['S']));r['doubles']=sum(x==y for s in q['S']for x,y in zip(s,s[1:]));r.update(detector_details(q['S'],hs,n));r['rank_bins']=rank_bins(q['S'])
 r.update({k:q[k]for k in ['trial','index','id','stage','control','language','book','packet_hash','source_hash','w','mode','back','back_short','source_tag','plan_hash']})
 if q['control']:r['parent_hash']=q['parent_hash']
 r['exact_E1W1_mask']={t for t in range(S.FORK[0,1]+1,min(S.FORK[0,1]+33,L[0],L[1]))if q['S'][0][t]==q['S'][1][t]}=={t for i,j,t in S.BASE if(i,j)==(0,1)and 1<=t-S.FORK[0,1]<=32}
 r['role_seal']=digest([r['trial'],r['id'],r['stage'],r['packet_hash']]);return augment(r)
def validate(rs,stage=None):
 seen=set()
 for r in rs:
  arm=r['id'].removesuffix('_NULL');assert arm in SPECS;_,w,d,sh,mode=SPECS[arm]
  assert(r['w'],r['back'],r['back_short'],r['mode'])==(w,d,sh,mode),'wrong BACK/dial'
  assert r['source_tag']==canon([w,d,sh,mode])and r['plan_hash']==expected_plan_hash(w,d,sh,mode)
  k=r['trial'],r['id'];assert k not in seen,'duplicate trial';seen.add(k)
  assert stage is None or r['stage']==stage,'pilot pooled into main'
  assert r['role_seal']==digest([r['trial'],r['id'],r['stage'],r['packet_hash']])
  ss=r['component_sizes'];assert sorted(ss)==ss and all(x>1 for x in ss)
  assert(r['R'],r['J'],r['M'])==(sum(ss),len(ss),sum(ss)-len(ss))
  assert r['class_histogram']=={str(k):v for k,v in collections.Counter(ss).items()}
  assert r['bins']==[sum(r['lag'][a:b])for a,b in[(0,4),(4,8),(8,16),(16,32),(32,64)]]
  assert r['S2']==sum(r['lag'][:32]);assert r['E8']==(sum(r['lag'][:8])/r['S2']if r['S2']else None)
  fresh=augment(r)
  for f in [*EVENTS,'largest','n5','gates','hits','first_failed']:assert canon(r[f])==canon(fresh[f]),f
 by={(r['trial'],r['id']):r for r in rs}
 for r in rs:
  if r['control']:
   parent=by.get((r['trial'],r['id'].removesuffix('_NULL')));assert parent is not None and parent['packet_hash']==r['parent_hash'],'unmatched null'
 return True
def join(rs,a,b):
 by={(r['trial'],r['id']):r for r in rs};assert len(by)==len(rs);aa={t for t,i in by if i==a};bb={t for t,i in by if i==b};ts=sorted(aa&bb)
 if b==a+'_NULL':assert bb<=aa
 av=[by[t,a]for t in ts];bv=[by[t,b]for t in ts]
 for x,y in zip(av,bv):
  assert all(x[f]==y[f]for f in['trial','index','stage','book','language']),'wrong trial pairing'
  if x['source_tag']==y['source_tag']:assert x['source_hash']==y['source_hash']
  if b==a+'_NULL':assert y['parent_hash']==x['packet_hash'],'unmatched parent'
 return av,bv
PAIRS=[('R63_B3',x)for x in['K0_W1','K0_F1','K0_B3','R63_W2','R63_B3_NULL']]+[('K0_W1','R63_W2')]
def pair_table(av,bv):
 return {f:paired([x[f]for x in av],[y[f]for y in bv])for f in EVENTS[:8]}
def summary(v):
 fields=['S2','E8','R','J','M','largest','n5','histogram_distance','merged_windows','X','closures_m',*FLOORS]
 out=dict(n=len(v),scalar={f:describe([r[f]for r in v])for f in fields},events={f:event([r[f]for r in v])for f in EVENTS},raw_bins=[describe([r['bins'][k]for r in v])for k in range(5)],event_bins=[describe([r['event_bins'][k]for r in v])for k in range(5)],rank_bins=[describe([r['rank_bins'][k]for r in v])for k in range(5)],floors={f:event([r['hits'][f]for r in v])for f in FLOORS},gates={f:event([r['gates'][f]for r in v])for f in v[0]['gates']},run_cuts={str(k):event([r['largest']<=5 and r['n5']>=k for r in v])for k in[8,12,16]},first_failure=dict(collections.Counter(r['first_failed']for r in v)),short_survival=[event([r['short_survival'][k]for r in v])for k in range(3)],class_histograms=dict(collections.Counter(canon(r['class_histogram'])for r in v)),CM5_corners=[dict(trial=r['trial'],language=r['language'],histogram=r['class_histogram'],n5=r['n5'],CM5F=r['CM5F'])for r in v if r['CM5']])
 out['full_histogram_distribution_hash']=digest(out.pop('class_histograms'));out['exact_E1W1_mask_report_only']=event([r.get('exact_E1W1_mask',False)for r in v])
 out['first_failure_CM5']=dict(collections.Counter(r['first_failed']if not r['CM']else'largest_le5'if r['largest']>5 else'PASS'for r in v));out['first_failure_CM5F']=dict(collections.Counter(r['first_failed']if not r['CM']else'largest_le5'if r['largest']>5 else'n5_ge12'if r['n5']<12 else'PASS'for r in v))
 eye={'R':363,'J':111,'M':252,'largest':5,'n5':18,'passages':18,'merged_windows':12,'X':6,'S2':66,'histogram_distance':0}
 eye.update(E8=sum(EYE_RAW[:2])/sum(EYE_RAW[:4]),extras=13,closures_m=cycles(WINDOWS))
 out['eye_midrank']={f:dict(value=x,midrank=(sum(r[f]<x for r in v)+.5*sum(r[f]==x for r in v))/len(v))for f,x in eye.items()}
 out['histogram_by_size']={str(k):describe([1027-r['R']if k==1 else r['component_sizes'].count(k)for r in v])for k in sorted({1}|{x for r in v for x in r['component_sizes']})}
 out['eye_midrank_raw_bins']=[dict(value=x,midrank=(sum(r['bins'][k]<x for r in v)+.5*sum(r['bins'][k]==x for r in v))/len(v))for k,x in enumerate(EYE_RAW)]
 out['eye_midrank_event_bins']=[dict(value=x,midrank=(sum(r['event_bins'][k]<x for r in v)+.5*sum(r['event_bins'][k]==x for r in v))/len(v))for k,x in enumerate(EYE_EVENT)]
 out['eye_midrank_rank_bins']=[dict(value=x,midrank=(sum(r['rank_bins'][k]<x for r in v)+.5*sum(r['rank_bins'][k]==x for r in v))/len(v))for k,x in enumerate(EYE_RANK)]
 out['unavailable_Eye_targets']=['exact closure count (only frozen floor69 supplied)','noncommuting and triangle exactness beyond frozen floors','random-event rates do not have an Eye population target']
 return out
def decision(z):
 return dict(groups={a:g['events']for a,g in((k.split('/')[0],v)for k,v in z['groups'].items()if k.endswith('/all'))},pairs={k.split('/')[0]:v for k,v in z['comparisons'].items()if k.endswith('/all')})
def finalizer(z):
 s=state()
 if not s['controls_done']or s['failed_control']or s['logic_repairs']>2 or s['no_value_repairs']>2 or s['formatting_repairs']>3:return'FAILED_CONTROL'
 if not s['complete']:return'INCOMPLETE'
 if s['source_failed']:return'NO_SOURCE'
 if not s['instrument']:return'INSTRUMENT_WEAK'
 pn=z['pairs']['R63_B3:R63_B3_NULL'];gn=z['groups']['R63_B3_NULL']['CM5']['count']
 if pn['CM5']['p_R']>=.01 and gn>=1:return'NULL_REACHES'
 if not s['powered']:return'UNPOWERED'
 refs=['K0_W1','K0_F1','K0_B3','R63_B3_NULL']
 if all(z['pairs']['R63_B3:'+x]['CM5F']['p_R']<.01 for x in refs):return'BACK_FULL'
 if any(z['pairs']['R63_B3:'+x][f]['p_K']<.01 for x in['K0_W1','K0_F1']for f in['CM5F','CM5']):return'BACK_K0'
 if all(z['pairs']['R63_B3:'+x]['CM5']['p_R']<.01 for x in refs):return'BACK_CM5'
 return'BACK_UNRESOLVED'
def tables(rs,stage):
 validate(rs,stage);out=dict(groups={},comparisons={},stage=stage)
 for a in sorted({r['id']for r in rs}):
  for lang in['all','en','fi']:
   v=[r for r in rs if r['id']==a and(lang=='all'or r['language']==lang)]
   if v:out['groups'][a+'/'+lang]=summary(v)
 for a,b in PAIRS:
  for lang in['all','en','fi']:
   av,bv=join([r for r in rs if lang=='all'or r['language']==lang],a,b)
   if av:out['comparisons'][a+':'+b+'/'+lang]=pair_table(av,bv)
 av,bv=join(rs,'R63_B3','R63_B3_NULL');common={}
 for a,b in itertools.product([False,True],repeat=2):
  p=[(x,y)for x,y in zip(av,bv)if x['gates']['S2_band']==a and y['gates']['S2_band']==b];common[str(int(a))+str(int(b))]=dict(n=len(p),CM5=paired([x['CM5']for x,y in p],[y['CM5']for x,y in p]))
 out['original_null_common_S2_band']=common;out['decision']=decision(out);return out
def auxiliary(z):
 g=z['groups'];p=z['comparisons'].get('R63_B3:R63_W2/all')
 if not p:return dict(RUN='NOT_RUN',COST='NOT_RUN')
 run=g['R63_B3/all']['events']['RUN5'];share=run['count']/run['n'];label='RUN_RESTORED'if p['RUN5']['p_R']<.01 and share>=.122 else'RUN_PARTIAL'if p['RUN5']['p_R']<.01 else'RUN_UNCHANGED'
 # Cost uses the same first matched trials as the unequal-n contrast.
 return dict(RUN=label,COST=z.get('cost_label','NOT_COMPUTED'),RUN5_share=share)
def renderer(z,label):
 lines=['Label: '+label,'','|Cell|n|passages|merged|R|J|RUN5|joint|bin1 gate|CM|CM5|CM5F|NOBIN5F|','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
 for k,g in sorted(z['groups'].items()):
  if not k.endswith('/all'):continue
  e=g['events'];sc=g['scalar'];lines.append('|'+k[:-4]+'|'+str(g['n'])+'|'+ '|'.join(str(sc[f]['median'])for f in['passages','merged_windows','R','J'])+'|'+ '|'.join(str(e[f]['count'])for f in['RUN5','joint'])+'|'+str(g['gates']['bin1']['count'])+'|'+ '|'.join(str(e[f]['count'])+' '+str(e[f]['exact95'])for f in['CM','CM5','CM5F','NOBIN5F'])+'|')
 return'\n'.join(lines)+'\n'
