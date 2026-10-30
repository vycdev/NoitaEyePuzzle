import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import json,pathlib,itertools,collections,math,statistics,datetime,time,hashlib,subprocess,sys
from scipy.stats import beta,binom
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[2];G=D/'generated'; START=datetime.datetime.fromisoformat('2026-10-30T09:24:13+00:00');CAP=10800
ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def save(p,obj):p.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);used=(now-START).total_seconds();assert used<CAP-1200
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),elapsed=used))+'\n')
def graph(S,H):
 edges=[];by=collections.defaultdict(list);offsets=collections.defaultdict(set)
 for h in H:
  i,j,a,b,c,d=(h[k] for k in ('i','j','start','end','other_start','other_end'));m=dict(h['arrows']);delta=c-a
  assert i<j and 0<=a<b<=len(S[i]) and 0<=c<d<=len(S[j]) and b-a==d-c==h['length'] and delta==h['offset']
  assert len(m)==len(h['arrows'])==len(set(S[i][a:b]))==len(set(m.values()))==h['distinct'] and all(m[x]==y for x,y in zip(S[i][a:b],S[j][c:d]))
  offsets[i,j].add(delta)
  for u,v,l,r,shift,mp in ((i,j,a,b,delta,m),(j,i,c,d,-delta,{y:x for x,y in m.items()})):
   e=(u,v,l,r,shift,mp,len(edges));edges.append(e);by[u].append(e)
 return edges,by,offsets
def triangle(S,edges,by):
 best=bad=0;w=[]
 for a in edges:
  for b in by[a[1]]:
   if b[1]==a[0]:continue
   for c in by[b[1]]:
    if c[1]!=a[0] or a[4]+b[4]+c[4]:continue
    lo=max(a[2],b[2]-a[4],c[2]-a[4]-b[4]);hi=min(a[3],b[3]-a[4],c[3]-a[4]-b[4])
    if lo>=hi:continue
    s=set(S[a[0]][lo:hi]);err=sum(c[5][b[5][a[5][x]]]!=x for x in s);bad+=err
    if not err:
     if len(s)>best:best=len(s)
     if len(s)>=23:w.append([a[6],b[6],c[6],lo,hi,len(s)])
 return best,bad,w
def closure(by):
 count=nodes=0;unknown=False
 def visit(root,at,seen,delta,lo,hi,first,prev,depth):
  nonlocal count,nodes,unknown
  nodes+=1
  if nodes>20000000:unknown=True;return
  for e in by[at]:
   if e[6]==(prev^1):continue
   l=max(lo,e[2]-delta);h=min(hi,e[3]-delta)
   if l>=h:continue
   if e[1]==root:
    if depth+1<=8 and delta+e[4]==0 and first<(e[6]^1):count+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:visit(root,e[1],seen|{e[1]},delta+e[4],l,h,first,e[6],depth+1)
   if count>=69 or unknown:return
 for root in range(9):
  for e in by[root]:
   if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if count>=69 or unknown:break
  if count>=69 or unknown:break
 return count,'UNKNOWN' if unknown else 'AT_LEAST' if count>=69 else 'EXACT'
def measure(q):
 S=q['S'];H=q['H'];edges,by,offs=graph(S,H);support,conf,w=triangle(S,edges,by);close,status=closure(by)
 extra=lambda h:(h['i'],h['j'],h['start'],h['other_start'],h['length']) not in ANCHORS
 nc=0
 for a,b in itertools.combinations(H,2):
  if not (extra(a) or extra(b)):continue
  x=dict(a['arrows']);y=dict(b['arrows']);nc+=sum(x[y[z]]!=y[x[z]] for z in x.keys()&y.keys() if y[z] in x and x[z] in y)
 hits=[0]*64;opp=[0]*64
 for a,b in itertools.combinations(S,2):
  n=min(len(a),len(b));first=next((i for i in range(n) if a[i]!=b[i]),n)
  if not 0<first<n:continue
  for lag in range(1,min(65,n-first)):
   opp[lag-1]+=1;hits[lag-1]+=a[first+lag]==b[first+lag]
 return dict(id=q['id'],trial=q['trial'],language=q['language'],book=q['book'],passages=len(H),extras=sum(map(extra,H)),offset=max(map(len,offs.values()),default=0),closures=close,closure_status=status,noncommuting=nc,support=support,conflicts=conf,lag=hits,opportunities=opp,S2=sum(hits[:32]),witnesses=w)
