"""Fixed-book rank, deletion and block bootstrap consumer, version frozen pre-pilot."""
import json, math, pathlib
import numpy as np
BOOKS=(1400,1342,5186,11940,13691,13920,36190,7000,45046)
ARMS=('R_6_3','K0'); TARGETS=(32.51,-.025)

def placement(v,w,target):
 v=np.asarray(v,dtype=float);w=np.asarray(w,dtype=float);ok=~np.isnan(v)&(w>0);v=v[ok];w=w[ok]
 if not len(v) or not w.sum():return {'n':0,'q':None,'band':None,'inside':None,'equal':0,'infinite':0}
 order=np.argsort(v,kind='stable');v=v[order];w=w[order];cum=np.cumsum(w);total=cum[-1]
 lo=v[min(np.searchsorted(cum,.025*total,side='left'),len(v)-1)];hi=v[min(np.searchsorted(cum,.975*total,side='left'),len(v)-1)]
 def val(x):return 'INF' if x==float('inf') else '-INF' if x==float('-inf') else float(x)
 return {'n':len(v),'q':float((w[v<target].sum()+.5*w[v==target].sum())/total),'band':[val(lo),val(hi)],'inside':bool(lo<=target<=hi),'equal':int(np.count_nonzero(v==target)),'infinite':int(np.count_nonzero(np.isinf(v)))}

def table(rows,deleted=None,mult=None):
 n=len(rows);mult=np.ones(n) if mult is None else np.asarray(mult);out={}
 for arm,target in zip(ARMS,TARGETS):
  for scope in ('all','en','fi'):
   for corner in (False,True):
    base=np.array([r['arm']==arm and (scope=='all' or r['language']==scope) and r['book']!=deleted for r in rows]); sel=np.array([not corner or r['corner'] is True for r in rows]);ok=base&sel
    vv=np.array([float('nan') if r['value'] is None else r['value'] for r in rows]);w=mult*base
    # Compute book weights before conditioning on corners and defined values.
    eq=np.zeros(n);langs=('en','fi') if scope=='all' else (scope,)
    missing=False
    for lang in langs:
     present=[b for b in BOOKS if any(base[i] and rows[i]['language']==lang and rows[i]['book']==b and mult[i]>0 for i in range(n))]
     if not present:missing=True;continue
     for book in present:
      idx=np.array([base[i] and rows[i]['language']==lang and rows[i]['book']==book for i in range(n)]);den=mult[idx].sum()
      eq[idx]=mult[idx]/den/(len(langs)*len(present))
    key=f'{arm}/{scope}/'+('corner' if corner else 'overall')
    out[key]={'allocation':placement(vv[ok],w[ok],target),'equal_book':None if missing else placement(vv[ok],eq[ok],target),'missing':int(np.count_nonzero(ok & np.isnan(vv))),'selected':int(np.count_nonzero(ok))}
 return out

def render(obj):
 lines=['| Arm/scope/selection | Deleted | Allocation q | Band | Inside | Equal-book q |','|---|---|---:|---|---|---:|']
 def fmt(v):return str(round(v,9)) if isinstance(v,float) else str(v)
 for d in sorted(obj):
  for k in sorted(obj[d]):
   v=obj[d][k];a=v['allocation'];e=v['equal_book'];band=None if a['band'] is None else [round(x,9) if isinstance(x,float) else x for x in a['band']]
   lines.append(f"| {k} | {d} | {fmt(a['q'])} | {band} | {a['inside']} | {fmt(None if e is None else e['q'])} |")
 return '\n'.join(lines)+'\n'

def consume(rows,runtime_stop=False):
 if runtime_stop:return {'status':'UNPOWERED_RUNTIME'}
 if not rows:return {'status':'EMPTY'}
 if any(r.get('status','PASS')!='PASS' for r in rows):return {'status':'FAIL'}
 ids={}
 for r in rows: ids.setdefault(r['trial'],set()).add(r['arm'])
 if any(x!=set(ARMS) for x in ids.values()):return {'status':'MISSING'}
 return {'status':'PASS','tables':{str(d):table(rows,d) for d in (None,*BOOKS)}}

