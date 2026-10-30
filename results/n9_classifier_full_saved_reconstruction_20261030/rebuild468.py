#!/usr/bin/env python3
"""Independent candidate-only N9 catalogue reconstruction; no producer code imported."""
import os
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
import json, hashlib, itertools, math, pathlib, sys, time
from fractions import Fraction as F
import numpy as np
HERE=pathlib.Path(__file__).resolve().parent
PRODUCER=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/ciphertext_only_n9_v4_20261030')
PERMS=list(itertools.permutations(range(3)))
def canonical(a):
 d={}; out=[]
 for x in a:
  if x not in d: d[x]=len(d)
  out.append(d[x])
 return tuple(out)
def dist(a,b):
 tab=[[0]*3 for _ in range(3)]
 for x,y in zip(a,b): tab[x][y]+=1
 return len(a)-max(sum(tab[i][p[i]] for i in range(3)) for p in PERMS)
def dist2(a,b): return min(sum(x!=p[y] for x,y in zip(a,b)) for p in PERMS)
def vectors(n):
 def rec(rem,k,p):
  if k==1: yield tuple(p+[rem]); return
  for i in range(rem+1): yield from rec(rem-i,k-1,p+[i])
 for v in rec(n,n,[]):
  mult=math.factorial(n)
  for c in v: mult//=math.factorial(c)
  yield v,mult
def readseed(obj):
 draws=obj['stats']['draws']; seen={}
 if draws<0: raise ValueError('negative draws')
 for c in obj['classes']:
  t=canonical(c['plaintext']); source=F(c['source']); mass=F(c['class_mass'])
  if t in seen: raise ValueError('duplicate canonical class')
  if source<0 or mass<0: raise ValueError('negative fraction')
  seen[t]=(source,mass)
 return draws,seen
def pool(seeds,radius=9):
 allkeys=sorted(set().union(*(s[1] for s in seeds))) if seeds else []
 draws=sum(x[0] for x in seeds)
 source={}
 for _,d in seeds:
  for t,(s,m) in d.items():
   if t in source and source[t]!=s: raise ValueError('inconsistent source')
   source[t]=s
 keys=[t for t in allkeys if source[t]>0 and any(d.get(t,(0,0))[1]>0 and n>0 for n,d in seeds)]
 if not keys or not draws: return {'keys':[], 'weights':[], 'ball':np.zeros((0,0),dtype=bool), 'centre':None,'total':F(0),'seeds':seeds}
 weights=[source[t]*sum((n*d.get(t,(0,F(0)))[1] for n,d in seeds),F(0))/draws for t in keys]
 # Matrix counts agree under each of six global permutations.
 a=np.asarray(keys,dtype=np.uint8); ball=np.zeros((len(keys),len(keys)),dtype=bool)
 for i,t in enumerate(a):
  best=np.full(len(keys),len(t),dtype=np.int16)
  for p in PERMS:
   best=np.minimum(best,np.count_nonzero(a!=np.asarray(p,dtype=np.uint8)[t],axis=1))
  ball[i]=best<=radius
 masses=[sum((w for w,inside in zip(weights,row) if inside),F(0)) for row in ball]
 best=max(masses); centre=next(i for i,x in enumerate(masses) if x==best)
 return dict(keys=keys,weights=weights,ball=ball,centre=centre,total=sum(weights,F(0)),masses=masses,seeds=seeds)
def ballhash(p,i): return hashlib.sha256('\n'.join(''.join(map(str,p['keys'][j])) for j in np.flatnonzero(p['ball'][i])).encode()).hexdigest()
def centrehash(t): return hashlib.sha256(''.join(map(str,t)).encode()).hexdigest()
def neighborhood_hash(keys,centre,radius=9):
 return hashlib.sha256('\n'.join(''.join(map(str,t)) for t in keys if dist(t,centre)<=radius).encode()).hexdigest()
