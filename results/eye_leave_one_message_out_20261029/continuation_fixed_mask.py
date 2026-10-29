#!/usr/bin/env python3
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'): os.environ[k]='1'
import collections, itertools, json, math, hashlib, time, pathlib, sys, datetime
from fractions import Fraction
P=pathlib.Path(__file__).resolve().parent; GEN=P/'generated'
NAMES=('E1','W1','E2','W2','E3','W3','E4','W4','E5'); CUT=(24,24,24,5,9,5,20,20,20); EDGES=((0,4),(4,8),(8,16),(16,32),(32,64))
def stamp(stage):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
def dump(path,x):
 t=path.with_suffix(path.suffix+'.tmp'); t.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n');t.replace(path)
def encode(x):
 if isinstance(x,float) and not math.isfinite(x):return 'Infinity' if x>0 else '-Infinity'
 if isinstance(x,dict):return {k:encode(v) for k,v in x.items()}
 if isinstance(x,(list,tuple)):return [encode(v) for v in x]
 return x
def lcp(a,b):
 n=0
 while n<min(len(a),len(b)) and a[n]==b[n]:n+=1
 return n
def detect(S,ids):
 cuts={i:max([lcp(S[i],S[j]) for j in ids[:z]] or [0]) for z,i in enumerate(ids)}; out=[]
 for i,j in itertools.combinations(ids,2):
  a,b=S[i],S[j]
  for off in range(1-len(a),len(b)):
   lo=max(cuts[i],cuts[j]-off,0,-off); hi=min(len(a),len(b)-off)
   if hi-lo<24:continue
   f={}; rev={}; cnt=collections.Counter(); right=lo; previous=-1; eq=0
   for left in range(lo,hi):
    while right<hi:
     x,y=a[right],b[right+off]
     if (x in f and f[x]!=y) or (y in rev and rev[y]!=x):break
     f[x]=y;rev[y]=x;cnt[x]+=1;eq+=x==y;right+=1
    length=right-left
    if right!=previous and length>=24 and eq*4<=length and length-len(f)>=3:
     out.append(dict(i=i,j=j,start=left,end=right,other_start=left+off,other_end=right+off,offset=off,length=length,arrows=sorted([x,y] for x,y in f.items()),literal_equalities=eq,distinct=len(f)))
    previous=right
    x,y=a[left],b[left+off];cnt[x]-=1;eq-=x==y
    if cnt[x]==0:del cnt[x];del f[x];del rev[y]
 return cuts,out
def masks(S,ids,H):
 m={i:set(range(min(CUT[i],len(S[i])))) for i in ids}
 for h in H:
  if h['i'] in m:m[h['i']].update(range(h['start'],h['end']))
  if h['j'] in m:m[h['j']].update(range(h['other_start'],h['other_end']))
 return m
def ranks(v):
 vals=sorted(set(v));return [sum(y<x for y in v)+(v.count(x)-1)/2 for x in v]
def flat(c,B):
 n=sum(c.values());return float(Fraction(B*sum(x*x for x in c.values())-n*n,n)) if n else None
def scalar(S,ids,H):
 bm=masks(S,ids,[]);cm=masks(S,ids,H)
 def hist(m):
  c=collections.Counter();p=collections.Counter()
  for i in ids:
   for t,x in enumerate(S[i]):
    if t not in m[i]:c[x]+=1
    if t and t not in m[i] and t-1 not in m[i]:p[S[i][t-1],x]+=1
  return c,p
 empty={i:set() for i in ids};a,ap=hist(empty);b,bp=hist(bm);c,cp=hist(cm)
 body={i:collections.Counter(x for t,x in enumerate(S[i]) if t not in bm[i]) for i in ids};ns={i:sum(body[i].values()) for i in ids}; n=sum(ns.values())
 cross=sum((Fraction(body[i][x]*83-ns[i],83)*Fraction(body[j][x]*83-ns[j],83)*2 for i,j in itertools.combinations(ids,2) for x in range(83)),Fraction())
 east=[sum(body[i][x] for i in ids if i%2==0) for x in range(83)];west=[sum(body[i][x] for i in ids if i%2) for x in range(83)];er=ranks(east);wr=ranks(west);em=sum(er)/83;wm=sum(wr)/83;den=math.sqrt(sum((x-em)**2 for x in er)*sum((x-wm)**2 for x in wr));rho=sum((x-em)*(y-wm) for x,y in zip(er,wr))/den if den else None
 return dict(flatness=flat(a,83),b=flat(b,83),bc=flat(c,83),T_b=flat(bp,6806),T_bc=flat(cp,6806),EW_b=rho,C6=float(83*cross/n) if n else None,characters_all=sum(a.values()),characters_b=sum(b.values()),characters_bc=sum(c.values()),transitions_all=sum(ap.values()),transitions_b=sum(bp.values()),transitions_bc=sum(cp.values()),doubles=sum(x==y for i in ids for x,y in zip(S[i],S[i][1:])))
