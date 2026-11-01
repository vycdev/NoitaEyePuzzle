print('ENTRY802 components',flush=True)
import faulthandler
faulthandler.enable()
import itertools,collections,copy,json,math,time
from pathlib import Path
import independent802 as ind
from rebuild802 import literal_support,queue_rows

def constraint_cases(H,a):
    """Complete bounded external assignment domains; auxiliaries existential."""
    M=H.direct.Model;cases=[]
    def add(name,model,vs,expected):cases.append((name,model,vs,expected))
    for op in ('eq','ne','lt','le'):
        m=M();x=m.new_int_var(0,a-1,'x');y=m.new_int_var(0,a-1,'y');g=m.new_bool_var('guard')
        rel={'eq':lambda:x==y,'ne':lambda:x!=y,'lt':lambda:x<y,'le':lambda:x<=y}[op]()
        m.add(rel).only_enforce_if(g)
        add('linear-'+op,m,[x,y,g],lambda v,op=op:not v[2] or {'eq':v[0]==v[1],'ne':v[0]!=v[1],'lt':v[0]<v[1],'le':v[0]<=v[1]}[op])
    m=M();x=m.new_int_var(0,a-1,'x');y=m.new_int_var(0,a-1,'y');g=m.new_bool_var('g');m.add_all_different([x,y]).only_enforce_if(g)
    add('all-different',m,[x,y,g],lambda v:not v[2] or v[0]!=v[1])
    m=M();x=m.new_int_var(0,a-1,'x');y=m.new_int_var(0,a-1,'y');g=m.new_bool_var('g');rows=[[z,(z+1)%a] for z in range(a)];m.add_allowed_assignments([x,y],rows).only_enforce_if(g)
    add('table',m,[x,y,g],lambda v:not v[2] or v[1]==(v[0]+1)%a)
    m=M();i=m.new_int_var(-1,a,'i');y=m.new_int_var(0,a-1,'y');g=m.new_bool_var('g');m.add_element(i,list(reversed(range(a))),y).only_enforce_if(g)
    add('element',m,[i,y,g],lambda v:not v[2] or (0<=v[0]<a and v[1]==a-1-v[0]))
    m=M();i=m.new_int_var(-1,2,'i');x=m.new_int_var(0,a-1,'x');y=m.new_int_var(0,a-1,'y');z=m.new_int_var(0,a-1,'z');g=m.new_bool_var('g');m.add_element(i,[x,y],z).only_enforce_if(g)
    add('variable-element',m,[i,x,y,z,g],lambda v:not v[4] or (v[0] in (0,1) and v[3]==v[1+v[0]]))
    m=M();x=m.new_int_var(0,a-1,'x');y=m.new_int_var(0,a-1,'y');b=m.new_bool_var('b');m.add(x==y).only_enforce_if(b);m.add(x!=y).only_enforce_if(b.Not())
    add('reification',m,[x,y,b],lambda v:bool(v[2])==(v[0]==v[1]))
    m=M();x=m.new_bool_var('x');y=m.new_bool_var('y');z=m.new_bool_var('z');m.add_bool_and([x,y]).only_enforce_if(z);m.add_bool_or([x.Not(),y.Not(),z])
    add('conjunction',m,[x,y,z],lambda v:bool(v[2])==(bool(v[0]) and bool(v[1])))
    m=M();x=m.new_bool_var('x');y=m.new_bool_var('y');z=m.new_bool_var('z');m.add_exactly_one([x,y,z])
    add('exactly-one',m,[x,y,z],lambda v:sum(v)==1)
    # Affine singleton + constants are used in motif idx=start+offset+k.
    m=M();x=m.new_int_var(6,6+a-1,'x');y=m.new_int_var(7,7+a,'y');m.add(y==x+1)
    add('affine-index',m,[x,y],lambda v:v[1]==v[0]+1)
    return cases

def primitive_tables(H,ir_valid):
    tables=[];totals=collections.Counter()
    for a in (3,4):
        for name,M,vs,expected in constraint_cases(H,a):
            C=H.CNF(M);C.sync();B=H.BaseCNF(M);B.sync();rows=[]
            try:
                for values in itertools.product(*(range(v.domain[0],v.domain[-1]+1) for v in vs)):
                    wanted=expected(values);got=C.solver.solve(assumptions=[C.lit(v.index,x) for v,x in zip(vs,values)])
                    baseline=B.solver.solve(assumptions=[B.lit(v.index,x) for v,x in zip(vs,values)])
                    assert baseline==got and B.clauses==C.clauses
                    assert got==wanted,(a,name,values,got,wanted)
                    # No auxiliaries exist in these IR models: literal IR evaluation is complete.
                    assignment=[None]*len(M.proto.variables)
                    for v,x in zip(vs,values):assignment[v.index]=x
                    assert ir_valid(M,assignment)==wanted
                    rows.append([*values,int(got)]);totals[name]+=1
            finally:C.solver.delete();B.solver.delete()
            tables.append(dict(a=a,name=name,rows=rows))
    return tables,dict(totals)

