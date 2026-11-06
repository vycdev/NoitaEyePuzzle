"""Exact naming-quotient circuit for a letter-selected puzzle deck.

At reset the deck contains origin numbers. Each observed glyph shares one
emitted-origin variable; distinct glyph variables are AllDifferent. Thus the
observed and emitted equality patterns coincide, exactly the condition that
the observed partial map extends to a bijection. Unseen glyphs are represented
by an explicit permutation family, never silently fixed as part of the key set.
"""
from nf1136_models import *
from ortools.sat.python import cp_model

def literal_encode(kind,k,naming,pt,n=83,A=27):
    # Separate PUSH positions, rather than the production PULL transition.
    pushes=[]
    for pull in actions(kind,k,n,A):
        push=[0]*n
        for dest,src in enumerate(pull):push[src]=dest
        pushes.append(push)
    out=[]
    for row in pt:
        pos=list(range(n));cy=[]
        for a in row:
            origin=pos.index(a);cy.append(naming[origin])
            pos=[pushes[a][x]for x in pos]
        out.append(cy)
    return out

def literal_decode(kind,k,naming,ct,n=83,A=27):
    inv=[0]*n
    for origin,g in enumerate(naming):inv[g]=origin
    pushes=[]
    for pull in actions(kind,k,n,A):
        push=[0]*n
        for dest,src in enumerate(pull):push[src]=dest
        pushes.append(push)
    pt=[]
    for row in ct:
        pos=list(inv);text=[]
        for g in row:
            a=pos[g]
            if a>=A:return None
            text.append(a);pos=[pushes[a][x]for x in pos]
        pt.append(text)
    return pt

def expand_family(w,n):
    nm=w['naming'];missing_g=w['unused_glyphs'];missing_o=w['unused_origins']
    for gs in itertools.permutations(missing_g):
        x=list(nm)
        for o,g in zip(missing_o,gs):x[o]=g
        yield tuple(x)

def build(kind,k,ct,n=83,A=27,disable_equality=False):
    start=time.monotonic();model=cp_model.CpModel();used=sorted(set(sum(ct,[])))
    origins={g:model.new_int_var(0,n-1,f'g{g}')for g in used}
    if not disable_equality:model.add_all_different(list(origins.values()))
    U=actions(kind,k,n,A);unique=list(dict.fromkeys(U));classes=[unique.index(u)for u in U]
    # A shared glyph prefix has a unique inverse plaintext for every naming.
    # Sharing those deterministic states preserves all legal keys.
    nodes=[dict(deck=list(range(n)),children={},a=None)];paths=[];transitions=0
    for b,row in enumerate(ct):
        node=0;path=[]
        for t,g in enumerate(row):
            parent=nodes[node]
            if g not in parent['children']:
                idx=len(nodes);a=model.new_int_var(0,A-1,f'a{idx}')
                emitted=origins[g]if not disable_equality else model.new_int_var(0,n-1,f'mut{idx}')
                model.add_element(a,parent['deck'][:A],emitted)
                group=model.new_int_var(0,len(unique)-1,f'u{idx}')
                model.add_allowed_assignments([a,group],[(a_,c)for a_,c in enumerate(classes)])
                deck=[]
                for site in range(n):
                    choices=[parent['deck'][u[site]]for u in unique]
                    if all(isinstance(x,int)for x in choices)and len(set(choices))==1:deck.append(choices[0])
                    elif len(choices)==1:deck.append(choices[0])
                    else:
                        v=model.new_int_var(0,n-1,f'd{idx}_{site}');model.add_element(group,choices,v);deck.append(v);transitions+=1
                nodes.append(dict(deck=deck,children={},a=a));parent['children'][g]=idx
            node=parent['children'][g];path.append(node)
        paths.append(path)
    validation=model.validate();assert not validation,validation
    return model,origins,nodes,paths,dict(build_seconds=time.monotonic()-start,trie_nodes=len(nodes)-1,deck_elements=transitions,distinct_actions=len(unique),variables=len(model.proto.variables),constraints=len(model.proto.constraints),observed_glyphs=len(used))

