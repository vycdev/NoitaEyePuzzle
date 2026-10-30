#!/usr/bin/env python3
"""Compact immutable receipts and deterministic witness rehydration, without SAT."""
import sys
import collections
from pathlib import Path
sys.dont_write_bytecode=True
import experiment as E
from physical_audit import replay
from certificate_checker import complete_check


def extend(p,key,arm,built):
    """Assign physical literals, then extend sequential chains by binary closure."""
    _,states,_,_=replay(p,key);n=p['n'];pool=built['pool'];top=pool.top
    assigned={};queue=collections.deque()
    def assign(lit):
        ident=abs(lit);value=lit>0
        if ident in assigned:assert assigned[ident]==value
        else:assigned[ident]=value;queue.append(lit)
    action_indices=[rows.index(t) for rows,t in zip(built['ls'],key['actions'])]
    support=[]
    for t in key['actions']:
        moved=[i for i in range(n) if t[i]!=i]
        if moved:
            u=min(moved);support.append([u,t[u],t[t[u]]])
        else:support.append([n,n,n])
    for ident in range(1,top+1):
        name=pool.obj(ident)
        if not isinstance(name,tuple):continue
        tag=name[0]
        if tag=='a':value=name[2]==action_indices[name[1]]
        elif tag=='i':value=key['deck'][name[2]]==name[1]
        elif tag=='m':value=key['actions'][name[1]][name[3]]==(name[2]-1)%n
        elif tag=='p':value=states[name[1]][name[3]][name[2]]==name[4]
        elif tag=='s':value=support[name[1]][name[2]]==name[3]
        elif tag=='h':
            b,c,t,r=name[1:];a=p['words'][b][t-1];site=support[a][r]
            value=site<n and (site+1)%n==states[b][t-1][c]
        else:raise AssertionError('unexpected semantic variable')
        assign(ident if value else -ident)
    implications=collections.defaultdict(list)
    for clause in built['clauses']:
        if len(clause)==1:assign(clause[0])
        elif len(clause)==2:
            u,v=clause;implications[-u].append(v);implications[-v].append(u)
    while queue:
        lit=queue.popleft()
        for consequence in implications[lit]:assign(consequence)
    assert len(assigned)==top,'nonunique/unassigned auxiliary requires explicit extension'
    model=[i if assigned[i] else -i for i in range(1,top+1)]
    output={'key':key,'arm':arm,'full_model':model,
            'auxiliary':E.extract_aux(pool,{v for v in model if v>0},n,len(p['reads']))}
    complete_check(p,output,built)
    return output


def archive():
    E.verify();E.clock('before compact receipt and explicit auxiliary extension archive')
    sealed=E.read(E.R/'OUTPUT_SEAL.json');rows=[]
    for entry in sealed['rows']:
        s=entry['seed'];a=entry['arm'];path=E.G/'main'/'solver'/f'output_{s}_{a}.json'
        assert E.digest(path)==entry['hash'];o=E.read(path)
        if o['status']=='SAT':
            p=E.read(E.G/'main'/'solver'/f'packet_{s}.json');b=E.engine(p,a,build_only=True)
            extension=extend(p,o['key'],a,b)
            assert extension['full_model']==o['full_model'] and extension['auxiliary']==o['auxiliary']
        receipt={k:v for k,v in o.items() if k not in ('full_model','auxiliary')}
        rows.append({'seed':s,'arm':a,'output':receipt,'sealed_output_hash':entry['hash'],
                     'persistence':E.read(path.with_suffix('.persistence.json'))})
    result={'immutable_timing_receipts':True,'timing_reruns':0,'rows':rows,
            'witness_extension':'physical semantic values plus binary closure of retained sequential exactly-one chains',
            'all_original_full_models_reproduced_exactly':True}
    E.dump(E.R/'TIMING_RECEIPTS.json',result)
    E.clock('compact immutable receipt and full model extension checkpoint')
    return result


def rehydrate(destination):
    assert destination.is_relative_to(E.G) and not destination.exists()
    receipt=E.read(E.R/'TIMING_RECEIPTS.json');assert receipt['immutable_timing_receipts']
    hashes=E.generate(destination,[(s,20,6) for s in E.MAIN])
    assert hashes==E.read(E.R/'OUTPUT_SEAL.json')['packets']
    for row in receipt['rows']:
        s=row['seed'];a=row['arm'];p=E.read(destination/'solver'/f'packet_{s}.json')
        out=dict(row['output']);built=E.engine(p,a,build_only=True)
        cnf=destination/'solver'/f'output_{s}_{a}.cnf';E.write_cnf(cnf,built['pool'].top,built['clauses'])
        assert E.digest(cnf)==out['cnf']
        if out['status']=='SAT':out.update(extend(p,out['key'],a,built))
        path=destination/'solver'/f'output_{s}_{a}.json';E.dump(path,out)
        assert E.digest(path)==row['sealed_output_hash']
        E.dump(path.with_suffix('.persistence.json'),row['persistence'])
    return destination


if __name__=='__main__':
    E.verify()
    if sys.argv[1]=='archive':archive()
    elif sys.argv[1]=='rehydrate':rehydrate(Path(sys.argv[2]).resolve())
    else:raise ValueError(sys.argv[1])
