import collections,math,json
from pathlib import Path
from instrument712 import rank
ARMS=('K0','R_6_3','R_6_3_NULL')
def quant(a,p):
 a=sorted(x for x in a if x is not None)
 return a[max(0,math.ceil(p*len(a))-1)] if a else None
def make(rows):
 out={}
 for arm in ARMS:
  for lang in ('all','en','fi'):
   subset=[x for x in rows if x['id']==arm and (lang=='all' or x['language']==lang)]
   data={}
   for f in ['T']+[str(p) for p in range(2,13)]:
    vals=[x['T'] if f=='T' else x['Z'][int(f)-2] for x in subset];v=[x for x in vals if x is not None];freq=collections.Counter(v)
    data[f]={'n':len(vals),'defined':len(v),'undefined':len(vals)-len(v),'zeros':sum(x==0 for x in v),'variance_zero':len(freq)<=1 if v else None,'band95':[quant(v,.025),quant(v,.975)],'ties_excess':sum(c-1 for c in freq.values()),'tie_groups':sum(c>1 for c in freq.values())}
   out[arm+'/'+lang]=data
 return out
def placement(target,rows):
 out={}
 for a in ARMS:
  for l in ('all','en','fi'):
   x=[r['T'] for r in rows if r['id']==a and (l=='all' or r['language']==l) and r['T'] is not None];v=target['T']
   out[a+'/'+l]={'rank':rank(v,x),'n':len(x),'greater':sum(t>v for t in x) if v is not None else None,'ties':sum(t==v for t in x) if v is not None else None}
 return out
def render(z):
 s=['| Arm and scope | n | T central 95% | undefined |','|---|---:|---|---:|']
 for key,v in z.items():
  t=v['T'];s.append(f"| {key} | {t['n']} | {t['band95']} | {t['undefined']} |")
 return '\n'.join(s)+'\n'
