import itertools, collections, math, json
from scipy.stats import binom, beta

ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def physical(q):
 k=q['key']; result=[]
 for backward in (False,True):
  outputs=[]
  for seq in q['S' if backward else 'pt']:
   if q['id']=='K0': state=k['deck'][:]; last=None; spare=next(i for i in range(83) if i not in k['read'])
   else: state=[k['D'][v['offset']+j] for v,start in zip(k['voices'],k['initial']) for j in v['mul'][start]]
   out=[]
   for x in seq:
    visible=state[:]
    if q['id']=='K0' and last is not None and visible.index(last) in k['read']:
     j=visible.index(last);visible[j],visible[spare]=visible[spare],visible[j]
    reads=k['read'] if q['id']=='K0' else k['read_global']
    bank=[visible[i] for i in reads]
    a=bank.index(x) if backward else x; c=x if backward else bank[a];out.append(a if backward else c)
    state=[state[i] for i in k['actions'][a]];last=c
   outputs.append(out)
  result.append(outputs)
 assert result==[q['S'],q['pt']]
 if q['id']=='K0':
  for action,tape in zip(k['actions'],k['tapes']):
   x=list(range(83))
   for a,b in tape:x[a],x[b]=x[b],x[a]
   assert action==[k['S'][v] for v in x]
 return sum(map(len,q['pt']))
def spancheck(S,H):
 offsets=collections.defaultdict(set)
 for h in H:
  i,j,a,b,n=(h[k] for k in ('i','j','start','other_start','length')); x=S[i][a:a+n];y=S[j][b:b+n]
  assert i<j and len(x)==len(y)==n and n>=24 and h['end']==a+n and h['other_end']==b+n and h['offset']==b-a
  # Equality-pattern test independent of forward/reverse map construction.
  assert all((x[u]==x[v])==(y[u]==y[v]) for u in range(n) for v in range(u))
  m=sorted(set(zip(x,y))); assert h['arrows']==[list(z) for z in m] and h['distinct']==len(m) and h['strength']==n-len(m)>=3 and h['literal_equalities']==sum(u==v for u,v in zip(x,y))<=n/4
  offsets[i,j].add(b-a)
 return max(map(len,offsets.values()),default=0),{f'{i},{j}':sorted(v) for (i,j),v in offsets.items()}
def graph(S,H):
 edges=[];adj=collections.defaultdict(list);maps=[];extras=[]
 for h in H:
  i,j,a,b,n=(h[k] for k in ('i','j','start','other_start','length'));m=dict(h['arrows']);maps.append(m);extras.append((i,j,a,b,n) not in ANCHORS)
  for u,v,start,shift,f in [(i,j,a,b-a,m),(j,i,b,a-b,{y:x for x,y in m.items()})]:
   e=(u,v,start,start+n,shift,f,len(edges));edges.append(e);adj[u].append(e)
 noncommute=0
 for i,j in itertools.combinations(range(len(H)),2):
  if extras[i] or extras[j]:
   f,g=maps[i],maps[j]
   for x in set(f)&set(g):
    if g[x] in f and f[x] in g:noncommute+=f[g[x]]!=g[f[x]]
 support=conflicts=0
 for e in edges:
  for f in adj[e[1]]:
   if f[1]==e[0]:continue
   for g in adj[f[1]]:
    if g[1]!=e[0] or e[4]+f[4]+g[4]:continue
    lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
    if lo>=hi:continue
    checks=[g[5][f[5][e[5][v]]]==v for v in set(S[e[0]][lo:hi])];conflicts+=checks.count(False)
    if all(checks):support=max(support,len(checks))
 count=nodes=0;unknown=False
 def walk(root,at,visited,shift,lo,hi,first,prev,depth):
  nonlocal count,nodes,unknown
  nodes+=1
  if nodes>20000000:unknown=True;return
  for e in adj[at]:
   if e[6]==(prev^1):continue
   l=max(lo,e[2]-shift);h=min(hi,e[3]-shift)
   if l>=h:continue
   if e[1]==root:
    if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):count+=1
   elif depth+1<8 and e[1]>root and e[1] not in visited:walk(root,e[1],visited|{e[1]},shift+e[4],l,h,first,e[6],depth+1)
   if unknown or count>=70:return
 for root in range(len(S)):
  for e in adj[root]:
   if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if unknown or count>=70:break
  if unknown or count>=70:break
 return dict(passages=len(H),extras=sum(extras),noncommuting=noncommute,triangle_agreements=support,triangle_failures=conflicts,closures=count,closure_status='UNKNOWN' if unknown else 'AT_LEAST' if count>=70 else 'EXACT')
def lag(S):
 hits=[0]*64;opp=[0]*64
 for a,b in itertools.combinations(S,2):
  n=min(len(a),len(b));d=next((i for i in range(n) if a[i]!=b[i]),n)
  if d==0 or d==n:continue
  for delta in range(1,65):
   if d+delta<n:opp[delta-1]+=1;hits[delta-1]+=a[d+delta]==b[d+delta]
 bounds=[0,4,8,16,32,64];c=[sum(hits[a:b]) for a,b in zip(bounds,bounds[1:])];o=[sum(opp[a:b]) for a,b in zip(bounds,bounds[1:])];s=sum(hits[:32])
 return dict(S2=s,E8=sum(hits[:8])/s if s else None,counts=c,opportunities=o,occupancy=[a/b if b else None for a,b in zip(c,o)])
