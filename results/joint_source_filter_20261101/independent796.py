"""Independent diagonal/union observer and raw-row count validator."""
from base796 import *
from fractions import Fraction

def components(lengths,spans):
 off=[0]
 for n in lengths:off.append(off[-1]+n)
 parent=list(range(off[-1]));used=set();edges=set()
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for i,j,d,a,b in spans:
  for t in range(a,b):
   x,y=off[i]+t,off[j]+t+d;edges.add((x,y));used.add(x);used.add(y);u,v=root(x),root(y)
   if u!=v:parent[u]=v
 groups=collections.defaultdict(list)
 for x in sorted(used):groups[root(x)].append(x)
 cc=sorted(sorted(c) for c in groups.values());hist=collections.Counter(map(len,cc));merged=[]
 for span in sorted(spans):
  if merged and span[:3]==merged[-1][:3] and span[3]<merged[-1][4]:merged[-1][4]=max(span[4],merged[-1][4])
  else:merged.append(list(span))
 return dict(R=len(used),J=len(cc),M=len(merged),largest=max(hist,default=1),histogram={str(k):v for k,v in sorted(hist.items())},classes=cc,edges=edges,windows=sorted(map(list,spans)))

def diagonal(pt,s,tags=None):
 spans=[]
 for i,j in itertools.combinations(range(len(pt)),2):
  for d in range(24+s-len(pt[i]),len(pt[j])-24-s+1):
   if d==0:continue
   lo=max(0,-d);hi=min(len(pt[i]),len(pt[j])-d);start=None
   for a in range(lo,hi+1):
    equal=a<hi and pt[i][a]==pt[j][a+d]
    if equal and tags is not None:
     x,y=tags[i][a],tags[j][a+d]
     equal=x['kind']==y['kind']=='donor' and x['donor']==y['donor'] and x['coordinate']==y['coordinate']
    if equal and start is None:start=a
    if not equal and start is not None:
     if a-start>=24+s:spans.append([i,j,d,start+s,a])
     start=None
 return components(list(map(len,pt)),spans)

def local_violations(pt):
 out=[]
 for i,j in itertools.combinations(range(len(pt)),2):
  f=0
  while f<min(len(pt[i]),len(pt[j])) and pt[i][f]==pt[j][f]:f+=1
  t=f+1
  while t<min(len(pt[i]),len(pt[j])):
   a=t
   while t<min(len(pt[i]),len(pt[j])) and pt[i][t]==pt[j][t]:t+=1
   if t-a>=24:out.append([i,j,a])
   t+=1
 return out

def check_measure(q,m):
 assert m['bad_runs']==local_violations(q['pt'])
 for s in (0,3):
  c=diagonal(q['pt'],s)
  for k in ['R','J','M','largest','histogram','windows']:assert c[k]==m['s'+str(s)][k],(s,k)
 return True

def ind_aggregate(joined):
 counts={};patterns=collections.Counter()
 for p in joined:
  patterns[''.join('?' if p['parts'][l] is None else str(int(not p['parts'][l]['bad'])) for l in LAWS)]+=1
  for law in LAWS:
   z=p['parts'][law];loc=law not in p['bad_laws'];joint=len(p['bad_laws'])==0
   for st in ['all',p['language'],'book'+str(p['book'])]:
    for pop,take in [('all',True),('local',loc),('illegal',not loc),('companion_discard',loc and not joint),('joint',joint)]:
     if not take:continue
     key=law+'/'+st+'/'+pop;v=counts.setdefault(key,[0,0,0,0,0]);v[0]+=1
     if z is None:v[2]+=1;continue
     v[1]+=1
     for idx,s in [(3,0),(4,3)]:
      c=z['s'+str(s)];dr=20 if s==0 else 22;dj=5 if s==0 else 7
      v[idx]+=int(c['largest']<=5 and c['M']>=12 and c['R']>=327-dr and c['R']<=399-dr and c['J']>=100-dj and c['J']<=122-dj)
 result={}
 for k,v in counts.items():result[k]=dict(zip(['n','known','unknown','A0','A3'],v),A0_bounds=[v[3],v[3]+v[2]],A3_bounds=[v[4],v[4]+v[2]])
 ratios={}
 for law in LAWS:
  for scope in ['all','en','fi']+['book'+str(b['book']) for b in read(D/'INPUT_ALLOWLIST.json')['books']]:
   key=law+'/'+scope;r={}
   for event in ['A0','A3']:
    vals={}
    for x,y in [('local','all'),('joint','local'),('joint','companion_discard'),('companion_discard','local'),('joint','all')]:
     a=result.get(key+'/'+x,dict(n=0,unknown=0,A0=0,A3=0));b=result.get(key+'/'+y,dict(n=0,unknown=0,A0=0,A3=0))
     value=None
     if a['n'] and b['n'] and b[event] and not a['unknown'] and not b['unknown']:
      frac=Fraction(a[event],a['n'])/Fraction(b[event],b['n']);value=[frac.numerator,frac.denominator]
     vals[x+'_over_'+y]=value
    r[event]=vals
   ratios[key]=r
 return dict(groups=result,patterns=dict(patterns),ratios=ratios,proposals=len(joined),missing=sum(v is None for p in joined for v in p['parts'].values()))

