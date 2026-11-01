print('ENTRY802 independent-local-recheck',flush=True)
import faulthandler
faulthandler.enable()
import collections,itertools,math

def certify_tables(data):
    checked=collections.Counter()
    for cell in data['primitives']:
        a=cell['a'];name=cell['name'];rows=cell['rows']
        if name.startswith('linear-') or name in ('all-different','table','reification'):domains=(range(a),range(a),range(2))
        elif name=='element':domains=(range(-1,a+1),range(a),range(2))
        elif name=='variable-element':domains=(range(-1,3),range(a),range(a),range(a),range(2))
        elif name in ('conjunction','exactly-one'):domains=(range(2),)*3
        elif name=='affine-index':domains=(range(6,6+a),range(7,8+a))
        else:raise ValueError(name)
        expected_domain=set(itertools.product(*domains));actual=[tuple(r[:-1]) for r in rows]
        assert len(actual)==len(set(actual)) and set(actual)==expected_domain
        for row in rows:
            v=row[:-1];answer=bool(row[-1])
            if name.startswith('linear-'):
                delta=v[0]-v[1];op=name.split('-')[1]
                test={'eq':delta==0,'ne':delta!=0,'lt':delta<0,'le':delta<=0}[op];wanted=(v[2]==0 or test)
            elif name=='all-different':wanted=(v[2]==0 or len(set(v[:2]))==2)
            elif name=='table':wanted=(v[2]==0 or (v[1]-v[0])%a==1)
            elif name=='element':wanted=(v[2]==0 or v[0] in range(a) and v[0]+v[1]==a-1)
            elif name=='variable-element':wanted=(v[4]==0 or {0:v[1],1:v[2]}.get(v[0])==v[3])
            elif name=='reification':wanted=(v[2]==int(len(set(v[:2]))==1))
            elif name=='conjunction':wanted=(v[2]==min(v[0],v[1]))
            elif name=='exactly-one':wanted=(sum(v)==1)
            elif name=='affine-index':wanted=(v[1]-v[0]==1)
            assert answer==wanted,(a,name,row);checked['primitive_rows']+=1
    for cell in data['queues']:
        a,m,d=cell['a'],cell['m'],cell['d'];rows=cell['rows']
        states=set()
        for row in rows:
            q=tuple(row[0]);x,shift,index,next_shift,old=row[1:]
            assert len(q)==d and 0<=x<a
            blank_count=sum(v==-1 for v in q)
            assert q[:blank_count]==(-1,)*blank_count and all(0<=v<a for v in q[blank_count:])
            weights=[0 if v<0 else v+1 for v in q]
            updated=collections.deque(weights,maxlen=d)
            if d:updated.append(x+1)
            assert shift==sum(weights)%m and index==(sum(weights)+x)%m
            assert next_shift==(sum(updated)%m if d else 0)
            assert old==(q[0] if d else x)
            states.add((q,x));checked['queue_rows']+=1
        independent_states={((-1,)*(d-k)+suffix,x) for k in range(d+1) for suffix in itertools.product(range(a),repeat=k) for x in range(a)}
        assert len(states)==len(rows)==a*(a**(d+1)-1)//(a-1) and states==independent_states
    for cell in data['queue_cnf']:
        a,m,d=cell['a'],cell['m'],cell['d']
        transitions=a*(a**(d+1)-1)//(a-1)
        assert cell['reachable_transitions']==transitions and cell['external_assignments']==m*m*transitions and cell['mismatches']==0
        checked['queue_cnf_assignments']+=m*m*transitions
    for cell in data['banks']:
        n,a=cell['n'],cell['a'];rows=cell['rows'];seen=set();admitted=0
        for row in rows:
            bank=tuple(row[:-1]);assert len(bank)==a and len(set(bank))==a
            assert bank not in seen;seen.add(bank)
            ordered=tuple(sorted(bank));rotations={ordered[k:]+ordered[:k] for k in range(a)}
            gaps=[(bank[(k+1)%a]-bank[k])%n for k in range(a)]
            wanted=bank in rotations and all(g>=2 for g in gaps)
            assert bool(row[-1])==wanted;admitted+=wanted;checked['bank_rows']+=1
        assert seen==set(itertools.permutations(range(n),a))
        independent_count=n*math.comb(n-a,a)//(n-a)*a
        assert admitted==cell['analytic_admitted']==independent_count;checked['bank_admitted']+=admitted
    for cell in data['motif']:
        a=cell['a'];seen=set()
        for body,index,child,obs,token,answer in cell['rows']:
            coords=(body,index,child,obs,token);assert coords not in seen;seen.add(coords)
            rejects=(obs!=token) and (body!=child or index!=6)
            assert bool(answer)==(not rejects);checked['motif_rows']+=1
        assert seen==set(itertools.product((1,2),(6,7),range(3),range(a),range(a)))
    assert dict(checked)==dict(primitive_rows=1220,queue_rows=998,queue_cnf_assignments=19514,bank_rows=5376,bank_admitted=148,motif_rows=300)
    return dict(checked)
