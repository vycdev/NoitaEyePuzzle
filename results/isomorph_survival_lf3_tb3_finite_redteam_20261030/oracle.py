#!/usr/bin/env python3
"""Step 369: standalone, serial finite oracle. No external inputs."""
import hashlib, itertools, json, math, os, random, sys, time
from collections import Counter
from pathlib import Path

CELLS=[(5,2),(5,3),(6,2),(6,3),(7,2),(7,3)]
def dump(x): return json.dumps(x,sort_keys=True,separators=(',',':'))+'\n'
def sha(x): return hashlib.sha256(x.encode()).hexdigest()
def key(n,a,seed):
 r=random.Random(seed); deck=list(range(n)); r.shuffle(deck); read=list(range(n));r.shuffle(read);read=read[:a]
 cyc=list(range(n));r.shuffle(cyc);S=[None]*n
 for i,p in enumerate(cyc): S[p]=cyc[(i+1)%n]
 actions=[];draws=[]
 for _ in range(a):
  raw=[]; chosen=[]
  while len(chosen)<4:
   x=r.randrange(n);raw.append(x)
   if x not in chosen: chosen.append(x)
  t=list(range(n)); t[chosen[0]],t[chosen[1]]=t[chosen[1]],t[chosen[0]];t[chosen[2]],t[chosen[3]]=t[chosen[3]],t[chosen[2]]
  actions.append([S[t[i]] for i in range(n)]);draws.append(raw)
 return {'n':n,'a':a,'seed':seed,'deck':deck,'read':read,'cycle':cyc,'S':S,'actions':actions,'draws':draws,'rejections':[len(x)-4 for x in draws]}
def inv(p):
 q=[0]*len(p)
 for i,x in enumerate(p):q[x]=i
 return tuple(q)
def init(k,model):return (tuple(k['deck']), (0,0) if model=='LF3' else (),-1)
def step(k,model,state,a):
 d,h,last=state; read=k['read'];n=k['n'];A=k['a'];q=list(range(n))
 if model=='LF3':
  for i,p in enumerate(read):q[p]=read[(sum(h)-i)%A]
 P=[d[x] for x in q]; pos=P.index(last) if last>=0 else -1;guard=pos in read
 if guard:
  spare=next(i for i in range(n) if i not in read);P[pos],P[spare]=P[spare],P[pos]
 c=P[read[a]]; assert c!=last and len({P[p] for p in read})==A
 nd=tuple(d[p] for p in k['actions'][a]); nh=(h[1],a) if model=='LF3' else ()
 return (nd,nh,c),c,guard,tuple(P[p] for p in read)
def istep(k,model,state,a):
 loc,h,last=state;read=k['read'];n=k['n'];A=k['a']; qi=list(range(n))
 if model=='LF3':
  for i,p in enumerate(read):qi[read[(sum(h)-i)%A]]=p
 pos=[qi[x] for x in loc];lastpos=pos[last] if last>=0 else -1; guard=lastpos in read
 if guard:
  spare=next(i for i in range(n) if i not in read)
  for label in range(n):
   if pos[label]==lastpos:pos[label]=spare
   elif pos[label]==spare:pos[label]=lastpos
 bank=tuple(pos.index(p) for p in read); c=bank[a]
 ui=inv(k['actions'][a]);newloc=tuple(ui[x] for x in loc);nh=(h[1],a) if model=='LF3' else ()
 return (newloc,nh,c),c,guard,bank
def inverse_state(s):return (inv(s[0]),s[1],s[2])
def reached(k,m,p):
 s=init(k,m);t=inverse_state(s)
 for a in p:
  s,c,g,b=step(k,m,s,a);t,d,h,bb=istep(k,m,t,a)
  assert (c,g,b)==(d,h,bb) and inverse_state(s)==t and b.index(c)==a
 return s
def conflict(xs,ys):
 for j in range(len(xs)):
  for i in range(j):
   if (xs[i]==xs[j]) != (ys[i]==ys[j]):return j
 return None
def extend(m,x,y):
 if (x in m and m[x]!=y) or (y in m.values() and m.get(x)!=y):return None
 z=m.copy();z[x]=y;return z
def valid_bank(k):
 n=k['n'];A=k['a'];d=tuple(range(n));count=0
 for m in ('LF3','TB3'):
  for h in (list(itertools.product(range(A),repeat=2)) if m=='LF3' else [()]):
   for last in range(-1,n):
    for a in range(A):
     _,_,_,b=step(k,m,(d,h,last),a);assert len(set(b))==A and last not in b;count+=1
 return count
def pack(k,m,p,q,s,t,counts):
 body={'key':k,'model':m,'prefix_left':p,'prefix_right':q,'state_left':s,'state_right':t,'counts':counts}
 return {'body':body,'sha256':sha(dump(body))}
