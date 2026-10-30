import json,sys,hashlib,statistics,random
from pathlib import Path
import numpy as np
O=Path(__file__).resolve().parent
BINS=[(1,4),(5,8),(9,16),(17,32),(33,64)]
def lcp(a,b):
 n=0
 while n<min(len(a),len(b)) and a[n]==b[n]: n+=1
 return n
def direct(pt,k):
 out=[]
 for p in pt:
  d=k['deck'][:]; row=[]
  for a in p:
   row.append(d[k['read'][a]]);d=[d[x] for x in k['actions'][a]]
  out.append(row)
 return out
def inverse(pt,k,decode=False):
 out=[];N=len(k['deck']); invs=[]
 for u in k['actions']:
  v=[0]*N
  for i,x in enumerate(u):v[x]=i
  invs.append(v)
 for p in pt:
  loc=[0]*N
  for i,x in enumerate(k['deck']):loc[x]=i
  row=[]
  for value in p:
   if decode:
    a=k['read'].index(loc[value]);row.append(a)
   else:
    a=value;row.append(loc.index(k['read'][a]))
   loc=[invs[a][x] for x in loc]
  out.append(row)
 return out
def records(pt,ct,forecast):
 rec=[];ix=0
 for i in range(9):
  for j in range(i+1,9):
   end=lcp(pt[i],pt[j]);assert lcp(ct[i],ct[j])==end
   hits=[int(ct[i][t]==ct[j][t]) for t in range(end+1,min(end+65,len(pt[i]),len(pt[j])))]
   x={'i':i,'j':j,'end':end,'hits':hits};assert x==forecast[ix];ix+=1;rec.append(x)
 return rec