def decide(r,t):
 floors={'P':r['passages']>=18,'extras':r['extras']>=13,'closure':r['closure_status']!='UNKNOWN' and r['closures']>=69,'NC':r['noncommuting']>=119,'triangle':r['support']>=t and r['conflicts']==0,'offset':r['offset']>=4}
 joint=all(floors[x] for x in ('P','extras','closure','NC','triangle')); h=r['lag'];o=r['opportunities'];a=sum(o[:4]);b=sum(o[4:8]);corner=joint and 45<=r['S2']<=95 and a>0 and b>0 and sum(h[:4])*144<=6*a and sum(h[4:8])*144>=8*b
 return dict(floors=floors,other=all(floors[x] for x in ('P','extras','closure','NC')),joint=joint,six=joint and floors['offset'],corner=bool(corner),corner6=bool(corner and floors['offset']))
def pair(a,b):
 w=sum(x and not y for x,y in zip(a,b));l=sum(y and not x for x,y in zip(a,b));n=len(a);p=binom.sf(w-1,w+l,.5) if w+l else 1.;return dict(lf_only=w,k0_only=l,ties=n-w-l,n=n,p=float(p),difference=(w-l)/n if n else None)
def verdict(p):return 'LF4_CORNER_LEAD_AT23' if p['p']<=.05 else 'ADVANTAGE_UNRESOLVED'
def cp(k,n,alpha=.05):return [float(beta.ppf(alpha/2,k,n-k+1)) if k else 0.,float(beta.ppf(1-alpha/2,k+1,n-k)) if k<n else 1.]
def aggregate(rows):
 result={};lookup={(r['trial'],r['id']):r for r in rows}
 for lang in ('all','en','fi'):
  trials=sorted(r['trial'] for r in rows if r['id']=='K0' and (lang=='all' or r['language']==lang)); z={}
  if not trials:continue
  for arm in ('K0','LF4_TC6'):
   rs=[lookup[t,arm] for t in trials]; stats={}
   for threshold in (23,25,27):
    ds=[decide(r,threshold) for r in rs];stats[str(threshold)]={k:sum(d[k] for d in ds) for k in ('other','joint','six','corner','corner6')};stats[str(threshold)]['floors']={f:sum(d['floors'][f] for d in ds) for f in ('P','extras','closure','NC','triangle','offset')};stats[str(threshold)]['corner_exact95']=cp(stats[str(threshold)]['corner'],len(rs))
   z[arm]=dict(n=len(rs),thresholds=stats,support_histogram=dict(sorted(collections.Counter(r['support'] for r in rs).items())),conflict_groups=sum(r['conflicts']>0 for r in rs),closure_unknown=sum(r['closure_status']=='UNKNOWN' for r in rs),missing_early=sum(sum(r['opportunities'][:4])==0 for r in rs),missing_late=sum(sum(r['opportunities'][4:8])==0 for r in rs),missing_E8=sum(r['S2']==0 for r in rs))
  z['paired']={}
  for t in (23,25,27):
   z['paired'][str(t)]={k:binary_aggregate([(decide(lookup[x,'LF4_TC6'],t)[k],decide(lookup[x,'K0'],t)[k]) for x in trials])['paired'] for k in ('joint','six','corner','corner6')}
   p=z['paired'][str(t)]['corner'];a=cp(p['lf_only'],len(trials),.025);b=cp(p['k0_only'],len(trials),.025);p['paired_95']=[a[0]-b[1],a[1]-b[0]]
  result[lang]=z
 result['verdict']=verdict(result['all']['paired']['23']['corner']);return result
def render(out):
 lines=['|Population / arm|n|Five joints 23/25/27|Six joints 23/25/27|Five corners 23/25/27|Six corners 23/25/27|','|---|---:|---|---|---|---|']
 for lang in ('all','en','fi'):
  if lang not in out:continue
  for arm in ('K0','LF4_TC6'):
   x=out[lang][arm];v=x['thresholds'];lines.append('|'+lang+' / '+arm+'|'+str(x['n'])+'|'+'|'.join('/'.join(str(v[str(t)][k]) for t in (23,25,27)) for k in ('joint','six','corner','corner6'))+'|')
 return '\n'.join(lines)+'\n'
def balanced(base,n):
 arms=[[],[]]
 while min(map(len,arms))<n//2:
  k=int(base%9>=3)
  if len(arms[k])<n//2:arms[k].append(base)
  base+=1
 return [a for p in zip(*arms) for a in p]
def binary_aggregate(pairs):
 a=[x[0] for x in pairs];b=[x[1] for x in pairs];p=pair(a,b);return {'paired':p,'verdict':verdict(p)}
