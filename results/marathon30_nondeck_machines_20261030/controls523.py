"""Serial exact controls and independent 83x83 forecast reconstruction."""
from common523 import *
from design523 import IDS,prototype,seed
from second523 import codec
import collections,itertools,random,subprocess
def words(A,depth):
    def visit(w,d):
        yield w
        if d:
            for a in range(A):yield from visit(w+[a],d-1)
    yield from visit([],depth)
def encoders():
    clock('stage2_before');checkseal('STAGE1_FREEZE.json');specs=[];algebra=0;cov=0;nodouble=0
    for name in IDS:
        for N in (7,8,9):
            k=prototype(name,2,N);k['D']=list(range(N))
            specs.append(dict(tag=f'{name}_N{N}',key=k,starts=[list(s) for s in itertools.product(*(range(g['n']) for g in k['voices']))],depth=8))
    ks=json.loads((D/'PROTOTYPES.json').read_text())['prototypes'];seen=set()
    for k in ks:
        k['D']=list(range(83));specs.append(dict(tag=f"{k['id']}_A{k['A']}_native",key=k,starts=[k['initial']],depth=3))
        for g in k['voices']:
            if g['kind'] in seen:continue
            seen.add(g['kind']);M=g['mul'];n=g['n'];inv=g['inv']
            for a,b,c in itertools.product(range(n),repeat=3):assert M[M[a][b]][c]==M[a][M[b][c]];algebra+=1
            for p,q,h in itertools.product(range(n),repeat=3):assert M[M[q][h]][inv[M[p][h]]]==M[q][inv[p]];cov+=1
        for a,b in itertools.product(range(k['A']),repeat=2):assert k['actions'][a][k['read_global'][b]]!=k['read_global'][a];nodouble+=1
    save('generated/control_specs.json',specs)
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'machines523.cjs'),str(G/'control_specs.json'),str(G/'native_control_hashes.json')],check=True,env=env(),cwd=ROOT,timeout=clock('stage2_native_encoder_before'))
    native=json.loads((G/'native_control_hashes.json').read_text());out=[]
    for q,ref in zip(specs,native):
        h=hashlib.sha256();calls=chars=0
        for start in q['starts']:
            for w in words(q['key']['A'],q['depth']):
                z=codec(q['key'],w,start=start);h.update((json.dumps(z,separators=(',',':'))+'\n').encode());calls+=1;chars+=len(w)
        got=dict(tag=q['tag'],calls=calls,characters=chars,sha256=h.hexdigest());assert got==ref,(got,ref);out.append(got)
    save('ENCODER_CONTROLS.json',dict(status='PASS',spec_pin=pin(G/'control_specs.json'),native_pin=pin(G/'native_control_hashes.json'),cases=out,calls=sum(x['calls'] for x in out),characters=sum(x['characters'] for x in out),native_group_associativity_triples=algebra,all_component_pair_update_covariance_checks=cov,no_double_input_pairs=nodouble,toy_scope='All initial tuples and every binary word length0..8 on N7/8/9 cyclic-voice scalings; native nonabelian group tables independently exhausted and every plaintext word length0..3 at A27/A30. Tiny scalings are not native S4/H27.'))
    clock('stage2_encoders_checkpoint')
