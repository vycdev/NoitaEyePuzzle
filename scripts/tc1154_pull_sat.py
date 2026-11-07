"""Exact TC4 puzzle SAT using backward origin paths and pure finite bitvectors.

For body source a0..at, observed glyph y at t satisfies
q[y] = (S*T_a0)(...((S*T_a(t-1))(reader[at]))...).
Every unprovided source letter is a finite SAT variable. No approximation,
array axiom, language score or planted naming is used in this formulation.
"""
from tc1154_models import *

def solve(packet,out):
    import z3 as z
    start=time.monotonic();cap=packet['cap'];n=packet.get('n',83);a=packet.get('a',27);radius=packet.get('radius',4)
    ct=packet['ciphertext'];crib=packet.get('crib',[[] for _ in ct]);mutant=packet.get('disable_no_double',False)
    bw=max(1,(n-1).bit_length());aw=max(1,(a-1).bit_length());cw=max(1,radius.bit_length())
    bv=lambda v:z.BitVecVal(v,bw);av=lambda v:z.BitVecVal(v,aw);cv=lambda v:z.BitVecVal(v,cw)
    s=z.SolverFor('QF_BV');s.set(random_seed=0,threads=1,max_memory=2048)
    rs=banks(n,a);q=[z.BitVec('q'+str(y),bw) for y in range(n)]
    progress=dict(phase='precheck',nodes=None,nodes_available=False,names_fixed_certified=0,actions_fixed_certified=1,endpoint_entries_fixed_certified=n,distinct_emission_constraints=0,path_updates=0,fixing_scope='Certified whole-value SAT units and explicit reset facts; lower bounds, not every entailed or bit-level fixed value.')
    def checkpoint(**kw):progress.update(kw,elapsed_seconds=time.monotonic()-start);write(str(out)+'.progress.json',progress)
    def result(status,reason=None,keys=None,complete=False):
        return dict(status=status,reason=reason,keys=keys or [],complete=complete,seconds=time.monotonic()-start,progress=progress,nodes=progress['nodes'])
    if not mutant and any(x==y for row in ct for x,y in zip(row,row[1:])):return result('UNSAT','PROVED_ADJACENT_DOUBLE',complete=True)
    for v in q:
        if n<(1<<bw):s.add(z.ULT(v,bv(n)))
    s.add(z.Distinct(q));U=[];V=[];D=[]
    for x in range(a):
        d=z.BitVec('distance'+str(x),cw);D.append(d)
        u=[z.BitVec(f'u{x}_{k}',bw) for k in range(radius)];v=[z.BitVec(f'v{x}_{k}',bw) for k in range(radius)];U.append(u);V.append(v)
        s.add(z.Or([d==j for j in range(0,min(radius,n-1)+1,2)]))
        if x==0:s.add(d==0)
        else:s.set_initial_value(d,min(radius,n-1)//2*2)
        for k in range(radius):
            s.add(z.If(z.ULT(cv(k),d),z.And(z.ULT(u[k],v[k]),z.ULT(v[k],bv(n)) if n<(1<<bw) else z.BoolVal(True)),z.And(u[k]==0,v[k]==0)))
            if k:s.add(z.Implies(z.ULT(cv(k),d),z.ULT(v[k-1],v[k])))
        if not mutant:
            for r in rs:
                p=bv(r)
                for k in reversed(range(radius)):p=z.If(p==u[k],v[k],z.If(p==v[k],u[k],p))
                s.add(p!=bv((rs[x]-1)%n))
    fixed_q=packet.get('fixed_key',{}).get('q',packet.get('fixed_q'));fixed_T=packet.get('fixed_key',{}).get('T',packet.get('fixed_T'))
    if fixed_q is not None:
        for y,p in enumerate(fixed_q):s.add(q[y]==bv(p))
        progress['names_fixed_certified']=n
    if fixed_T is not None:
        for x,T in enumerate(fixed_T):
            tape=canonical_tape(T);s.add(D[x]==len(tape))
            for k in range(radius):
                u,v=tape[k] if k<len(tape) else (0,0);s.add(U[x][k]==bv(u),V[x][k]==bv(v))
        progress['actions_fixed_certified']=a;progress['endpoint_entries_fixed_certified']=a*n
    known={};initial_names={}
    for b,row in enumerate(ct):
        for t,x in enumerate(crib[b]):
            if x is None:continue
            edge=tuple(row[:t+1])
            if edge in known and known[edge]!=x:return result('UNSAT','RESET_HISTORY_CRIB_CONFLICT',complete=True)
            known[edge]=x
            if t==0:initial_names[row[0]]=rs[x]
    progress['names_fixed_certified']=max(progress['names_fixed_certified'],len(initial_names))
    def select(tab,x):
        if z.is_bv_value(x):return tab[x.as_long()]
        v=tab[-1]
        for j in reversed(range(a-1)):v=z.If(x==av(j),tab[j],v)
        return v
    def shift1(p):return z.If(p==bv(n-1),bv(0),p+bv(1))
    nodes={};updates=0;letters={};body_vars=[]
    for b,row in enumerate(ct):
        prefix=();history=[];body=[]
        for t,y in enumerate(row):
            edge=prefix+(y,)
            if edge not in nodes:
                x=av(known[edge]) if edge in known else z.BitVec('letter'+str(len(nodes)),aw)
                if edge not in known and a<(1<<aw):s.add(z.ULT(x,av(a)))
                rr=select([bv(r) for r in rs],x);p=rr
                for past in reversed(history):
                    if past['known']==0:p=shift1(p);updates+=1;continue
                    for k in reversed(range(radius)):
                        u,v=past['u'][k],past['v'][k];p=z.If(p==u,v,z.If(p==v,u,p));updates+=1
                    p=shift1(p)
                s.add(q[y]==p)
                nodes[edge]=dict(x=x,known=known.get(edge),u=[select([U[j][k] for j in range(a)],x) for k in range(radius)],v=[select([V[j][k] for j in range(a)],x) for k in range(radius)])
                letters[edge]=x
                if len(nodes)%16==0:
                    checkpoint(phase='building',distinct_emission_constraints=len(nodes),path_updates=updates)
                    if time.monotonic()-start>cap:return result('CAPPED','EXACT_PATH_CONSTRUCTION_DEADLINE')
            body.append(nodes[edge]['x']);history.append(nodes[edge]);prefix=edge
        body_vars.append(body)
    checkpoint(phase='checking',distinct_emission_constraints=len(nodes),path_updates=updates,assertions=len(s.assertions()))
    keys=[];checks=0
    while True:
        remaining=cap-(time.monotonic()-start)
        if remaining<=0:return result('CAPPED','SOLVER_BUDGET_EXHAUSTED',keys)
        s.set(timeout=max(1,int(remaining*1000)));checks+=1;r=s.check();stats={str(k):v for k,v in s.statistics()}
        dkey=next((k for k in ['sat decisions','decisions'] if k in stats),None)
        checkpoint(phase='check_returned',nodes=stats[dkey] if dkey else None,nodes_available=dkey is not None,statistics=stats,checks=checks,z3_result=str(r))
        try:
            units=s.units();targets={v.get_id():('name',y) for y,v in enumerate(q)}
            for x in range(a):
                for k in range(radius):
                    for j,v in enumerate((U[x][k],V[x][k])):targets[v.get_id()]=('endpoint',x,k,j)
            fixed={}
            for eq in units:
                if z.is_eq(eq):
                    for v,h in [(eq.arg(0),eq.arg(1)),(eq.arg(1),eq.arg(0))]:
                        if v.get_id() in targets and z.is_bv_value(h):fixed[targets[v.get_id()]]=h.as_long()
            nm=sum(k[0]=='name' for k in fixed);na=sum(all(('endpoint',x,k,j) in fixed for k in range(radius) for j in (0,1)) for x in range(1,a))
            progress['names_fixed_certified']=max(progress['names_fixed_certified'],nm);progress['actions_fixed_certified']=max(progress['actions_fixed_certified'],1+na)
            progress['endpoint_entries_fixed_certified']=n*progress['actions_fixed_certified']
            checkpoint(root_unit_audit=dict(available=True,units=len(units),whole_naming_values=nm,fully_fixed_unknown_actions=na))
        except z.Z3Exception as exc:checkpoint(root_unit_audit=dict(available=False,reason=str(exc)))
        if r==z.unknown:return result('CAPPED',s.reason_unknown(),keys)
        if r==z.unsat:return result('SAT' if keys else 'UNSAT',keys=keys,complete=True)
        m=s.model();naming=[m.eval(v,model_completion=True).as_long() for v in q];T=[]
        for x in range(a):
            tape=[[m.eval(U[x][k],model_completion=True).as_long(),m.eval(V[x][k],model_completion=True).as_long()] for k in range(radius)]
            T.append(endpoint(tape,n))
        pt=[[m.eval(x,model_completion=True).as_long() for x in row] for row in body_vars]
        assert legal(T,n,a,radius,disabled=mutant)
        assert encode(pt,pulls(T,n),naming,n,a)==ct==physical(pt,T,naming,n,a)
        keys.append(dict(T=T,q=naming,plaintext=pt))
        if not packet.get('enumerate_all',False):return result('SAT',keys=keys)
        variables=q+[v for row in U[1:]+V[1:] for v in row]
        s.add(z.Or([v!=m.eval(v,model_completion=True) for v in variables]))

if __name__=='__main__':
    inp,out=map(Path,sys.argv[1:3]);r=solve(read(inp),out);write(out,r)
    print(json.dumps({k:v for k,v in r.items() if k!='keys'}),flush=True)