def controls():
 clock('controls_start');q=json.loads((G/'control_packet.jsonl').read_text());r=measure(q);cert=json.loads((D/'ORACLE_CERTIFICATE.json').read_text());assert (r['support'],r['conflicts'])==(cert['support'],cert['conflicts'])
 assert [decide(r,t)['joint'] for t in (23,25,27)]==[True,False,False]
 # Complete duplicate of an actual passage changes multiplicities but not the maximum.
 dup=dict(q,H=q['H']+[q['H'][0]]);dr=measure(dup);assert (dr['support'],dr['conflicts'])==(r['support'],r['conflicts'])
 base=dict(passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,support=27,conflicts=0,offset=4,lag=[0]*64,opportunities=[36]*64,S2=45)
 base['lag'][0]=6;base['lag'][4]=8;base['lag'][8]=31
 assert all(decide(base,t)['corner'] for t in (23,25,27))
 for count,status,expected in [(68,'AT_LEAST',False),(69,'AT_LEAST',True),(70,'AT_LEAST',True),(69,'UNKNOWN',False)]:assert decide(dict(base,closures=count,closure_status=status),23)['joint']==expected
 assert not decide(dict(base,conflicts=1),23)['joint']
 for index,change in [(0,1),(4,-1),(8,-1)]:
  a=base['lag'][:];a[index]+=change;assert not decide(dict(base,lag=a,S2=sum(a[:32])),23)['corner']
 assert not decide(dict(base,opportunities=[0]*64),23)['corner']
 assert pair([False],[False])['p']==1
 # Missing edge and reversed orientation are checked against literal oracle on a physical graph.
 import oracle623
 missing=dict(q,H=q['H'][:-1]);e,b,_=graph(missing['S'],missing['H']);x=triangle(missing['S'],e,b);lit=oracle623.literal(missing);assert x[:2]==(lit['support'],lit['conflicts'])
 assert any(w[0]%2 or w[1]%2 or w[2]%2 for w in r['witnesses'])
 # Two arms traverse actual aggregation and Markdown serialization.
 fixture=[dict(r,id='K0'),dict(r,id='LF4_TC6')]; z=aggregate(fixture); text=render(z);assert '1/0/0' in text and z['all']['paired']['23']['corner']['ties']==1
 save(G/'control_rows.json',fixture);save(G/'control_report.json',z);(G/'control_report.md').write_text(text);rebuilt=aggregate(json.loads((G/'control_rows.json').read_text()));assert json.loads(json.dumps(rebuilt))==json.loads((G/'control_report.json').read_text()) and render(rebuilt)==(G/'control_report.md').read_text()
 save(D/'CONTROLS.json',dict(status='PASS',packet={'id':r['id'],'trial':r['trial'],'support':r['support'],'conflicts':r['conflicts'],'P':r['passages'],'extras':r['extras'],'closures':r['closures'],'closure_status':r['closure_status'],'NC':r['noncommuting'],'joint23_25_27':[True,False,False]},checks=['physical packet discovery and JSON/report','duplicate/reversed witnesses','missing edge literal oracle','support >=27','conflict veto','closure 68/69/70/UNKNOWN','lag boundary and zero denominator','zero discordance']))
 clock('controls_complete')
def power():
 clock('power_start');import random
 n=128;cut=[next((k for k in range(d+1) if binom.sf(k-1,d,.5)<=.05),d+1) for d in range(n+1)]
 exact=sum(binom.pmf(d,n,.23)*binom.sf(cut[d]-1,d,.18/.23) for d in range(n+1));null=sum(binom.pmf(d,n,.23)*binom.sf(cut[d]-1,d,.5) for d in range(n+1));assert exact>=.8
 # Actual decision, paired test, and verdict; cohorts are serialized and reloaded.
 rng=random.Random(623);N=10000;hits=nhits=0;path=G/'power_cohorts.jsonl'
 with path.open('w') as f:
  for i in range(N):
   a=[rng.random() for _ in range(n)];b=[rng.random() for _ in range(n)];f.write(json.dumps({'alt':[0 if x<.18 else 1 if x<.23 else 2 for x in a],'null':[0 if x<.115 else 1 if x<.23 else 2 for x in b]},separators=(',',':'))+'\n')
 with path.open() as f:
  for line in f:
   item=json.loads(line)
   def run(xs):
    pairs=[]
    for x in xs:
     # Each serialized binary draw traverses the actual floor/corner predicate.
     def row(on):return dict(passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,support=23 if on else 22,conflicts=0,offset=4,lag=[6,0,0,0,8,0,0,0,31]+[0]*55,opportunities=[36]*64,S2=45)
     pairs.append((decide(row(x==0),23)['corner'],decide(row(x==1),23)['corner']))
    return binary_aggregate(pairs)['verdict']=='LF4_CORNER_LEAD_AT23'
   hits+=run(item['alt']);nhits+=run(item['null'])
 assert pair([True]*3+[False]*3,[False]*3+[True]*3)['p']>.05
 save(D/'POWER.json',dict(n=n,discordances=[.18,.05],exact_power=exact,exact_conditional_null_size=null,simulations=N,seed=623,alternative_rejections=hits,alternative_mc95=cp(hits,N),null_rejections=nhits,null_mc95=cp(nhits,N),scope='Fixed paired effect; no guarantee for the actual source/key law.'))
 clock('power_complete')