def float_predictions():
    clock('stage2_moment_crosscheck_before');import numpy as np
    ks=json.loads((D/'PROTOTYPES.json').read_text())['prototypes'];pred=json.loads((D/'PREDICTIONS.json').read_text());laws=json.loads((D/'SOURCE_LAWS.json').read_text())['books'];results=[]
    for k in ks:
        U=np.asarray(k['actions'],int);r=np.asarray(k['read_global'],int)
        for b in laws:
            if b['A']!=k['A']:continue
            pi=np.asarray(b['counts'],float)/b['total'];q=float(pi@pi);M=np.zeros((83,83))
            for p,u in zip(pi,U):M[np.arange(83),u]+=p
            def common(H,square=False):
                out=np.zeros_like(H)
                for p,u in zip(pi,U):out+=(p*p if square else p)*H[np.ix_(u,u)]
                return out
            def diff(H):return (M@H@M.T-common(H,True))/(1-q)
            def reward(H,different=False):
                V=H[np.ix_(r,r)];same=float(pi@np.diag(V))
                return float((pi@V@pi-np.dot(pi*pi,np.diag(V)))/(1-q)) if different else same
            ph=np.asarray(b['histogram'],float)/b['K_total'];v=diff(np.eye(83));s=ph[1]*v;tail=1-ph[1];values=[]
            for ell in range(1,65):
                values.append(reward(s)+tail*reward(v,True));v=diff(v);s=common(s)+ph[ell+1]*v;tail-=ph[ell+1]
            ref=next(x for x in pred['rows'] if x['id']==k['id']);ref=next(x for x in ref['books'] if x['book']==b['book']);err=max(abs(a-b) for a,b in zip(values,ref['lag_float']));assert err<5e-11,(k['id'],b['book'],err)
            results.append(dict(id=k['id'],book=b['book'],max_absolute_error=err,lags=64))
    save('MOMENT_CROSSCHECK.json',dict(status='PASS',method='Separate N83 squared-position moment transfer with Float64 vs integer/Fraction relative-group forecast; all64 lags in every book/arm.',comparisons=results,max_absolute_error=max(x['max_absolute_error'] for x in results)))
    clock('stage2_moment_crosscheck_checkpoint')
