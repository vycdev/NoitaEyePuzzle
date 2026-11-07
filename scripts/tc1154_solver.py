"""Exact finite TC puzzle decoder: canonical endpoints and chronological arrays.

Each active transposition has a strictly increasing larger endpoint. Every
permutation has exactly one such insertion factorization, with n-cycles swaps.
The active count is even and <=4. No action, glyph name, or unprovided source
letter is supplied to search. Arrays store actual cards, never scored projections.
"""
from tc1154_models import *

def solve(packet,out):
    import z3 as z
    start=time.monotonic();cap=packet['cap'];n=packet.get('n',83);a=packet.get('a',27);radius=packet.get('radius',4)
    ct=packet['ciphertext'];crib=packet.get('crib',[[] for _ in ct]);all_keys=packet.get('enumerate_all',False)
    mutant=packet.get('disable_no_double',False);bits=max(1,(n-1).bit_length());abits=max(1,(a-1).bit_length())
    BV=z.BitVecSort(bits);AX=z.BitVecSort(abits);bv=lambda x:z.BitVecVal(x,bits)
    av=lambda x:z.BitVecVal(x,abits);s=z.SimpleSolver();s.set(random_seed=0,threads=1,max_memory=2048)
    rs=banks(n,a);qfixed={};known={};contradictory_crib=False
    for b,row in enumerate(ct):
        if not row:continue
        if crib[b] and crib[b][0] is not None:qfixed[row[0]]=rs[crib[b][0]]
        for t,value in enumerate(crib[b]):
            if value is None:continue
            edge=tuple(row[:t+1])
            if edge in known and known[edge]!=value:contradictory_crib=True
            known[edge]=value
    progress=dict(phase='precheck',nodes=0,conflicts=0,names_fixed_certified=len(qfixed),actions_fixed_certified=1,endpoint_entries_fixed_certified=n,fixing_scope='Explicit reset-crib equalities and structurally fixed T0 only; lower bounds, not total solver-implied singleton counts.',distinct_emission_constraints=0)
    def checkpoint(**kw):
        progress.update(kw,elapsed_seconds=time.monotonic()-start);write(str(out)+'.progress.json',progress)
    if contradictory_crib:
        return dict(status='UNSAT',reason='RESET_IDENTICAL_HISTORY_DIFFERENT_SOURCE_CRIB',keys=[],seconds=time.monotonic()-start,progress=progress,nodes=0)
    # This rejection follows from the model's independently tested no-double law.
    if not mutant and any(x==y for row in ct for x,y in zip(row,row[1:])):
        return dict(status='UNSAT',reason='PROVED_ADJACENT_DOUBLE',keys=[],seconds=time.monotonic()-start,progress=progress,nodes=0)
    init=z.Array('initial_cards',BV,BV);deck=[z.Select(init,bv(j)) for j in range(n)]
    for v in deck:s.add(z.ULT(v,bv(n)) if n<(1<<bits) else z.BoolVal(True))
    s.add(z.Distinct(deck))
    U=[z.Function('u'+str(k),AX,BV) for k in range(radius)]
    V=[z.Function('v'+str(k),AX,BV) for k in range(radius)]
    cbits=max(1,radius.bit_length());cv=lambda i:z.BitVecVal(i,cbits);counts=[]
    for x in range(a):
        d=z.BitVec('count'+str(x),cbits);counts.append(d)
        s.add(z.Or([d==j for j in range(0,min(radius,n-1)+1,2)]))
        if x==0:s.add(d==0)
        else:s.set_initial_value(d,min(radius,n-1)//2*2)
        for k in range(radius):
            u,v=U[k](av(x)),V[k](av(x))
            s.add(z.If(z.ULT(cv(k),d),z.And(z.ULT(u,v),z.ULT(v,bv(n)) if n<(1<<bits) else z.BoolVal(True)),z.And(u==0,v==0)))
            if k:s.add(z.Implies(z.ULT(cv(k),d),z.ULT(V[k-1](av(x)),v)))
        if not mutant:
            for r in rs:
                p=bv(r)
                for k in reversed(range(radius)):
                    u,v=U[k](av(x)),V[k](av(x));p=z.If(p==u,v,z.If(p==v,u,p))
                s.add(p!=bv((rs[x]-1)%n))
    fixed_q=packet.get('fixed_key',{}).get('q',packet.get('fixed_q'))
    fixed_T=packet.get('fixed_key',{}).get('T',packet.get('fixed_T'))
    if fixed_q is not None:
        progress['names_fixed_certified']=n
        initial=[fixed_q.index(j) for j in range(n)]
        for p,v in enumerate(initial):s.add(deck[p]==bv(v))
    if fixed_T is not None:
        progress['actions_fixed_certified']=a
        progress['endpoint_entries_fixed_certified']=n*a
        for x,T in enumerate(fixed_T):
            tape=canonical_tape(T);s.add(counts[x]==len(tape))
            for k in range(radius):
                u,v=tape[k] if k<len(tape) else (0,0)
                s.add(U[k](av(x))==bv(u),V[k](av(x))==bv(v))
    def addshift(p,t):
        t%=n
        return p if t==0 else z.If(z.ULT(p,bv(n-t)),p+bv(t),p-bv(n-t))
    def reader(x):
        if (n,a)==(83,27):return 3*z.ZeroExt(bits-abits,x)
        y=bv(rs[-1])
        for j in reversed(range(a-1)):y=z.If(x==av(j),bv(rs[j]),y)
        return y
    states={():init};letters={};occurrences={};index=0
    for b,row in enumerate(ct):
        prefix=()
        for t,y in enumerate(row):
            edge=prefix+(y,)
            if edge not in letters:
                x=av(known[edge]) if edge in known else z.BitVec('letter'+str(index),abits);index+=1
                if edge not in known and a<(1<<abits):s.add(z.ULT(x,av(a)))
                E=states[prefix]
                s.add(z.Select(E,addshift(reader(x),t))==bv(y))
                for k in range(0 if known.get(edge)==0 else radius):
                    u=addshift(U[k](x),t+1);v=addshift(V[k](x),t+1)
                    eu=z.Select(E,u);ev=z.Select(E,v)
                    E=z.Store(z.Store(E,u,ev),v,eu)
                states[edge]=E;letters[edge]=x;occurrences[edge]=[]
            x=letters[edge];occurrences[edge].append([b,t])
            if t<len(crib[b]) and crib[b][t] is not None:s.add(x==av(crib[b][t]))
            prefix=edge
            if index%32==0:checkpoint(phase='building',distinct_emission_constraints=index)
    checkpoint(phase='checking',distinct_emission_constraints=index,assertions=len(s.assertions()))
    keys=[];checks=0
    while True:
        remaining=cap-(time.monotonic()-start)
        if remaining<=0:return dict(status='CAPPED',reason='BUILD_OR_ENUMERATION_DEADLINE',keys=keys,seconds=time.monotonic()-start,progress=progress,nodes=progress['nodes'])
        s.set(timeout=max(1,int(remaining*1000)));checks+=1;r=s.check()
        stats={str(k):v for k,v in s.statistics()};nodes=int(stats.get('decisions',stats.get('sat decisions',0)))
        unit_audit={}
        try:
            units=s.units();targets={v.get_id():('name',p) for p,v in enumerate(deck)}
            for x in range(a):
                for k in range(radius):
                    for j,f in enumerate((U[k],V[k])):targets[f(av(x)).get_id()]=('endpoint',x,k,j)
            values={}
            for eq in units:
                if not z.is_eq(eq):continue
                for l,h in [(eq.arg(0),eq.arg(1)),(eq.arg(1),eq.arg(0))]:
                    if l.get_id() in targets and z.is_bv_value(h):values[targets[l.get_id()]]=h.as_long()
            names_count=sum(k[0]=='name' for k in values)
            full_actions=sum(all(('endpoint',x,k,j) in values for k in range(radius) for j in (0,1)) for x in range(1,a))
            progress['names_fixed_certified']=max(progress['names_fixed_certified'],names_count)
            progress['actions_fixed_certified']=max(progress['actions_fixed_certified'],1+full_actions)
            progress['endpoint_entries_fixed_certified']=n*progress['actions_fixed_certified']
            unit_audit=dict(available=True,inferred_units=len(units),whole_card_equalities=names_count,fully_fixed_unknown_actions=full_actions,scope='Certified whole-value root-unit equalities plus explicit reset facts; bit-level-only implications and all other entailed values are not counted.')
        except z.Z3Exception as exc:unit_audit=dict(available=False,reason=str(exc))
        checkpoint(phase='check_returned',nodes=nodes,conflicts=int(stats.get('conflicts',stats.get('sat conflicts',0))),statistics=stats,checks=checks,z3_result=str(r),root_unit_audit=unit_audit)
        if r==z.unknown:return dict(status='CAPPED',reason=s.reason_unknown(),keys=keys,seconds=time.monotonic()-start,progress=progress,nodes=nodes)
        if r==z.unsat:return dict(status='SAT' if keys else 'UNSAT',complete=True,keys=keys,seconds=time.monotonic()-start,progress=progress,nodes=nodes)
        m=s.model();initial=[m.eval(v,model_completion=True).as_long() for v in deck];q=[initial.index(y) for y in range(n)];T=[]
        for x in range(a):
            tape=[[m.eval(U[k](av(x)),model_completion=True).as_long(),m.eval(V[k](av(x)),model_completion=True).as_long()] for k in range(radius)]
            T.append(endpoint(tape,n))
        pt=[]
        for row in ct:
            prefix=();body=[]
            for y in row:prefix+=(y,);body.append(m.eval(letters[prefix],model_completion=True).as_long())
            pt.append(body)
        assert legal(T,n,a,radius,disabled=mutant)
        assert encode(pt,pulls(T,n),q,n,a)==ct==physical(pt,T,q,n,a)
        key=dict(T=T,q=q,plaintext=pt);keys.append(key)
        if not all_keys:return dict(status='SAT',complete=False,keys=keys,seconds=time.monotonic()-start,progress=progress,nodes=nodes)
        block=[v!=m.eval(v,model_completion=True) for v in deck]
        for x in range(1,a):
            for k in range(radius):
                for f in (U[k],V[k]):block.append(f(av(x))!=m.eval(f(av(x)),model_completion=True))
        s.add(z.Or(block))

def main():
    inp,out=map(Path,sys.argv[1:3]);packet=read(inp)
    result=solve(packet,out);write(out,result)
    print(json.dumps({k:v for k,v in result.items() if k!='keys'}),flush=True)

if __name__=='__main__':main()
