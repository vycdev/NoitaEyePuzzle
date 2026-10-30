#!/Users/vycdev/eyeloop/venv/bin/python
"""Own graph, saved-field corner and three-book consumers. No producer reducers."""
import collections, itertools, json, pathlib, sys, time, datetime
from fractions import Fraction
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'
BOOKS={'en':(1342,1400,5186),'fi':(7000,11940,13691,13920,36190,45046)}
INVENTORY=tuple(sorted(sum((list(x) for x in BOOKS.values()),[])))
MASKS=[()] + list(itertools.combinations(INVENTORY,3))

def graph(seq, passages):
 offsets=[0]
 for s in seq: offsets.append(offsets[-1]+len(s))
 n=offsets[-1]; parent=list(range(n)); sz=[1]*n; adj=collections.defaultdict(set)
 def find(i):
  while parent[i]!=i:
   parent[i]=parent[parent[i]]; i=parent[i]
  return i
 for h in passages:
  i,j=h['i'],h['j']; a,b,L=h['start'],h['other_start'],h['length']
  assert i!=j and 0<=a<=a+L<=len(seq[i]) and 0<=b<=b+L<=len(seq[j])
  for k in range(L):
   x,y=offsets[i]+a+k,offsets[j]+b+k
   adj[x].add(y); adj[y].add(x)
   u,v=find(x),find(y)
   if u!=v:
    if sz[u]<sz[v]:u,v=v,u
    parent[v]=u;sz[u]+=sz[v]
 comps=collections.Counter(find(x) for x in adj)
 uf=(sum(comps.values()),len(comps),sum(v-1 for v in comps.values()))
 unseen=set(adj); sizes=[]
 while unseen:
  x=unseen.pop(); stack=[x]; size=1
  while stack:
   for y in adj[stack.pop()]:
    if y in unseen: unseen.remove(y);stack.append(y);size+=1
  sizes.append(size)
 bfs=(sum(sizes),len(sizes),sum(v-1 for v in sizes))
 assert uf==bfs,(uf,bfs)
 return uf

def corner(row):
 h,o=row['lag_counts'],row['opportunities']; d1=sum(o[:4]);d2=sum(o[4:8]); assert d1>0 and d2>0
 return bool(row['passages']>=18 and row['extras']>=13 and row['closures']>=69 and row['closure_status']!='UNKNOWN' and row['noncommuting']>=119 and row['triangle_agreements']>=25 and row['triangle_failures']==0 and row['doubles']==0 and 45<=sum(h[:32])<=95 and sum(h[:4])*144<=6*d1 and sum(h[4:8])*144>=8*d2)

def reduce_packet(p,r):
 R,J,M=graph(p['S'],p['H']); c=corner(r); e=bool(c and R>=363 and J>=111 and M>=252)
 assert (R,J,M)==(r['R'],r['J'],r['M']); assert c==r['group_corner']
 if 'E' in r: assert e==r['E']
 return {'trial':p['trial'],'arm':p['id'],'lang':p['language'],'book':p['book']['id'],'C':int(c),'E':int(e),'R':R,'J':J,'M':M}

def frac(f):return None if f is None else str(f)
def build(rows,arms):
 # Actual common support is the intersection of trial identities for each arm pair.
 by={}; bytrial=collections.defaultdict(dict)
 for r in rows:
  key=(r['trial'],r['arm'])
  if key in by: raise ValueError('duplicate')
  if r['lang'] not in BOOKS or r['book'] not in BOOKS[r['lang']]:raise ValueError('book/language')
  by[key]=r; bytrial[r['trial']][r['arm']]=r
 for t,g in bytrial.items():
  if len({(x['book'],x['lang']) for x in g.values()})!=1:raise ValueError('paired identity')
  if 'K0' not in g:raise ValueError('missing K0')
  if set(g)-set(arms):raise ValueError('wrong role')
 # book sufficient statistics; separate full marginals and paired cells
 stats=collections.defaultdict(lambda:collections.Counter())
 for r in rows:
  c=stats[('m',r['arm'],r['lang'],r['book'])];c['n']+=1
  for e in ('C','E'):c[e]+=r[e]
 pairs=[(a,'K0') for a in arms if a not in ('K0','R_6_3_NULL')]
 if 'R_6_3_NULL' in arms:pairs.append(('R_6_3','R_6_3_NULL'))
 for t,g in bytrial.items():
  for a,b in pairs:
   if a in g and b in g:
    x,y=g[a],g[b];c=stats[('p',a,b,x['lang'],x['book'])];c['n']+=1
    for e in ('C','E'):c[e+str(x[e])+str(y[e])]+=1
 def calc(mask,scope):
  langs=('en','fi') if scope=='all' else (scope,)
  kept={l:[b for b in BOOKS[l] if b not in mask] for l in langs}
  def agg(k):
   return sum((stats[k+(l,b)] for l in langs for b in kept[l]),collections.Counter())
  out={'retained_books':kept,'marginals':{},'contrasts':{}}
  for a in arms:
   v=agg(('m',a));out['marginals'][a]={'n':v['n'],**{e:v[e] for e in ('C','E')},**{e+'_rate':frac(Fraction(v[e],v['n']) if v['n'] else None) for e in ('C','E')}}
  for a,b in pairs:
   v=agg(('p',a,b)); z={'n':v['n']}
   for e in ('C','E'):
    trans={x:v[e+x] for x in ('00','01','10','11')}; diff=Fraction(trans['10']-trans['01'],v['n']) if v['n'] else None
    equal=None
    if all(kept[l] for l in langs):
     terms=[]
     for l in langs:
      for book in kept[l]:
       c=stats[('p',a,b,l,book)]
       if not c['n']:terms=[];break
       terms.append(Fraction(c[e+'10']-c[e+'01'],len(langs)*len(kept[l])*c['n']))
      if not terms:break
     if terms:equal=sum(terms,Fraction())
    z[e]={'transitions':trans,'allocation':frac(diff),'equal_book':frac(equal)}
   out['contrasts'][a+' minus '+b]=z
  return out
 return stats,pairs,calc