def check_record(obj,k,m,p,q):
 b=obj['body']; assert obj['sha256']==sha(dump(b)); assert b['key']==k and b['model']==m and b['prefix_left']==list(p) and b['prefix_right']==list(q)
 assert b['state_left']==json.loads(dump(reached(k,m,p))) and b['state_right']==json.loads(dump(reached(k,m,q)))
 assert len(b['counts'])>0
 return b
def transfer(k,m,s,t,horizon,initial=None):
 # Independent forward killed partial-injection reducer, aggregating identical
 # complete paired states plus canonical partial arrow set with integer mass.
 dist={(s,t,tuple(sorted((initial or {}).items()))):1}; counts=[1]
 for _ in range(horizon):
  nxt=Counter()
  for (x,y,arrows),mass in dist.items():
   for a in range(k['a']):
    nx,c,_,_=step(k,m,x,a);ny,d,_,_=step(k,m,y,a)
    more=extend(dict(arrows),c,d)
    if more is not None:nxt[(nx,ny,tuple(sorted(more.items())))]+=mass
  dist=nxt; counts.append(sum(dist.values()))
 return counts

def census(k,m,horizon, controls=False):
 A=k['a']; prefixes=list(itertools.product(range(A),repeat=2));states={p:reached(k,m,p) for p in prefixes};rows=[];ticks=0;unequal=0;first_diff=[];witness=None
 for p in prefixes:
  for q in prefixes:
   counts=[0]*(horizon+1); counts[0]=1
   def walk(s,t,si,ti,xs,ys,mp,depth,killed):
    nonlocal ticks,unequal,witness
    if depth==horizon:return
    for a in range(A):
     ns,x,g,b=step(k,m,s,a);nt,y,gg,bb=step(k,m,t,a)
     ni,xx,ig,ib=istep(k,m,si,a);nj,yy,jg,jb=istep(k,m,ti,a)
     assert (x,g,b)==(xx,ig,ib) and (y,gg,bb)==(yy,jg,jb) and inverse_state(ns)==ni and inverse_state(nt)==nj
     assert b.index(x)==a and bb.index(y)==a
     X=xs+(x,);Y=ys+(y,);f=conflict(X,Y);nm=extend(mp,x,y) if mp is not None else None
     assert (f is None)==(nm is not None)
     assert f==(killed if killed is not None else (depth if nm is None else None))
     if nm is not None:counts[depth+1]+=1
     if depth==0 and x!=y:unequal+=1
     if f is not None and witness is None:witness={'prefix_left':p,'prefix_right':q,'word_outputs':[X,Y],'first_conflict':f}
     ticks+=1; walk(ns,nt,ni,nj,X,Y,nm,depth+1,f)
   walk(states[p],states[q],inverse_state(states[p]),inverse_state(states[q]),(),(),{},0,None)
   assert counts==transfer(k,m,states[p],states[q],horizon)
   rows.append(pack(k,m,p,q,states[p],states[q],counts))
 return {'rows':rows,'ticks':ticks,'first_unequal':unequal,'witness':witness,'prefix_count':len(prefixes)}
def validate_rows(result,k,m,h):
 A=k['a'];ps=list(itertools.product(range(A),repeat=2));rows=result['rows']; assert len(rows)==len(ps)**2
 for row,(p,q) in zip(rows,itertools.product(ps,repeat=2)):
  b=check_record(row,k,m,p,q);assert len(b['counts'])==h+1 and b['counts'][0]==1 and all(0<=v<=A**i for i,v in enumerate(b['counts']))
 return [[b['body']['counts'][i] for b in rows] for i in range(h+1)]
def symmetry(k,m):
 n=k['n'];A=k['a'];ps=list(itertools.product(range(A),repeat=2));states=[reached(k,m,p) for p in ps]
 perms=list(itertools.permutations(range(n)))
 if n==7:perms=random.Random(369900007).sample(perms,64)
 checks=0;guards=0;mapchecks=0
 for s in states:
  for perm in perms:
   rel=(tuple(perm[x] for x in s[0]),s[1],perm[s[2]] if s[2]>=0 else -1)
   for a in range(A):
    x,c,g,_=step(k,m,s,a);y,d,gg,_=step(k,m,rel,a)
    assert d==perm[c] and g==gg and y==(tuple(perm[v] for v in x[0]),x[1],perm[x[2]])
    checks+=1;guards+=g
 for s in states:
  for t in states:
   old=tuple(t[0][i] for i in inv(s[0]))
   for a in range(A):
    # Persistent action alone; guard has no persistent deck mutation.
    sd=tuple(s[0][i] for i in k['actions'][a]);td=tuple(t[0][i] for i in k['actions'][a])
    assert old==tuple(td[i] for i in inv(sd));mapchecks+=1
 return {'permutations':len(perms),'equivariance':checks,'guarded':guards,'persistent_map':mapchecks}