class Collector(cp_model.CpSolverSolutionCallback):
    def __init__(self,kind,k,ct,n,A,origins,nodes,paths,mutant=False):
        super().__init__();self.keys=[];self.kind=kind;self.k=k;self.ct=ct;self.n=n;self.A=A;self.origins=origins;self.nodes=nodes;self.paths=paths;self.mutant=mutant
    def on_solution_callback(self):
        pt=[[self.value(self.nodes[i]['a'])for i in path]for path in self.paths]
        if self.mutant:
            self.keys.append(dict(mechanical=self.k,mutant=True,text=pt));self.stop_search();return
        nm=[-1]*self.n
        for g,v in self.origins.items():nm[self.value(v)]=g
        missing_o=[i for i,g in enumerate(nm)if g<0];missing_g=sorted(set(range(self.n))-set(self.origins))
        w=dict(mechanical=self.k,naming=nm,unused_origins=missing_o,unused_glyphs=missing_g,multiplicity=math.factorial(len(missing_o)),text=pt)
        full=next(expand_family(w,self.n));assert literal_encode(self.kind,self.k,full,pt,self.n,self.A)==self.ct
        assert literal_decode(self.kind,self.k,full,self.ct,self.n,self.A)==pt
        self.keys.append(w)

def solve_setting(kind,k,ct,label,cap,n=83,A=27,disable_equality=False):
    start=time.monotonic();model,origins,nodes,paths,info=build(kind,k,ct,n,A,disable_equality)
    remaining=cap-(time.monotonic()-start)
    if remaining<=0:return dict(mechanical=k,status='CAPPED',reason='build_budget',keys=[],seconds=time.monotonic()-start,**info)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=remaining
    solver.parameters.enumerate_all_solutions=not disable_equality;solver.parameters.random_seed=1136
    solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
    log=G/f'outputs/{label}_k{k}.log'
    cb=Collector(kind,k,ct,n,A,origins,nodes,paths,disable_equality)
    with log.open('w')as f:
        solver.log_callback=lambda s:f.write(s+'\n')
        status=solver.solve(model,cb)
    done=status in [cp_model.OPTIMAL,cp_model.INFEASIBLE]
    return dict(mechanical=k,status='COMPLETE'if done else'CAPPED',solver_status=solver.status_name(status),keys=cb.keys,seconds=time.monotonic()-start,conflicts=solver.num_conflicts,branches=solver.num_branches,solver_wall_seconds=solver.wall_time,response=solver.response_stats(),log=pin(log),**info)

def enumerate_keys(kind,ct,label,cap=600,n=83,A=27,settings=range(4),disable_equality=False):
    start=time.monotonic();rows=[];settings=list(settings)
    for i,k in enumerate(settings):
        remaining=start+cap*(i+1)/len(settings)-time.monotonic()
        row=solve_setting(kind,k,ct,label,max(.001,remaining),n,A,disable_equality);rows.append(row)
        write(G/f'outputs/{label}.progress.json',dict(label=label,settings=rows,seconds=time.monotonic()-start))
    keys=[w for r in rows for w in r['keys']]
    obj=dict(model=kind,status='COMPLETE'if all(r['status']=='COMPLETE'for r in rows)else'CAPPED',keys=keys,key_families=len(keys),key_count=sum(w.get('multiplicity',1)for w in keys),key_count_kind='exact'if all(r['status']=='COMPLETE'for r in rows)else'lower_bound',settings=[{k:v for k,v in r.items()if k!='keys'}for r in rows],seconds=time.monotonic()-start,cap=cap,n=n,A=A)
    write(G/f'outputs/{label}.json',obj);return obj

if __name__=='__main__':
    kind,inp,label,cap=sys.argv[1:];obj=enumerate_keys(kind,read(inp)['ciphertext'],label,float(cap))
    print(json.dumps({k:obj[k]for k in ['status','key_count','key_families','seconds']}),flush=True)
