"""Exact puzzle naming circuit with compositional shared-prefix relations.

A table row records the two reader choices, the second emission's origin in
its incoming deck, and the composed transport. Incoming origin names remain
variables. Thus this finite relation factors shared prefix paths without
enumerating the exponential Cartesian product of their boundary states.
"""
from nf1138_models import *
from ortools.sat.python import cp_model
# Load pure old functions without importing its path-mutating common module.
defs(ROOT/'scripts/nf1136_circuit.py',{'literal_encode','literal_decode','expand_family','Collector'},globals())

@lru_cache(None)
def table(kind,k,n=83,A=27):
    U=actions(kind,k,n,A);comps=[];index={};rows=[]
    for a in range(A):
        for b in range(A):
            comp=tuple(U[a][U[b][s]]for s in range(n))
            if comp not in index:index[comp]=len(comps);comps.append(comp)
            rows.append((a,b,U[a][b],index[comp]))
    return tuple(rows),tuple(comps)

def build(kind,k,ct,n=83,A=27,disable_equality=False,table_on=True,passages=()):
    start=time.monotonic();model=cp_model.CpModel();used=sorted(set(sum(ct,[])))
    origins={g:model.new_int_var(0,n-1,f'g{g}')for g in used}
    if not disable_equality:model.add_all_different(list(origins.values()))
    U=actions(kind,k,n,A);unique=list(dict.fromkeys(U));classes=[unique.index(u)for u in U]
    nodes=[dict(deck=list(range(n)),children={},a=None,count=0,g=None)];paths=[]
    for row in ct:
        p=0;path=[]
        for g in row:
            if g not in nodes[p]['children']:
                idx=len(nodes);nodes.append(dict(deck=None,children={},a=None,count=0,g=g));nodes[p]['children'][g]=idx
            p=nodes[p]['children'][g];nodes[p]['count']+=1;path.append(p)
        paths.append(path)
    transitions=0;blocks=0;plain=0
    def selected(ix,choices,name):
        nonlocal transitions
        if len(choices)==1 or all(isinstance(x,int)for x in choices)and len(set(choices))==1:return choices[0]
        v=model.new_int_var(0,n-1,name);model.add_element(ix,choices,v);transitions+=1;return v
    def emit(idx,parent,reader=None):
        a=model.new_int_var(0,A-1,f'a{idx}');nodes[idx]['a']=a
        emitted=origins[nodes[idx]['g']]if not disable_equality else model.new_int_var(0,n-1,f'mut{idx}')
        model.add_element(a if reader is None else reader,parent[:A]if reader is None else parent,emitted)
        return a
    def visit(parent_idx):
        nonlocal blocks,plain
        parent=nodes[parent_idx]['deck']
        for idx in nodes[parent_idx]['children'].values():
            node=nodes[idx];a=emit(idx,parent)
            # Factor only globally shared chains; no source/copy premise.
            if table_on and node['count']>1 and len(node['children'])==1:
                nxt=next(iter(node['children'].values()))
                if nodes[nxt]['count']>1:
                    rows,comps=table(kind,k,n,A)
                    relative=model.new_int_var(0,n-1,f'e{nxt}')
                    b=emit(nxt,parent,relative);combo=model.new_int_var(0,len(comps)-1,f'c{idx}')
                    model.add_allowed_assignments([a,b,relative,combo],rows)
                    nodes[nxt]['deck']=[selected(combo,[parent[u[s]]for u in comps],f'd{nxt}_{s}')for s in range(n)]
                    blocks+=1;visit(nxt);continue
            group=model.new_int_var(0,len(unique)-1,f'u{idx}')
            model.add_allowed_assignments([a,group],[(a_,c)for a_,c in enumerate(classes)])
            node['deck']=[selected(group,[parent[u[s]]for u in unique],f'd{idx}_{s}')for s in range(n)]
            plain+=1;visit(idx)
    visit(0)
    for bi,ti,bj,tj,length in passages:
        for d in range(length):model.add(nodes[paths[bi][ti+d]]['a']==nodes[paths[bj][tj+d]]['a'])
    validation=model.validate();assert not validation,validation
    return model,origins,nodes,paths,dict(build_seconds=time.monotonic()-start,trie_nodes=len(nodes)-1,deck_elements=transitions,distinct_actions=len(unique),variables=len(model.proto.variables),constraints=len(model.proto.constraints),observed_glyphs=len(used),table_blocks=blocks,ordinary_steps=plain,table_on=table_on,passage_cells=sum(x[-1]for x in passages))

def solve(kind,k,ct,label,cap=60,n=83,A=27,table_on=True,first=True,passages=(),disable_equality=False):
    write(G/f'inputs/{label}.json',dict(ciphertext=ct))
    start=time.monotonic();model,origins,nodes,paths,info=build(kind,k,ct,n,A,disable_equality,table_on,passages)
    remaining=cap-(time.monotonic()-start)
    if remaining<=0:return dict(status='CAPPED',reason='build_budget',keys=[],seconds=time.monotonic()-start,conflicts=0,branches=0,**info)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=remaining
    solver.parameters.enumerate_all_solutions=not disable_equality;solver.parameters.random_seed=1138;solver.parameters.stop_after_first_solution=first
    cb=Collector(kind,k,ct,n,A,origins,nodes,paths,disable_equality);status=solver.solve(model,cb)
    complete=status in [cp_model.OPTIMAL,cp_model.INFEASIBLE]and not(first and cb.keys)
    obj=dict(model=kind,n=n,A=A,mechanical=k,status='COMPLETE'if complete else'WITNESS'if cb.keys else'CAPPED',solver_status=solver.status_name(status),keys=cb.keys,key_families=len(cb.keys),complete_key_set=complete,seconds=time.monotonic()-start,conflicts=solver.num_conflicts,branches=solver.num_branches,response=solver.response_stats(),**info)
    write(G/f'outputs/{label}.json',obj);return obj

def packet(ct,label,cap=60,first=True,settings=range(4),table_on=True,passages=()):
    start=time.monotonic();rs=[];keys=[];settings=list(settings)
    write(G/f'inputs/{label}.json',dict(ciphertext=ct))
    for i,k in enumerate(settings):
        remaining=max(.001,start+cap*(i+1)/len(settings)-time.monotonic())
        o=solve('STABLE_EXTRACT',k,ct,f'{label}_k{k}',remaining,first=first,table_on=table_on,passages=passages)
        keys+=o['keys'];rs.append({q:v for q,v in o.items()if q!='keys'})
    complete=all(x['complete_key_set']for x in rs)
    status='UNSAT'if complete and not keys else'COMPLETE'if complete else'WITNESS'if keys else'CAPPED'
    out=dict(model='STABLE_EXTRACT',n=83,A=27,status=status,keys=keys,key_families=len(keys),complete_key_set=complete,settings=rs,seconds=time.monotonic()-start,cap=cap,conflicts=sum(r['conflicts']for r in rs),branches=sum(r['branches']for r in rs))
    write(G/f'outputs/{label}.json',out);return out
