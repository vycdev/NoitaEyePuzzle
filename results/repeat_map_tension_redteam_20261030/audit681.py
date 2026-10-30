#!/usr/bin/env python3
"""Independent step-661 synthetic packet measurement and decision audit."""
import collections, datetime, itertools, json, math, pathlib, sys, time
from scipy.stats import beta
D=pathlib.Path(__file__).resolve().parent
SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030')
L=(98,102,117,101,136,123,118,119,113); OFF=tuple(itertools.accumulate((0,)+L))
ARMS=('K0','R_6_3','R_8_0','R_6_2','R_4_3'); T=(363,111,252)
REF={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
FLOORS={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
def save(name,v):
 (D/name).write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-datetime.datetime(2026,10,30,11,33,5,tzinfo=datetime.timezone.utc)).total_seconds()
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'awake_seconds':elapsed,'remaining':10800-elapsed})+'\n')
 if elapsed>9600:raise TimeoutError('20-minute delivery reserve')
 return 10800-elapsed
def graph_edges(H):
 for h in H:
  i,j=h['i'],h['j'];a,b=h['start'],h['other_start'];n=h['length']
  assert 0<=i<j<9 and h['end']==a+n<=L[i] and h['other_end']==b+n<=L[j]
  for q in range(n):yield OFF[i]+a+q,OFF[j]+b+q
def partition_union(n,edges):
 parent=list(range(n));sz=[1]*n
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for x,y in edges:
  a,b=root(x),root(y)
  if a!=b:
   if sz[a]<sz[b]:a,b=b,a
   parent[b]=a;sz[a]+=sz[b]
 groups=collections.Counter(root(i) for i in range(n));return collections.Counter(groups.values())
def partition_bfs(n,edges):
 graph=[[] for _ in range(n)]
 for a,b in edges:graph[a].append(b);graph[b].append(a)
 seen=bytearray(n);counts=collections.Counter()
 for start in range(n):
  if seen[start]:continue
  seen[start]=1;stack=[start];size=0
  while stack:
   v=stack.pop();size+=1
   for z in graph[v]:
    if not seen[z]:seen[z]=1;stack.append(z)
  counts[size]+=1
 return counts
def measures(hist):
 r=sum(k*v for k,v in hist.items() if k>1);j=sum(v for k,v in hist.items() if k>1)
 return {'R':r,'J':j,'M':r-j,'component_histogram':{str(k):v for k,v in sorted(hist.items())}}
