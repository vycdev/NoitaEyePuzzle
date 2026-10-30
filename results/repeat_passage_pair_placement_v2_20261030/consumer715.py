#!/Users/vycdev/eyeloop/venv/bin/python
"""Independent table/resample consumer: no instrument imports."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import collections, fractions, itertools, json, math, pathlib, sys
import numpy as np
D=pathlib.Path(__file__).resolve().parent
ARMS=('K0','R_6_3','R_8_0','R_6_2','R_4_3'); NAMES=('east1','west1','east2','west2','east3','west3','east4','west4','east5'); PAIRS=list(itertools.combinations(range(9),2))
def measure(xs,y):
 n=len(xs); counts=[0,0,0]
 for x in xs:counts[(x>y)-(x<y)+1]+=1
 xs=sorted(xs)
 def value(x):return [x.numerator,x.denominator] if isinstance(x,fractions.Fraction) else x
 return {'n':n,'below':counts[0],'equal':counts[1],'above':counts[2],'midrank':(2*counts[0]+counts[1])/(2*n) if n else None,'band':[value(xs[(n+39)//40-1]),value(xs[(39*n+39)//40-1])] if n else [None,None]}
def verify_primitives(rows):
 for r in rows:
  p=r['primitive'];hits=p['lag_counts'];op=p['opportunities'];assert len(hits)==len(op)==64
  independent=(p['passages']>=18 and p['extras']>=13 and p['closures']>=69 and p['closure_status']!='UNKNOWN' and p['noncommuting']>=119 and p['triangle_agreements']>=25 and p['triangle_failures']==0 and 45<=sum(hits[:32])<=95 and sum(op[:4])>0 and sum(op[4:8])>0 and 144*sum(hits[:4])<=6*sum(op[:4]) and 144*sum(hits[4:8])>=8*sum(op[4:8]))
  assert independent==r['corner'],(r['trial'],r['arm'],'corner')
  assert p['passages']==r['P'] and sum(r['v'])==r['P'] and sum(x!=0 for x in r['v'])==r['A'] and max(r['v'])==r['B']
def tables(rows,targets):
 verify_primitives(rows)
 tables={}
 for a in ARMS:
  scopes={}
  for scope in ('all','en','fi'):
   allrows=[r for r in rows if r['arm']==a and (scope=='all' or r['language']==scope)]; selected=[r for r in allrows if r['corner']];valid=[r for r in selected if r['P']]
   def histogram(field):
    d={}
    for r in selected:d[str(r[field])]=d.get(str(r[field]),0)+1
    return d
   scopes[scope]={'total':len(allrows),'corners':len(selected),'undefined_F':len(selected)-len(valid),'A':measure([r['A'] for r in selected],8),'F':measure([fractions.Fraction(r['B'],r['P']) for r in valid],fractions.Fraction(2,9)),'P':histogram('P'),'B':histogram('B'),'pairs':[measure([r['v'][i] for r in selected],targets[i]) for i in range(36)]}
  tables[a]=scopes
 return tables
def draws(rows):
 blocks={}
 for r in rows:blocks.setdefault(r['trial'],{})[r['arm']]=r
 strata=collections.defaultdict(list)
 for t,block in blocks.items():
  x=next(iter(block.values()));strata[(x['language'],x['book'],tuple(a for a in ARMS if a in block))].append(t)
 rng=np.random.default_rng(7152026);counts=np.zeros((2000,30,3),dtype=np.int64)
 for key,ts in sorted(strata.items()):
  ts.sort();size=len(ts);weights=rng.multinomial(size,np.full(size,1/size),size=2000);cols=np.zeros((size,90),dtype=np.int8)
  for j,t in enumerate(ts):
   for ai,a in enumerate(ARMS):
    if a not in blocks[t]:continue
    r=blocks[t][a]
    if not r['corner']:continue
    for si,scope in enumerate(('all','en','fi')):
     if scope!='all' and scope!=key[0]:continue
     for fi in range(2):
      if fi and r['P']==0:continue
      x,y=(r['A'],8) if not fi else (9*r['B'],2*r['P']);category=0 if x<y else 1 if x==y else 2
      cols[j,3*(6*ai+2*si+fi)+category]=1
  counts+=(weights@cols).reshape(2000,30,3)
 results={}
 for ai,a in enumerate(ARMS):
  for si,s in enumerate(('all','en','fi')):
   for fi,f in enumerate(('A','F')):
    values=[];missing=0
    for lo,eq,hi in counts[:,6*ai+2*si+fi,:]:
     n=int(lo+eq+hi)
     if n:values.append((2*int(lo)+int(eq))/(2*n))
     else:missing+=1
    values.sort();n=len(values);results[f'{a}/{s}/{f}']={'undefined':missing,'interval':[values[(n+39)//40-1],values[(39*n+39)//40-1]] if n else [None,None]}
 return results,counts.tolist()
def markdown(out,target):
 lines=['| Arm | Scope | Total | Corner | P=0 | A below/equal/above; midrank; band | F below/equal/above; midrank; band |','|---|---|---:|---:|---:|---|---|']
 for a in ARMS:
  for s in ('all','en','fi'):
   z=out[a][s]
   def fmt(x):return f"{x['below']}/{x['equal']}/{x['above']}; {x['midrank']}; {x['band']}"
   lines.append(f"| {a} | {s} | {z['total']} | {z['corners']} | {z['undefined_F']} | {fmt(z['A'])} | {fmt(z['F'])} |")
 lines.extend(['','Pair tables: each cell is target count; below/equal/above; midrank; nearest-rank 95% band. Denominator is the corner count above.',''])
 for a in ARMS:
  for s in ('all','en','fi'):
   lines.extend([f'### {a} {s}','','| Pair | Target | Below / equal / above | Midrank | Band |','|---|---:|---|---:|---|'])
   for (i,j),t,z in zip(PAIRS,target,out[a][s]['pairs']):lines.append(f"| {NAMES[i]}–{NAMES[j]} | {t} | {z['below']}/{z['equal']}/{z['above']} | {z['midrank']} | {z['band']} |")
   lines.append('')
 return '\n'.join(lines)+'\n'
if __name__=='__main__':
 rows=json.loads(pathlib.Path(sys.argv[1]).read_text());target=json.loads((D/'INPUTS.json').read_text())['target'];out=tables(rows,target);res,raw=draws(rows);prefix=pathlib.Path(sys.argv[2]);prefix.mkdir(parents=True,exist_ok=True)
 for name,obj in [('tables.json',out),('bootstrap.json',res),('draws.json',raw)]: (prefix/name).write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
 (prefix/'tables.md').write_text(markdown(out,target))
