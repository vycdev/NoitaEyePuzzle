"""Independent construction of all point tables and bootstrap block vectors."""
import collections
from analysis693 import ARMS,GATES,EVENTS
UNDEFINED={'unknown_closure','early_undefined','next_undefined'}

def records(rows):
 blocks={}
 for r in rows:
  t=r['trial'];d=blocks.setdefault(t,{})
  if r['id'] in d:raise ValueError('duplicate')
  d[r['id']]=r
 return blocks

def events(r):
 bits=[bool(r['fail']&(1<<i)) for i in range(8)]
 eligible=r['eligible'];q=r['q']
 c=eligible and sum(bits)==0
 return [c,c and q]+[eligible and not any(bits[:i]+bits[i+1:]) for i in range(8)]+[q and eligible and not any(bits[:i]+bits[i+1:]) for i in range(8)]

def independent_vector(rs):
 out=[]
 for a in ARMS:
  if a not in rs:out += [0]*22;continue
  r=rs[a];e=events(r);out += [1,int(r['eligible']),int(r['q']),int(r['q'] and r['eligible'] and r['fail']!=0)]+[int(x) for x in e]
 for arm in ARMS[1:]:
  for j in range(18):
   z=[0,0,0,0,0]
   if arm in rs and 'K0' in rs:
    x,y=rs['K0'],rs[arm]
    if x['eligible'] and y['eligible']:z[2*int(events(x)[j])+int(events(y)[j])]=1
    else:z[4]=1
   out+=z
 for arm in ARMS:
  r=rs.get(arm);out.append(int(bool(r and UNDEFINED.intersection(r['reasons']))))
 for arm in ARMS[1:]:
  a,b=rs.get('K0'),rs.get(arm);out.append(int(bool(a and b and (UNDEFINED.intersection(a['reasons']) or UNDEFINED.intersection(b['reasons'])))))
 return out

def check_vectors(rows):
 from bootstrap693 import block_vector
 for rs in records(rows).values():
  assert independent_vector(rs)==block_vector(rs)
 return True
def independent_cell(rows):
 patterns={f'{i:08b}':0 for i in range(256)};epatterns=patterns.copy();counter=collections.Counter();tot=[0]*18
 for r in rows:
  counter['allocated']+=1;counter['eligible']+=r['eligible'];counter['Q']+=r['q'];counter['ineligible']+=not r['eligible'];counter['undefined']+=bool(UNDEFINED.intersection(r['reasons']))
  if r['q']:
   if UNDEFINED.intersection(r['reasons']):counter['Q_pattern_undefined']+=1
   else:patterns[f"{r['fail']:08b}"]+=1
   if r['eligible']:
    epatterns[f"{r['fail']:08b}"]+=1;counter['Q_and_not_C_eligible']+=r['fail']!=0
  counter.update({'excluded:'+reason:1 for reason in r['reasons']})
  for j,b in enumerate(events(r)):tot[j]+=bool(b)
 z={'allocated':counter['allocated'],'eligible':counter['eligible'],'excluded':{k[9:]:v for k,v in counter.items() if k.startswith('excluded:')},'Q':counter['Q'],'C':tot[0],'E':tot[1],'relaxed_C':{},'relaxed_E':{},'new_C':{},'new_E':{},'Q_failure_patterns':patterns,'Q_eligible_failure_patterns':epatterns,'Q_pattern_undefined':counter['Q_pattern_undefined'],'ineligible':counter['ineligible'],'undefined':counter['undefined'],'Q_and_not_C':counter['Q']-tot[1],'Q_and_not_C_eligible':counter['Q_and_not_C_eligible'],'recovered_fraction':{},'eligible_recovered_fraction':{}}
 for i,g in enumerate(GATES):
  z['relaxed_C'][g]=tot[2+i];z['relaxed_E'][g]=tot[10+i];z['new_C'][g]=tot[2+i]-tot[0];z['new_E'][g]=tot[10+i]-tot[1];z['recovered_fraction'][g]=z['new_E'][g]/z['Q_and_not_C'] if z['Q_and_not_C'] else None;z['eligible_recovered_fraction'][g]=z['new_E'][g]/z['Q_and_not_C_eligible'] if z['Q_and_not_C_eligible'] else None
 return z

def independent_pair(rs,arm):
 out={e:{'00':0,'01':0,'10':0,'11':0,'excluded':0,'undefined':0,'difference':None} for e in EVENTS}
 for group in rs:
  if arm not in group or 'K0' not in group:continue
  x,y=group['K0'],group[arm]
  for e,a,b in zip(EVENTS,events(x),events(y)):
   if not x['eligible'] or not y['eligible']:
    out[e]['excluded']+=1
    if UNDEFINED.intersection(x['reasons']) or UNDEFINED.intersection(y['reasons']):out[e]['undefined']+=1
   else:out[e][str(int(a))+str(int(b))]+=1
 for z in out.values():
  n=sum(z[k] for k in ('00','01','10','11'));z['defined_n']=n;z['difference']=(z['01']-z['10'])/n if n else None
 return out