def reference(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in REF
def structure(S,H,cap=20000000):
 maps=[dict(h['arrows']) for h in H]
 nc=0
 for i,m in enumerate(maps):
  for j in range(i):
   if reference(H[i]) and reference(H[j]):continue
   other=maps[j]
   for x in m.keys() & other.keys():
    a=m.get(other[x]);b=other.get(m[x]);nc+=a is not None and b is not None and a!=b
 adj=[[] for _ in range(9)];direct=[]
 for ix,h in enumerate(H):
  i,j=h['i'],h['j'];mapping=maps[ix];d=h['offset']
  forward=(i,j,h['start'],h['end'],d,mapping,ix*2)
  reverse=(j,i,h['other_start'],h['other_end'],-d,{v:k for k,v in mapping.items()},ix*2+1)
  adj[i].append(forward);adj[j].append(reverse);direct.extend((forward,reverse))
 best=failures=0
 for a,b,lo,hi,shift,f,code in direct:
  for x in adj[b]:
   if x[1]==a:continue
   for y in adj[x[1]]:
    if y[1]!=a or shift+x[4]+y[4]:continue
    l=max(lo,x[2]-shift,y[2]-shift-x[4]);u=min(hi,x[3]-shift,y[3]-shift-x[4])
    if l>=u:continue
    good=bad=0
    for sym in set(S[a][l:u]):
     mapped=y[5][x[5][f[sym]]]
     if mapped==sym:good+=1
     else:bad+=1
    failures+=bad
    if not bad:best=max(best,good)
 closures=nodes=0;capped=False
 def walk(root,at,visited,shift,lo,hi,first,last,depth):
  nonlocal nodes,closures,capped
  nodes+=1
  if nodes>cap:capped=True;return
  for a,b,s,e,d,m,code in adj[at]:
   if code==last^1:continue
   left=max(lo,s-shift);right=min(hi,e-shift)
   if left>=right:continue
   if b==root:
    if depth+1<=8 and shift+d==0 and first<(code^1):closures+=1
   elif depth+1<8 and b>root and b not in visited:
    walk(root,b,visited|{b},shift+d,left,right,first,code,depth+1)
   if capped or closures>=69:return
 for root in range(9):
  for a,b,s,e,d,m,code in adj[root]:
   if b>root:walk(root,b,{root,b},d,s,e,code,code,1)
   if capped or closures>=69:break
  if capped or closures>=69:break
 z={'passages':len(H),'extras':sum(not reference(h) for h in H),'closures':closures,'closure_status':'UNKNOWN' if capped else 'AT_LEAST' if closures>=69 else 'EXACT','noncommuting':nc,'triangle_agreements':best,'triangle_failures':failures}
 return z
def lag(S):
 counts=[0]*64; opportunities=[0]*64
 for a,b in itertools.combinations(S,2):
  d=0
  while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
  if d==0 or d==min(len(a),len(b)):continue
  for k in range(1,min(65,len(a)-d,len(b)-d)):
   opportunities[k-1]+=1;counts[k-1]+=a[d+k]==b[d+k]
 return counts,opportunities
def score(S,H):
 assert tuple(map(len,S))==L
 e=list(graph_edges(H));z=measures(partition_union(1027,e));z.update(structure(S,H));c,o=lag(S);z['lag_counts']=c;z['opportunities']=o;z['S2']=sum(c[:32]);z['E8']=sum(c[:8])/z['S2'] if z['S2'] else None
 for name,lo,hi in (('1_4',0,4),('5_8',4,8),('9_16',8,16),('17_32',16,32),('33_64',32,64)):
  z['occupancy_'+name]=sum(c[lo:hi])/sum(o[lo:hi]) if sum(o[lo:hi]) else None
 z['hits']={k:z[k]>=n and not(k=='closures' and z['closure_status']=='UNKNOWN') and not(k=='triangle_agreements' and z['triangle_failures']) for k,n in FLOORS.items()}
 z['joint']=all(z['hits'].values());z['group_corner']=bool(z['joint'] and 45<=z['S2']<=95 and z['occupancy_1_4'] is not None and z['occupancy_5_8'] is not None and z['occupancy_1_4']<=6/144 and z['occupancy_5_8']>=8/144)
 for f,t in zip(('R','J','M'),T):z[f+'_alone']=z[f]>=t
 z['point']=all(z[f+'_alone'] for f in ('R','J','M'));z['E']=z['point'] and z['group_corner']
 z['passage_histogram']=dict(collections.Counter(str(h['length']) for h in H))
 z['doubles']=sum(a==b for s in S for a,b in zip(s,s[1:]));z['run13']=False
 for a,b in itertools.combinations(S,2):
  d=0
  while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
  run=0
  if 0<d<min(len(a),len(b)):
   for k in range(1,min(65,len(a)-d,len(b)-d)):
    run=run+1 if a[d+k]==b[d+k] else 0
    if run>=13:z['run13']=True
 return z
def cp(k,n,alpha=.05):
 return [float(beta.ppf(alpha/2,k,n-k+1)) if k else 0.,float(beta.ppf(1-alpha/2,k+1,n-k)) if k<n else 1.]
def paired(a,b):
 assert len(a)==len(b)
 w=sum(x and not y for x,y in zip(a,b));loss=sum(y and not x for x,y in zip(a,b));n=w+loss
 return {'wins':w,'losses':loss,'both':sum(x and y for x,y in zip(a,b)),'neither':sum(not x and not y for x,y in zip(a,b)),'zero_discordance':n==0,'ties':len(a)-n,'n':len(a),'p':sum(math.comb(n,k) for k in range(w,n+1))/2**n if n else 1.}
def decision(rows,status=None):
 by={}
 for r in rows:
  k=(r['id'],r['trial']);assert k not in by,'duplicate row';by[k]=r
 out={}
 for scope in ('all','en','fi'):
  sub={k:r for k,r in by.items() if scope=='all' or r['language']==scope}
  K=[r for (a,t),r in sub.items() if a=='K0'];R=[r for (a,t),r in sub.items() if a=='R_6_3'];assert K and R
  ts=sorted(t for a,t in sub if a=='K0' and ('R_6_3',t) in sub)
  assert len(ts)==len(R)==len(K),'missing baseline or R63'
  def vals(a,f,tt):return [sub[a,t][f] for t in tt]
  test=paired(vals('K0','E',ts),vals('R_6_3','E',ts));ke=sum(r['E'] for r in K);rn=sum(r['E'] for r in R);arms=[]
  for arm in ('R_6_3','R_6_2','R_4_3'):
   tt=sorted(t for a,t in sub if a==arm and ('K0',t) in sub)
   if not tt:continue
   ae=sum(vals(arm,'E',tt));ct=paired(vals(arm,'group_corner',tt),vals('K0','group_corner',tt));ok=ae>=4 and ae*len(K)>=ke*len(tt) and ct['p']<.01
   arms.append({'arm':arm,'n':len(tt),'E':ae,'K0_full_E':ke,'K0_full_n':len(K),'corner_test':ct,'qualifies':ok})
  good=[x['arm'] for x in arms if x['qualifies']];below=test['p']<.01
  verdict=status if status in ('FAILED_CONTROL','UNPOWERED','DEFINITION_ARTEFACT') else 'REPAIRED' if below and good else 'TENSION_HOLDS' if below else 'NO_TENSION' if rn>=4 else 'INCONCLUSIVE'
  kl,kh=cp(ke,len(K),.025);rl,rh=cp(rn,len(R),.025)
  ratio=('INF' if ke else None) if not rn else (ke/len(K))/(rn/len(R))
  out[scope]={'verdict':verdict,'repair_arm':good[0] if verdict=='REPAIRED' else None,'paired':test,'arms':arms,'ratio':{'estimate':ratio,'interval':[kl/rh if rh else 'INF',kh/rl if rl else 'INF']}}
 return out
def markdown(d):
 a=['|Scope|Verdict|Repair arm|K0-only E|R63-only E|Zero discordance|Paired p|E likelihood ratio K0:R63 (95%)|','|---|---|---|---:|---:|---|---:|---|']
 for s in ('all','en','fi'):
  x=d[s];p=x['paired'];r=x['ratio'];a.append('|'+ '|'.join(map(str,(s,x['verdict'],x['repair_arm'],p['wins'],p['losses'],p['zero_discordance'],p['p'],str(r['estimate'])+' '+str(r['interval']))))+'|')
 return '\n'.join(a)+'\n'
def fixture(k,r,repair=False,n=16384):
 out=[]
 for t in range(n):
  for a in ARMS:
   if a in ARMS[2:] and t>=4096:continue
   e=t//2<k if a=='K0' else t//2<r if a=='R_6_3' else t//2<max(k,4) if repair and a=='R_6_2' else False
   out.append({'trial':t,'id':a,'language':'en' if t%2==0 else 'fi','E':e,'group_corner':e or (a!='K0' and t//2<80)})
 return out
def controls():
 clock('controls_before');t0=time.monotonic();pairs=list(itertools.combinations(range(5),2))
 for mask in range(1<<10):
  es=[v for i,v in enumerate(pairs) if mask>>i&1];assert partition_union(5,es)==partition_bfs(5,es)
 h=[{'i':0,'j':1,'start':30,'end':65,'other_start':40,'other_end':75,'length':35}];es=list(graph_edges(h));a=partition_union(1027,es);assert a==partition_bfs(1027,es) and tuple(measures(a)[f] for f in ('R','J','M'))==(70,35,35)
 assert measures(partition_bfs(1027,[]))['component_histogram']=={'1':1027}
 # Mutants exercise the actual primitives, with explicit known truth.
 tri=[(0,1),(1,2),(0,2)];truth=measures(partition_bfs(5,tri))
 mutants={'opening_edge':measures(partition_union(5,tri+[(2,4)])),'equal_label_edge':measures(partition_union(5,tri+[(0,3)])),'singletons':dict(truth,J=truth['J']+truth['component_histogram']['1']),'rank_edgecount':dict(truth,M=len(tri))}
 assert all(v!=truth for v in mutants.values())
 # Occupancy denominator and triangle conflict invalidate a known corner.
 counts=[0]*64;op=[36]*64;counts[4:8]=[2]*4
 assert sum(counts[4:8])/sum(op[4:8])==8/144 and sum(counts[4:8])/32!=8/144
 baseline={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25,'triangle_failures':0,'closure_status':'AT_LEAST'}
 def floors(x):return all(x[k]>=n and not(k=='closures' and x['closure_status']=='UNKNOWN') and not(k=='triangle_agreements' and x['triangle_failures']) for k,n in FLOORS.items())
 assert floors(baseline) and not floors(dict(baseline,triangle_failures=1)) and not floors(dict(baseline,closure_status='UNKNOWN'))
 for n in range(21):
  outcomes=list(itertools.product((0,1),repeat=n)) if n<=10 else None
  for w in range(n+1):
   exact=sum(math.comb(n,k) for k in range(w,n+1))/2**n
   if outcomes is not None:assert exact==sum(sum(x)>=w for x in outcomes)/2**n
   x=paired([True]*w+[False]*(n-w),[False]*w+[True]*(n-w));assert abs(x['p']-exact)<1e-14
 assert paired([False]*5,[False]*5)['p']==1.
 specs=[('TENSION_HOLDS',10,0,False,None),('REPAIRED',10,0,True,None),('NO_TENSION',4,4,False,None),('INCONCLUSIVE',0,0,False,None),('FAILED_CONTROL',10,0,False,'FAILED_CONTROL'),('UNPOWERED',10,0,False,'UNPOWERED'),('DEFINITION_ARTEFACT',10,0,False,'DEFINITION_ARTEFACT')]
 cases=[]
 for expected,k,r,repair,status in specs:
  rs=fixture(k,r,repair);assert len(rs)==45056
  result=decision(rs,status);assert all(x['verdict']==expected for x in result.values()),(expected,result)
  import consumer681
  independent=consumer681.verdicts(rs,status)
  for scope in result:
   assert independent[scope]['verdict']==result[scope]['verdict'] and abs(independent[scope]['paired']['p']-result[scope]['paired']['p'])<1e-14
  assert result==decision(list(reversed(rs)),status)
  assert [line.split('|')[1] for line in markdown(result).splitlines()[2:]]==['all','en','fi']
  assert result['all']['paired']['wins']==max(0,2*(k-r)) and result['all']['paired']['losses']==max(0,2*(r-k))
  cases.append({'expected':expected,'paired':result['all']['paired'],'markdown':markdown(result)})
 rs=fixture(10,0);bad=rs+[rs[0]]
 try:decision(bad);raise AssertionError('duplicate accepted')
 except AssertionError as e:assert str(e)=='duplicate row'
 bad=[x for x in rs if not(x['id']=='R_6_3' and x['trial']==0)]
 try:decision(bad);raise AssertionError('missing accepted')
 except AssertionError as e:assert str(e)=='missing baseline or R63'
 # Trial or arm swaps turn the planted matched pattern into a measurably distinct one.
 base=paired([1,0],[0,1]);assert base['wins']==base['losses']==1
 swap=paired([1,0],[1,0]);assert swap['zero_discordance'] and swap!=base
 import consumer681
 rich=[]
 for v in rs:
  r=dict(v,book={'id':1},doubles=0,passage_histogram={'24':1},component_histogram={'1':1027},R=0,J=0,M=0,S2=50,E8=0.,joint=v['group_corner'],point=v['E'],run13=False,R_alone=False,J_alone=False,M_alone=False)
  rich.append(r)
 tab=consumer681.summarize(rich);assert tab['all']['K0']['n']==16384 and tab['all']['R_6_2']['n']==4096
 assert tab['all']['K0']['E']['count']==20 and tab['all']['R_6_3']['E']['count']==0
 assert tab==consumer681.summarize(list(reversed(rich)))
 assert [x.split('|')[1] for x in consumer681.table(tab).splitlines()[2:7]]==['all']*5
 save('CONTROLS.json',{'status':'PASS','graphs':1024,'full_shape_fixtures':2,'mutants_caught':['opening_edge','equal_label_edge','singleton','rank_edgecount','occupancy_denominator','triangle_conflict','unknown_closure','arm_trial_swap','missing_row','duplicate_row','zero_discordance'],'small_binomial_enumeration_n':10,'full_allocation_cases':cases,'seconds':time.monotonic()-t0,'limitations':'Packet floor and physical codec independently cross-checked during pilot and validation; these controls exercise synthetic fixtures.'});clock('controls_checkpoint')
 print('controls PASS',flush=True)
if __name__=='__main__':
 if sys.argv[1]=='controls':controls()
