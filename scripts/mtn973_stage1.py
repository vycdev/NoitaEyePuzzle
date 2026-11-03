from mtn973_common import *
from mtn973_native import Engine
from mtn973_ties import T,discover
from mtn973_source import packet
from mtn973_reference import encrypt,decode
from mtn973_independent import independent_blocks
OLD=ROOT/'results/free_naming_crib_972_20261103'
def build():
 for src,out in [('mtn973_engine.cpp','engine.dylib'),('mtn973_detect.cpp','detect.dylib')]:subprocess.run(['clang++','-std=c++17','-O3','-dynamiclib',str(ROOT/'scripts'/src),'-o',str(G/out)],check=True)

def retention():
 freeze=dict(before_generation=True,seeds=[973010000+i for i in range(8)],cells=[dict(rule=RULES[i%6],A=27 if i%2==0 else 30,book=[4980,78699,2917,79313][i%4])for i in range(8)],margins=[0,3,6],trim='m removed from both ends; every reported detector hit used; no truth-selected hits',selection='smallest m with 100% equality on all8 plants; otherwise6 TIES_IMPURE')
 write(R/'RETENTION_FREEZE.json',freeze);rows=[]
 for i,cell in enumerate(freeze['cells']):
  seed=freeze['seeds'][i];A=cell['A'];rule=cell['rule'];s=packet('A'+str(A),cell['book'],seed);rng=random.Random(seed+1000);w=[rng.randrange(A)for _ in range(6)];q=list(range(83));rng.shuffle(q);ct=encrypt(s['plaintext'],w,q,rule,A);hits=discover(ct);assert hits==independent_blocks(ct),'FAILED_CONTROL_DETECTOR';flat=flatten(s['plaintext']);ms=[]
  for m in freeze['margins']:
   t=T(ct,m);true=sum(flat[a]==flat[b]for a,b in t['pairs']);ms.append(dict(m=m,pairs=len(t['pairs']),true=true,purity=true/len(t['pairs'])if t['pairs']else None,false_pairs=[p for p in t['pairs']if flat[p[0]]!=flat[p[1]]],positions=t['positions']))
  rows.append(dict(seed=seed,**cell,passages=len(hits),margins=ms));write(G/f'controls/retention{i}.json',dict(ciphertext=ct,source=s,word=w,q=q,hits=hits));clock('stage1_retention_plant_checkpoint',plant=i,passages=len(hits),margins=ms)
 good=[m for m in freeze['margins']if all(next(v for v in row['margins']if v['m']==m)['pairs']>0 and next(v for v in row['margins']if v['m']==m)['true']==next(v for v in row['margins']if v['m']==m)['pairs']for row in rows)];m=min(good)if good else 6
 write(R/'RETENTION.json',dict(rows=rows));write(R/'TIE_FREEZE.json',dict(m=m,label='TIES_PURE_8'if good else'TIES_IMPURE',rule=freeze['trim'],detector=sha(ROOT/'scripts/mtn973_detect.cpp'),independent_detector=sha(ROOT/'scripts/mtn973_independent.py'),before_pilot=True,retention_only_not_universal=True));return m