def packet(p):
 assert p['book']['id']==p['book_id'] and p['book']['language']==p['language']
 a,b=p['pt'],p['control'];k=p['key'];assert len(a)==len(b)==9
 assert [len(x) for x in a]==[98,102,117,101,136,123,118,119,113]
 assert all(len(x)==len(y) for x,y in zip(a,b))
 assert [lcp(a[i],a[j]) for i in range(9) for j in range(i+1,9)]==[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
 for t in range(max(map(len,a))):
  for i in range(9):
   for j in range(i+1,9):
    if t<min(len(a[i]),len(a[j])):assert (a[i][t]==a[j][t])==(b[i][t]==b[j][t])
 assert all(k['actions'][x][r]!=k['read'][x] for x in range(len(k['read'])) for r in k['read'])
 ret=[]
 for arm,pt,f in zip(('NAT','UNIFORM_PARTITION'),(a,b),p['forecast']):
  ct=direct(pt,k);assert inverse(pt,k)==ct and inverse(ct,k,True)==pt
  assert all(all(x!=y for x,y in zip(s,s[1:])) for s in ct)
  ret.append({'trial':p['trial'],'language':p['language'],'book_id':p['book_id'],'arm':arm,'pairs':records(pt,ct,f)})
 return ret
def calc(rows):
 hits=[0]*64;opp=[0]*64;events=[0]*64;risk=[0]*64
 for row in rows:
  assert len(row['pairs'])==36
  for p in row['pairs']:
   alive=True
   for i,v in enumerate(p['hits']):
    assert v in (0,1);opp[i]+=1;hits[i]+=v
    if alive:
     risk[i]+=1;events[i]+=v
     if v:alive=False
 def rat(x,y):return x/y if y else None
 bins=[]
 for a,b in BINS:
  h=sum(hits[a-1:b]);o=sum(opp[a-1:b]);e=sum(events[a-1:b]);r=sum(risk[a-1:b]);bins.append({'hits':h,'opportunities':o,'occupancy':rat(h,o),'events':e,'risk':r,'hazard':rat(e,r)})
 e,l=bins[0]['hazard'],bins[1]['hazard'];s=sum(hits[:32]);early=sum(hits[:8]);return {'bins':bins,'H':rat(l,e) if e is not None and l is not None else None,'S2':s,'E8':rat(early,s),'hits':hits,'opportunities':opp,'events':events,'risk':risk}
def valid(rows,jobs):
 assert len(rows)==2*len(jobs);seen=set();d={x['trial']:x for x in jobs}
 for r in rows:
  key=(r['trial'],r['arm']);assert key not in seen and r['trial'] in d;seen.add(key);assert r['language']==d[r['trial']]['language'] and r['book_id']==d[r['trial']]['book_id'];assert r['arm'] in ('NAT','UNIFORM_PARTITION')
 assert len(seen)==2*len(jobs)
def metrics(rows):
 x=calc(rows);a,b=x['bins'][:2];return {'difference':b['occupancy']-a['occupancy'] if a['occupancy'] is not None and b['occupancy'] is not None else None,'S2':x['S2']/len(rows),'E8':x['E8'],'H':x['H']}
def compare(rows,draws=4000):
 groups={};
 for r in rows:groups.setdefault(r['trial'],{})[r['arm']]=r
 strata=[[v for v in groups.values() if v['NAT']['language']==lang] for lang in ('en','fi')]
 rng=np.random.default_rng(519009000);samples=[]
 # The sufficient integer totals are recomputed from the pair records once.
 counts={}
 for trial,g in groups.items():
  counts[trial]={}
  for arm,row in g.items():
   x=calc([row]);counts[trial][arm]=np.array([sum(x['hits'][:4]),sum(x['opportunities'][:4]),sum(x['hits'][4:8]),sum(x['opportunities'][4:8]),sum(x['hits'][:32]),sum(x['events'][:4]),sum(x['risk'][:4]),sum(x['events'][4:8]),sum(x['risk'][4:8])],dtype=np.int64)
 def fast(picked,arm):
  h,o,l,p,s,e,r,f,q=sum((counts[g['NAT']['trial']][arm] for g in picked),np.zeros(9,dtype=np.int64))
  difference=float(l/p-h/o) if p and o else None
  E8=float((h+l)/s) if s else None
  H=float((f/q)/(e/r)) if q and r and e else None
  return difference,E8,H
 for _ in range(draws):
  picked=[s[i] for s in strata for i in rng.integers(0,len(s),len(s))]
  na=fast(picked,'NAT');co=fast(picked,'UNIFORM_PARTITION');samples.append((na[0],na[0]-co[0] if na[0] is not None and co[0] is not None else None,na[1],co[1],na[2],co[2]))
 def interval(i):
  v=[x[i] for x in samples if x[i] is not None];return {'lower':float(np.quantile(v,.0125)) if v else None,'upper':float(np.quantile(v,.9875)) if v else None,'undefined':len(samples)-len(v)}
 result={}
 for lang in ('en','fi','balanced'):
  sub=[r for r in rows if lang=='balanced' or r['language']==lang];result[lang]={}
  for arm in ('NAT','UNIFORM_PARTITION'):
   rs=[x for x in sub if x['arm']==arm]; cs=[calc([r]) for r in rs];result[lang][arm]={'pooled':calc(rs),'median_S2':statistics.median(c['S2'] for c in cs),'median_E8':statistics.median(c['E8'] for c in cs if c['E8'] is not None) if any(c['E8'] is not None for c in cs) else None,'undefined_E8':sum(c['E8'] is None for c in cs)}
 n=metrics([x['NAT'] for x in groups.values()]);c=metrics([x['UNIFORM_PARTITION'] for x in groups.values()]);result['contrasts']={'NAT':n['difference'],'paired_change':n['difference']-c['difference'],'intervals':[interval(i) for i in range(6)]}
 return result
if __name__=='__main__':
 src,dest,jobs=sys.argv[1:];ps=[json.loads(x) for x in Path(src).read_text().splitlines()];js=json.loads(Path(jobs).read_text());assert [p['trial'] for p in ps]==[j['trial'] for j in js]
 rows=[r for p in ps for r in packet(p)];valid(rows,js);Path(dest).write_text(json.dumps({'rows':rows,'comparison':compare(rows)},sort_keys=True,indent=2)+'\n')