def classify(discovered, success, n, agreement, lower, delta, sd, disagree, reversal):
 if not discovered: return 'DISCOVERY'
 if success: return 'SUCCESS'
 if n<4: return 'UNRESOLVED'
 if n==8 and agreement>=7 and lower is not None and lower>0: return 'STABLE-INFORMATION'
 if disagree or reversal: return 'NOISE'
 if n==4 and agreement==4 and lower is not None and lower>0 and delta is not None and sd is not None and delta>sd: return 'INFORMATION'
 return 'UNRESOLVED'
def bootstrap(p):
 n=len(p['seeds']); keys=p['keys']; c=p['centre']
 if c is None: return {'win':0.,'vectors':math.comb(2*n-1,n-1),'ordered':n**n,'deltas':None}
 # Common scaling preserves all ratios and avoids underflow of raw source weights.
 raw=[[F(d.get(t,(0,0))[0])*F(d.get(t,(0,0))[1])*draw for t in keys] for draw,d in p['seeds']]
 scale=max(max(row) for row in raw); mat=np.array([[float(v/scale) for v in row] for row in raw]); bm=mat @ p['ball'].T
 selected=p['ball'][c]; wins=0; total=0
 for v,m in vectors(n):
  scores=np.asarray(v) @ bm; maxscore=max(scores); idx=int(np.flatnonzero(scores==maxscore)[0]);
  if np.array_equal(p['ball'][idx],selected): wins+=m
  total+=m
 return {'win':wins/total,'vectors':math.comb(2*n-1,n-1),'ordered':total,'deltas':None}
def summary(seeds):
 p=pool(seeds); c=p['centre']
 if c is None: return dict(classes=0,total_defined=False,selected=None,ball=None,per_seed=[{'draws':s[0],'classes':len(s[1]),'centre':None,'ball':None} for s in seeds],stopping=[{'n':n,'probability':0.0,'stable':False,'selected':None} for n in range(2,min(4,len(seeds))+1)])
 b=bootstrap(p); per=[]
 for s in seeds:
  q=pool([s]); i=q['centre']; per.append({'draws':s[0], 'classes':len(s[1]),'centre':centrehash(q['keys'][i]) if i is not None else None,'ball':neighborhood_hash(p['keys'],q['keys'][i]) if i is not None else None})
 stops=[]
 for n in range(2,min(4,len(seeds))+1):
  q=pool(seeds[:n]); z=bootstrap(q); stops.append({'n':n,'probability':z['win'],'stable':z['win']>=.8,'selected':centrehash(q['keys'][q['centre']]) if q['centre'] is not None else None});
  if z['win']>=.8: break
 return dict(classes=len(p['keys']),total_defined=True,selected=centrehash(p['keys'][c]),ball=ballhash(p,c),ball_size=int(sum(p['ball'][c])),ball_mass=str(p['masses'][c]/p['total']),agreement=sum(x['ball']==ballhash(p,c) for x in per),per_seed=per,bootstrap=b,stopping=stops)