def pair(a,b):
 d=lcp(a,b); out=[]
 for k in range(1,65):
  p=d+k;out.append(None if not (0<d<min(len(a),len(b)) and p<min(len(a),len(b))) else int(a[p]==b[p]))
 return d,out
def marg(c,o):
 n=sum(c[:4])
 if not n or not all(o[:4]):return [None]*4
 x=[2.5,6.5,12.5,24.5];y=[math.log((c[i]+.5)/o[i]) for i in range(4)]; w=o[:4];xm=sum(a*b for a,b in zip(x,w))/sum(w);ym=sum(a*b for a,b in zip(y,w))/sum(w);s=sum(w[i]*(x[i]-xm)*(y[i]-ym) for i in range(4))/sum(w[i]*(x[i]-xm)**2 for i in range(4))
 p=sum(c[1:4])/sum(o[1:4]);q=sum(c[1:3])/sum(o[1:3]);e=(c[0]/o[0])/p if p else None;f=(c[3]/o[3])/q if q else None
 return [c[0]/n,c[3]/n,s,e/f if e is not None and f else (math.inf if e and f==0 else None)]
def lag(S,ids):
 rows=[]; allruns=[];lc=[0]*64;op=[0]*64
 for i,j in itertools.combinations(ids,2):
  d,v=pair(S[i],S[j]);runs=[];start=None
  for z,x in enumerate(v+[None]):
   if x==1 and start is None:start=z+1
   if x!=1 and start is not None:runs.append([start,z,z-start+1]);start=None
  for k,x in enumerate(v):
   if x is not None:op[k]+=1;lc[k]+=x
  allruns.extend((i,j,*r) for r in runs);rows.append(dict(i=i,j=j,first_mismatch=d,vector=v,runs=runs))
 c=[sum(lc[a:b]) for a,b in EDGES];o=[sum(op[a:b]) for a,b in EDGES];n=sum(c[:4]);ret=sum(lc);lengths=[r[4] for r in allruns]
 return dict(counts=c,opportunities=o,lag_counts=lc,lag_opportunities=op,S2=n,E8=(c[0]+c[1])/n if n else None,marginals=marg(c,o),Lmax=max(lengths,default=0),N4=sum(x>=4 for x in lengths),N8=sum(x>=8 for x in lengths),RF=sum(x for x in lengths if x>=2)/ret if ret else None,RF_numerator=sum(x for x in lengths if x>=2),RF_denominator=ret,runs=allruns,pairs=rows)
def witness(S,h,cuts):
 i,j=h['i'],h['j'];a=S[i];b=S[j];s=h['start'];t=h['end'];off=h['offset'];f={};g={}
 assert s>=cuts[i] and s+off>=cuts[j] and t<=len(a) and t+off<=len(b)
 for x,y in zip(a[s:t],b[s+off:t+off]):
  assert f.get(x,y)==y and g.get(y,x)==x;f[x]=y;g[y]=x
 assert sorted([x,y] for x,y in f.items())==h['arrows'] and len(f)==h['distinct'] and t-s==h['length'] and sum(x==y for x,y in zip(a[s:t],b[s+off:t+off]))==h['literal_equalities']
 assert h['length']>=24 and h['literal_equalities']*4<=h['length'] and h['length']-len(f)>=3
 for q in (s-1,t):
  if q>=cuts[i] and q+off>=cuts[j] and 0<=q<len(a) and 0<=q+off<len(b):
   x,y=a[q],b[q+off];assert (x in f and f[x]!=y) or (y in g and g[y]!=x)