class Prepared:
 def __init__(self,rows):
  self.rows=rows;self.arm=np.array([r['arm'] for r in rows]);self.book=np.array([r['book'] for r in rows]);self.lang=np.array([r['language'] for r in rows]);self.corner=np.array([r['corner'] is True for r in rows]);self.v=np.array([float('nan') if r['value'] is None else r['value'] for r in rows]);self.trial=np.array([r['trial'] for r in rows])
 def one(self,arm,scope,corner,deleted=None,mult=None):
  n=len(self.rows);mult=np.ones(n) if mult is None else mult
  base=(self.arm==arm)&(self.book!=deleted)
  if scope!='all':base &= self.lang==scope
  select=base & (self.corner if corner else True);w=mult*base;eq=np.zeros(n); langs=('en','fi') if scope=='all' else (scope,);missing=False
  for lang in langs:
   eligible=base&(self.lang==lang); present=[b for b in BOOKS if np.any(eligible&(self.book==b)&(mult>0))]
   if not present:missing=True;continue
   for b in present:
    idx=eligible&(self.book==b);den=mult[idx].sum();eq[idx]=mult[idx]/den/(len(langs)*len(present))
  v=self.v[select];target=TARGETS[ARMS.index(arm)]
  return {'allocation':placement(v,w[select],target),'equal_book':None if missing else placement(v,eq[select],target),'selected':int(select.sum()),'missing':int(np.isnan(v).sum())}
 def tables(self,mult=None):
  return {str(d):{f'{a}/{l}/'+('corner' if c else 'overall'):self.one(a,l,c,d,mult) for a in ARMS for l in ('all','en','fi') for c in (False,True)} for d in (None,*BOOKS)}

def bootstrap(rows,draws=2000,seed=66820261030):
 # Q uses additive below/equal and defined masses.  Aggregate per-book after
 # whole-block sampling; selection is applied anew in every draw.
 groups={}
 for r in rows:groups.setdefault((r['language'],r['book']),{}).setdefault(r['trial'],{})[r['arm']]=r
 rng=np.random.default_rng(seed); vals={};keys=[(a,l,c) for a in ARMS for l in ('all','en','fi') for c in (False,True)]
 for draw in range(draws):
  bookstats={}
  for (lang,book),blocks in groups.items():
   block=list(blocks.values()); counts=np.bincount(rng.integers(0,len(block),len(block)),minlength=len(block)); stats={}
   for a in ARMS:
    for corner in (False,True):
     numer=denom=0
     for n,b in zip(counts,block):
      v=b[a]['value'];selected=(not corner or b[a]['corner'] is True)
      if n and selected and v is not None and not math.isnan(v):
       denom+=int(n);numer+=int(n)*((v<TARGETS[ARMS.index(a)])+.5*(v==TARGETS[ARMS.index(a)]))
     stats[a,corner]=(numer,denom)
   bookstats[lang,book]=stats
  for d in (None,*BOOKS):
   for a,l,corner in keys:
    langs=('en','fi') if l=='all' else (l,); valid=[(ll,b,s) for (ll,b),s in bookstats.items() if b!=d and ll in langs];num=sum(s[a,corner][0] for ll,b,s in valid);den=sum(s[a,corner][1] for ll,b,s in valid)
    alloc=num/den if den else None;en=ed=0.;missing=False
    for ll in langs:
     bs=[(b,s) for q,b,s in valid if q==ll]
     if not bs:missing=True;continue
     for b,s in bs:
      weight=1/(len(langs)*len(bs)*len(groups[ll,b]));en+=weight*s[a,corner][0];ed+=weight*s[a,corner][1]
    equal=en/ed if ed and not missing else None;key=f'{a}/{l}/'+('corner' if corner else 'overall')
    for typ,v in (('allocation',alloc),('equal_book',equal)):vals.setdefault((str(d),key,typ),[]).append(v)
 out={}
 for (d,key,typ),v in vals.items():
  a=sorted(x for x in v if x is not None);out.setdefault(d,{}).setdefault(key,{})[typ]={'defined':len(a),'interval':[a[max(0,math.ceil(.025*len(a))-1)],a[max(0,math.ceil(.975*len(a))-1)]] if a else None}
 return out

def inventory_distributions(rows):
 out={}
 for a in ARMS:
  for b in BOOKS:
   for corner in (False,True):
    rr=[r for r in rows if r['arm']==a and r['book']==b and (not corner or r['corner'] is True)];v=sorted(r['value'] for r in rr if r['value'] is not None and not math.isnan(r['value']));target=TARGETS[ARMS.index(a)]
    def quantile(q):
     if not v:return None
     z=v[max(0,math.ceil(q*len(v))-1)];return 'INF' if z==math.inf else '-INF' if z==-math.inf else z
    out[f"{a}/{b}/"+('corner' if corner else 'overall')]={'n':len(rr),'defined':len(v),'missing':len(rr)-len(v),'infinite':sum(math.isinf(x) for x in v),'ties_target':sum(x==target for x in v),'below_target':sum(x<target for x in v),'q025_median_q975':[quantile(x) for x in (.025,.5,.975)]}
 return out

def full(rows):
 result=consume(rows)
 if result['status']!='PASS':return result
 result['books']=inventory_distributions(rows);return result
