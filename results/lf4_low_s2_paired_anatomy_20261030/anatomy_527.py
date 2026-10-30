#!/usr/bin/env python3
"""Fixed paired cohort: independent physical machines and serialized analysis route."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import json,hashlib,subprocess,itertools,collections,statistics,datetime,time,random,copy,sys
from pathlib import Path
from shared_counts_527 import measure as historical_returns
from shared_floors_527 import evaluate,scalars,LIMIT
O=Path(__file__).resolve().parent; ROOT=O.parent.parent; G=O/'generated'
START=datetime.datetime.fromisoformat('2026-10-30T06:15:45+00:00')
ARMS=('K0','LF4'); STRATA=('0–44','45–66','67–95','>=96'); CATS=('K0_only','LF4_only','both','neither')
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(x):return hashlib.sha256(canon(x)).hexdigest()
def filepin(p):
 b=Path(p).read_bytes();return {'path':str(Path(p).relative_to(ROOT)) if Path(p).is_relative_to(ROOT) else str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def write(p,x):Path(p).write_bytes(canon(x)+b'\n')
def load(p):return json.loads(Path(p).read_text())
def seal(x):return {'sha256':sha(x),'data':x}
def unseal(p):
 x=load(p);assert x['sha256']==sha(x['data']),'hash';return x['data']
def clock(stage,reserve=0):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'elapsed':elapsed,'remaining':10800-elapsed})+'\n')
 assert elapsed+reserve<10800,'hard time limit';return elapsed

def select():
 e=[];f=[];i=305100000
 while len(e)<32 or len(f)<32:
  q=e if i%9<3 else f
  if len(q)<32:q.append(i)
  i+=1
 return [x for p in zip(e,f) for x in p]

def node(request):
 p=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'factory_527.cjs')],input=json.dumps(request),capture_output=True,text=True,check=True,env={**os.environ,'EDIT_NAMESPACE':'305000000','NOITA_DATA_ROOT':str(ROOT)},timeout=1200)
 return json.loads(p.stdout) if request['mode']=='detect' else [json.loads(s) for s in p.stdout.splitlines()]

def physical(plant,arm):
 k=plant['key'];n=len(k['deck']);R=k['read'];A=len(R);spare=next(p for p in range(n) if p not in R);S=[];T=[]
 assert sorted(k['deck'])==list(range(n)) and len(set(R))==A
 assert all(sorted(U)==list(range(n)) for U in k['actions'])
 for seq in plant['pt']:
  D=k['deck'][:];h=[] if arm=='LF4' else [A]*12;prev=None;out=[];trace=[]
  for a in seq:
   req=(sum(h)-a)%A if arm=='LF4' else a
   guard=prev is not None and D.index(prev) in R
   guardsite=D.index(prev) if guard else None
   target=R[req];redirect=guard and target==guardsite;eff=spare if redirect else target;c=D[eff]
   assert c!=prev
   trace.append({'deck':D,'history':h,'previous':prev,'input':a,'request':req,'requested_site':target,'effective_site':eff,'guard':guard,'guard_site':guardsite,'redirect':redirect,'output':c})
   D=[D[p] for p in k['actions'][a]];h=(h+[a])[-(3 if arm=='LF4' else 12):];prev=c;out.append(c)
  S.append(out);T.append(trace)
 return {'S':S,'trace':T}

def inverse(plant,arm,S=None):
 # Separate label->site machine. Decode by enumerating legal input/read pairs.
 k=plant['key'];N=len(k['deck']);R=k['read'];A=len(R);spare=min(set(range(N))-set(R));out=[];tr=[]
 inv=[]
 for U in k['actions']:
  v=[None]*N
  for dst,src in enumerate(U):v[src]=dst
  inv.append(v)
 for bi,seq in enumerate(plant['pt'] if S is None else S):
  pos=[None]*N
  for site,label in enumerate(k['deck']):pos[label]=site
  H=[] if arm=='LF4' else [A]*12;last=None;body=[];trace=[]
  for v in seq:
   guarded=last is not None and pos[last] in R;gs=pos[last] if guarded else None
   def emit(a):
    j=(sum(H)-a)%A if arm=='LF4' else a;p=R[j]
    actual=spare if guarded and p==gs else p
    return pos.index(actual),j,actual
   if S is None:a=v
   else:
    possible=[a for a in range(A) if emit(a)[0]==v];assert len(possible)==1,'decode';a=possible[0]
   c,j,p=emit(a);assert c!=last
   deck=[pos.index(s) for s in range(N)]
   trace.append({'deck':deck,'history':H,'previous':last,'input':a,'request':j,'requested_site':R[j],'effective_site':p,'guard':guarded,'guard_site':gs,'redirect':p!=R[j],'output':c})
   body.append(c if S is None else a);pos=[inv[a][s] for s in pos];last=c;H=(H+[a])[-(3 if arm=='LF4' else 12):]
  out.append(body);tr.append(trace)
 return {'S':out,'trace':tr}

def ciphertext_counter(S):
 # Independent nested-loop only; no physical trace or production opportunity code.
 h=[0]*64;o=[0]*64;forks=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   end=min(len(S[i]),len(S[j]));f=0
   while f<end and S[i][f]==S[j][f]:f+=1
   valid=0<f<end;forks.append([i,j,f,end,valid])
   if valid:
    for t in range(f+1,min(end,f+65)):
     o[t-f-1]+=1;h[t-f-1]+=int(S[i][t]==S[j][t])
 return {'hits':h,'opportunities':o,'forks':forks}

def stratum(v):return STRATA[0 if v<=44 else 1 if v<=66 else 2 if v<=95 else 3]
def histdepth(a,b):
 n=0
 for x,y in zip(a[::-1],b[::-1]):
  if x!=y or n==3:break
  n+=1
 return n

def geometry(S,H):
 # Re-read arrow maps from ciphertext, not from another arm or a graph certificate.
 arrows=[];adj=collections.defaultdict(list)
 for ix,h in enumerate(H):
  x=S[h['i']][h['start']:h['end']];y=S[h['j']][h['other_start']:h['other_end']]
  f=dict(zip(x,y));assert len(f)==len(set(y)) and all(f[a]==b for a,b in zip(x,y))
  assert sorted([list(z) for z in f.items()])==h['arrows']
  assert len(f)==h['distinct'] and len(x)-len(f)==h['strength']
  arrows.append({'passage':ix,'length':len(x),'support':len(f),'density':len(f)/len(x)})
  i,j=h['i'],h['j'];d=h['offset']
  adj[i].append((j,h['start'],h['end'],d,ix));adj[j].append((i,h['other_start'],h['other_end'],-d,ix))
 triangles=[]
 for i in range(len(S)):
  for j,lo,hi,d,ab in adj[i]:
   if j<=i:continue
   for k,l2,r2,e,bc in adj[j]:
    if k<=j:continue
    for kk,l3,r3,f,ac in adj[i]:
     if kk!=k or d+e!=f:continue
     l=max(lo,l2-d,l3);r=min(hi,r2-d,r3)
     if l>=r:continue
     labels=set(S[i][l:r]);length=r-l
     # Exact same coordinates imply composing observed relabellings.
     fab=dict(H[ab]['arrows']);fbc=dict(H[bc]['arrows']);fac=dict(H[ac]['arrows'])
     if H[bc]['i']!=j:fbc={v:k for k,v in fbc.items()}
     assert all(fbc[fab[x]]==fac[x] for x in labels)
     triangles.append({'passages':[ab,bc,ac],'root':i,'start':l,'end':r,'length':length,'distinct':len(labels),'density':len(labels)/length})
 return {'arrows':arrows,'triangles':triangles,'triangle_count':len(triangles),'max_overlap':max((x['length'] for x in triangles),default=0),'max_distinct':max((x['distinct'] for x in triangles),default=0),'max_density':max((x['density'] for x in triangles),default=None)}

def group_record(plant,Hs=None):
 arms={a:physical(plant,a) for a in ARMS}
 for a,v in arms.items():
  assert inverse(plant,a)==v,'inverse physical'
  z=inverse(plant,a,v['S']);assert z['S']==plant['pt'] and z['trace']==v['trace'],'inverse decode'
 for x,y in zip(arms['K0']['trace'],arms['LF4']['trace']):
  assert all(s['deck']==t['deck'] for s,t in zip(x,y)),'paired persistent paths'
 if Hs is None:Hs=node({'mode':'detect','packets':[arms[a]['S'] for a in ARMS]})
 for a,H in zip(ARMS,Hs):
  v=arms[a];v['H']=H;v['metrics']={'returns':historical_returns(v['S']),'structure':evaluate(v['S'],H),'scalars':scalars(v['S'])};v['geometry']=geometry(v['S'],H)
  z=ciphertext_counter(v['S']);assert z['hits']==v['metrics']['returns']['lag_counts'] and z['opportunities']==v['metrics']['returns']['opportunities']
  assert v['geometry']['max_distinct']==v['metrics']['structure']['triangle_agreements'],'triangle support'
 return json.loads(canon({'trial':plant['trial'],'language':plant['language'],'book':plant['book']['id'] if isinstance(plant['book'],dict) else plant['book'],'plant':plant,'arms':arms,'stratum':stratum(arms['LF4']['metrics']['returns']['S2'])}))

def opportunities(q):
 K=q['arms']['K0'];L=q['arms']['LF4'];cK=ciphertext_counter(K['S']);cL=ciphertext_counter(L['S']);assert cK['forks']==cL['forks'],'paired fork/eligibility'
 R=q['plant']['key']['read'];A=len(R);out=[]
 for i,j,f,end,valid in cK['forks']:
  if not valid:continue
  for lag in range(1,min(32,end-f-1)+1):
   t=f+lag;z={'trial':q['trial'],'i':i,'j':j,'fork':f,'t':t,'lag':lag,'window':'1–8' if lag<=8 else '9–32'}
   states={a:[q['arms'][a]['trace'][b][t] for b in (i,j)] for a in ARMS}
   D,E=(x['deck'] for x in states['K0']);common=set(D[p] for p in R)&set(E[p] for p in R)
   z['available']={'all_sites':len(D),'reader_bank':len(common),'same_site_reader':sum(D[p]==E[p] for p in R),'same_site_all':sum(x==y for x,y in zip(D,E)),'A':A}
   for a,(x,y) in states.items():
    def bank(v):
     B=[v['deck'][p] for p in R]
     if v['guard']:B[R.index(v['guard_site'])]=v['deck'][min(set(range(len(D)))-set(R))]
     return B
    bx,by=bank(x),bank(y)
    z[a]={'hit':x['output']==y['output'],'equal_requested':x['requested_site']==y['requested_site'],'equal_effective':x['effective_site']==y['effective_site'],'history_depth':histdepth(x['history'],y['history']),'full_history_equal':x['history']==y['history'],'previous_equal':x['previous']==y['previous'],'guard':[x['guard'],y['guard']],'redirect':[x['redirect'],y['redirect']],'adjusted_bank_available':len(set(bx)&set(by)),'unguarded_selected_hit':x['deck'][x['requested_site']]==y['deck'][y['requested_site']]}
   k,l=z['K0']['hit'],z['LF4']['hit'];z['category']=CATS[2 if k and l else 0 if k else 1 if l else 3];out.append(z)
 for a,c in [('K0',cK),('LF4',cL)]:
  assert sum(z[a]['hit'] for z in out)==sum(c['hits'][:32])
  assert len(out)==sum(c['opportunities'][:32])
 return {'trial':q['trial'],'stratum':q['stratum'],'rows':out}

def distribution(x):
 v=[z for z in x if z is not None];return {'n':len(x),'valid':len(v),'missing':len(x)-len(v),'mean':statistics.mean(v) if v else None,'median':statistics.median(v) if v else None,'min':min(v) if v else None,'max':max(v) if v else None}
def agg(groups,exports):
 ids=[g['trial'] for g in groups];rows=[r for e in exports for r in e['rows']];cat=collections.Counter(r['category'] for r in rows);gap=cat['K0_only']-cat['LF4_only']
 rel={};discord={};cross=collections.Counter();availability=collections.Counter();hist=collections.Counter();guards={}
 for a in ARMS:
  rel[a]={name:sum(r[a]['hit'] and r[a]['equal_effective']==eq for r in rows) for name,eq in [('equal',True),('different',False)]}
  discord[a]={name:sum(r['category']==('K0_only' if a=='K0' else 'LF4_only') and r[a]['equal_effective']==eq for r in rows) for name,eq in [('equal',True),('different',False)]}
  guards[a]={'bank_endpoints':sum(sum(r[a]['guard']) for r in rows),'selected_endpoints':sum(sum(r[a]['redirect']) for r in rows),'unguarded_selected_returns':sum(r[a]['unguarded_selected_hit'] for r in rows)}
 for r in rows:
  cross['|'.join(map(str,[r['category'],r['K0']['equal_effective'],r['LF4']['equal_effective'],r['K0']['equal_requested'],r['LF4']['equal_requested'],r['K0']['history_depth'],r['LF4']['history_depth'],any(r['LF4']['guard']),any(r['LF4']['redirect'])]))]+=1
  availability[str(r['available']['reader_bank'])]+=1
  hist[f"{r['K0']['history_depth']}|{r['LF4']['history_depth']}"]+=1
 arm={}
 for a in ARMS:
  ret=[g['arms'][a]['metrics']['returns'] for g in groups];st=[g['arms'][a]['metrics']['structure'] for g in groups];ge=[g['arms'][a]['geometry'] for g in groups]
  arm[a]={'S2_total':sum(z['S2'] for z in ret),'S2':distribution([z['S2'] for z in ret]),'E8':distribution([z['E8'][0]/z['E8'][1] if z['E8'] else None for z in ret]),'early_total':sum(sum(z['lag_counts'][:8]) for z in ret),'late_total':sum(sum(z['lag_counts'][8:32]) for z in ret),'floors':{k:sum(s['hits'][k] for s in st) for k in LIMIT},'joint':sum(s['joint'] for s in st),'triangle_count':sum(x['triangle_count'] for x in ge),'triangle_max_overlap':distribution([x['max_overlap'] for x in ge]),'triangle_max_distinct':distribution([x['max_distinct'] for x in ge]),'triangle_max_density':distribution([x['max_density'] for x in ge]),'triangle_lengths':distribution([t['length'] for x in ge for t in x['triangles']]),'triangle_distinct':distribution([t['distinct'] for x in ge for t in x['triangles']]),'triangle_density':distribution([t['density'] for x in ge for t in x['triangles']]),'triangle_length_distinct_histogram':dict(collections.Counter(f"{t['length']}|{t['distinct']}" for x in ge for t in x['triangles'])),'arrow_support':distribution([x['support'] for v in ge for x in v['arrows']]),'arrow_density':distribution([x['density'] for v in ge for x in v['arrows']])}
  assert arm[a]['S2_total']==sum(r[a]['hit'] for r in rows)
 assert arm['K0']['S2_total']-arm['LF4']['S2_total']==gap
 signed={r:rel['K0'][r]-rel['LF4'][r] for r in ('equal','different')};assert sum(signed.values())==gap
 dis={r:discord['K0'][r]-discord['LF4'][r] for r in ('equal','different')};assert sum(dis.values())==gap
 def avg(fn):return sum(fn(r) for r in rows)/len(rows) if rows else None
 floor_intersection={'both_joint':0,'K0_only_joint':0,'LF4_only_joint':0,'neither_joint':0,'K0_joint_LF4_triangle_fails':0,'K0_joint_LF4_only_triangle_fails':0}
 for g in groups:
  k,l=(g['arms'][a]['metrics']['structure'] for a in ARMS)
  tag='both_joint' if k['joint'] and l['joint'] else 'K0_only_joint' if k['joint'] else 'LF4_only_joint' if l['joint'] else 'neither_joint';floor_intersection[tag]+=1
  if k['joint'] and not l['joint']:
   floor_intersection['K0_joint_LF4_triangle_fails']+=not l['hits']['triangle_agreements']
   floor_intersection['K0_joint_LF4_only_triangle_fails']+=sum(not v for v in l['hits'].values())==1 and not l['hits']['triangle_agreements']
 return {'n':len(groups),'ids':ids,'language_counts':dict(collections.Counter(g['language'] for g in groups)),'opportunities':len(rows),'partition':{c:cat[c] for c in CATS},'gap':gap,'arms':arm,'all_return_relation':rel,'signed_relation':signed,'signed_relation_share':{k:100*v/gap if gap else None for k,v in signed.items()},'discordant_relation':discord,'discordant_signed':dis,'floor_intersection':floor_intersection,'availability':{'reader_bank_mean':avg(lambda r:r['available']['reader_bank']),'same_site_reader_mean':avg(lambda r:r['available']['same_site_reader']),'same_site_all_mean':avg(lambda r:r['available']['same_site_all']),'reader_bank_density':avg(lambda r:r['available']['reader_bank']/r['available']['A']**2),'same_site_reader_density':avg(lambda r:r['available']['same_site_reader']/r['available']['A']),'histogram':dict(availability)},'availability_by_category':{c:{'n':sum(r['category']==c for r in rows),'reader_bank_mean':statistics.mean([r['available']['reader_bank'] for r in rows if r['category']==c]) if any(r['category']==c for r in rows) else None,'same_site_reader_mean':statistics.mean([r['available']['same_site_reader'] for r in rows if r['category']==c]) if any(r['category']==c for r in rows) else None} for c in CATS},'guard_signed_contribution':gap-(guards['K0']['unguarded_selected_returns']-guards['LF4']['unguarded_selected_returns']),'unguarded_selection_gap':guards['K0']['unguarded_selected_returns']-guards['LF4']['unguarded_selected_returns'],'reader_relations':{a:{k:sum(r[a][k] for r in rows) for k in ('equal_requested','equal_effective','full_history_equal','previous_equal')} for a in ARMS},'guard_adjusted_availability':{a:avg(lambda r:r[a]['adjusted_bank_available']) for a in ARMS},'guards':guards,'history_depth_cross':dict(hist),'cross':dict(cross),'gaps':distribution([g['arms']['K0']['metrics']['returns']['S2']-g['arms']['LF4']['metrics']['returns']['S2'] for g in groups]),'windows':{w:{'opportunities':sum(r['window']==w for r in rows),'partition':{c:sum(r['window']==w and r['category']==c for r in rows) for c in CATS},'signed_relation':{rel:sum((int(r['K0']['hit'] and r['K0']['equal_effective']==eq)-int(r['LF4']['hit'] and r['LF4']['equal_effective']==eq)) for r in rows if r['window']==w) for rel,eq in [('equal',True),('different',False)]}} for w in ('1–8','9–32')}}

def tables(groups,exports):
 assert [g['trial'] for g in groups]==[e['trial'] for e in exports]
 def subset(predicate):
  ix=[i for i,g in enumerate(groups) if predicate(g)];return agg([groups[i] for i in ix],[exports[i] for i in ix])
 out={'pooled':agg(groups,exports),'strata':{s:subset(lambda g:g['stratum']==s) for s in STRATA},'language':{s:subset(lambda g:g['language']==s) for s in ('en','fi')},'book':{str(b):subset(lambda g:g['book']==b) for b in sorted(set(g['book'] for g in groups),key=str)},'stratum_language':{s:{l:subset(lambda g:g['stratum']==s and g['language']==l) for l in ('en','fi')} for s in STRATA},'stratum_book':{s:{str(b):subset(lambda g:g['stratum']==s and g['book']==b) for b in sorted(set(g['book'] for g in groups),key=str)} for s in STRATA}}
 out['groups']=[{'trial':g['trial'],'language':g['language'],'book':g['book'],'stratum':g['stratum'],'availability':agg([g],[e])['availability'],'gap':g['arms']['K0']['metrics']['returns']['S2']-g['arms']['LF4']['metrics']['returns']['S2'],'arms':{a:{'metrics':g['arms'][a]['metrics'],'geometry_summary':{k:v for k,v in g['arms'][a]['geometry'].items() if k not in ('arrows','triangles')}} for a in ARMS}} for g,e in zip(groups,exports)]
 return out

def fmt(x):return 'undefined' if x is None else f'{x:.6f}' if isinstance(x,float) else str(x)
def render(T):
 lines=['# Fixed 305 paired low-S2 anatomy: numerical report','', 'Descriptive conditioning on observed LF4 S2; shared source/key factory, discovery and graph evaluator. No independent replication or causal inference.','', '|LF4 S2 stratum|n EN/FI|K0/LF4 returns|loss/gain/both/neither|gap|equal/different signed contributions (share %)|reader-bank availability mean / density|same-site availability mean|joint K0/LF4|','|---|---|---|---|---|---|---|---|---|']
 for s,c in [('pooled',T['pooled']),*T['strata'].items()]:
  a=c['arms'];p=c['partition'];lines.append(f"|{s}|{c['n']} {c['language_counts'].get('en',0)}/{c['language_counts'].get('fi',0)}|{a['K0']['S2_total']}/{a['LF4']['S2_total']}|{p['K0_only']}/{p['LF4_only']}/{p['both']}/{p['neither']}|{c['gap']}|"+', '.join(f"{r} {c['signed_relation'][r]} ({fmt(c['signed_relation_share'][r])}%)" for r in ('equal','different'))+f"|{fmt(c['availability']['reader_bank_mean'])} / {fmt(c['availability']['reader_bank_density'])}|{fmt(c['availability']['same_site_reader_mean'])}|{a['K0']['joint']}/{a['LF4']['joint']}|")
 lines+=['','Floor order: passages, extras, max offsets, closures, noncommuting, triangle agreements.','']
 for s,c in [('pooled',T['pooled']),*T['strata'].items()]:
  lines.append(f"{s}: floor intersection {json.dumps(c['floor_intersection'],sort_keys=True)}.")
  for a in ARMS:
   d=c['arms'][a];lines.append(f"{a}: floors {list(d['floors'].values())}; S2 median {fmt(d['S2']['median'])}; E8 median/mean {fmt(d['E8']['median'])}/{fmt(d['E8']['mean'])}, missing {d['E8']['missing']}; triangle maximum overlap median {fmt(d['triangle_max_overlap']['median'])}, distinct median {fmt(d['triangle_max_distinct']['median'])}; guards bank/selected {c['guards'][a]['bank_endpoints']}/{c['guards'][a]['selected_endpoints']}.")
  for w,cw in c['windows'].items():lines.append(f"{s}, lags {w}: {json.dumps(cw,sort_keys=True)}.")
 return '\n'.join(lines)+'\n'

def validate_route(dest,expected_plants,check_physical=True):
 ids=[x['trial'] for x in expected_plants];assert len(ids)==len(set(ids))
 index=unseal(dest/'INDEX.json');assert index==ids,'missing/duplicate/swapped IDs'
 groups=[];exports=[]
 for plant in expected_plants:
  i=plant['trial'];q=unseal(dest/f'{i}.physical.json');assert q['plant']==plant,'source/key identity'
  if check_physical:
   fresh=group_record(plant);assert canon(q)==canon(fresh),'physical/state/reader/floor/stratum semantics'
  e=unseal(dest/f'{i}.opportunities.json');assert e==opportunities(q),'opportunity/return semantics'
  groups.append(q);exports.append(e)
 t=tables(groups,exports);assert unseal(dest/'TABLES.json')==t,'table semantics';assert (dest/'REPORT.md').read_text()==render(t),'prose semantics'
 return t

def build(dest,plants,originals=None):
 dest=Path(dest);dest.mkdir(exist_ok=False,parents=True);ids=[p['trial'] for p in plants];assert len(ids)==len(set(ids))
 # Batch detector call, no concurrent worker. Parent waits throughout child work.
 basics=[{a:physical(p,a) for a in ARMS} for p in plants];Hs=node({'mode':'detect','packets':[b[a]['S'] for b in basics for a in ARMS]})
 groups=[];exports=[]
 for pi,(p,b) in enumerate(zip(plants,basics)):
  if originals is not None:
   old=originals[p['trial']];assert old['equal_common_arrays'];assert all(b[a]['S']==old['arms'][a]['S'] for a in ARMS),'original packet authentication'
  q=group_record(p,Hs[2*pi:2*pi+2]);e=opportunities(q);write(dest/f"{p['trial']}.physical.json",seal(q));write(dest/f"{p['trial']}.opportunities.json",seal(e));groups.append(q);exports.append(e)
 write(dest/'INDEX.json',seal(ids));T=tables(groups,exports);write(dest/'TABLES.json',seal(T));(dest/'REPORT.md').write_text(render(T));return T

def fixtures():
 plants=[]
 for i,N in enumerate((7,7,13,31,83,83,7,7)):
  r=random.Random(527000+i);A=3;deck=list(range(N));r.shuffle(deck);R=r.sample(range(N),A);actions=[]
  for _ in range(A):U=list(range(N));r.shuffle(U);actions.append(U)
  pt=[[0,1]+[r.randrange(A) for _ in range(64+b)] for b in range(9)]
  if i==6:pt=[[0,0,1,2] if b%2 else [0,0,2,1] for b in range(9)]
  if i==7:pt=[[0,1,2,0] for _ in range(9)]
  plants.append({'trial':527000+i,'language':'en' if i%2==0 else 'fi','book':{'id':'legal-fixture','language':'en' if i%2==0 else 'fi','start':i},'pt':pt,'key':{'deck':deck,'read':R,'actions':actions}})
 return plants

def controls():
 clock('before_serialized_controls',1200);plants=fixtures();a=G/'controls_schema_a';t=build(a,plants);assert validate_route(a,plants)==t
 b=G/'controls_schema_b';build(b,plants);assert directory_manifest(a)==directory_manifest(b),'control rebuild'
 rows=[z for p in plants for z in unseal(a/f"{p['trial']}.opportunities.json")['rows']]
 samples={c:next((z for z in rows if z['category']==c),None) for c in CATS};assert all(samples.values()),'all four categories'
 features={}
 for arm in ARMS:
  for k in ('equal_requested','equal_effective'):
   for v in (False,True):features[f'{arm}/{k}/{v}']=sum(z[arm][k]==v for z in rows)
 assert all(features.values()),'reader sensitivity'
 assert any(any(z['LF4']['guard']) and not any(z['LF4']['redirect']) for z in rows)
 assert any(any(z['LF4']['redirect']) for z in rows)
 assert any(z['LF4']['history_depth']==0 for z in rows) and any(z['LF4']['history_depth']==3 for z in rows)
 assert t['groups'][-1]['arms']['LF4']['metrics']['returns']['S2']==0
 assert t['groups'][-1]['arms']['LF4']['metrics']['returns']['E8'] is None
 # Explicit empty reset history and unequal history lengths outside opportunity eligibility.
 first=unseal(a/f"{plants[0]['trial']}.physical.json")
 assert first['arms']['LF4']['trace'][0][0]['history']==[]
 assert len(first['arms']['K0']['trace'][0][0]['history'])==12
 assert [first['arms']['LF4']['trace'][0][i]['history'] for i in (0,1,2)]==[[],[0],[0,1]]
 # Fork clipping, requested lags and positive-prefix eligibility independently counted.
 boundary=[]
 for L in (1,8,9,32):
  x=[0,1]+[2]*(L+1);y=[0,3]+[4]*(L-1)+[2];c=ciphertext_counter([x,y]);assert c['hits'][L-1]==1 and sum(c['hits'])==1;boundary.append(L)
 assert not any(ciphertext_counter([[1,2],[3,2]])['opportunities'])
 assert not any(ciphertext_counter([[1,2],[1,2,3]])['opportunities'])
 # Every fault travels through the production disk finalizer; restore bytes after rejection.
 rejected=[]
 def fault(name,path,mutate):
  old=path.read_bytes()
  try:
   if path.suffix=='.json':v=unseal(path);mutate(v);write(path,seal(v))
   else:path.write_text(path.read_text()+'CORRUPTED PROSE\n')
   try:validate_route(a,plants)
   except (AssertionError,ValueError,KeyError,IndexError):rejected.append(name)
   else:raise RuntimeError('fault accepted '+name)
  finally:path.write_bytes(old)
 fault('missing_group',a/'INDEX.json',lambda x:x.pop())
 fault('duplicate_group',a/'INDEX.json',lambda x:x.append(x[0]))
 fault('swapped_group_ids',a/'INDEX.json',lambda x:x.reverse())
 pp=a/f"{plants[0]['trial']}.physical.json";ep=a/f"{plants[0]['trial']}.opportunities.json"
 fault('state',pp,lambda x:x['arms']['K0']['trace'][0][3]['deck'].reverse())
 fault('reader',pp,lambda x:x['arms']['LF4']['trace'][0][3].__setitem__('request',999))
 fault('return',ep,lambda x:x['rows'][0]['K0'].__setitem__('hit',not x['rows'][0]['K0']['hit']))
 fault('stratum',pp,lambda x:x.__setitem__('stratum','BAD'))
 fault('floor_status',pp,lambda x:x['arms']['LF4']['metrics']['structure']['hits'].__setitem__('passages',not x['arms']['LF4']['metrics']['structure']['hits']['passages']))
 fault('swapped_payload_id',pp,lambda x:x.__setitem__('trial',plants[1]['trial']))
 fault('history',pp,lambda x:x['arms']['K0']['trace'][0][0]['history'].pop())
 fault('guard',pp,lambda x:x['arms']['LF4']['trace'][0][3].__setitem__('guard',not x['arms']['LF4']['trace'][0][3]['guard']))
 fault('numerical_prose',a/'REPORT.md',lambda x:None)
 fault('table_return',a/'TABLES.json',lambda x:x['pooled'].__setitem__('gap',9999))
 assert len(rejected)==13
 # Locate both signs on legal fixtures, and exact per-fixture arithmetic checked above.
 gaps=[x['gap'] for x in t['groups']];assert min(gaps)<0<max(gaps),'signed sensitivity'
 result={'status':'PASS','physical_fixtures':len(plants),'opportunities':len(rows),'categories':t['pooled']['partition'],'samples':samples,'reader_features':features,'gaps':gaps,'rehashed_faults_rejected':rejected,'lag_boundary_controls':boundary,'zero_S2':True,'empty_and_unequal_history':True,'guard_bank_without_selected_and_selected':True,'inverse_decode_and_ciphertext_agree':True,'rebuilt_equal':True,'fixture_manifests':directory_manifest(a)}
 write(O/'CONTROLS.json',result);clock('controls_checkpoint',1200);return result

def directory_manifest(p):return {x.name:{'bytes':x.stat().st_size,'sha256':hashlib.sha256(x.read_bytes()).hexdigest()} for x in sorted(Path(p).iterdir()) if x.is_file()}

if __name__=='__main__':
 if sys.argv[1]=='controls':controls()