def sig(h):return(tuple(h['word']),tuple(h['q']),tuple(tuple(v)for v in h['plaintext']))
def controls():
 eng=Engine();rr=random.Random(973020000);rows=[];faults=[]
 for rule in RULES:
  for A,N in [(3,11),(4,13)]:
   w=[rr.randrange(2)for _ in range(6)];q=list(range(N));rr.shuffle(q);pt=[[rr.randrange(A)for _ in range(9)],[rr.randrange(A)for _ in range(8)]];pt[1][4:7]=pt[0][2:5];ct=encrypt(pt,w,q,rule,A,N);sel=rr.sample(range(N),3);sites=[q[c]for c in sel];allow=[[int(p==q[c]or(c in sel and p in sites))for p in range(N)]for c in range(N)];true=[[2,13],[3,14],[4,15]];false=[[2,next(9+j for j,a in enumerate(pt[1])if a!=pt[0][2])]]
   for kind,ties in [('true',true),('false',false)]:
    for covered in [False,True]:
     crib=[row[:6]for row in pt]if covered else[[],[]];expected=set();trials=0
     for word in itertools.product(range(2),repeat=6):
      for perm in itertools.permutations(sites):
       qq=q[:]
       for c,p in zip(sel,perm):qq[c]=p
       text=decode(ct,word,qq,rule,A,N);trials+=1
       if text is None:continue
       flat=flatten(text)
       if all(row[:len(pr)]==pr for row,pr in zip(text,crib))and all(flat[a]==flat[b]for a,b in ties):expected.add((word,tuple(qq),tuple(map(tuple,text))))
     z=eng.run(ct,rule,A,crib,cap=20,maxhits=0,N=N,domain=2,allowed=allow,canonical=False,ties=ties);got=set(map(sig,z['hits']));assert z['exhaustive']and got==expected,('FAILED_CONTROL_SETS',rule,A,kind,covered,len(got),len(expected));planted=(tuple(w),tuple(q),tuple(map(tuple,pt)));assert(planted in got)==(kind=='true')
     for h in z['hits']:assert encrypt(h['plaintext'],h['word'],h['q'],rule,A,N)==ct
     row=dict(rule=rule,A=A,N=N,kind=kind,covered=covered,trials=trials,keys=len(got),nodes=z['stats']['nodes'],true_retained=planted in got);rows.append(row);write(G/f'controls/{rule}_{A}_{kind}_{covered}.json',dict(row=row,ciphertext=ct,crib=crib,ties=ties,allowed=allow,result=z,expected=[list(x)for x in sorted(expected)]))
  clock('stage1_tiny_checkpoint',rule=rule,cases=len(rows))
 # Three independent injected contradictions with exact supplied components.
 for i in range(3):
  fixed=[[int(p==q[c])for p in range(N)]for c in range(N)];bad=[r[:]for r in ct];crib=[r[:]for r in pt];ties=true
  if i==0:ties=false;name='false tied plaintext equality with full crib'
  elif i==1:bad[0][1]=bad[0][0];name='adjacent repeated output'
  else:fixed[ct[0][0]]=[0]*N;name='empty required naming domain'
  z=eng.run(bad,rule,A,crib,cap=10,maxhits=0,N=N,domain=2,allowed=fixed,canonical=False,ties=ties);assert z['status']=='EMPTY',('FAILED_CONTROL_FAULT',name);faults.append(dict(fault=name,caught=True))
 write(R/'CONTROLS.json',dict(label='ENGINE_SOUND',rows=rows,exact_sets=len(rows),trials=sum(r['trials']for r in rows),faults=faults))

def replay():
 eng=Engine();rows=[]
 # Four H2/H3 plants are exhaustive empty at1x and exact legal at2x in972.
 for rule,A,pi in [('H2',27,0),('H2',30,1),('H3',27,0),('H3',30,1)]:
  ident=f'{rule}_A{A}_{pi}';ct=read(OLD/f'generated/inputs/{ident}.json')['ciphertext'];pt=read(OLD/f'generated/answers/{ident}.json')['source']['plaintext']
  for name,m in [('1x',1),('2x',2)]:
   crib=[r[:int(n*m)]for r,n in zip(pt,OPEN)];old=read(OLD/f'generated/outputs/{ident}_{name}.json');z=eng.run(ct,rule,A,crib,cap=30,maxnodes=200000000,maxhits=16);assert z['status']==old['status']and list(map(sig,z['hits']))==list(map(sig,old['hits'])),('FAILED_CONTROL_REPLAY',ident,name,z['status'],old['status']);assert not z['exhaustive']or z['stats']==old['stats'],'FAILED_CONTROL_NODE_REPLAY';rows.append(dict(plant=ident,rung=name,status=z['status'],nodes=z['stats']['nodes'],witnesses=len(z['hits']),same_ordered_witnesses=True,same_stats=z['stats']==old['stats']));write(G/f'controls/replay_{ident}_{name}.json',z);clock('stage1_replay_checkpoint',plant=ident,rung=name,status=z['status'])
 write(R/'REPLAY.json',dict(label='PASS',plants=4,calls=rows))
if __name__=='__main__':
 stage('stage0_pins',lambda:None)
 stage('stage1_build',build);stage('stage1_retention',retention);stage('stage1_controls',controls);stage('stage1_untied_replay',replay)
 clock('stage1_complete')
