#!/usr/bin/env python3
"""Independent census reducers for the exposed step-632 confirmation data."""
import collections, itertools, json, math, pathlib, time
from gates648 import gates
ROOT=pathlib.Path('results/r63_gate_anatomy_census_20261030')
G=ROOT/'generated'; G.mkdir(exist_ok=True)
LENGTHS=[98,102,117,101,136,123,118,119,113]
ARMS=('R_6_3','R_6_3_NULL','K0')
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}

def pair_events(bodies):
 hits=[0]*64; opp=[0]*64
 for i in range(len(bodies)):
  for j in range(i+1,len(bodies)):
   a,b=bodies[i],bodies[j]; d=0
   while d<min(len(a),len(b)) and a[d]==b[d]: d+=1
   if d==0 or d==min(len(a),len(b)): continue
   for t in range(d+1,min(len(a),len(b),d+65)):
    k=t-d-1;opp[k]+=1;hits[k]+=a[t]==b[t]
 return hits,opp

def boolean_lags(bodies):
 pairs=[]
 for a,b in itertools.combinations(bodies,2):
  different=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),None)
  if different is not None and different>0:pairs.append((a,b,different))
 opportunities=[sum(d+k<min(len(a),len(b)) for a,b,d in pairs) for k in range(1,65)]
 hits=[sum(d+k<min(len(a),len(b)) and a[d+k]==b[d+k] for a,b,d in pairs) for k in range(1,65)]
 return hits,opportunities