def brute_detector(S,ids):
 # Independent brute-force maximal-window oracle, without sliding state reuse.
 cuts={i:max([lcp(S[i],S[j]) for j in ids[:z]] or [0]) for z,i in enumerate(ids)};out=[]
 for i,j in itertools.combinations(ids,2):
  a,b=S[i],S[j]
  for d in range(1-len(a),len(b)):
   lo=max(cuts[i],cuts[j]-d,0,-d);hi=min(len(a),len(b)-d)
   for start in range(lo,max(lo,hi-23)):
    f={};g={};end=start
    while end<hi:
     x,y=a[end],b[end+d]
     if (x in f and f[x]!=y) or (y in g and g[y]!=x):break
     f[x]=y;g[y]=x;end+=1
    if end-start<24:continue
    if start>lo:
     x,y=a[start-1],b[start-1+d]
     if (x not in f or f[x]==y) and (y not in g or g[y]==x):continue
    if sum(a[t]==b[t+d] for t in range(start,end))*4>end-start or end-start-len(f)<3:continue
    out.append((i,j,start,end,start+d,end+d))
 return sorted(out)
def key(h):return (h['i'],h['j'],h['start'],h['end'],h['other_start'],h['other_end'])
def structures(S,H):
 ae={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 def historical(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in ae
 maps=[dict(h['arrows']) for h in H];nc=0;edges=[];adj=collections.defaultdict(list);offsets=collections.defaultdict(set)
 for z,h in enumerate(H):
  f=maps[z];offsets[h['i'],h['j']].add(h['offset'])
  for e in [(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*z),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*z+1)]:edges.append(e);adj[e[0]].append(e)
  for y,g in enumerate(maps[:z]):
   if historical(h) and historical(H[y]):continue
   for a in f.keys() & g.keys():
    if g[a] in f and f[a] in g:nc+=f[g[a]]!=g[f[a]]
 best=bad=0
 for a,b,lo,hi,d,f,code in edges:
  for e in adj[b]:
   if e[1]==a:continue
   for q in adj[e[1]]:
    if q[1]!=a or d+e[4]+q[4]:continue
    left=max(lo,e[2]-d,q[2]-d-e[4]);right=min(hi,e[3]-d,q[3]-d-e[4])
    if left>=right:continue
    good=fail=0
    for x in set(S[a][left:right]):
     if q[5][e[5][f[x]]]==x:good+=1
     else:fail+=1
    bad+=fail
    if not fail:best=max(best,good)
 count=0
 def walk(root,at,seen,delta,lo,hi,first,last,depth):
  nonlocal count
  for a,b,s,t,d,f,code in adj[at]:
   if code==(last^1):continue
   left=max(lo,s-delta);right=min(hi,t-delta)
   if left>=right:continue
   if b==root:
    if depth+1<=8 and delta+d==0 and first<(code^1):count+=1
   elif depth+1<8 and b>root and b not in seen:walk(root,b,seen|{b},delta+d,left,right,first,code,depth+1)
   if count>=69:return
 for root in range(9):
  for a,b,lo,hi,d,f,code in adj[root]:
   if b>root:walk(root,b,{root,b},d,lo,hi,code,code,1)
   if count>=69:break
  if count>=69:break
 return dict(passages=len(H),extras=sum(not historical(h) for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=count,closure_status='AT_LEAST' if count>=69 else 'EXACT',noncommuting=nc,triangle_agreements=best,triangle_failures=bad)
def build(S):
 ids=list(range(9));fullcuts,H=detect(S,ids);results=[]
 for removed in [None]+ids:
  keep=[i for i in ids if i!=removed];cuts,sub=detect(S,keep);ind=[h for h in H if h['i'] in keep and h['j'] in keep]
  for h in sub:witness(S,h,cuts)
  for h in ind:witness(S,h,fullcuts)
  assert len({key(h) for h in sub})==len(sub)
  fixed=scalar(S,keep,H);secondary=scalar(S,keep,sub);r=lag(S,keep)
  results.append(dict(structure_induced=structures(S,ind),structure_subset=structures(S,sub),selector='full' if removed is None else NAMES[removed],ids=keep,primary=fixed,subset_bc=secondary['bc'],subset_T_bc=secondary['T_bc'],subset_characters_bc=secondary['characters_bc'],subset_transitions_bc=secondary['transitions_bc'],lag=r,induced=ind,detector=sub,prefix_cuts=cuts,primary_masks={str(i):sorted(x) for i,x in masks(S,keep,H).items()},subset_masks={str(i):sorted(x) for i,x in masks(S,keep,sub).items()},new=[h for h in sub if key(h) not in {key(v) for v in ind}],lost=[h for h in ind if key(h) not in {key(v) for v in sub}]))
 return results
def independent(S,row,full_H):
 ids=row['ids'];m={int(i):set(v) for i,v in row['primary_masks'].items()};bm={i:set(range(min(CUT[i],len(S[i])))) for i in ids};hist=collections.Counter();ph=collections.Counter();bh=collections.Counter();allh=collections.Counter();bph=collections.Counter();groups=[]
 for i in ids:
  h=collections.Counter()
  for t,x in enumerate(S[i]):
   allh[x]+=1
   if t not in bm[i]:bh[x]+=1;h[x]+=1
   if t not in m[i]:hist[x]+=1
   if t and t not in m[i] and t-1 not in m[i]:ph[S[i][t-1],x]+=1
   if t and t not in bm[i] and t-1 not in bm[i]:bph[S[i][t-1],x]+=1
  groups.append(h)
 p=row['primary'];n=sum(bh.values())
 def check(a,b):assert a is None and b is None or a is not None and b is not None and abs(a-b)<1e-9,(a,b)
 for field,h,B in [('flatness',allh,83),('b',bh,83),('bc',hist,83),('T_b',bph,6806),('T_bc',ph,6806)]:
  total=sum(h.values());v=float(sum((Fraction((B*h.get(k,0)-total)**2,B*total) for k in (range(83) if B==83 else itertools.permutations(range(83),2))),Fraction()) + (sum((Fraction(B*h.get((a,a),0)**2,total)-2*h.get((a,a),0) for a in range(83)),Fraction()) if B!=83 else 0)) if total else None;check(p[field],v)
 if n:
  pooled=sum((bh.get(a,0)-n/83)**2 for a in range(83));within=sum(sum((g.get(a,0)-sum(g.values())/83)**2 for a in range(83)) for g in groups);check(p['C6'],83*(pooled-within)/n)
 east=[sum(groups[k][a] for k,i in enumerate(ids) if i%2==0) for a in range(83)];west=[sum(groups[k][a] for k,i in enumerate(ids) if i%2) for a in range(83)]
 def rank2(v):
  order=sorted(range(83),key=lambda i:v[i]);out=[0]*83;z=0
  while z<83:
   e=z+1
   while e<83 and v[order[e]]==v[order[z]]:e+=1
   for k in order[z:e]:out[k]=(z+e-1)/2
   z=e
  return out
 x,y=rank2(east),rank2(west);xx=sum((v-41)**2 for v in x);yy=sum((v-41)**2 for v in y);check(p['EW_b'],sum((u-41)*(v-41) for u,v in zip(x,y))/math.sqrt(xx*yy) if xx and yy else None)
 # Independent per-position lag and maximal run scan, avoiding pair() and lag().
 lc=[0]*64;op=[0]*64;runs=[]
 for i,j in itertools.combinations(ids,2):
  mismatch=next((t for t in range(min(len(S[i]),len(S[j]))) if S[i][t]!=S[j][t]),None)
  vec=[]
  for k in range(1,65):
   t=(mismatch or 0)+k;valid=mismatch is not None and mismatch>0 and t<len(S[i]) and t<len(S[j]);v=valid and S[i][t]==S[j][t];op[k-1]+=valid;lc[k-1]+=v;vec.append(bool(v))
  for val,g in itertools.groupby(enumerate(vec),lambda z:z[1]):
   z=list(g)
   if val:runs.append((i,j,z[0][0]+1,z[-1][0]+1,len(z)))
 r=row['lag'];assert lc==r['lag_counts'] and op==r['lag_opportunities'] and runs==[tuple(x) for x in r['runs']]
 assert [sum(lc[a:b]) for a,b in EDGES]==r['counts'] and [sum(op[a:b]) for a,b in EDGES]==r['opportunities']
 assert r['Lmax']==max([z[4] for z in runs] or [0]) and r['N4']==sum(z[4]>=4 for z in runs) and r['N8']==sum(z[4]>=8 for z in runs)
 assert r['S2']==sum(lc[:32]) and r['E8']==(sum(lc[:8])/sum(lc[:32]) if sum(lc[:32]) else None)
 c=r['counts'];o=r['opportunities'];n=sum(c[:4]);m=[None]*4
 if n and all(o[:4]):
  x=[2.5,6.5,12.5,24.5];y=[math.log((c[k]+.5)/o[k]) for k in range(4)];W=sum(o[:4]);X=sum(o[k]*x[k] for k in range(4));Y=sum(o[k]*y[k] for k in range(4));XX=sum(o[k]*x[k]**2 for k in range(4));XY=sum(o[k]*x[k]*y[k] for k in range(4));slope=(W*XY-X*Y)/(W*XX-X*X)
  ratio=None
  if sum(c[1:4]) and sum(c[1:3]):
   if c[3]:ratio=float(Fraction(c[0]*sum(o[1:4])*o[3]*sum(c[1:3]),o[0]*sum(c[1:4])*c[3]*sum(o[1:3])))
   elif c[0]:ratio=math.inf
  m=[c[0]/n,c[3]/n,slope,ratio]
 for a,b in zip(r['marginals'],encode(m)):
  if isinstance(a,(float,int)) and isinstance(b,(float,int)):check(a,b)
  else:assert a==b or encode(a)==b
 assert r['RF_numerator']==sum(z[4] for z in runs if z[4]>=2) and r['RF_denominator']==sum(lc)
 # Stable ID, masks, and detector witness checks.
 assert ids==[i for i in range(9) if row['selector']=='full' or NAMES[i]!=row['selector']]
 assert len({key(h) for h in row['detector']})==len(row['detector'])
 assert {str(i):max([lcp(S[i],S[j]) for j in ids[:z]] or [0]) for z,i in enumerate(ids)}=={str(i):v for i,v in row['prefix_cuts'].items()}
 assert {str(i):sorted(v) for i,v in masks(S,ids,full_H).items()}==row['primary_masks']
 assert {str(i):sorted(v) for i,v in masks(S,ids,row['detector']).items()}==row['subset_masks']
 cm={int(i):set(v) for i,v in row['subset_masks'].items()};ch=collections.Counter();cp=collections.Counter()
 for i in ids:
  for t,x in enumerate(S[i]):
   if t not in cm[i]:ch[x]+=1
   if t and t not in cm[i] and t-1 not in cm[i]:cp[S[i][t-1],x]+=1
 check(row['subset_bc'],flat(ch,83));check(row['subset_T_bc'],flat(cp,6806));assert row['subset_characters_bc']==sum(ch.values()) and row['subset_transitions_bc']==sum(cp.values())
 for h in row['detector']:witness(S,h,{int(i):x for i,x in row['prefix_cuts'].items()})
def validate(S,rows):
 assert [r['selector'] for r in rows]==['full']+list(NAMES)
 for row in rows:
  independent(S,row,rows[0]['detector'])
  assert sorted(key(h) for h in row['detector'])==brute_detector(S,row['ids'])
 full=rows[0]['detector']
 for r in rows:
  assert [key(h) for h in r['induced']]==[key(h) for h in full if h['i'] in r['ids'] and h['j'] in r['ids']]
  assert {key(h) for h in r['new']}=={key(h) for h in r['detector']}-{key(h) for h in r['induced']}
 return True
def finalize(S,path):
 if not path.exists():return 'INCOMPLETE'
 try:
  rows=json.loads(path.read_text());validate(S,rows);return 'COMPLETE'
 except (AssertionError,KeyError,ValueError,TypeError,IndexError):return 'DISCREPANCY'
def pilot():
 stamp('pilot_start');t=time.monotonic()
 # Exhaust all pairs of binary strings through length 5 against a direct oracle.
 strings=[list(z) for n in range(6) for z in itertools.product(range(2),repeat=n)];checked=0
 for a in strings:
  for b in strings:
   d,v=pair(a,b);m=next((i for i in range(min(len(a),len(b))) if a[i]!=b[i]),None)
   expected=[int(a[m+k]==b[m+k]) if m is not None and m>0 and m+k<min(len(a),len(b)) else None for k in range(1,65)]
   assert v==expected;checked+=1
 assert marg([0]*5,[0]*5)==[None]*4 and marg([1,1,1,0,0],[4,4,8,16,1])[3]==math.inf
 assert [sum(([1]*64)[a:b]) for a,b in EDGES]==[4,4,8,16,32]
 # Deterministic distinct-ish baseline, plus a return run carried by endpoint 0/1.
 S=[[((17*i+11*t+t*t)%83) for t in range(100)] for i in range(9)]
 S[0]=[(t*7+t*t)%83 for t in range(100)];S[1]=S[0][:1]+[(S[0][1]+1)%83]+[(S[0][t] if 10<=t<23 else (S[0][t]+2)%83) for t in range(2,100)]
 # Iso fixture: shifted alphabet on a planted nonrepeating pattern.
 S[2]=[(t*t+3*t)%83 for t in range(100)];S[3]=[(x+19)%83 for x in S[2]]
 rows=build(S);f=rows[0];assert any(r[0:2]==(0,1) and r[4]>=13 for r in f['lag']['runs']);assert any(h['i']==2 and h['j']==3 for h in f['detector']);assert not any(r[0:2]==(0,1) for r in rows[1]['lag']['runs']);assert not any(h['i']==2 and h['j']==3 for h in rows[3]['detector'])
 assert any(h['i']==2 and h['j']==3 and set(range(h['other_start'],h['other_end'])) <= set(rows[3]['primary_masks']['3']) for h in rows[0]['detector'])
 validate(S,rows);path=GEN/'fixed_mask_pilot_writer.json';dump(path,encode(rows));assert finalize(S,path)=='COMPLETE'
 import copy
 failures=[]
 for name,mut in [('scalar',lambda q:q[0]['primary'].__setitem__('b',q[0]['primary']['b']+1)),('omitted',lambda q:q.pop()),('duplicate',lambda q:q[0]['detector'].append(q[0]['detector'][0])),('stale_mask',lambda q:q[0]['primary_masks']['0'].append(99))]:
  q=copy.deepcopy(rows);mut(q);dump(path,encode(q));assert finalize(S,path)=='DISCREPANCY';failures.append(name)
 assert finalize(S,GEN/'nonexistent.json')=='INCOMPLETE'
 # Exhaustive maximal runs, clipping and zero-return semantics.
 for n in range(9):
  for bits in itertools.product([0,1],repeat=n):
   observed=[];start=None
   for z,x in enumerate(list(bits)+[0]):
    if x and start is None:start=z
    if not x and start is not None:observed.append((start,z));start=None
   assert sum(b-a for a,b in observed)==sum(bits)
   assert all(all(bits[a:b]) and (a==0 or not bits[a-1]) and (b==n or not bits[b]) for a,b in observed)
 assert lag([[0],[1]]+[[] for _ in range(7)],list(range(9)))['RF'] is None
 import random
 rng=random.Random(273000000);balanced=[]
 for i in range(9):
  z=list(range(83));rng.shuffle(z);balanced.append(z)
 assert flat(collections.Counter(itertools.chain.from_iterable(balanced)),83)==0
 assert all(flat(collections.Counter(itertools.chain.from_iterable(balanced[:i]+balanced[i+1:])),83)==0 for i in range(9))
 assert not detect(balanced,list(range(9)))[1]
 # Breaking run and iso controls.
 broken=[x[:] for x in S];broken[1][10:23]=[(x+3)%83 for x in broken[1][10:23]];broken[3]=[(x+t)%83 for t,x in enumerate(broken[3])];assert not any(r[0:2]==(0,1) and r[4]>=13 for r in lag(broken,list(range(9)))['runs']);assert not any(h['i']==2 and h['j']==3 and h['start']==0 for h in detect(broken,list(range(9)))[1])
 elapsed=time.monotonic()-t;forecast=2*elapsed;assert forecast<9300
 dump(P/'FIXED_MASK_PILOT.json',{'status':'PASS','exhaustive_short_pairs':checked,'corruptions_detected':failures,'writer_finalizer':'PASS','run_carrier':'PASS','isomorph_carrier':'PASS','breaking_controls':'PASS','balanced_flat_no_carrier':'PASS','exhaustive_binary_runs_through_8':'PASS','elapsed_seconds':elapsed,'conservative_2x_seconds':forecast,'namespace':273000000});stamp('pilot_pass')
def target():
 stamp('target_start');assert json.loads((P/'FIXED_MASK_PILOT.json').read_text())['status']=='PASS';marker=GEN/'fixed_mask_read_once.marker';assert not marker.exists();marker.write_text('one read authorized after frozen pilot\n')
 raw=(P.parents[1]/'data/derived/messages.json').read_bytes();digest=hashlib.sha256(raw).hexdigest();data=json.loads(raw);names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];S=[data['messages'][n]['values'][1:] for n in names];del raw,data
 assert list(map(len,S))==[98,102,117,101,136,123,118,119,113];assert all(type(x)==int and 0<=x<83 for s in S for x in s)
 cuts,H=detect(S,list(range(9)));p=scalar(S,list(range(9)),H);r=lag(S,list(range(9)));st=structures(S,H)
 refs={'flatness':155.4469328140214,'b':110.9041095890411,'bc':92.26900584795321,'T_b':7116.508650519031,'T_bc':6863.093117408906,'EW_b':.08782557042401293,'C6':32.50913242009129}
 checks={k:abs(p[k]-v)<1e-9 for k,v in refs.items()};checks.update(lengths=True,passages=len(H)==18 and sorted(key(h) for h in H)==brute_detector(S,list(range(9))),lag_counts=r['counts']==[4,11,17,34,17],opportunities=r['opportunities']==[144,144,288,576,1152],S2=r['S2']==66,E8=r['E8']==15/66,runs=(r['Lmax'],r['N4'],r['N8'],r['RF_numerator'],r['RF_denominator'])==(13,2,1,26,83),marginals=all(abs(a-b)<1e-12 for a,b in zip(r['marginals'],[.06060606060606061,.5151515151515151,.010473108393564188,.4958886780518659])),structures=all(st[k]==v for k,v in {'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25,'triangle_failures':0}.items()))
 for h in H:witness(S,h,cuts)
 dump(P/'FIXED_MASK_BASELINE_CATALOGUE.json',encode({'cuts':cuts,'passages':H}));dump(P/'FIXED_MASK_BASELINE.json',encode({'status':'PASS' if all(checks.values()) else 'DISCREPANCY','checks':checks,'input_sha256':digest,'input_bytes':sum(map(len,S)),'scalars':p,'lag':{k:v for k,v in r.items() if k not in ('pairs','lag_counts','lag_opportunities','runs')},'structure':st,'prefix_cuts':cuts}))
 stamp('baseline_checkpoint')
 if not all(checks.values()):return
 rows=build(S);dump(GEN/'fixed_mask_ten_sets.json',encode(rows));stamp('ten_set_output_sealed_before_validation');validate(S,rows);status=finalize(S,GEN/'fixed_mask_ten_sets.json');assert status=='COMPLETE';dump(P/'FIXED_MASK_VALIDATION.json',{'status':status,'ten_sets':10,'independent_scalar_and_lag':'PASS','detector_witnesses':'PASS','induced_and_new_membership':'PASS','closed_file_reopen':'PASS','input_sha256':digest});stamp('ten_set_seal_and_validation')
if __name__=='__main__':
 if sys.argv[1]=='pilot':pilot()
 elif sys.argv[1]=='target':target()
