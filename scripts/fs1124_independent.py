"""Independent Z3 encoding: forward emitted coordinates and integer steps.
This deliberately does not call the CP model builder or edge extraction.
"""
from fs1124_catalogue import *
import z3

def legacy_verify_z3(model,rung,ct,n=83,A=27,switch=49,cap=60,facts=None,supplied=None):
 start=time.monotonic();s=z3.Solver();s.set(timeout=max(1,int(cap*1000)),threads=1)
 pos=[z3.Int(f'p{g}') for g in range(n)];q=z3.Int('reset');D=[z3.Int(f'd{a}') for a in range(A)]
 s.add(*[z3.And(v>=0,v<n) for v in pos+[q]],z3.Distinct(pos),*[z3.And(d>0,d<n) for d in D],z3.Distinct(D))
 base=steps(model,n,A)
 if rung=='R4':s.add(*[D[a]<D[a+1] for a in range(A-1)])
 elif rung=='R0':s.add(*[d==v for d,v in zip(D,base)])
 elif rung in ['R1','R1_16']:
  cc=z3.Int('offset');opts=catalogue(model,'ADD',n,A)[:16 if rung=='R1_16' else n-A];shifts=[(d[0]-base[0])%n for d in opts]
  s.add(z3.Or(*[cc==v for v in shifts]),*[d==(v+cc)%n for d,v in zip(D,base)])
 elif rung=='R2':
  k=z3.Int('multiplier');c=z3.Int('offset');s.add(z3.Or(*[k==v for v in range(1,n) if math.gcd(v,n)==1]),c>=0,c<n,*[d==(v*k+c)%n for d,v in zip(D,base)])
 else:
  books=tuple(dict.fromkeys(catalogue(model,'AFFINE',n,A)+catalogue(model,'BANK',n,A)))
  s.add(z3.Or(*[z3.And(*[x==v for x,v in zip(D,book)]) for book in books]))
 cache={}
 def coord(g,b):
  if g==n:return q
  if b==0:return pos[g]
  if (g,b) not in cache:
   zz=z3.Int(f'site{g}_{b}');ph=chart(model,b,n)
   # Forward chart, encoded as implications rather than inverse Element.
   s.add(zz>=0,zz<n,*[z3.Implies(zz==x,pos[g]==ph[x]) for x in range(n)])
   cache[g,b]=zz
  return cache[g,b]
 if facts is None:
  edges=set()
  for b,row in enumerate(ct):
   for t,g in enumerate(row):edges.add((n if t==0 else row[t-1],g,-1 if t==0 else 0 if t-1<switch else b,0 if t<switch else b))
 else:edges=[f['edge'] for f in facts]
 for u,v,p,c in edges:
  a=coord(u,p);b=coord(v,c)
  s.add(z3.Or(*[(b-a)%n==d for d in D]))
 if supplied:
  s.add(*[v==x for v,x in zip(pos,supplied['X'])],q==supplied['q'],*[v==x for v,x in zip(D,supplied['D'])])
 s.set(timeout=max(1,int((cap-(time.monotonic()-start))*1000)))
 st=s.check();out=dict(status=str(st).upper(),seconds=time.monotonic()-start,solver='Z3 integer forward chart',reason=s.reason_unknown() if st==z3.unknown else None)
 if st==z3.sat:
  mm=s.model();out['assignment']=dict(X=[mm.eval(v).as_long() for v in pos],q=mm.eval(q).as_long(),D=[mm.eval(d).as_long() for d in D])
 return out

def exhaustive(model,rung,ct,n=5,A=3,switch=3):
 # Enumerate every ordered codebook, every full naming, every reset.
 from fs1124_solver import books_for
 books=books_for(model,rung,n,A)
 if books is None:books=tuple(itertools.combinations(range(1,n),A))
 found={}
 for dd in books:
  for sig in itertools.permutations(range(n)):
   for q in range(n):
    pt=[];ok=True
    for b,row in enumerate(ct):
     at=q;plain=[]
     for t,g in enumerate(row):
      choices=[]
      for a,step in enumerate(dd):
       target=at
       for _ in range(step):target=(target+1)%n
       physical=target if t<switch else chart(model,b,n)[target]
       if sig[physical]==g:choices.append((a,target))
      if len(choices)!=1:ok=False;break
      a,at=choices[0];plain.append(a)
     if not ok:break
     pt.append(plain)
    if ok:found[(q,tuple(sig),tuple(dd))]=pt
 return found

