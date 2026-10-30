"""Additional predeclared Q-only paired tables; whole-source-block bootstrap."""
import collections,json,sys,numpy as np
from analysis693 import ARMS
from check_full693 import records,independent_vector
from bootstrap693 import block_vector
SEED=69320261030
NAMES=('00','01','10','11')
def vector(rs):
 out=[]
 for a in ARMS[1:]:
  z=[0,0,0,0]
  if a in rs:z[2*int(rs['K0']['q'])+int(rs[a]['q'])]=1
  out.extend(z)
 return out
def calc(rows):
 blocks=records(rows);groups=collections.defaultdict(list);by={'all':np.zeros(16,dtype='int64'),'en':np.zeros(16,dtype='int64'),'fi':np.zeros(16,dtype='int64')}
 for rs in blocks.values():
  k=rs['K0'];v=vector(rs);groups[(k['language'],str(k['book']),len(rs))].append((block_vector(rs),v));by['all']+=v;by[k['language']]+=v
 rng=np.random.default_rng(SEED);ms={s:np.zeros((2000,16),dtype='int64') for s in by}
 for (lang,book,allocation),vs in sorted(groups.items()):
  unique,idx,cnt=np.unique(np.asarray([x[0] for x in vs],dtype='int64'),axis=0,return_index=True,return_counts=True);qvalues=np.asarray([vs[i][1] for i in idx],dtype='int64');sample=rng.multinomial(len(vs),cnt/len(vs),size=2000)@qvalues;ms['all']+=sample;ms[lang]+=sample
 return by,ms
def independent(rows):
 blocks=collections.defaultdict(dict)
 for r in rows:
  if r['id'] in blocks[r['trial']]:raise ValueError('duplicate')
  blocks[r['trial']][r['id']]=r
 grouped=collections.defaultdict(list);counts={s:np.zeros(16,dtype='int64') for s in ('all','en','fi')}
 for b in blocks.values():
  base=b['K0'];v=[]
  for arm in ARMS[1:]:
   v.extend([int(arm in b and int(base['q'])==x and int(b[arm]['q'])==y) for x in (0,1) for y in (0,1)])
  grouped[(base['language'],str(base['book']),len(b))].append((independent_vector(b),v));counts['all']+=v;counts[base['language']]+=v
 rng=np.random.default_rng(SEED);m={s:np.zeros((2000,16),dtype='int64') for s in counts}
 for key,v in sorted(grouped.items()):
  a,idx,n=np.unique(np.asarray([x[0] for x in v],dtype='int64'),axis=0,return_index=True,return_counts=True);qvalues=np.asarray([v[i][1] for i in idx],dtype='int64');weights=rng.multinomial(len(v),n/len(v),size=2000);m['all']+=weights@qvalues;m[key[0]]+=weights@qvalues
 return counts,m
def summarize(by,m):
 z={}
 def interval(x):
  a=sorted(float(y) for y in x if np.isfinite(y));n=len(a)
  return {'lo':round(a[int(np.ceil(.025*n))-1],8) if n else None,'hi':round(a[int(np.ceil(.975*n))-1],8) if n else None,'defined':n}
 for s in ('all','en','fi'):
  z[s]={}
  for j,arm in enumerate(ARMS[1:]):
   v=by[s][4*j:4*j+4];x=m[s][:,4*j:4*j+4];n=int(sum(v));d=x.sum(axis=1);rates=np.divide(x[:,1]-x[:,2],d,out=np.full(2000,np.nan),where=d!=0)
   z[s][arm]={'counts':dict(zip(NAMES,map(int,v))),'n':n,'difference':(int(v[1])-int(v[2]))/n if n else None,'count_intervals':{k:interval(x[:,i]) for i,k in enumerate(NAMES)},'difference_interval':interval(rates)}
 return z
def independent_summary(by,m):
 import math
 def rank(values):
  v=sorted(float(x) for x in values if math.isfinite(float(x)));n=len(v)
  return {'lo':round(v[math.ceil(n*.025)-1],8) if n else None,'hi':round(v[math.ceil(n*.975)-1],8) if n else None,'defined':n}
 result={}
 for scope in ('all','en','fi'):
  result[scope]={}
  for j,arm in enumerate(ARMS[1:]):
   v=by[scope][4*j:4*j+4];a=m[scope][:,4*j:4*j+4];n=int(sum(v));rat=[]
   for x in a:
    d=int(sum(x));rat.append((int(x[1])-int(x[2]))/d if d else float('nan'))
   result[scope][arm]={'counts':{k:int(v[i]) for i,k in enumerate(NAMES)},'n':n,'difference':(int(v[1])-int(v[2]))/n if n else None,'count_intervals':{k:rank(a[:,i]) for i,k in enumerate(NAMES)},'difference_interval':rank(rat)}
 return result
def check(rows):
 a,b=calc(rows);c,d=independent(rows)
 assert all(np.array_equal(a[k],c[k]) and np.array_equal(b[k],d[k]) for k in a)
 result=summarize(a,b);assert result==independent_summary(c,d)
 return result
def main():
 from census693 import D
 g=D/'generated';pilot=[json.loads(x) for x in open(g/'pilot_own_rows.jsonl')];check(pilot)
 (g/'PILOT_PAIRED_Q.json').write_text(json.dumps(check(pilot),sort_keys=True,separators=(',',':'))+'\n')
 if len(sys.argv)>1 and sys.argv[1]=='pilot':
  print(json.dumps({'status':'PASS','pilot_carriers':len(pilot)}));return
 rows=[json.loads(x) for x in open(g/'census_rows.jsonl')];z=check(rows);(g/'PAIRED_Q.json').write_text(json.dumps(z,sort_keys=True,separators=(',',':'))+'\n')
 print(json.dumps({'status':'PASS','pilot_carriers':len(pilot),'main_carriers':len(rows),'seed':SEED,'resamples':2000,'paired_Q':z['all']}))
if __name__=='__main__':main()
