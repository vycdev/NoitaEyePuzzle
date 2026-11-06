"""Naming-independent exact deck-pair decision; a cap never excludes a puzzle."""
from rj1130_models import *
ACTIVE=[m for m in MODELS if m!='PREFIX_FOLD']
def solve(m,k,n=83,A=27,mask=MASK[24:],strict=True,cap=25,label=None):
    text=f'{n} {A} {len(mask)} {int(strict)} {cap}\n'+' '.join(str(int(x))for x in mask)+'\n'+'\n'.join(' '.join(map(str,u))for u in actions(m,k,n,A))+'\n'
    label=label or f'{m}_{k}_{int(strict)}';ip=G/f'inputs/rejoin_{label}.txt';op=G/f'outputs/rejoin_{label}.json';ip.write_text(text)
    t=time.monotonic()
    try:
        with op.open('w')as f:subprocess.run([str(G/'rejoin')],input=text,text=True,stdout=f,timeout=cap+5,check=True)
        o=read(op)
    except subprocess.TimeoutExpired:o=dict(status='CAPPED',method='own_child_watchdog',seconds=time.monotonic()-t);write(op,o)
    o['input']=pin(ip);o['output']=pin(op)
    if o['status']=='FEASIBLE':
        pt=o['plaintext'];ct=encode(m,[k,1,0],pt,n,A)
        assert all((a==b)==eq for a,b,eq in zip(*ct,mask))
        assert all((a==b)if eq else (a!=b if strict else True)for a,b,eq in zip(*pt,mask))
        # Replay through the original1126 function, extracted without top-level writes.
        ns=dict(actions=actions);defs(ROOT/'scripts/m93_1126_models.py',{'encode'},ns)
        assert ns['encode'](m,[k,1,0],pt,n,A)==ct
        if n==83 and len(mask)==25:
            full=[[0]*24+r for r in pt];fc=encode(m,[k,1,0],full)
            assert [a==b for a,b in zip(*fc)]==MASK
            o['first49_plaintext']=full
        o['witness_independently_rechecked']=True
    return o

def exhaustive(m,k,n,A,mask,strict):
    # Independent literal PUSH positions, complete state sets after each clock.
    push=[]
    for u in actions(m,k,n,A):
        p=[0]*n
        for dst,src in enumerate(u):p[src]=dst
        push.append(p)
    states={(tuple(range(n)),tuple(range(n)))};sizes=[]
    for eq in mask:
        nxt=set()
        for d,e in states:
            for a in range(A):
                for b in range(A):
                    if eq and a!=b or not eq and strict and a==b:continue
                    g=d.index(a);h=e.index(b)
                    if (g==h)!=eq:continue
                    nxt.add((tuple(push[a][p]for p in d),tuple(push[b][p]for p in e)))
        states=nxt;sizes.append(len(states))
    return bool(states),sizes

def main():
    clock('stage1_before');subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/rj1130_rejoin.cpp'),'-o',str(G/'rejoin')],check=True)
    controls=[]
    for i,m in enumerate(ACTIVE[:6]):
        for strict in [True,False]:
            mask=[False,False,True,True,False,True]
            expected,sizes=exhaustive(m,i%4,5,2,mask,strict);o=solve(m,i%4,5,2,mask,strict,10,f'reduced_{i}_{strict}')
            assert o['status']in ['FEASIBLE','EXHAUSTED']and(o['status']=='FEASIBLE')==expected
            controls.append(dict(model=m,n=5,A=2,strict=strict,expected=expected,states=sizes,status=o['status']))
    # Two supplied feasible witnesses, and two incompatible equal/unequal reader facts.
    # Identity decks cannot emit equal origins at two different readers at clock0.
    planted=[];faults=[]
    for k in [0,1]:
        o=solve('STABLE_EXTRACT',k,83,27,MASK[24:],True,10,f'planted_{k}');assert o['status']=='FEASIBLE';planted.append(o)
        # Reduced A1: unequal emissions at reset are impossible, exhaustive proves it.
        ex,sz=exhaustive('EUCLID_SPLICE',k,3,1,[False],False);o=solve('EUCLID_SPLICE',k,3,1,[False],False,10,f'fault_{k}');assert not ex and o['status']=='EXHAUSTED'
        faults.append(dict(premise='Identical reset decks, one reader; first emissions must be equal.',n=3,A=1,k=k,status='INFEASIBLE',independent_state_sizes=sz,result=o))
    write(R/'REJOIN_CONTROLS1130.json',dict(status='PASS',reduced=controls,planted=planted,proven_faults=faults))
    rows=[]
    for m in ACTIVE:
        for k in range(4):
            clock('rejoin_before',model=m,mechanical=k)
            strong=solve(m,k,cap=25)
            if strong['status']=='FEASIBLE':weak=dict(status='FEASIBLE',implied_by_strong=True,first49_plaintext=strong['first49_plaintext'])
            else:weak=solve(m,k,strict=False,cap=10)
            # EXHAUSTED only promotes after independent exhaustive replay.
            for o,strict in [(strong,True),(weak,False)]:
                if o['status']=='EXHAUSTED':
                    ex,sz=exhaustive(m,k,83,27,MASK[24:],strict);assert not ex;o['status']='INFEASIBLE';o['certificate']=dict(independent_layer_counts=sz)
            rows.append(dict(model=m,mechanical=k,strong=strong,weak=weak));write(R/'REJOIN1130.json',dict(status='RUNNING',rows=rows,prefix_cancellation='Common24letter action is a bijection of origin names; cancel it exactly, then solve remaining25clocks.',budget='25s strong,10s weak unless strong witness already proves weak'))
    o=read(R/'REJOIN1130.json');o['status']='COMPLETE';write(R/'REJOIN1130.json',o)
    clock('stage1_complete');checkpoint('stage1 exact rejoin decisions and independent reduced checks')
if __name__=='__main__':main()