def literal(rows,mask,scope,a,b,event):
 group=collections.defaultdict(dict)
 for r in rows:
  if r['book'] not in mask and (scope=='all' or r['lang']==scope):group[r['trial']][r['arm']]=r
 v=collections.Counter()
 for g in group.values():
  if a in g and b in g:v[str(g[a][event])+str(g[b][event])]+=1
 return v

def tables(rows,arms,validate=True):
 stats,pairs,calc=build(rows,arms); out={}; multip=collections.Counter()
 for m in MASKS:
  k=','.join(map(str,m)) or 'reference';out[k]={}
  for scope in ('all','en','fi'):
   v=calc(m,scope);out[k][scope]=v
   if scope!='all':multip[(scope,tuple(v['retained_books'][scope]))]+=1
   if validate:
    for a,b in pairs:
     for e in ('C','E'):
      got=v['contrasts'][a+' minus '+b][e]['transitions'];direct=literal(rows,m,scope,a,b,e)
      assert all(got[x]==direct[x] for x in ('00','01','10','11'))
 result={'masks':out,'retained_strata_multiplicities':[{'scope':k[0],'books':list(k[1]),'multiplicity':v} for k,v in sorted(multip.items())]}
 return result

def fixtures():
 # Unequal allocations, concentrated three-book reversal, cancellation, empty language and tie extrema.
 rows=[];t=0
 for lang,books in BOOKS.items():
  for j,b in enumerate(books):
   for q in range(j+1):
    t+=1
    x=int(b in (1342,1400,5186));y=1-x
    for arm,c in [('K0',y),('R_6_3',x)]:rows.append({'trial':t,'arm':arm,'lang':lang,'book':b,'C':c,'E':0})
 _,_,calc=build(rows,['K0','R_6_3']); full=calc((),'all')['contrasts']['R_6_3 minus K0']; de=calc((1342,1400,5186),'all')['contrasts']['R_6_3 minus K0']
 assert Fraction(full['C']['allocation'])<0 and Fraction(de['C']['allocation'])<0 # unequal allocation fixture
 assert de['C']['equal_book'] is None and calc((1342,1400,5186),'en')['marginals']['K0']['C_rate'] is None
 # Explicit reversal with equal EN/FI and concentrated positives in three books.
 rs=[];t=0
 for l,books in BOOKS.items():
  for b in books:
   for q in range(4):
    t+=1; x=int(b in (1342,1400,5186)); y=int(not x and q==0)
    for arm,c in [('K0',y),('R_6_3',x)]:rs.append({'trial':t,'arm':arm,'lang':l,'book':b,'C':c,'E':0})
 _,_,c=build(rs,['K0','R_6_3']); assert Fraction(c((),'all')['contrasts']['R_6_3 minus K0']['C']['allocation'])>0 and Fraction(c((1342,1400,5186),'all')['contrasts']['R_6_3 minus K0']['C']['allocation'])<0
 tab=tables(rs,['K0','R_6_3']); assert len(tab['masks'])==85
 # Duplicate, wrong book/language and missing reference must fail.
 for bad in (rows+[rows[0]], [{**rows[0],'book':7000}], [rows[1]]):
  try:build(bad,['K0','R_6_3']);raise AssertionError('identity mutant survived')
  except ValueError:pass
 # two-component graph with a cycle; all isolates omitted.
 seq=[[0]*3,[0]*3,[0]*3]; H=[{'i':0,'j':1,'start':0,'other_start':0,'length':2},{'i':1,'j':2,'start':0,'other_start':0,'length':2},{'i':0,'j':2,'start':0,'other_start':0,'length':2}];assert graph(seq,H)==(6,2,4)
 return {'status':'partial controls pass','masks':85,'note':'Not full required mutation/rehearsal suite'}

if __name__=='__main__':
 print(json.dumps(fixtures(),indent=2))
