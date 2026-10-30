"""Independent rational-weight reconstruction of full placement tables."""
from fractions import Fraction
from collections import defaultdict
import math
import consumer as c

def recalc(rows,delete=None):
 result={}
 for arm,target in zip(c.ARMS,c.TARGETS):
  for scope in ('all','en','fi'):
   for corner in (False,True):
    eligible=[r for r in rows if r['arm']==arm and r['book']!=delete and (scope=='all' or r['language']==scope)]
    per=defaultdict(list)
    for r in eligible:per[r['language'],r['book']].append(r)
    langs=('en','fi') if scope=='all' else (scope,);missing=any(not any(k[0]==l for k in per) for l in langs)
    weights={k:Fraction(1,len(langs)*sum(x[0]==k[0] for x in per)*len(v)) for k,v in per.items()}
    subset=[r for r in eligible if not corner or r['corner'] is True]
    def calc(weighted):
     pairs=sorted([(r['value'],weights[r['language'],r['book']] if weighted else Fraction(1)) for r in subset if r['value'] is not None and not math.isnan(r['value'])],key=lambda x:x[0]);total=sum((w for v,w in pairs),Fraction())
     if not total:return {'n':0,'q':None,'band':None,'inside':None,'equal':0,'infinite':0}
     q=float(sum((w*(1 if v<target else Fraction(1,2) if v==target else 0) for v,w in pairs),Fraction())/total)
     def at(frac):
      s=Fraction()
      for v,w in pairs:
       s+=w
       if s>=frac*total:return v
      return pairs[-1][0]
     lo,hi=at(Fraction(1,40)),at(Fraction(39,40));fmt=lambda x:'INF' if x==math.inf else '-INF' if x==-math.inf else float(x)
     return {'n':len(pairs),'q':q,'band':[fmt(lo),fmt(hi)],'inside':lo<=target<=hi,'equal':sum(v==target for v,w in pairs),'infinite':sum(math.isinf(v) for v,w in pairs)}
    k=f'{arm}/{scope}/'+('corner' if corner else 'overall');result[k]={'allocation':calc(False),'equal_book':None if missing else calc(True),'missing':sum(r['value'] is None or math.isnan(r['value']) for r in subset),'selected':len(subset)}
 return result

def compare(rows):
 original=c.Prepared(rows).tables();independent={str(d):recalc(rows,d) for d in (None,*c.BOOKS)}
 for d in original:
  for key in original[d]:
   x,y=original[d][key],independent[d][key]
   for typ in ('allocation','equal_book'):
    if x[typ] is None:assert y[typ] is None;continue
    for prop in x[typ]:
     a,b=x[typ][prop],y[typ][prop]
     if prop=='q' and a is not None:assert abs(a-b)<1e-12,(d,key,typ,a,b)
     else:assert a==b,(d,key,typ,prop,a,b)
   assert x['selected']==y['selected'] and x['missing']==y['missing']
 return independent
