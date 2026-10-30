import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
import json, pathlib, collections, itertools, hashlib, time, datetime, random, statistics, sys
from replay_queued603 import verify as queued_verify
from replay_dice603 import verify as dice_verify
from replay_k0603 import verify as k0_verify
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; G.mkdir(exist_ok=True)
START=datetime.datetime.fromisoformat('2026-10-30T08:45:36+00:00'); CAP=7200
R9=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results'); R1=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results')
D570=R9/'lf4_k0_fresh_replication_20261030'; D582=R1/'queued_reader_tape_grid_20261030'; D586=R9/'dice24_language_split_20261030'
ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
T={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
def clock(label):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds(); x={'stage':label,'utc':now.isoformat(),'elapsed_seconds':elapsed}; print(x,flush=True)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 if elapsed>CAP and os.environ.get('REPLAY603')!='1': raise TimeoutError(label)
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def lines(p):return [json.loads(s) for s in p.open()]
def pin(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def identity(q): return (q['study'],q['id'],q['trial'],q['language'])
def check_ids(qs,expected):
 ids=[identity(q) for q in qs];assert len(ids)==len(set(ids));assert set(ids)==expected

def load():
 out=[]; sources=[]
 jobs=json.loads((D570/'JOBS.json').read_text()); ts={x['trial'] for x in jobs}; assert len(ts)==64
 for fam,prefix in [('K0','k0'),('LF4-TC6','lf')]:
  for part in ('pilot','main'):
   p=D570/'generated'/f'{prefix}_{part}.jsonl';sources.append(p)
   for q in lines(p): q.update(study='570',id=fam,control=False);out.append(q)
 expected={('570',f,t,'en' if t%9<3 else 'fi') for f in ('K0','LF4-TC6') for t in ts}
 for study,d,p in [('582',D582,D582/'generated/main/packets.jsonl'),('586',D586,D586/'generated/main.jsonl')]:
  sources.append(p);qs=lines(p)
  for q in qs:q['study']=study
  out.extend(qs)
  j=json.loads((d/'generated'/('main/jobs.json' if study=='582' else 'main.jobs.json')).read_text())
  if study=='582':
   print('582 jobs shape',str(j)[:300],flush=True)
  actual={(x['id'],x['trial'],x['language']) for x in qs}
  arms=['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3'] if study=='582' else ['K0','DICE24']
  trials={x['trial'] for x in j};assert len(trials)==(64 if study=='582' else 32)
  ex={(f+suffix,t,'en' if t%9<3 else 'fi') for t in trials for f in arms for suffix in ('','_NULL')}
  assert actual==ex,(study,len(actual),len(ex),list(actual-ex)[:3],list(ex-actual)[:3]);expected|={(study,*x) for x in ex}
  sources += [d/'generated'/('main/jobs.json' if study=='582' else 'main.jobs.json'),d/'GENERATED_MANIFEST.json']
  manifest=json.loads((d/'GENERATED_MANIFEST.json').read_text()); rec=next(x for x in manifest['files'] if x['path'].endswith('generated/main/packets.jsonl' if study=='582' else 'generated/main.jsonl')); assert pin(p)['sha256']==rec['sha256'] and p.stat().st_size==rec['bytes']
 check_ids(out,expected)
 sources += [D570/'JOBS.json',D570/'ROWS.json',D570/'FACTORY_PINS.json',D582/'generated/main/scores.jsonl',D586/'ROWS.json']
 save(P/'IDENTITIES.json',{'count':len(out),'identities':[list(x) for x in sorted(expected)],'source_pins':[pin(p) for p in sources],'570_qualification':'the producer did not provide a bulk manifest for its ignored packets; authenticated comparisons to committed ROWS and JOBS are performed during recount'})
 return out

def spans(S,H,reverse=False):
 pairs={(i,j):[] for i in range(9) for j in range(i+1,9)}
 for h in H:
  i,j=h['i'],h['j'];a,b=h['start'],h['other_start'];L=h['length']; assert 0<=i<j<9 and L>=24 and 0<=a<a+L<=len(S[i]) and 0<=b<b+L<=len(S[j]);assert h['end']==a+L and h['other_end']==b+L and h['offset']==b-a
  x,y=S[i][a:a+L],S[j][b:b+L]; mapping={}; rev={}
  for u,v in zip(x,y):
   assert u not in mapping or mapping[u]==v;assert v not in rev or rev[v]==u;mapping[u]=v;rev[v]=u
  assert sorted([list(z) for z in mapping.items()])==h['arrows'];assert len(mapping)==h['distinct'] and L-len(mapping)==h['strength'] and sum(u==v for u,v in zip(x,y))==h['literal_equalities'];assert h['strength']>=3 and h['literal_equalities']*4<=L
  if reverse: pairs[i,j].append(-(a-b))
  else:pairs[i,j].append(b-a)
 return pairs

def graph(S,H):
 edges=[];adj=[[] for _ in S]; maps=[];extra=[]
 for n,h in enumerate(H):
  m=dict(h['arrows']);maps.append(m);extra.append((h['i'],h['j'],h['start'],h['other_start'],h['length']) not in ANCHORS)
  i,j=h['i'],h['j'];a,b=h['start'],h['other_start'];L=h['length']
  for u,v,lo,delta,f,ix in [(i,j,a,b-a,m,2*n),(j,i,b,a-b,{v:k for k,v in m.items()},2*n+1)]:
   e=(u,v,lo,lo+L,delta,f,ix);edges.append(e);adj[u].append(e)
 nc=0
 for a,b in itertools.combinations(range(len(H)),2):
  if extra[a] or extra[b]:
   x,y=maps[a],maps[b]
   for k in x.keys() & y.keys():
    if y[k] in x and x[k] in y and x[y[k]]!=y[x[k]]:nc+=1
 best=fail=0
 for e in edges:
  a,b,lo,hi,d,f,_=e
  for v in adj[b]:
   if v[1]==a:continue
   for w in adj[v[1]]:
    if w[1]!=a or d+v[4]+w[4]:continue
    low=max(lo,v[2]-d,w[2]-d-v[4]);high=min(hi,v[3]-d,w[3]-d-v[4])
    if low>=high:continue
    checks=[w[5][v[5][f[x]]]==x for x in set(S[a][low:high])];fail+=checks.count(False)
    if all(checks):best=max(best,len(checks))
 found=nodes=0;unknown=False
 def visit(root,node,seen,shift,lo,hi,first,prev,depth):
  nonlocal found,nodes,unknown
  nodes+=1
  if nodes>20000000:unknown=True;return
  for e in adj[node]:
   if e[6]==(prev^1):continue
   l=max(lo,e[2]-shift);h=min(hi,e[3]-shift)
   if l>=h:continue
   if e[1]==root:
    if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):found+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:visit(root,e[1],seen|{e[1]},shift+e[4],l,h,first,e[6],depth+1)
   if unknown or found>=70:return
 for root in range(len(S)):
  for e in adj[root]:
   if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if unknown or found>=70:break
  if unknown or found>=70:break
 return dict(passages=len(H),extras=sum(extra),noncommuting=nc,triangle_agreements=best,triangle_failures=fail,closures=found,closure_status='UNKNOWN' if unknown else 'AT_LEAST' if found>=70 else 'EXACT')
def flags(g):
 z={k:g[k]>=v for k,v in T.items()};z['triangle_agreements'] &= g['triangle_failures']==0
 if g['closure_status']=='UNKNOWN' or (g['closure_status']=='AT_LEAST' and g['closures']<69):z['closures']=None
 return z
def joint(z,include):
 vals=[z[k] for k in T if include or k!='max_offsets'];return False if False in vals else None if None in vals else True
def decisions(g,S2,early,late):
 f=flags(g);gate=45<=S2<=95 and early<=6/144 and late>=8/144
 a,b=joint(f,False),joint(f,True)
 return {'hits':f,'joint5':a,'joint6':b,'corner5':False if not gate else a,'corner6':False if not gate else b}
def lag(S):
 h=[0]*64;o=[0]*64
 for a,b in itertools.combinations(S,2):
  n=min(len(a),len(b));t=0
  while t<n and a[t]==b[t]:t+=1
  if t==0 or t==n:continue
  for j in range(64):
   i=t+j+1
   if i<n:o[j]+=1;h[j]+=int(a[i]==b[i])
 return sum(h[:32]),sum(h[:4])/sum(o[:4]),sum(h[4:8])/sum(o[4:8])
def run(q):
 p=spans(q['S'],q['H']);p2=spans(q['S'],q['H'],True);assert p==p2
 g=graph(q['S'],q['H']);g['max_offsets']=max(map(lambda a:len(set(a)),p.values()));s,e,l=lag(q['S']);z=decisions(g,s,e,l)
 pairs={f'{i},{j}':{'offsets':sorted(set(v)),'multiplicities':{str(k):n for k,n in sorted(collections.Counter(v).items())}} for (i,j),v in p.items()}
 return {'study':q['study'],'id':q['id'],'trial':q['trial'],'language':q['language'],'control':q['control'],'graph':g,'S2':s,'early':e,'late':l,'pairs':pairs,'maximizers':[k for k,v in pairs.items() if len(v['offsets'])==g['max_offsets']],**z}
def nullcheck(q,p):
 P=q['null_receipt']['P'];assert sorted(P)==list(range(83))
 for i,(s,t) in enumerate(zip(q['S'],p['S'])):
  def lcp(x,y):
   n=0
   for a,b in zip(x,y):
    if a!=b:break
    n+=1
   return n
  opening=max(lcp(t,v) for j,v in enumerate(p['S']) if j!=i)
  assert collections.Counter(s)==collections.Counter(t) and s[:opening+1]==t[:opening+1] and all(a!=b for a,b in zip(s,s[1:]))
 for h in p['H']:
  for i,a in ((h['i'],h['start']),(h['j'],h['other_start'])):assert q['S'][i][a:a+h['length']]==[P[x] for x in p['S'][i][a:a+h['length']]]
def baselines():
 a=json.loads((D570/'ROWS.json').read_text());d={('570',f,r['trial'],r['language']):r for f,rs in a.items() for r in rs}
 for study,rs in [('582',lines(D582/'generated/main/scores.jsonl')),('586',json.loads((D586/'ROWS.json').read_text()))]:
  for r in rs:d[study,r['id'],r['trial'],r['language']]=r
 return d
def compare(r,b):
 g=b.get('graph',b)
 for k in ('passages','extras','max_offsets','noncommuting','triangle_agreements','triangle_failures'): assert r['graph'][k]==g[k],(identity(r),k,r['graph'][k],g[k])
 assert r['hits']==b['hits'] and r['joint6']==b['joint'] and r['S2']==b['S2'],identity(r)
 if r['graph']['closure_status']=='EXACT' and g['closure_status']=='EXACT':assert r['graph']['closures']==g['closures']
 assert r['graph']['closure_status']==g['closure_status'],(identity(r),'closure')
def summarize(rows):
 groups=collections.defaultdict(list)
 for r in rows:
  for lang in (r['language'],'pooled'):groups[(r['study'],r['id'],lang)].append(r)
 out={}
 for key,a in sorted(groups.items()):
  hist=collections.Counter(x['graph']['max_offsets'] for x in a)
  z={'n':len(a),'histogram':{str(k):v for k,v in sorted(hist.items())}}
  z['offset_at_least']={str(n):sum(r['graph']['max_offsets']>=n for r in a) for n in (3,4,5)}
  z['floors']={k:{'pass':sum(r['hits'][k] is True for r in a),'unknown':sum(r['hits'][k] is None for r in a)} for k in T}
  for k in ('joint5','joint6','corner5','corner6'):z[k]={'pass':sum(r[k] is True for r in a),'unknown':sum(r[k] is None for r in a)}
  z['joint_gain_ids']=[r['trial'] for r in a if r['joint5'] is True and r['joint6'] is False];z['corner_gain_ids']=[r['trial'] for r in a if r['corner5'] is True and r['corner6'] is False]
  z['offset_effect']='OFFSET_EFFECT_PRESENT' if z['joint_gain_ids'] else 'OFFSET_SATURATED';out['/'.join(key)]=z
 rankings={}
 for study in ('570','582','586'):
  for language in ('en','fi','pooled'):
   for control in (False,True):
    entries=[(k.split('/')[1],v) for k,v in out.items() if k.split('/')[0]==study and k.split('/')[2]==language and k.split('/')[1].endswith('_NULL')==control]
    if not entries:continue
    for metric in ('joint','corner'):
     # Descriptive count rankings; tied counts are explicitly grouped.
     order=[]
     for floor in (6,5):
      by=collections.defaultdict(list)
      for name,v in entries:by[v[f'{metric}{floor}']['pass']].append(name)
      order.append([{'count':n,'ties':sorted(by[n])} for n in sorted(by,reverse=True)])
     rankings[f'{study}/{language}/{"null" if control else "original"}/{metric}']={'six':order[0],'five':order[1],'status':'RANKING_UNCHANGED' if [x['ties'] for x in order[0]]==[x['ties'] for x in order[1]] else 'RANKING_CHANGED'}
 # Resample matched whole trial blocks, separately within each study/language, retaining nulls.
 effects={}; rng=random.Random(60320261030)
 index={(r['study'],r['id'],r['trial'],r['language']):r for r in rows}
 for study in ('570','582','586'):
  for lang in ('en','fi','pooled'):
   a=[r for r in rows if r['study']==study and r['id']=='K0' and (lang=='pooled' or r['language']==lang)]; trials=[(r['trial'],r['language']) for r in a]
   resamples=[[rng.randrange(len(trials)) for _ in trials] for _ in range(3000)] if trials else []
   fam=sorted({r['id'] for r in rows if r['study']==study and not r['control'] and r['id']!='K0'})
   for f in fam:
    for suffix in ([''] if study=='570' else ['','_NULL']):
     for metric in ('joint','corner'):
      vals=[]
      for t,l in trials:
       r=index[study,f+suffix,t,l];k=index[study,'K0'+suffix,t,l]
       if any(x is None for x in (r[metric+'5'],r[metric+'6'],k[metric+'5'],k[metric+'6'])):continue
       vals.append((int(r[metric+'6'])-int(k[metric+'6']),int(r[metric+'5'])-int(k[metric+'5'])))
      if not vals:continue
      bs=[]
      for indices in resamples:
       sample=[vals[i] for i in indices if i<len(vals)];bs.append(sum(b-a for a,b in sample)/len(sample))
      bs.sort();effects[f'{study}/{lang}/{f+suffix}/{metric}']={'n':len(vals),'six_difference':sum(x[0] for x in vals)/len(vals),'five_difference':sum(x[1] for x in vals)/len(vals),'change':sum(b-a for a,b in vals)/len(vals),'change_ci95':[bs[74],bs[2924]],'unknown_excluded':len(trials)-len(vals)}
 return {'cohorts':out,'rankings':rankings,'paired':effects,'interval':'3000 percentile resamples of complete within-study paired trial blocks; random seed 60320261030; shared block draws retain all arms and their nulls'}
def controls():
 base={'passages':18,'extras':13,'max_offsets':3,'closures':69,'closure_status':'EXACT','noncommuting':119,'triangle_agreements':25,'triangle_failures':0}
 d=decisions(base,60,0,8/144);assert d['joint5'] and not d['joint6'] and d['corner5'] and not d['corner6']
 for field in T:
  q=dict(base,max_offsets=4);q[field]=T[field]-1;assert flags(q)[field] is False
 for status,count in [('UNKNOWN',69),('AT_LEAST',68)]:assert flags(dict(base,closure_status=status,closures=count))['closures'] is None
 assert flags(dict(base,closure_status='AT_LEAST',closures=69))['closures'] is True
 assert flags(dict(base,triangle_failures=1))['triangle_agreements'] is False
 # Every interval is a physical bijection with repetitions; signed offsets and multiplicities are deliberate.
 S=[list(range(20))*5 for _ in range(9)]
 def h(i,j,a,b):
  x=S[i][a:a+30];y=S[j][b:b+30];return {'i':i,'j':j,'start':a,'end':a+30,'other_start':b,'other_end':b+30,'offset':b-a,'length':30,'strength':10,'distinct':20,'literal_equalities':sum(u==v for u,v in zip(x,y)),'arrows':sorted([list(v) for v in dict(zip(x,y)).items()])}
 # Nonzero shifts avoid the literal-equality filter.
 assert all(not v for v in spans(S,[]).values())
 hs=[h(0,1,20,20+i) for i in (-3,-2,-1,1,2)]; hs += [hs[0],h(2,3,20,21)]
 for n in (3,4,5):
  v=spans(S,hs[:n]);assert max(len(set(x)) for x in v.values())==n and v==spans(S,hs[:n],True)
 assert len(spans(S,hs)[0,1])==6
 # Zero offset with differing symbol labels, but identical equality pattern.
 Q=[x[:] for x in S];Q[1]=[(x+30)%83 for x in Q[1]];zero=h(0,1,20,20);zero['arrows']=sorted([list(v) for v in dict(zip(Q[0][20:50],Q[1][20:50])).items()]);zero['literal_equalities']=0;assert spans(Q,[zero])[0,1]==[0]
 check_ids([{'study':'x','id':'a','trial':1,'language':'en'}],{('x','a',1,'en')})
 for arr,exp in [([],{('x','a',1,'en')}),([{'study':'x','id':'a','trial':1,'language':'en'}]*2,{('x','a',1,'en')})]:
  try:check_ids(arr,exp);raise RuntimeError('identity accepted corruption')
  except AssertionError:pass
 # Run actual serialized decisions and canonical summary with a planted ranking tie change.
 def row(f,t,g):
  return {'study':'570','id':f,'trial':t,'language':'en','control':False,'graph':g,'S2':60,'early':0,'late':8/144,**decisions(g,60,0,8/144)}
 a=row('K0',1,dict(base,max_offsets=4));b=row('LF4-TC6',1,base)
 fixtures=[a,b];save(G/'fixture_rows.json',fixtures);r=json.loads((G/'fixture_rows.json').read_text());z=summarize(r);save(G/'fixture_table.json',z);assert json.loads((G/'fixture_table.json').read_text())==summarize(r)
 rank=z['rankings']['570/en/original/joint'];assert rank['status']=='RANKING_CHANGED' and rank['six'][0]['ties']==['K0'] and rank['five'][0]['ties']==['K0','LF4-TC6']
 assert all(a['graph'][k]==b['graph'][k] for k in base if k!='max_offsets')
 save(P/'CONTROLS.json',{'status':'PASS','cases':['empty','repeated offsets','reverse orientation','negative zero positive','multiple pairs','maxima 3 4 5','missing duplicate identities','closure UNKNOWN and AT_LEAST','triangle veto','all floor boundaries','serialized exporter and table','offset-only gain and ranking tie'], 'ranking_fixture':rank})
def replay(qs):
 selected=[]
 for study in ('570','582','586'):
  picks=[next(q for q in qs if q['study']==study and q['id']=='K0' and q['language']==l) for l in ('en','fi')]
  for q in picks:
   chars=(queued_verify(q) if study=='582' else dice_verify(q) if study=='586' else k0_verify(q));selected.append({'study':study,'id':q['id'],'trial':q['trial'],'characters':chars})
   if study!='570':
    null=next(x for x in qs if x['study']==study and x['id']=='K0_NULL' and x['trial']==q['trial']);nullcheck(null,q)
 save(P/'PHYSICAL_CONTROLS.json',{'status':'PASS','replays':selected,'note':'Independent archived inverse-location implementation, copied locally, re-encrypts and decrypts each selected original; own null protection independently rechecked where present.'})
def main():
 clock('before_identity');qs=load();clock('identity_checkpoint');clock('before_controls');controls();replay(qs);clock('controls_checkpoint')
 base=baselines();clock('before_pilot');start=time.monotonic();picks={}
 for study in ('570','582','586'):
  for lang in ('en','fi'):picks[study,lang]=next(q['trial'] for q in qs if q['study']==study and q['language']==lang and q['id']=='K0')
 pilot=[run(q) for q in qs if q['trial']==picks[q['study'],q['language']]]
 for r in pilot:compare(r,base[identity(r)])
 save(G/'pilot_rows.json',pilot); t=summarize(json.loads((G/'pilot_rows.json').read_text()));save(G/'pilot_table.json',t);assert json.loads((G/'pilot_table.json').read_text())==summarize(json.loads((G/'pilot_rows.json').read_text()))
 elapsed=time.monotonic()-start;forecast=2*elapsed*len(qs)/len(pilot)+1200;assert os.environ.get('REPLAY603')=='1' or forecast<(CAP-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds())
 save(P/'PILOT.json',{'status':'PASS','rows':len(pilot),'seconds':elapsed,'forecast_twice_full_plus_1200_seconds':forecast,'trials':{f'{s}/{l}':v for (s,l),v in picks.items()}});clock('pilot_checkpoint')
 clock('before_census');rows=[]
 for i,q in enumerate(qs):
  r=run(q);compare(r,base[identity(r)]);rows.append(r)
  if (i+1)%128==0:clock(f'census_{i+1}')
 save(G/'rows.json',rows);compact=[{k:v for k,v in r.items() if k not in ('pairs','maximizers')} for r in rows];(P/'ROWS.json').write_text(json.dumps(compact,sort_keys=True,separators=(',',':'))+'\n');clock('census_checkpoint')
 clock('before_rebuild');reloaded=json.loads((G/'rows.json').read_text());table=summarize(reloaded);save(P/'TABLES.json',table);assert json.loads((P/'TABLES.json').read_text())==summarize(reloaded);clock('rebuild_checkpoint')
if __name__=='__main__':main()