def verify_z3(model,rung,ct,n=83,A=27,switch=49,cap=60,facts=None,supplied=None):
 start=time.monotonic();s=z3.Solver();s.set(timeout=max(1,int(cap*1000)),threads=1)
 pos=[z3.IntVal(x) for x in supplied['X']] if supplied else [z3.Int(f'p{g}') for g in range(n)];q=z3.IntVal(supplied['q']) if supplied else z3.Int('reset');D=[z3.IntVal(x) for x in supplied['D']] if supplied else [z3.Int(f'd{a}') for a in range(A)]
 s.add(*[z3.And(v>=0,v<n) for v in pos+[q]],z3.Distinct(pos),*[z3.And(d>0,d<n) for d in D],z3.Distinct(D))
 base=steps(model,n,A)
 if rung=='R4':s.add(*[D[a]<D[a+1] for a in range(A-1)])
 elif rung=='R0':s.add(*[d==v for d,v in zip(D,base)])
 elif rung in ['R1','R1_16']:
  cc=z3.Int('offset');opts=catalogue(model,'ADD',n,A)[:16 if rung=='R1_16' else n-A];shifts=[(d[0]-base[0])%n for d in opts]
  s.add(z3.Or(*[cc==v for v in shifts]),*[d==(v+cc)%n for d,v in zip(D,base)])
 elif rung=='R2':
  k=z3.Int('multiplier');c=z3.Int('offset');s.add(z3.Or(*[k==v for v in range(1,n) if math.gcd(v,n)==1]),c>=0,c<n,*[d==(v*k+c)%n for d,v in zip(D,base)])
 else:
  books=tuple(dict.fromkeys(catalogue(model,'AFFINE',n,A)+catalogue(model,'BANK',n,A)))
  s.add(z3.Or(*[z3.And(*[x==v for x,v in zip(D,book)]) for book in books]))
 cache={}
 def coord(g,b):
  if g==n:return q
  if b==0:return pos[g]
  if (g,b) not in cache:
   ph=chart(model,b,n)
   if supplied:
    pre=next(x for x in range(n) if ph[x]==supplied['X'][g]);zz=z3.IntVal(pre)
    s.add(pos[g]==ph[pre])
   else:
    zz=z3.Int(f'site{g}_{b}');arr=z3.K(z3.IntSort(),z3.IntVal(-1))
    for x,value in enumerate(ph):arr=z3.Store(arr,x,value)
    s.add(zz>=0,zz<n,z3.Select(arr,zz)==pos[g])
   cache[g,b]=zz
  return cache[g,b]
 if facts is None:
  edges=set()
  for b,row in enumerate(ct):
   for t,g in enumerate(row):edges.add((n if t==0 else row[t-1],g,-1 if t==0 else 0 if t-1<switch else b,0 if t<switch else b))
 else:edges=[f['edge'] for f in facts]
 for u,v,p,c in edges:
  a=coord(u,p);b=coord(v,c)
  s.add(z3.Or(*[(b-a)%n==d for d in D]))
 s.set(timeout=max(1,int((cap-(time.monotonic()-start))*1000)))
 st=s.check();out=dict(status=str(st).upper(),seconds=time.monotonic()-start,solver='Z3 integer forward chart',reason=s.reason_unknown() if st==z3.unknown else None)
 if st==z3.sat:
  if supplied:out['assignment']=supplied
  else:
   mm=s.model();out['assignment']=dict(X=[mm.eval(v).as_long() for v in pos],q=mm.eval(q).as_long(),D=[mm.eval(d).as_long() for d in D])
 return out