def queue_tables():
    rows=[]
    for a in (3,4):
        for m in (a,5):
            for d in (0,1,3):
                local=[]
                states=[(-1,)*(d-k)+w for k in range(d+1) for w in itertools.product(range(a),repeat=k)]
                for q in states:
                    for x in range(a):
                        s=sum(v+1 for v in q if v!=-1)%m
                        index=(s+x)%m;old=q[0] if d else x
                        after=q[1:]+(x,) if d else ()
                        updated=0 if not d else (s+x+1-(old+1 if old>=0 else 0))%m
                        assert updated==sum(v+1 for v in after if v>=0)%m
                        local.append((q,x,s,index,updated,old))
                assert sorted(local)==queue_rows(a,m,d)
                rows.append(dict(a=a,m=m,d=d,rows=local,analytic=a*sum(a**k for k in range(d+1))))
    return rows

def bank_tables(H):
    tables=[]
    for n,a in ((8,3),(10,4)):
        want=[];old=H.banks(n,a)
        for row in itertools.permutations(range(n),a):
            independent=len(set(row))==a and all((x+1)%n not in row for x in row)
            positive_order=sum((row[(i+1)%a]-row[i])%n for i in range(a))==n
            good=independent and positive_order
            assert (row in old)==good
            want.append([*row,int(good)])
        count=sum(r[-1] for r in want)
        assert count==n*math.comb(n-a-1,a-1)
        tables.append(dict(n=n,a=a,rows=want,analytic_total=math.perm(n,a),analytic_admitted=n*math.comb(n-a-1,a-1)))
    return tables

def source_mutants(H,audit,fixtures):
    from types import SimpleNamespace
    extract=audit.extract;D=audit.D
    src,_=extract(D.parents[1]/'results/delayed_rung_reissue_20261101/encoder_template795.py',{'source'},'Encoding')
    p=ind.parameters(11,3);good=ind.instantiate(p,1);zero=copy.deepcopy(good)
    for b,val in ((1,0),(2,1)):
        for t in range(6,len(zero[b])):zero[b][t]=val
    relaxed=copy.deepcopy(good);relaxed[8][0]=(relaxed[8][0]+1)%3
    for text,want in ((good,True),(zero,False),(relaxed,False)):
        assert ind.source_member(p,text)==literal_support(p,text)==want
    low=copy.deepcopy(good)
    for b in range(3,9):
        for t in range(6,len(low[b])):low[b][t]=(2*b+3*t)%p['a']
    positives=[]
    for tag,text in [('positive-edited',good),('low-positive',low),('motif-zero',zero),('prefix-zero',relaxed)]:
        s=audit.source_only(H,p,text);assert s['sat']==(tag in ('positive-edited','low-positive'))
        prob=H.probability(p,text);assert (prob>0)==s['sat']
        positives.append(dict(id=tag,sat=s['sat'],probability=str(prob),variables=s['variables'],constraints=s['constraints']))
    assert 0<H.probability(p,low)<audit.Fraction(1,10**20)
    # Component-specific geometry bindings ensure an exemption mutant cannot hide behind a rival placement.
    M=H.direct.Model();P=[[M.new_int_var(0,2,f'p{i}_{t}') for t in range(L)] for i,L in enumerate(p['lengths'])]
    H.source(SimpleNamespace(model=M,P=P,packet={'params':p}))
    def bound(M,text):
        pairs=[(v,x) for row,vals in zip(P,text) for v,x in zip(row,vals)]
        pairs += [(v,6 if v.name.startswith('start') else 1) for v in M.proto.variables if v.name in ('start1','start2','last_edit_child')]
        return pairs
    r=audit.solve_model(H,M,bound(M,good));assert r['sat']
    mutated=src.replace('M.add(obs == token).only_enforce_if(edited.Not())','M.add(obs == token)')
    assert mutated!=src;ns={};exec(mutated,ns)
    M2=H.direct.Model();P2=[[M2.new_int_var(0,2,f'p{i}_{t}') for t in range(L)] for i,L in enumerate(p['lengths'])]
    ns['source'](SimpleNamespace(model=M2,P=P2,packet={'params':p}));P=P2
    r2=audit.solve_model(H,M2,bound(M2,good));assert not r2['sat']
    # Relax the complete early-prefix component (pair conditions plus early latent columns).
    mutant=src.replace('M.add(P[i][t] == P[j][t])','pass').replace('M.add(P[i][want] != P[j][want])','pass').replace('for t in range(6):','for t in range(0):')
    ns={};exec(mutant,ns);M3=H.direct.Model();P3=[[M3.new_int_var(0,2,f'p{i}_{t}') for t in range(L)] for i,L in enumerate(p['lengths'])]
    ns['source'](SimpleNamespace(model=M3,P=P3,packet={'params':p}));r3=audit.solve_model(H,M3,[(v,x) for row,vals in zip(P3,relaxed) for v,x in zip(row,vals)]);assert r3['sat']
    return dict(source_fixtures=positives,edited_position=dict(lawful=r['sat'],mutant=r2['sat']),relaxed_prefix_background=dict(lawful=False,mutant=r3['sat']),texts=dict(positive=good,motif_zero=zero,prefix_zero=relaxed))