def check_attribution(q,a,full_check=True):
 # Provenance independently assigned by last covering plan operation.
 tags=[]
 for i,pt in enumerate(q['pt']):
  body=[]
  for t in range(len(pt)):
   ops=[o for o in q['plan'] if o['body']==i and o['start']<=t<o['end']]
   if ops and ops[-1]['donor'] is not None:
    o=ops[-1];u=t-o['start'];body.append(dict(kind='donor',donor=o['donor'],coordinate=u,public_coordinate=q['passageTrace'][o['donor']]['at']+u))
   else:body.append(dict(kind='other'))
  tags.append(body)
 forced=diagonal(q['pt'],a['s'],tags)
 full=diagonal(q['pt'],a['s']) if full_check else components(L,a['full']['windows'])
 for name,v in [('full',full),('forced',forced)]:
  for k in ['R','J','M','largest','histogram','windows']:assert v[k]==a[name][k],(q['trial'],a['s'],name,k)
 assert sorted(c['positions'] for c in a['classes'])==full['classes']
 assert forced['edges']<=full['edges']
 forced_index={p:i for i,c in enumerate(forced['classes']) for p in c};coords=[(i,t) for i,n in enumerate(L) for t in range(n)]
 counts=collections.Counter()
 grouped=collections.defaultdict(set)
 for cc,c in zip(full['classes'],sorted(a['classes'],key=lambda c:c['positions'])):
  assert cc==c['positions'];parts={('f',forced_index[p]) if p in forced_index else ('s',p) for p in cc}
  assert c['forced_parts']==len(parts) and c['joins_required']==len(parts)-1
  categories=collections.Counter()
  for x,y in full['edges']:
   if x not in cc:continue
   i,t=coords[x];j,u=coords[y];v,w=tags[i][t],tags[j][u];cat='other_literal'
   if v['kind']==w['kind']=='donor':
    if v['donor']==w['donor'] and v['coordinate']==w['coordinate']:cat='forced_donor'
    elif v['donor']!=w['donor'] and v['public_coordinate']==w['public_coordinate']:cat='cross_donor_same_book_coordinate'
    elif v['donor']==w['donor']:cat='cross_column_periodicity'
   categories[cat]+=1
   grouped[cat].add((x,y))
  assert dict(categories)==c['categories'];counts.update(categories)
 assert dict(counts)=={k:v for k,v in a['edge_counts'].items() if v}
 # Independently rebuild interval projections for every category and staged
 # union. The staged order is bookkeeping, not a causal attribution ordering.
 def projection(edges):
  pairs=collections.defaultdict(set)
  for x,y in edges:
   i,t=coords[x];j,u=coords[y];pairs[i,j,u-t].add(t)
  spans=[]
  for (i,j,d),times in pairs.items():
   for t in sorted(times):
    if t-1 in times:continue
    end=t+1
    while end in times:end+=1
    spans.append([i,j,d,t,end])
  c=components(L,spans);return {k:c[k] for k in ['R','J','M','largest']}
 for cat,v in grouped.items():assert projection(v)==a['category_graphs'][cat]
 active=set(forced['edges']);previous={k:forced[k] for k in ['R','J','M','largest']}
 for step in a['cumulative']:
  extra=(grouped['forced_donor']-forced['edges']) if step['added']=='context_admitted_donor' else grouped[step['added']]
  active|=extra;now=projection(active)
  assert step['edges']==len(extra) and step['graph']==now and step['delta']=={k:now[k]-previous[k] for k in ['R','J','M']}
  previous=now
 return dict(large=sum(c['size']>5 for c in a['classes']),small=sum(c['size']<=5 for c in a['classes']))
