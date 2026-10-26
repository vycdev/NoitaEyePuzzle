"""Exact finite permutation constraints. Reads only the explicit synthetic packet.

Gauge: initial deck is identity in observed-card coordinates. Q=S^-1.
For a card at x, the update for letter a is T_a(Q(x)). No repairs.
"""
import argparse
import ctypes
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
GEN=ROOT/'results/near_class_crib_feasibility_20261025/generated'
os.environ.update(TEMP=str(GEN/'tmp'),TMP=str(GEN/'tmp'),PIP_CACHE_DIR=str(GEN/'pip-cache'))
sys.dont_write_bytecode=True
sys.path.insert(0,str(GEN/'python'))
import z3

def solve_cp(packet,seconds,seed=1,oracle=None):
    sys.path.insert(0,str(GEN/'python-cp'))
    from ortools.sat.python import cp_model
    begin=time.perf_counter();abegin=awake();n=packet['n'];a=packet['a']
    m=cp_model.CpModel();new=lambda name:m.new_int_var(0,n-1,name)
    q=[new('q'+str(i)) for i in range(n)];r=[new('r'+str(i)) for i in range(a)]
    x=[new('x'+str(i)) for i in range(a)];y=[new('y'+str(i)) for i in range(a)]
    m.add_all_different(q);m.add_all_different(r)
    def apply(b,v,name):
        z=new(name);u=new(name+'q');m.add_element(v,q,u)
        eqx=m.new_bool_var(name+'x');eqy=m.new_bool_var(name+'y')
        m.add(u==x[b]).only_enforce_if(eqx);m.add(u!=x[b]).only_enforce_if(eqx.Not())
        m.add(u==y[b]).only_enforce_if(eqy);m.add(u!=y[b]).only_enforce_if(eqy.Not())
        m.add(z==y[b]).only_enforce_if(eqx);m.add(z==x[b]).only_enforce_if([eqx.Not(),eqy])
        m.add(z==u).only_enforce_if([eqx.Not(),eqy.Not()]);return z
    for b in range(a):
        m.add(x[b]<=y[b]);eq=m.new_bool_var('identity'+str(b))
        m.add(x[b]==y[b]).only_enforce_if(eq);m.add(x[b]!=y[b]).only_enforce_if(eq.Not());m.add(x[b]==0).only_enforce_if(eq)
        qr=new('qr'+str(b));m.add_element(r[b],q,qr);tr=apply(b,r[b],'tr'+str(b))
        for c in range(a):m.add(qr!=r[c]);m.add(tr!=r[c])
    if oracle:
        for label,vs in [('Q',q),('read',r)]:
            if label in oracle:
                for v,value in zip(vs,oracle[label]):m.add(v==value)
        if 'transpositions' in oracle:
            for i,(u,v) in enumerate(oracle['transpositions']):
                if u<0:u=v=0
                m.add(x[i]==u);m.add(y[i]==v)
    cache={};prefixes={():0};parents=[None];letters=[None];equations=0
    for text,cipher in zip(packet['known'],packet['ciphertext']):
        prefix=();node=0
        for b,c in zip(text,cipher):
            if awake()-abegin>=seconds:return dict(status='UNKNOWN',reason='construction budget',mode='cp',awake_seconds=awake()-abegin,equations=equations)
            stack=[];cur=node
            while cur and (cur,c) not in cache:stack.append(cur);cur=parents[cur]
            expr=cache[(cur,c)] if cur else c
            for cur in reversed(stack):
                expr=apply(letters[cur],expr,'p'+str(cur)+'_'+str(c));cache[(cur,c)]=expr;equations+=1
            m.add(expr==r[b]);nextprefix=prefix+(b,)
            if nextprefix not in prefixes:prefixes[nextprefix]=len(parents);parents.append(node);letters.append(b)
            node=prefixes[nextprefix];prefix=nextprefix
    build=time.perf_counter()-begin;s=cp_model.CpSolver();s.parameters.max_time_in_seconds=max(.001,seconds-(awake()-abegin));s.parameters.num_search_workers=2;s.parameters.random_seed=seed;s.parameters.max_memory_in_mb=2048
    status=s.solve(m);out=dict(mode='cp',status=s.status_name(status),build_seconds=build,equations=equations,known_characters=sum(map(len,packet['known'])),budget_seconds=seconds,awake_seconds=awake()-abegin,elapsed_seconds=time.perf_counter()-begin,statistics=s.response_stats())
    if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
        qq=[s.value(v) for v in q];ss=[0]*n
        for i,v in enumerate(qq):ss[v]=i
        ts=[[s.value(u),s.value(v)] if s.value(u)!=s.value(v) else [-1,-1] for u,v in zip(x,y)]
        out.update(status='SAT',key=dict(S=ss,read=[s.value(v) for v in r],transpositions=ts))
    elif status==cp_model.INFEASIBLE:out['status']='UNSAT'
    return out