def independent_tables(rows):
 blocks=records(rows);z={'cells':{},'paired':{},'books':{}}
 for scope in ('all','en','fi'):
  subset=[r for r in rows if scope=='all' or r['language']==scope]
  z['cells'][scope]={a:independent_cell([r for r in subset if r['id']==a]) for a in ARMS}
  gr=[v for v in blocks.values() if scope=='all' or v['K0']['language']==scope]
  z['paired'][scope]={a:independent_pair(gr,a) for a in ARMS[1:]}
 for lang,book in sorted({(r['language'],str(r['book'])) for r in rows}):
  z['books'][lang+','+book]={a:independent_cell([r for r in rows if r['language']==lang and str(r['book'])==book and r['id']==a]) for a in ARMS}
 return z
def independent_resamples(rows,n=2000,seed=69320261030):
 import numpy as np
 groups=collections.defaultdict(list)
 for group in records(rows).values():
  k=group['K0'];groups[(k['language'],str(k['book']),len(group))].append(independent_vector(group))
 rng=np.random.default_rng(seed);m={s:np.zeros((n,479),dtype=np.int64) for s in ('all','en','fi')}
 for (language,book,size),vectors in sorted(groups.items()):
  v,counts=np.unique(np.array(vectors,dtype=np.int64),axis=0,return_counts=True)
  sampled=rng.multinomial(len(vectors),counts/len(vectors),size=n)@v
  m[language]+=sampled;m['all']+=sampled
 return m

def independent_intervals(matrices):
 import math
 def quantile(vals):
  s=sorted(float(v) for v in vals if math.isfinite(float(v)));n=len(s)
  return {'lo':round(s[math.ceil(n*.025)-1],8) if n else None,'hi':round(s[math.ceil(n*.975)-1],8) if n else None,'defined':n}
 def ratio(n,d):return [float(a)/float(b) if b else float('nan') for a,b in zip(n,d)]
 result={}
 for scope,m in matrices.items():
  out={'arms':{},'paired':{}}
  for i,a in enumerate(ARMS):
   v=m[:,22*i:22*(i+1)];z={}
   for name,col in [('allocated',0),('eligible',1),('Q',2),('Q_and_not_C_eligible',3)]:z[name]=quantile(v[:,col])
   z['excluded']=quantile(v[:,0]-v[:,1]);z['undefined']=quantile(m[:,470+i]);z['Q_and_not_C']=quantile(v[:,2]-v[:,5])
   for j,e in enumerate(EVENTS):
    val=v[:,4+j];z[e+'_count']=quantile(val);z[e+'_per_allocated']=quantile(ratio(val,v[:,0]));z[e+'_per_eligible']=quantile(ratio(val,v[:,1]))
   for j,g in enumerate(GATES):
    nc=v[:,6+j]-v[:,4];ne=v[:,14+j]-v[:,5]
    z['new_C_'+g]=quantile(nc);z['new_E_'+g]=quantile(ne);z['recovered_fraction_'+g]=quantile(ratio(ne,v[:,2]-v[:,5]));z['eligible_recovered_fraction_'+g]=quantile(ratio(ne,v[:,3]))
   out['arms'][a]=z
  for i,a in enumerate(ARMS[1:]):
   z={}
   for j,e in enumerate(EVENTS):
    x=m[:,110+90*i+5*j:115+90*i+5*j];d=x[:,:4].sum(axis=1)
    r={k:quantile(x[:,h]) for h,k in enumerate(('00','01','10','11','excluded'))};r['undefined']=quantile(m[:,475+i]);r['defined_n']=quantile(d);r['difference']=quantile(ratio(x[:,1]-x[:,2],d));z[e]=r
   out['paired'][a]=z
  result[scope]=out
 return result

def independent_render(z):
 a=['| Scope | Arm | Allocated | Eligible | Ineligible | Undefined | Q | C | E | Q and not C |','|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
 for s in ('all','en','fi'):
  for arm in ARMS:
   x=z['cells'][s][arm];a.append('| '+' | '.join(str(x[k]) for k in ('allocated','eligible','ineligible','undefined','Q','C','E','Q_and_not_C')).join([]) if False else '| '+' | '.join(map(str,[s,arm,*[x[k] for k in ('allocated','eligible','ineligible','undefined','Q','C','E','Q_and_not_C')]]))+' |')
 a.extend(['','| Scope | Arm | Removed | Relaxed C | New C | Relaxed E | New E | Fraction of all Q and not C |','|---|---|---|---:|---:|---:|---:|---:|'])
 for s in ('all','en','fi'):
  for arm in ARMS:
   x=z['cells'][s][arm]
   for g in GATES:
    v=x['recovered_fraction'][g];a.append('| '+' | '.join(map(str,[s,arm,g,x['relaxed_C'][g],x['new_C'][g],x['relaxed_E'][g],x['new_E'][g],'undefined' if v is None else format(v,'.8f')]))+' |')
 a.extend(['','| Scope | Arm | Event | 00 | 01 | 10 | 11 | Excluded | Undefined | Difference arm − K0 |','|---|---|---|---:|---:|---:|---:|---:|---:|---:|'])
 for s in ('all','en','fi'):
  for arm in ARMS[1:]:
   for e in EVENTS:
    x=z['paired'][s][arm][e];v=x['difference'];a.append('| '+' | '.join(map(str,[s,arm,e,*[x[k] for k in ('00','01','10','11','excluded','undefined')],'undefined' if v is None else format(v,'.8f')]))+' |')
 return '\n'.join(a)+'\n'