def controls():
 assert len(PERMS)==6
 a=(0,1,2)*8; b=(2,1,0)*8
 for p in PERMS:
  z=tuple(p[x] for x in a); assert canonical(z)==canonical(a) and dist(a,z)==dist2(a,z)==0
 assert dist(a,b)==dist2(a,b)
 for i in range(30):
  x=tuple((j*j+i*j+i)%3 for j in range(24));y=tuple((j*j+2*j+i//3)%3 for j in range(24));assert dist(x,y)==dist2(x,y)
 assert sum(m for _,m in vectors(8))==8**8 and len(list(vectors(8)))==6435
 assert sum(m for _,m in vectors(4))==len(list(itertools.product(range(4),repeat=4)))==256
 A=canonical((0,1,2)*8); B=canonical((0,1,2)*7+(2,1,0))
 s1=(2,{A:(F(1),F(1,3)),B:(F(1),F(1,6))}); s2=(1,{A:(F(1),F(1,6)),B:(F(1),F(1,3))})
 p=pool([s1,s2],0); assert p['weights']==[F(5,18),F(2,9)] and p['centre']==0
 assert pool([(0,{})])['centre'] is None
 assert pool([(1,{A:(F(0),F(1))})])['centre'] is None
 try: readseed({'stats':{'draws':1},'classes':[{'plaintext':A,'source':'1','class_mass':'1'}]*2}); assert False
 except ValueError: pass
 assert classify(False,False,8,8,1,1,0,True,True)=='DISCOVERY'
 assert classify(True,False,8,7,.01,1,0,True,True)=='STABLE-INFORMATION'
 assert classify(True,False,8,7,0,1,0,True,False)=='NOISE'
 assert classify(True,False,8,8,None,1,0,False,False)=='UNRESOLVED'
 assert classify(True,False,4,4,.01,2,1,False,False)=='INFORMATION'
 assert classify(True,False,4,4,.01,.5,1,False,False)=='UNRESOLVED'
 assert classify(True,False,2,2,.01,2,1,False,False)=='UNRESOLVED'
 return {'classifier_precedence':True,'six_way':True,'ordered_four':256,'eight_vectors':6435,'eight_ordered':8**8,'unequal_draws':True,'zero_and_duplicate':True}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 if sys.argv[1]=='controls':
  result=controls(); (HERE/'CONTROLS.json').write_text(json.dumps(result,indent=2)+'\n'); print(result); return
 if sys.argv[1] in ('export','pool'):
  raise SystemExit('Disabled: pre-freeze controls and independent physical verification incomplete')
 if sys.argv[1]=='export':
  manifest={x['path']:x for x in json.loads((PRODUCER/'GENERATED_MANIFEST.json').read_text())['files']}
  out={}
  for group,tags in [('miss',[289100001,289100003,289100005,289100007]),('dev',range(349200000,349200008)),('rung',range(349300000,349300008))]:
   for tag in tags:
    if group=='miss': stems=[f'miss{tag}_r{i}' for i in range(8)]; aggregate=None
    else:
     ap=f'generated/solver/{group}{tag}.output.json'; a=PRODUCER/ap; assert ap in manifest and sha(a)==manifest[ap]['sha256']; aggregate=json.loads(a.read_text()); stems=aggregate['replicate_stems']
    seeds=[]; sourcefiles=[]
    for stem in stems:
     path=f'generated/solver/{stem}.output.json'; f=PRODUCER/path
     if path not in manifest or not f.exists() or sha(f)!=manifest[path]['sha256']: raise ValueError('missing or altered '+path)
     obj=json.loads(f.read_text()); seeds.append({'stem':stem,'draws':obj['stats']['draws'],'classes':[{'plaintext':c['plaintext'],'source':c['source'],'class_mass':c['class_mass']} for c in obj['classes']],'accepted':obj.get('accepted'),'exact_reencryption':obj.get('exact_reencryption'),'seconds':obj.get('seconds')}); sourcefiles.append({'path':path,'sha256':sha(f),'bytes':f.stat().st_size})
    out[str(tag)]={'group':group,'seeds':seeds,'sourcefiles':sourcefiles,'aggregate': None if aggregate is None else {k:aggregate.get(k) for k in ['accepted','exact_reencryption','stopping_history','stability','seconds','replicate_stems']}}
  dest=HERE/'generated'/'export.json';dest.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))); print('exported',len(out),dest.stat().st_size,sha(dest));return
 if sys.argv[1]=='pool':
  data=json.loads((HERE/'generated'/'export.json').read_text()); out={}
  for tag,x in data.items():
   seeds=[readseed({'stats':{'draws':s['draws']},'classes':s['classes']}) for s in x['seeds']];out[tag]={'group':x['group'],'summary':summary(seeds),'aggregate':x['aggregate']}; print(tag, out[tag]['summary']['classes'],flush=True)
  dest=HERE/'generated'/'pool.json';dest.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('seal',sha(dest));return
if __name__=='__main__': main()