def awake():
    v=ctypes.c_ulonglong()
    if not ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(v)):raise OSError('clock')
    return v.value/1e7

def solve(packet,seconds,seed=1,mode='uf',oracle=None):
    if mode=='cp':return solve_cp(packet,seconds,seed,oracle)
    latent=mode=='latent'
    begin=time.perf_counter();abegin=awake();n=packet['n'];a=packet['a'];bits=(n-1).bit_length()
    sort=z3.BitVecSort(bits);val=lambda i:z3.BitVecVal(i,bits)
    fixed=mode.startswith('fixed');mode0=mode.replace('fixed','') if fixed else mode
    if latent:mode0='uf'
    s=z3.Tactic('smt').solver() if mode0=='smt' else z3.SolverFor('QF_BV' if mode0=='mux' else ('QF_UFBV' if mode0=='uf' else 'QF_AUFBV'))
    s.set(timeout=max(1,int(seconds*1000)),random_seed=seed)
    q=z3.Function('Q',sort,sort) if mode0 in ['uf','smt'] else z3.Array('Q',sort,sort)
    select=(lambda x:q(x)) if mode0 in ['uf','smt'] else (lambda x:z3.Select(q,x))
    if mode0=='mux':
        q=[z3.BitVec('q'+str(i),bits) for i in range(n)]
        def select(v):
            if z3.is_bv_value(v):return q[v.as_long()]
            def tree(lo,hi):
                if hi-lo==1:return q[lo]
                mid=(lo+hi)//2;return z3.If(z3.ULT(v,val(mid)),tree(lo,mid),tree(mid,hi))
            return tree(0,n)
    r=[val(i) if fixed else z3.BitVec('r'+str(i),bits) for i in range(a)]
    h=[z3.BitVec('h'+str(i),bits) for i in range(n)] if fixed else [val(i) for i in range(n)]
    if fixed:
        s.add(z3.Distinct(h))
        for v in h:s.add(z3.ULT(v,val(n)))
        # Residual non-read slot gauge: put the initial non-read cards in order.
        for i in range(n):
            for j in range(i+1,n):
                s.add(z3.Implies(z3.And(z3.UGE(h[i],val(a)),z3.UGE(h[j],val(a))),z3.ULT(h[i],h[j])))
    x=[z3.BitVec('x'+str(i),bits) for i in range(a)]
    y=[z3.BitVec('y'+str(i),bits) for i in range(a)]
    for v in r+x+y:s.add(z3.ULT(v,val(n)))
    s.add(z3.Distinct(r));s.add(z3.Distinct([select(val(i)) for i in range(n)]))
    for i in range(n):s.add(z3.ULT(select(val(i)),val(n)))
    if latent:
        rf=z3.Function('R',sort,sort);xf=z3.Function('X',sort,sort);yf=z3.Function('Y',sort,sort)
        for b in range(a):s.add(rf(val(b))==r[b],xf(val(b))==x[b],yf(val(b))==y[b])
    def trans(b,v):
        u,w=(x[b],y[b]) if isinstance(b,int) else (xf(b),yf(b))
        return z3.If(v==u,w,z3.If(v==w,u,v))
    for b in range(a):
        s.add(z3.ULE(x[b],y[b]))
        # x=y=0 is the one canonical identity; no extra symmetry fixing.
        s.add(z3.Implies(x[b]==y[b],x[b]==0))
        qr=select(r[b]);tr=trans(b,qr)
        for c in range(a):s.add(qr!=r[c],tr!=r[c])
    if oracle:
        if 'Q' in oracle:
            for i,v in enumerate(oracle['Q']):s.add(select(val(i))==val(v))
        if 'read' in oracle:
            for i,v in enumerate(oracle['read']):s.add(r[i]==val(v))
        if 'transpositions' in oracle:
            for i,(u,v) in enumerate(oracle['transpositions']):
                if u<0:u=v=0
                s.add(x[i]==val(u),y[i]==val(v))
    # Recurrence is memoized across shared plaintext prefixes and card labels.
    cache={};prefixes={():0};parents=[None];letters=[None];equations=0
    latent_count=0
    for message,(text,cipher) in enumerate(zip(packet['known'],packet['ciphertext'])):
        prefix=();node=0
        events=[]
        for t,c in enumerate(cipher[:len(cipher) if latent else len(text)]):
            if t<len(text):b=text[t];token=b
            else:
                b=z3.BitVec('letter'+str(message)+'_'+str(t),bits);s.add(z3.ULT(b,val(a)));token=('latent',message,t);latent_count+=1
            events.append((b,c,token))
        for b,c,token in events:
            if awake()-abegin>=seconds:
                return dict(status='UNKNOWN',reason='construction budget',mode=mode,
                    build_seconds=time.perf_counter()-begin,equations=equations,
                    awake_seconds=awake()-abegin,budget_seconds=seconds)
            stack=[];cur=node
            while cur and (cur,c) not in cache:
                stack.append(cur);cur=parents[cur]
            expr=cache[(cur,c)] if cur else h[c]
            for cur in reversed(stack):
                v=z3.BitVec('p'+str(cur)+'_'+str(c),bits)
                s.add(v==trans(letters[cur],select(expr)));equations+=1
                if mode0=='mux':s.add(z3.ULT(v,val(n)))
                cache[(cur,c)]=v;expr=v
            s.add(expr==(r[b] if isinstance(b,int) else rf(b)))
            nextprefix=prefix+(token,)
            if nextprefix not in prefixes:
                prefixes[nextprefix]=len(parents);parents.append(node);letters.append(b)
            node=prefixes[nextprefix];prefix=nextprefix
    build=time.perf_counter()-begin
    # Bound total process awake time including construction, not just check().
    remain=seconds-(awake()-abegin)
    result=dict(mode=mode,z3_version=z3.get_version_string(),build_seconds=build,
        equations=equations,prefix_nodes=len(parents),assertions=len(s.assertions()),
        known_characters=sum(map(len,packet['known'])),latent_characters=latent_count,seed=seed,budget_seconds=seconds)
    if remain<=0:result.update(status='UNKNOWN',reason='construction budget')
    else:
        s.set(timeout=max(1,int(remain*1000)))
        status=s.check();result['status']=str(status).upper()
        if status==z3.sat:
            m=s.model();get=lambda v:m.eval(v,model_completion=True).as_long()
            qq=[get(select(val(i))) for i in range(n)];ss=[0]*n
            for i,v in enumerate(qq):ss[v]=i
            ts=[]
            for u,v in zip(x,y):
                u,v=get(u),get(v);ts.append([-1,-1] if u==v else [u,v])
            if fixed:
                # Convert back to the declared D=id gauge before independent replay.
                hh=[get(v) for v in h];ih=[0]*n
                for i,v in enumerate(hh):ih[v]=i
                ss=[ih[ss[hh[i]]] for i in range(n)]
                rr=[ih[i] for i in range(a)]
                ts=[sorted([ih[u],ih[v]]) if u>=0 else [-1,-1] for u,v in ts]
            else:rr=[get(v) for v in r]
            result['key']=dict(S=ss,read=rr,transpositions=ts)
        elif status==z3.unknown:result['reason']=s.reason_unknown()
    result.update(awake_seconds=awake()-abegin,elapsed_seconds=time.perf_counter()-begin,
        statistics={str(k):v for k,v in s.statistics()})
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('packet');p.add_argument('output');p.add_argument('--seconds',type=float,default=60);p.add_argument('--seed',type=int,default=1);p.add_argument('--mode',default='uf');p.add_argument('--oracle')
    args=p.parse_args();start=awake()
    if not ctypes.windll.kernel32.SetThreadExecutionState(0x80000001):raise OSError('wake request')
    try:
        packet=json.loads(Path(args.packet).read_bytes())
        oracle=json.loads(Path(args.oracle).read_bytes()) if args.oracle else None
        result=solve(packet,args.seconds,args.seed,args.mode,oracle)
        with Path(args.output).open('x',encoding='utf8') as f:json.dump(result,f,separators=(',',':'))
        print(json.dumps({k:v for k,v in result.items() if k not in ['key','statistics']}),flush=True)
    finally:ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