def graph(bodies,passages,cap=20_000_000):
 # Rebuild every map from its full span, never trusting saved arrows.
 maps=[]; arcs=[]; byfrom=collections.defaultdict(list); offsets=collections.defaultdict(set)
 for z,h in enumerate(passages):
  i,j=h['i'],h['j']; lo,hi=h['start'],h['end']; lo2,hi2=h['other_start'],h['other_end']; off=lo2-lo
  assert 0<=i<j<len(bodies) and 0<=lo<hi<=len(bodies[i]) and 0<=lo2<hi2<=len(bodies[j]) and hi-lo==hi2-lo2 and h['offset']==off
  f={};inv={}
  for a,b in zip(bodies[i][lo:hi],bodies[j][lo2:hi2]):
   assert (a not in f or f[a]==b) and (b not in inv or inv[b]==a)
   f[a]=b;inv[b]=a
  assert sorted(map(list,sorted(f.items())))==h['arrows']
  maps.append(f); offsets[i,j].add(off)
  for u,v,start,end,delta,m,rev in [(i,j,lo,hi,off,f,0),(j,i,lo2,hi2,-off,inv,1)]:
   arc=(u,v,start,end,delta,m,2*z+rev); arcs.append(arc);byfrom[u].append(arc)
 special=[(h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE for h in passages]
 nc=0
 for x,y in itertools.combinations(range(len(maps)),2):
  if special[x] and special[y]: continue
  f,g=maps[x],maps[y]
  for label in f.keys()&g.keys():
   if g[label] in f and f[label] in g:nc+=f[g[label]]!=g[f[label]]
 best=conflicts=0
 for e in arcs:
  a,b,start,end,delta,f,_=e
  for z in byfrom[b]:
   if z[1]==a:continue
   for w in byfrom[z[1]]:
    if w[1]!=a or delta+z[4]+w[4]!=0:continue
    lower=max(start,z[2]-delta,w[2]-delta-z[4]);upper=min(end,z[3]-delta,w[3]-delta-z[4])
    if lower>=upper:continue
    labels=set(bodies[a][lower:upper]); bad=sum(w[5][z[5][f[v]]]!=v for v in labels)
    conflicts+=bad
    if not bad:best=max(best,len(labels))
 # Enumerate directed simple cycles with root as smallest vertex and retain one orientation.
 total=0; visits=0; capped=False
 def visit(root,current,seen,shift,low,high,first,last,depth):
  nonlocal total,visits,capped
  visits+=1
  if visits>cap:capped=True;return
  for e in byfrom[current]:
   u,v,s,t,delta,_,code=e
   if code==(last^1):continue
   l=max(low,s-shift); h=min(high,t-shift)
   if l>=h:continue
   if v==root:
    if depth+1<=8 and shift+delta==0 and first<(code^1):total+=1
   elif depth+1<8 and v>root and v not in seen:
    visit(root,v,seen|{v},shift+delta,l,h,first,code,depth+1)
   if capped or total>=69:return
 for root in range(len(bodies)):
  for e in byfrom[root]:
   if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if capped or total>=69:break
  if capped or total>=69:break
 return dict(passages=len(passages),extras=len(passages)-sum(special),max_offsets=max(map(len,offsets.values()),default=0),closures=total,closure_status='UNKNOWN' if capped else 'AT_LEAST' if total>=69 else 'EXACT',noncommuting=nc,triangle_agreements=best,triangle_failures=conflicts)

def measure(packet):
 S=packet['S']; assert list(map(len,S))==LENGTHS
 h,o=pair_events(S);assert (h,o)==boolean_lags(S)
 row=graph(S,packet['H']);row.update(S2=sum(h[:32]),early_hits=sum(h[:4]),early_opp=sum(o[:4]),late_hits=sum(h[4:8]),late_opp=sum(o[4:8]),lag_hits=h,lag_opportunities=o)
 row.update({k:packet[k] for k in ('id','trial','language','book')});row.update(gates(row));return row

def codec(key,values,decode=False):
 deck=list(key['deck']); queue=[-1]*key['d']; history=[]; last=-1; out=[]
 for token in values:
  kind=key['kind']; n=len(key['read']); width=len(deck)//2 if kind=='RAIL' else n
  shift=0 if kind=='K0' else sum(history) if kind=='LF4' else sum(x+1 for x in queue if x>=0)
  sites=[2*((a+shift)%width) if kind=='RAIL' else key['read'][(shift-a)%n if kind=='LF4' else (a+shift)%n] for a in range(n)]
  faces=[deck[p] for p in sites]
  if key['guard'] and last in faces: faces[faces.index(last)]=deck[key['spare']]
  symbol=faces.index(token) if decode else token; face=faces[symbol];out.append(symbol if decode else face)
  old=symbol if not queue else queue.pop(0)
  if key['d']:queue.append(symbol)
  action=key['S'] if old<0 else key['actions'][old];deck=[deck[p] for p in action]
  if kind=='LF4':history=(history+[symbol])[-3:]
  last=face
 return out

def null_checks(p,n):
 S,T=p['S'],n['S'];P=n['null_receipt']['P']
 for a,b in zip(S,T):assert collections.Counter(a)==collections.Counter(b) and all(x!=y for x,y in zip(b,b[1:]))
 for i,(a,b) in enumerate(zip(S,T)):
  cut=max(next((k for k,(x,y) in enumerate(zip(a,z)) if x!=y),min(len(a),len(z))) for j,z in enumerate(S) if i!=j)
  assert a[:cut+1]==b[:cut+1]
 for h in p['H']:
  for i,s in [(h['i'],h['start']),(h['j'],h['other_start'])]:
   assert all(T[i][t]==P[S[i][t]] for t in range(s,s+h['length']))

def load_selected():
 path=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030/generated/confirmation/packets.jsonl')
 with path.open() as f:
  for line in f:
   p=json.loads(line)
   if p['id'] in ARMS:yield p

FLOORS=('passages','extras','closures','noncommuting','triangle_agreements')
GATES=('B','A','D')
FLAGS=('J5','R','C5','J6','C6','B','A','D')
def pattern(x):return ''.join('u' if x[k] is None else '1' if x[k] else '0' for k in GATES)
def pattern_counts(values):
 c=collections.Counter(pattern(v) for v in values);return {**{''.join(x):c[''.join(x)] for x in itertools.product('01',repeat=3)},**{k:v for k,v in c.items() if 'u' in k}}
def ratio(a,b):return {'numerator':a,'denominator':b,'rate':a/b if b else None}
def assoc(x):
 a=sum(v['J5'] and v['R'] for v in x);b=sum(v['J5'] and not v['R'] for v in x);c=sum(not v['J5'] and v['R'] for v in x);d=len(x)-a-b-c
 den=b*c;num=a*d
 return {'cells_JR_11_10_01_00':[a,b,c,d], 'covariance':(a/len(x)-(a+b)*(a+c)/len(x)**2) if x else None,'odds_ratio':num/den if den else ('infinity' if num else None)}
def aggregate(x):
 j=[v for v in x if v['J5']];r=[v for v in x if v['R']];c=sum(v['C5'] for v in x)
 failure={k:sum(not bool(v[k]) for v in j) for k in GATES}
 failure_pairs={a+'_'+b:sum(not bool(v[a]) and not bool(v[b]) for v in j) for a,b in itertools.combinations(GATES,2)}
 def passes(v,k):return v['floors'][k[6:]] if k.startswith('floor:') else bool(v[k])
 allg=tuple('floor:'+k for k in FLOORS)+GATES
 overlap={scope:{'individual':{k:sum(not passes(v,k) for v in vv) for k in allg},'pairwise':{a+' & '+b:sum(not passes(v,a) and not passes(v,b) for v in vv) for a,b in itertools.combinations(allg,2)}} for scope,vv in [('all',x),('within_J5',j)]}
 return {'n':len(x),'floors':{k:sum(v['floors'][k] for v in x) for k in FLOORS},'counts':{k:sum(bool(v[k]) for v in x) for k in FLAGS},'patterns':{name:pattern_counts(vs) for name,vs in [('overall',x),('within_J5',j),('outside_J5',[v for v in x if not v['J5']])]},'S2_low_in_high':[sum(v['S2']<45 for v in x),sum(45<=v['S2']<=95 for v in x),sum(v['S2']>95 for v in x)],'undefined':{k:sum(v[k] is None for v in x) for k in ('A','D')},'failure_overlap':overlap,'J5_failure_overlap':failure,'J5_failure_pairs':failure_pairs,'C5_given_J5':ratio(c,len(j)),'C5_given_R':ratio(c,len(r)),'association':assoc(x)}
def transition(rows, other):
 def patterns(pairs):
  c=collections.Counter(pattern(a)+'->'+pattern(b) for a,b in pairs); keys=[''.join(x) for x in itertools.product('01',repeat=3)];return {**{a+'->'+b:c[a+'->'+b] for a in keys for b in keys},**{k:v for k,v in c.items() if 'u' in k}}
 out={}
 for flag in FLAGS+tuple('floor:'+x for x in FLOORS):
  def val(x):return x['floors'][flag[6:]] if flag.startswith('floor:') else bool(x[flag])
  counts=[0]*4
  for a,b in rows:counts[2*int(val(a))+int(val(b))]+=1
  out[flag]=counts
 return {'arm':other,'transitions_00_01_10_11':out,'pattern_to_pattern':patterns(rows), 'conditioned_on_both_J5':patterns([(a,b) for a,b in rows if a['J5'] and b['J5']]), 'conditioned_on_R63_J5':patterns([(a,b) for a,b in rows if a['J5']])}

def summarize(rows,strict=True):
 indexed={(r['trial'],r['id']):r for r in rows};assert len(indexed)==len(rows)
 trials=sorted({r['trial'] for r in rows})
 if strict:
  assert all((t,a) in indexed for t in trials for a in ARMS),'missing arm'
 for r in rows:assert r['C5']==(r['J5'] and r['R']) and r['C6']==(r['J6'] and r['R'])
 strata={}
 for lang in ('all','en','fi'):
  for arm in ARMS:
   selected=[v for v in rows if v['id']==arm and (lang=='all' or v['language']==lang)]
   strata[lang+':'+arm]=aggregate(selected)
 pairs={}
 for other in ARMS[1:]:
  valid=[(indexed[t,ARMS[0]],indexed[t,other]) for t in trials if (t,ARMS[0]) in indexed and (t,other) in indexed]
  for lang in ('all','en','fi'):
   v=[p for p in valid if lang=='all' or p[0]['language']==lang]
   data=transition(v,other)
   assert all(sum(z)==len(v) for z in data['transitions_00_01_10_11'].values())
   pairs[lang+':'+other]=data
 return {'strata':strata,'pairs':pairs,'block_count':len(trials)}

def writer(rows,out,status='success',budget_ok=True,control_ok=True,strict=True,bootstrap=None):
 out=pathlib.Path(out);out.mkdir(parents=True,exist_ok=True)
 if not budget_ok: data={'status':'BUDGET_STOP'}
 elif not control_ok:data={'status':'FAILED_CONTROL'}
 else:
  try:data={'status':status,'summary':summarize(rows,strict)};data.update({'bootstrap':bootstrap} if bootstrap is not None else {})
  except AssertionError as e:data={'status':'MISSING_OR_INVALID','reason':str(e)}
 (out/'tables.json').write_text(json.dumps(data,sort_keys=True,indent=2,allow_nan=False)+'\n')
 md=['# R63 gate anatomy','',f"Status: {data['status']}",'']
 if 'summary' in data:
  md += ['| Stratum | n | J5 | R | C5 | J6 | C6 |','|---|---:|---:|---:|---:|---:|---:|']
  for k,v in data['summary']['strata'].items():md.append('| '+k+' | '+str(v['n'])+' | '+' | '.join(str(v['counts'][f]) for f in ('J5','R','C5','J6','C6'))+' |')
 (out/'report.md').write_text('\n'.join(md)+'\n')
 return data