def run(seedkeys,horizon, do_sym):
 out={'cells':[],'horizon':horizon}
 for cell,n,a,idx,seed in seedkeys:
  k=key(n,a,seed);bank=valid_bank(k);entry={'cell':cell,'key_index':idx,'key':k,'bank_checks':bank,'models':{}}
  for m in ('LF3','TB3'):
   r=census(k,m,horizon); validate_rows(json.loads(dump(r)),k,m,horizon)
   if do_sym:r['symmetry']=symmetry(k,m)
   entry['models'][m]=r
  out['cells'].append(entry)
 return out
def control():
 k=key(5,2,369000002);p=(0,1);q=(1,0);m='LF3';s=reached(k,m,p);t=reached(k,m,q)
 # Direct conflict versus unequal, forward and reverse injection, empty word.
 assert conflict((0,1),(2,3)) is None and 0!=2 and conflict((0,1),(2,2))==1 and conflict((0,0),(2,3))==1 and conflict((),()) is None
 assert extend({0:2},1,2) is None and extend({0:2},0,3) is None
 # Round-trip real records; mutated or duplicate/missing cells, even rehashed state, rejected.
 r=census(k,m,4);r=json.loads(dump(r));validate_rows(r,k,m,4)
 def rejected(mut):
  try:validate_rows(mut,k,m,4)
  except (AssertionError,KeyError,IndexError):return True
  return False
 bad=json.loads(dump(r));bad['rows'].pop();assert rejected(bad)
 bad=json.loads(dump(r));bad['rows'][1]=bad['rows'][0];assert rejected(bad)
 for field in ('state_left','state_right'):
  bad=json.loads(dump(r));b=bad['rows'][0]['body'];b[field][1][0]^=1;bad['rows'][0]['sha256']=sha(dump(b));assert rejected(bad)
 # Positive related complete state uses actual serialization and actual reducer.
 perm=(1,2,3,4,0); rel=(tuple(perm[v] for v in s[0]),s[1],perm[s[2]])
 pair=json.loads(dump({'left':s,'right':rel,'arrows':[]}));left=(tuple(pair['left'][0]),tuple(pair['left'][1]),pair['left'][2]);right=(tuple(pair['right'][0]),tuple(pair['right'][1]),pair['right'][2]);live={}
 for a in (0,1,1,0,0,1):
  left,x,_,_=step(k,m,left,a);right,y,_,_=step(k,m,right,a);live=extend(live,x,y);assert live is not None and y==perm[x]
 badmap={0:1};assert extend(badmap,2,1) is None
 # Reducer, exporter and reload with a deliberately incompatible first arrow.
 a=0;_,cx,_,_=step(k,m,s,a);_,cy,_,_=step(k,m,rel,a)
 wrong=(cy+1)%k['n']; fixture=json.loads(dump({'left':s,'right':rel,'arrows':[[cx,wrong]],'conflict_input':a}))
 fs=(tuple(fixture['left'][0]),tuple(fixture['left'][1]),fixture['left'][2]);ft=(tuple(fixture['right'][0]),tuple(fixture['right'][1]),fixture['right'][2])
 assert extend(dict(fixture['arrows']),cx,cy) is None
 # The reducer's total must omit at least that known conflicting child.
 assert transfer(k,m,fs,ft,1,dict(fixture['arrows']))[1]<k['a']
 assert transfer(k,m,s,rel,4)==[2**i for i in range(5)]
 # A raw deck relabelling with an unrelated prior face can fail immediately.
 raw_failure=None
 for pref in itertools.product(range(2),repeat=2):
  x=reached(k,m,pref)
  for perm in itertools.permutations(range(5)):
   for prev in range(5):
    y=(tuple(perm[v] for v in x[0]),x[1],prev)
    for a in range(2):
     _,cx,_,_=step(k,m,x,a);_,cy,_,_=step(k,m,y,a)
     if cy!=perm[cx]:raw_failure={'prefix':pref,'permutation':perm,'wrong_previous':prev,'letter':a,'outputs':[cx,cy]};break
    if raw_failure:break
   if raw_failure:break
  if raw_failure:break
 assert raw_failure
 return {'kernel_reverse_and_forward':True,'empty':True,'record_rebuild':True,'missing_duplicate_rehashed_history':True,'positive_relabel':True,'bad_arrows':True,'raw_deck_only_witness':raw_failure,'reached_guard':any(step(k,m,reached(k,m,p),a)[2] for p in itertools.product(range(2),repeat=2) for a in range(2))}
def main():
 mode=sys.argv[1];dest=Path(sys.argv[2]);dest.mkdir(parents=True,exist_ok=True);start=time.monotonic()
 if mode=='pilot':
  ctl=control(); out=run([(0,5,2,i,369000000+i) for i in range(2)],4,True);out['controls']=ctl
 elif mode=='main':out=run([(i,n,a,j,369100000+100*i+j) for i,(n,a) in enumerate(CELLS) for j in range(4)],6,True)
 else:raise ValueError(mode)
 data=dump(out);(dest/(mode+'.json')).write_text(data); print(dump({'mode':mode,'seconds':time.monotonic()-start,'bytes':len(data),'sha256':sha(data)}),end='')
if __name__=='__main__':main()