def rejected():
    clock('stage2_rejected_covariance_before');ids=['DICE_NEIGHBOR','DICE_ECHO','CUE_ODOM','CUE_ROLL','LOCK_RESERVOIR','LOCK_ROUTE','CREST_SUM','CREST_LATCH'];rows=[]
    for name in ids:
      for N,A in ((7,2),(8,2),(9,2),(83,27),(83,30)):
        r=random.Random(seed('rejected',name,N,A));P=[r.sample(range(N),N) for _ in range(3)];tables={}
        def hole(raw,last):
            bank=[]
            for c in raw:
                c%=N
                if c==last or c in bank:c=next(v for v in range(N) if v!=last and v not in bank and v not in [z%N for z in raw]) if len(set(raw)|{last})<N else next(v for v in range(N) if v!=last and v not in bank)
                bank.append(c)
            return bank
        def row(u,v):
            if (u,v) not in tables:
                rr=random.Random(seed('row',name,N,A,u,v));tables[u,v]=rr.sample([x for x in range(N) if x!=v],A)
            return tables[u,v]
        if name=='DICE_ECHO':initial=(0,1)
        elif name=='CUE_ROLL':initial=(0,-1)
        elif name in ('CREST_SUM','LOCK_ROUTE'):initial=(0,0,-1)
        elif name=='CUE_ODOM':initial=(0,0,0,-1)
        else:initial=(0,0,0,0,-1)
        def tick(s,a):
            last=s[-1]
            if name=='DICE_ECHO':c=row(*s)[a];return (s[1],c),c
            if name=='CUE_ROLL':c=hole(P[s[0]][:A],last)[a];return ((s[0]+a+1)%3,c),c
            if name=='CREST_SUM':
                u,v,_=s;c=hole([u+v+2*b for b in range(A)],last)[a];return ((u+a+1)%N,(2*v+a+1)%N,c),c
            if name=='LOCK_ROUTE':
                m=N//2;n=N-m;u,v,_=s;raw=[(u+(b//2))%m if (b+u%2)%2==0 else m+(v+b//2)%n for b in range(A)];c=hole(raw,last)[a];return ((u+a+1)%m,(v+a+1)%n,c),c
            if name=='CUE_ODOM':
                z=list(s[:-1]);mods=(7,11,13);c=hole([sum(w*x for w,x in zip((1,7,77),z))+2*b for b in range(A)],last)[a];j=a%3;z[j]+=1+a//3
                if z[j]>=mods[j]:z[(j+1)%3]=(z[(j+1)%3]+1)%mods[(j+1)%3]
                z[j]%=mods[j];return (*z,c),c
            z=list(s[:-1])
            if name=='CREST_LATCH':
                shift=sum((j+1)*v for j,v in enumerate(z));c=hole([shift+b for b in range(A)],last)[a];return (*z[1:],c,c),c
            shift=sum((8 if name=='DICE_NEIGHBOR' else 5)**j*v for j,v in enumerate(z));c=hole([shift+(2*b if name=='DICE_NEIGHBOR' else b) for b in range(A)],last)[a]
            j=a%4
            if name=='LOCK_RESERVOIR':z[j]=(z[j]+z[(j+1)%4]+1+a//4)%5
            else:
                def dm(x,y):return ((x//4)^(y//4))*4+((x%4)+(-1)**(x//4)*(y%4))%4
                z[j]=dm(dm(z[j],z[(j+1)%4]),1+a%7)
            return (*z,c),c
        def follow(w):
            s=initial
            for a in w:s,_=tick(s,a)
            return s
        result=None
        histories=[(0,),(1,),(0,0),(0,1),(1,0),(1,1)]
        pairs=iter(itertools.combinations(histories,2));all_pairs_checked=0;expanded=False;exhaustive_states=None
        while True:
            try:left,right=next(pairs)
            except StopIteration:
                if expanded:
                    result=dict(id=name,N=N,A=A,status='COVARIANT_DEGENERATE_SCALE',reachable_states=exhaustive_states,ordered_state_pairs_checked=all_pairs_checked*2);break
                # A tiny scaling can be covariant even if the native rule is not.
                # Exhaust its complete reachable-state graph instead of assuming
                # every projected N7..9 law must inherit the native failure.
                reachable={initial:()};queue=collections.deque([initial])
                while queue:
                    st=queue.popleft()
                    for a in range(A):
                        ns,_=tick(st,a)
                        if ns not in reachable:reachable[ns]=reachable[st]+(a,);queue.append(ns)
                    assert len(reachable)<200000,'explicit reachable-state cap'
                histories=list(reachable.values());exhaustive_states=len(histories);pairs=iter(itertools.combinations(histories,2));expanded=True;continue
            all_pairs_checked+=1
            todo=collections.deque([(follow(left),follow(right),())]);seen=set();forward={};backward={};witness=None
            while todo:
                p,q,path=todo.popleft()
                if (p,q) in seen:continue
                seen.add((p,q))
                for a in range(A):
                    pp,x=tick(p,a);qq,y=tick(q,a);w=path+(a,)
                    if x in forward and forward[x][0]!=y:witness=dict(kind='one source label has two images',first=forward[x],second=[y,list(w)],source_label=x);break
                    if y in backward and backward[y][0]!=x:witness=dict(kind='two source labels have one image',first=backward[y],second=[x,list(w)],target_label=y);break
                    forward[x]=(y,list(w));backward[y]=(x,list(w));todo.append((pp,qq,w))
                if witness:break
                assert len(seen)<200000,'finite check budget needs explicit status'
            if witness:result=dict(id=name,N=N,A=A,status='NONCOVARIANT_WITNESS',left_history=left,right_history=right,visited_product_states=len(seen),witness=witness);break
        assert result
        if N==83:assert result['status']=='NONCOVARIANT_WITNESS',(name,A,'native eligibility needs a new task; no promotion')
        rows.append(result)
    save('REJECTED_COVARIANCE.json',dict(status='PASS_EXPECTED_REJECTIONS',rows=rows,method='Finite continuation product-tree traversal; conflicting image/preimage is a complete counterexample to one fixed relabelling. If the initial six-history grid has no conflict, exhaust all reachable state pairs and their continuation products; a degenerate tiny law can pass. Native failures, not tiny failures, establish rejection.',parameters='All eight catalogue laws as written, N replaces83, A2 for N7..9 and native A27/30 for N83, same native counter moduli; D identity, seed SHA256([523000000,rejected,id,N,A]); table rows use SHA256([523000000,row,id,N,A,u,v]). Four D4 orientations retain8 states at toy N; no claim all machines have exactly N internal states.'))
    clock('stage2_rejected_covariance_checkpoint')
if __name__=='__main__':{'encoders':encoders,'moments':float_predictions,'rejected':rejected}[__import__('sys').argv[1]]()