def decide(g):
 f={'passages':g['passages']>=18,'extras':g['extras']>=13,'closures':g['closures']>=69 and g['closure_status']!='UNKNOWN','noncommuting':g['noncommuting']>=119,'triangle_agreements':g['triangle_agreements']>=25 and g['triangle_failures']==0,'max_offsets':g['max_offsets']>=4}
 j=all(v for k,v in f.items() if k!='max_offsets');o=g['occupancy'];corner=45<=g['S2']<=95 and o[0] is not None and o[1] is not None and o[0]<=6/144 and o[1]>=8/144
 return dict(floors=f,J5=j,J6=j and f['max_offsets'],C5=bool(j and corner),C6=bool(j and corner and f['max_offsets']))
def score(q):
 if q.get('FAIL'):return {k:q[k] for k in ('id','trial','language','FAIL','null_receipt')}
 mx,offs=spancheck(q['S'],q['H']);v=graph(q['S'],q['H']);v.update(lag(q['S']));v.update(max_offsets=mx,pair_offsets=offs,doubles=sum(a==b for s in q['S'] for a,b in zip(s,s[1:])));return {k:q[k] for k in ('id','trial','language','book')}|v|decide(v)
def nullcheck(q,p):
 r=q['null_receipt'];perm=r['P'];assert sorted(perm)==list(range(83)) and r['proposals']==2048 and len(r['attempts'])==9 and all(1<=a<=100000 for a in r['attempts'])
 for i,(s,t) in enumerate(zip(p['S'],q['S'])):
  assert collections.Counter(s)==collections.Counter(t) and all(a!=b for a,b in zip(t,t[1:]))
  d=max(next((z for z in range(min(len(s),len(x))) if s[z]!=x[z]),min(len(s),len(x))) for j,x in enumerate(p['S']) if i!=j);assert s[:d+1]==t[:d+1]
 for h in p['H']:
  for i,a in ((h['i'],h['start']),(h['j'],h['other_start'])):
   for t in range(a,a+h['length']):assert q['S'][i][t]==perm[p['S'][i][t]]
def pvalue(x,y):
 n=x+y;return float(binom.sf(x-1,n,.5)) if n else 1.0
def reduce_pairs(pairs):
 plus=sum(a and not b for a,b in pairs);minus=sum(b and not a for a,b in pairs);p=pvalue(plus,minus)
 return {'plus':plus,'minus':minus,'p':p,'difference':(plus-minus)/len(pairs) if pairs else None,'verdict':'CONTRAST_REPLICATES' if p<=.05 else 'CONTRAST_NOT_ESTABLISHED'}
def report(rows):
 arms=('DICE24','DICE24_NULL','K0');d={(x['trial'],x['id']):x for x in rows}
 if len(d)!=len(rows):raise ValueError('duplicate')
 trials=sorted({x['trial'] for x in rows});
 if set(d)!={(t,a) for t in trials for a in arms}:raise ValueError('missing arm')
 groups={}
 for a in arms:
  for lang in ('en','fi','pooled'):
   rr=[d[t,a] for t in trials if (lang=='pooled' or d[t,a]['language']==lang) and not d[t,a].get('FAIL')];z={'n':len(rr),'fail':sum(bool(d[t,a].get('FAIL')) for t in trials if lang=='pooled' or d[t,a]['language']==lang)}
   for name in ('J5','J6','C5','C6'):
    k=sum(r[name] for r in rr);n=len(rr);z[name]={'count':k,'interval':[float(beta.ppf(.025,k,n-k+1)) if k else 0,float(beta.ppf(.975,k+1,n-k)) if k<n else 1] if n else None}
   z['floors']={f:sum(r['floors'][f] for r in rr) for f in ('passages','extras','closures','noncommuting','triangle_agreements','max_offsets')};z['S2_gate']=sum(45<=r['S2']<=95 for r in rr);z['onset_gate']=sum(r['occupancy'][0] is not None and r['occupancy'][1] is not None and r['occupancy'][0]<=6/144 and r['occupancy'][1]>=8/144 for r in rr)
   for f in ('S2','E8','counts','opportunities','doubles','triangle_failures','closure_status'):z[f]=[r[f] for r in rr]
   groups[a+'/'+lang]=z
 complete=[t for t in trials if not d[t,'DICE24_NULL'].get('FAIL')];plus=sum(d[t,'DICE24']['C5'] and not d[t,'DICE24_NULL']['C5'] for t in complete);minus=sum(d[t,'DICE24_NULL']['C5'] and not d[t,'DICE24']['C5'] for t in complete);missing=len(trials)-len(complete)
 reduced=reduce_pairs([(d[t,'DICE24']['C5'],d[t,'DICE24_NULL']['C5']) for t in complete]);verdict='INCOMPLETE_NULL' if missing else reduced['verdict']
 return {'groups':groups,'primary':{'complete':len(complete),'missing':missing,'plus':plus,'minus':minus,'p':pvalue(plus,minus),'difference':(plus-minus)/len(complete) if complete else None,'difference_bounds':[(plus-minus-missing)/len(trials),(plus-minus+missing)/len(trials)] if trials else None},'verdict':verdict if trials else 'EMPTY'}
def markdown(t):
 lines=['| Arm | n | J5 | J6 | C5 | C6 | S2 gate | onset gate |','|---|---:|---:|---:|---:|---:|---:|---:|']
 for a in ('DICE24','DICE24_NULL','K0'):
  g=t['groups'][a+'/pooled'];lines.append('| '+a+' | '+str(g['n'])+' | '+' | '.join(str(g[x]['count']) for x in ('J5','J6','C5','C6'))+' | '+str(g['S2_gate'])+' | '+str(g['onset_gate'])+' |')
 return '\n'.join(lines)+'\n\n'+json.dumps(t['primary'],sort_keys=True)+'\n'+t['verdict']+'\n'
