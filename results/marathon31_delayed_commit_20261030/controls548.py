"""Finite exhaustive controls, analytic clock crosscheck, and physical fixtures."""
from common548 import *
from design548 import IDS,prototype
from second548 import codec
import itertools,subprocess,math
def words(A,depth):
    yield []
    if depth:
        for a in range(A):
            for w in words(A,depth-1):yield [a]+w
def tick(k,s,a):
    deck,q=s;m=k['N']//2;off=sum(x+1 for x in q if x>=0)%m if k['pipeline'] else 0
    c=deck[2*((a+off)%m)];old=q[0];U=k['S'] if old<0 else k['actions'][old]
    return ([deck[i] for i in U],q[1:]+[a]),c
def follow(k,state,w):
    for a in w:state,_=tick(k,state,a)
    return state
def encoders():
    clock('stage2_controls_before');checkseal('STAGE1_FREEZE.json');specs=[];cov=zero=refuted=settle=nodouble=0
    for name in IDS:
      for N in (7,8,9):
        k=prototype(name,2,N);queues=list(itertools.product((-1,0,1),repeat=k['d']))
        for j,q in enumerate(queues):specs.append(dict(tag=f'{name}_N{N}_q{j}',key=k,start=dict(D=list(range(N)),q=list(q)),depth=8))
        for prefix in itertools.product(range(2),repeat=k['d']):
            reference=follow(k,(list(range(N)),[-1]*k['d']),prefix)
            for q in queues:
                other=follow(k,([(i+2)%N for i in range(N)],list(q)),prefix);assert other[1]==reference[1]==list(prefix);settle+=1
                inv=[0]*N
                for i,label in enumerate(reference[0]):inv[label]=i
                sigma=[other[0][inv[label]] for label in range(N)]
                for a in range(2):
                    p,x=tick(k,reference,a);r,y=tick(k,other,a)
                    assert y==sigma[x] and r[0]==[sigma[v] for v in p[0]] and r[1]==p[1];cov+=1
        for a,b in ((0,1),(1,0)):
          for suffix in itertools.product(range(2),repeat=k['d']):
            p=(list(range(N)),[-1]*k['d']);q=(list(range(N)),[-1]*k['d']);p,_=tick(k,p,a);q,_=tick(k,q,b)
            for c in suffix:
                p,x=tick(k,p,c);q,y=tick(k,q,c)
                assert (x!=y) if k['pipeline'] else (x==y)
                if k['pipeline']:zero+=1
                else:refuted+=1
        # Any pending input maps every possible reader to the opposite rail.
        for U in [k['S']]+k['actions']:
          for r in range(0,2*(N//2),2):
            for s in range(0,2*(N//2),2):assert U[s]!=r;nodouble+=1
    save('generated/control_specs.json',specs)
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'machines548.cjs'),str(G/'control_specs.json'),str(G/'native_controls.json')],check=True,env=env(),timeout=clock('stage2_native_encoder_before'))
    native=json.loads((G/'native_controls.json').read_text());calls=chars=0;hashes=[]
    for i,(s,ref) in enumerate(zip(specs,native)):
        h=hashlib.sha256();cc=zz=0
        for w in words(2,s['depth']):
            value=codec(s['key'],w,start=s['start']);h.update((json.dumps(value,separators=(',',':'))+'\n').encode());cc+=1;zz+=len(w)
        got=dict(tag=s['tag'],calls=cc,characters=zz,sha256=h.hexdigest());assert got==ref,(got,ref)
        hashes.append(got);calls+=cc;chars+=zz
        if (i+1)%500==0:clock('stage2_python_controls_'+str(i+1))
    save('generated/second_controls.json',hashes)
    save('ENCODER_CONTROLS.json',dict(status='PASS',specs=len(specs),calls=calls,characters=chars,queue_settling_cases=settle,fixed_relabelling_transition_checks=cov,PIPE_isolated_fork_zero_ticks=zero,WB_isolated_fork_ONE_ticks=refuted,universal_no_double_site_pairs=nodouble,scope='N7/8/9,A2: every pending queue over{-1,0,1}, every binary word length0..8; identity deck. Both implementations are exactly equivariant under arbitrary initial output relabelling, extending agreement to all N! initial decks. All common d-letter continuations from every pending queue, every subsequent letter, and all pending-action/reader pairs. Native83 supplied-key checks run on physical fixture and every pilot/main packet.',files=[pin(G/x) for x in ('control_specs.json','native_controls.json','second_controls.json')]))
    clock('stage2_encoder_checkpoint')
def moments():
    clock('stage2_moments_before');import numpy as np
    from predict548 import operators,curve
    laws=json.loads((D/'SOURCE_LAWS.json').read_text())['books'];errors=[]
    for d in (1,2,3,4,6):
      for b in laws:
        k=prototype('WB'+str(d),b['A']);pi=np.asarray(b['counts'],float)/sum(b['counts']);C,B,R=operators(k,pi);ph=np.asarray(b['histogram'],float)/sum(b['histogram']);ref=curve(k,b['counts'],b['histogram']);v=[]
        # Independent fixed-K decomposition; state clock advances before rewards.
        for t in range(1,65):
            n=max(0,t-d);H=np.eye(83)
            for _ in range(n):H=B(H)
            v.append((1-sum(ph[1:t+1]))*R(H,True)+sum(ph[n+1:t+1])*R(H))
        H=np.eye(83)
        for K in range(1,65-d+1):
            H=B(H);F=H.copy()
            for n in range(K,65-d):
                v[n+d-1]+=ph[K]*R(F);F=C(F)
        err=max(abs(a-b) for a,b in zip(ref,v));assert err<2e-11,(d,b['book'],err);errors.append(err)
    # Exact rational physical paths vs optimized moments on nonuniform tiny laws.
    from fractions import Fraction as F
    toy=[]
    for N in (7,8,9):
      for d in (1,2,3):
        k=prototype('WB'+str(d),2,N);pi=[F(1,3),F(2,3)];hist=[0,F(1,4),F(1,2),0,F(1,4)];exact=[F(0)]*5
        unequal=[(0,1,F(1,2)),(1,0,F(1,2))]
        for K in (1,2,4):
            states={(tuple(range(N)),tuple([-1]*d),tuple(range(N)),tuple([-1]*d)):hist[K]}
            for t in range(6):
                out={}
                choices=unequal if t<K else [(a,a,p) for a,p in enumerate(pi)]
                for (L,lq,R,rq),w in states.items():
                  for a,b,p in choices:
                    l,x=tick(k,(list(L),list(lq)),a);r,y=tick(k,(list(R),list(rq)),b)
                    if t and x==y:exact[t-1]+=w*p
                    st=(tuple(l[0]),tuple(l[1]),tuple(r[0]),tuple(r[1]));out[st]=out.get(st,F(0))+w*p
                states=out
        ref=curve(k,[1,2],hist+[0]*8,T=5);err=max(abs(float(a)-b) for a,b in zip(exact,ref));assert err<2e-12
        toy.append(dict(N=N,d=d,exact=[str(x) for x in exact],max_error=err))
    save('MOMENT_CROSSCHECK.json',dict(status='PASS',fullsize_fixed_K_comparisons=45*64,max_absolute_error=max(errors),exact_rational_toys=toy))
    clock('stage2_moments_checkpoint')
if __name__=='__main__':{'encoders':encoders,'moments':moments}[__import__('sys').argv[1]]()