def queue_cnf_tables(H,queues):
    output=[]
    for cell in queues:
        a,m,d=cell['a'],cell['m'],cell['d'];cache={};checks=0
        try:
            for q,x,s,idx,nxt,old in cell['rows']:
                # Cache only by delayed-head value; source and key are not enumerated.
                if old not in cache:
                    M=H.direct.Model();vs=[M.new_int_var(0,m-1,'s'),M.new_int_var(0,a-1,'x'),M.new_int_var(0,m-1,'idx'),M.new_int_var(0,m-1,'next')];sv,xv,iv,nv=vs
                    M.add_allowed_assignments([sv,xv,iv],[[z,j,(z+j)%m] for z in range(m) for j in range(a)])
                    if d:
                        plus=M.new_int_var(0,m-1,'plus');M.add_allowed_assignments([sv,xv,plus],[[z,j,(z+j+1)%m] for z in range(m) for j in range(a)])
                        if old<0:M.add(nv==plus)
                        else:M.add_allowed_assignments([plus,old,nv],[[z,j,(z-j-1)%m] for z in range(m) for j in range(a)])
                    else:M.add(sv==0);M.add(nv==0)
                    C=H.CNF(M);C.sync();cache[old]=(C,vs)
                C,vs=cache[old]
                for got_idx,got_next in itertools.product(range(m),repeat=2):
                    got=C.solver.solve(assumptions=[C.lit(v.index,w) for v,w in zip(vs,(s,x,got_idx,got_next))])
                    assert got==((got_idx,got_next)==(idx,nxt))
                    checks+=1
            assert checks==cell['analytic']*m*m
            output.append(dict(a=a,m=m,d=d,external_assignments=checks,reachable_transitions=len(cell['rows']),mismatches=0))
        finally:
            for C,vs in cache.values():C.solver.delete()
    return output

def mechanical_mutants(H,audit,fx):
    base=fx[0];p=ind.parameters(base['n'],base['a']);p.update(law='R',d=base['d'],k=2)
    key=base['key'];text=base['text'];ct=base['ciphertext'];rows=[]
    def run(name,packet,key,klass=H.Encoding):
        E=klass(packet,source=False,fixed_key=key,fixed_text=text);res=audit.solve_model(H,E.model)
        assert not res['sat'],name
        rows.append(dict(id=name,sat=res['sat'],variables=res['variables'],constraints=res['constraints']))
    run('wrong-delay',{'params':{**p,'d':0},'ciphertext':ct},key)
    changed=copy.deepcopy(key);S=key['S'];changed['actions']=[]
    for ps in key['pairs']:
        T=list(range(p['n']))
        for x,y in ps:T[x],T[y]=T[y],T[x]
        changed['actions'].append([T[S[x]] for x in range(p['n'])])
    assert H.encode(changed,text)!=ct
    run('wrong-composition',{'params':p,'ciphertext':ct},changed)
    src,_=audit.extract(audit.ROOT/'results/delayed_rung_reissue_20261101/cnf_model795.py',{'Encoding'})
    mutant=src.replace('self.B=list(range(0,n-1,2))','self.B=list(range(0,2*a,2))');assert mutant!=src
    ns={'direct':H.direct,'itertools':itertools,'flatten':lambda x:[v for r in x for v in r],'banks':H.banks,'source_support':H.source};exec(mutant,ns)
    run('missing-rail-tail-bank',{'params':p,'ciphertext':ct},key,ns['Encoding'])
    return rows

def motif_tables(H):
    out=[]
    for a in (3,4):
        rows=[]
        for body in (1,2):
            M=H.direct.Model();idx=M.new_int_var(6,7,'idx');child=M.new_int_var(0,2,'child');obs=M.new_int_var(0,a-1,'obs');token=M.new_int_var(0,a-1,'token')
            at6=M.new_bool_var('at6');same=M.new_bool_var('same');edited=M.new_bool_var('edited')
            M.add(idx==6).only_enforce_if(at6);M.add(idx!=6).only_enforce_if(at6.Not())
            M.add(child==body).only_enforce_if(same);M.add(child!=body).only_enforce_if(same.Not())
            M.add_bool_and([at6,same]).only_enforce_if(edited);M.add_bool_or([at6.Not(),same.Not(),edited]);M.add(obs==token).only_enforce_if(edited.Not())
            C=H.CNF(M);C.sync()
            try:
                for i,c,o,t in itertools.product((6,7),range(3),range(a),range(a)):
                    wanted=(i==6 and c==body) or o==t
                    got=C.solver.solve(assumptions=[C.lit(v.index,w) for v,w in zip((idx,child,obs,token),(i,c,o,t))]);assert got==wanted
                    rows.append([body,i,c,o,t,int(got)])
            finally:C.solver.delete()
        out.append(dict(a=a,rows=rows,analytic=12*a*a))
    return out
