"""Alternative exact finite per-letter-action encoding; explicit packet only."""
import argparse
import ctypes
import json
import os
from pathlib import Path
import sys
import time
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1];GEN=ROOT/'results/near_class_crib_feasibility_20261025/generated'
os.environ.update(TEMP=str(GEN/'tmp'),TMP=str(GEN/'tmp'))
sys.path.insert(0,str(GEN/'python'))
import z3

def awake():
    v=ctypes.c_ulonglong();assert ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(v));return v.value/1e7

def solve(packet,seconds,seed=1,incremental=True,oracle=None):
    start=time.perf_counter();abegin=awake();n=packet['n'];a=packet['a'];bits=(n-1).bit_length();sort=z3.BitVecSort(bits);val=lambda i:z3.BitVecVal(i,bits)
    s=z3.SolverFor('QF_UFBV');s.set(random_seed=seed)
    q=z3.Function('Q',sort,sort);f=[z3.Function('F'+str(b),sort,sort) for b in range(a)]
    r=[z3.BitVec('r'+str(b),bits) for b in range(a)];x=[z3.BitVec('x'+str(b),bits) for b in range(a)];y=[z3.BitVec('y'+str(b),bits) for b in range(a)]
    for v in r+x+y:s.add(z3.ULT(v,val(n)))
    s.add(z3.Distinct(r));s.add(z3.Distinct([q(val(i)) for i in range(n)]))
    for i in range(n):s.add(z3.ULT(q(val(i)),val(n)))
    for b in range(a):
        s.add(z3.ULE(x[b],y[b]),z3.Implies(x[b]==y[b],x[b]==0))
        for i in range(n):
            v=q(val(i));s.add(f[b](val(i))==z3.If(v==x[b],y[b],z3.If(v==y[b],x[b],v)))
        for c in range(a):s.add(q(r[b])!=r[c],f[b](r[b])!=r[c])
    if oracle:
        for label,vs in [('Q',[q(val(i)) for i in range(n)]),('read',r)]:
            if label in oracle:
                for v,w in zip(vs,oracle[label]):s.add(v==val(w))
        if 'transpositions' in oracle:
            for b,(u,v) in enumerate(oracle['transpositions']):
                if u<0:u=v=0
                s.add(x[b]==val(u),y[b]==val(v))
    prefixmap={():0};parents=[None];letters=[None];prefixnodes=[]
    for text in packet['known']:
        nodes=[];prefix=();node=0
        for b in text:
            nodes.append(node);new=prefix+(b,)
            if new not in prefixmap:prefixmap[new]=len(parents);parents.append(node);letters.append(b)
            node=prefixmap[new];prefix=new
        prefixnodes.append(nodes)
    tasks=sorted([(t,m,b,packet['ciphertext'][m][t],prefixnodes[m][t]) for m,p in enumerate(packet['known']) for t,b in enumerate(p)])
    cache={};equations=0;checks=[];last=None;status=z3.unknown;added=0
    def extract(model):
        get=lambda v:model.eval(v,model_completion=True).as_long();qq=[get(q(val(i))) for i in range(n)];ss=[0]*n
        for i,v in enumerate(qq):ss[v]=i
        ts=[]
        for u,v in zip(x,y):
            u,v=get(u),get(v);ts.append([-1,-1] if u==v else [u,v])
        return dict(S=ss,read=[get(v) for v in r],transpositions=ts)
    for j,(t,m,b,c,node) in enumerate(tasks):
        if awake()-abegin>=seconds:break
        cur=node;stack=[]
        while cur and (cur,c) not in cache:stack.append(cur);cur=parents[cur]
        expr=cache[(cur,c)] if cur else val(c)
        for cur in reversed(stack):
            v=z3.BitVec('p'+str(cur)+'_'+str(c),bits);s.add(v==f[letters[cur]](expr),z3.ULT(v,val(n)));equations+=1;cache[(cur,c)]=v;expr=v
        s.add(expr==r[b]);added+=1
        check=(j==len(tasks)-1) or (incremental and tasks[j+1][0]!=t)
        if check:
            remain=seconds-(awake()-abegin)
            if remain<=0:break
            s.set(timeout=max(1,int(remain*1000)));status=s.check();checks.append(dict(depth=t+1,known=added,status=str(status).upper(),awake_seconds=awake()-abegin))
            if status==z3.sat:last=extract(s.model())
            else:break
    complete=added==len(tasks) and status==z3.sat
    out=dict(mode='actions_incremental' if incremental else 'actions_batch',status='SAT' if complete else ('UNSAT' if status==z3.unsat else 'UNKNOWN'),awake_seconds=awake()-abegin,elapsed_seconds=time.perf_counter()-start,equations=equations,checks=checks,known_characters=sum(map(len,packet['known'])),budget_seconds=seconds)
    if complete:out['key']=last
    elif last:out.update(last_partial_key=last,last_partial_constraints=checks[-2] if status!=z3.sat and len(checks)>=2 else checks[-1])
    if status==z3.unknown:out['reason']=s.reason_unknown()
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('packet');p.add_argument('output');p.add_argument('--seconds',type=float,default=120);p.add_argument('--seed',type=int,default=1);p.add_argument('--batch',action='store_true');p.add_argument('--oracle');args=p.parse_args()
    if not ctypes.windll.kernel32.SetThreadExecutionState(0x80000001):raise OSError('wake')
    try:
        packet=json.loads(Path(args.packet).read_bytes());oracle=json.loads(Path(args.oracle).read_bytes()) if args.oracle else None;out=solve(packet,args.seconds,args.seed,not args.batch,oracle)
        with Path(args.output).open('x',encoding='utf8') as f:json.dump(out,f,separators=(',',':'))
        print(json.dumps({k:v for k,v in out.items() if k not in ['key','last_partial_key']}),flush=True)
    finally:ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
