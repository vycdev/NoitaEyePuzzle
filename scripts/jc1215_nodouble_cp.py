"""Construct synthetic puzzle passages at public offsets under a supplied key.

This does not solve or load the Eye ciphertext.  All symbol variables below
are new synthetic symbols; the public coordinates alone specify the pattern.
"""
from jc1215_common import *
from jc1215_models import rankperm,chart,encode,replay,legal
from ortools.sat.python import cp_model
def main(ip,op):
    req=read(ip);cfg=req['config'];key=req['key'];sigma=req['sigma'];base=req['plaintext'];maps=req['maps'];mask=req['mask'];legal(cfg,key,sigma)
    assert len(set(key['tau']))==1
    flat=[sum(L[:b]) for b in range(9)];free=set()
    for m in maps:
        for b,s in [(m['i'],m['s']),(m['j'],m['u'])]:free.update((b,t) for t in range(s,s+m['n']))
    if mask:free.update((b,t) for b in [0,1] for t in range(49))
    if req.get('no_doubles'):
        initial=encode(cfg,key,sigma,base)
        for b,row in enumerate(initial):
            for t in range(1,len(row)):
                if row[t]==row[t-1]:free.update([(b,t-1),(b,t)])
    tree=read(ROOT/'results/famdiv2_1148_20261106/OPENINGTREE1148.json');names=tree['names'];forks=[(names.index(x['a']),names.index(x['b']),x['length']) for x in tree['pairwise_common_prefix']]
    while True:
        old=len(free)
        for a,b,n in forks:
            for t in range(n):
                if (a,t) in free or (b,t) in free:free.update([(a,t),(b,t)])
        if len(free)==old:break
    model=cp_model.CpModel();av=[];gv=[]
    for b,n in enumerate(L):
        for t in range(n):
            a=model.new_int_var(0,26,f'a{b}_{t}')
            if (b,t) not in free:model.add(a==base[b][t])
            v=key['tau'][0] if t else 0
            h=((t if t<49 else t-ALIGN[b]+key['offsets'][b])+v)%key['period']+key['period']*key['rank']
            table=[]
            for letter in range(27):
                x=(key['multiplier']*pow(letter+1,key['power'],83)+key['shift'])%83;g=rankperm(cfg['base_name'],h)[x]
                if t>=49:g=chart(b)[g]
                table.append(sigma[g])
            g=model.new_int_var_from_domain(cp_model.Domain.from_values(table),f'g{b}_{t}');model.add_element(a,table,g);av.append(a);gv.append(g)
    if req.get('no_doubles'):
        for b,n in enumerate(L):
            for t in range(1,n):model.add(gv[flat[b]+t]!=gv[flat[b]+t-1])
    for a,b,n in forks:
        for t in range(n):model.add(av[flat[a]+t]==av[flat[b]+t])
        model.add(av[flat[a]+n]!=av[flat[b]+n])
    eqcache={}
    def equal(i,j):
        if i==j:return model.new_constant(1)
        p=tuple(sorted((i,j)))
        if p not in eqcache:
            q=model.new_bool_var(f'e{p[0]}_{p[1]}');model.add(gv[i]==gv[j]).only_enforce_if(q);model.add(gv[i]!=gv[j]).only_enforce_if(q.Not());eqcache[p]=q
        return eqcache[p]
    if mask:
        for t,yes in enumerate(tree['mask49']):model.add(equal(t,flat[1]+t)==int(yes))
    for z,m in enumerate(maps):
        xx=[flat[m['i']]+m['s']+k for k in range(m['n'])];yy=[flat[m['j']]+m['u']+k for k in range(m['n'])]
        for k in range(m['n']):
            for j in range(k):model.add(equal(xx[k],xx[j])==equal(yy[k],yy[j]))
        # Same richness and nonliteral criteria as the frozen independent
        # passage detector; all-unique matching windows cannot count.
        first=[model.new_constant(1)]
        for k in range(1,m['n']):
            q=model.new_bool_var(f'new{z}_{k}');earlier=[equal(xx[k],xx[j]) for j in range(k)];model.add_bool_and([v.Not() for v in earlier]).only_enforce_if(q);model.add_bool_or(earlier).only_enforce_if(q.Not());first.append(q)
        model.add(sum(first)<=m['n']-3);model.add(sum(equal(x,y) for x,y in zip(xx,yy))<=m['n']//4)
    # Retained source is a hint in freed passages, not a language objective.
    for a,val in zip(av,sum(base,[])):model.add_hint(a,val)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=req['cap'];solver.parameters.random_seed=req['seed']%2000000000;solver.parameters.max_memory_in_mb=4096
    status=solver.solve(model);out=dict(status=solver.status_name(status),seconds=solver.wall_time,branches=solver.num_branches,conflicts=solver.num_conflicts,free_plaintext_cells=len(free),maps=len(maps),mask=mask,key_scope='Supplied fresh key and fixed public-corpus letters outside freed feature cells; not the full unknown-key design',memory_megabytes=4096)
    if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
        values=[solver.value(a) for a in av];pt=[values[flat[b]:flat[b]+n] for b,n in enumerate(L)];ct=encode(cfg,key,sigma,pt);assert replay(cfg,key,sigma,pt)==ct
        out.update(plaintext=pt,ciphertext=ct,key=key,sigma=sigma,config=cfg,source_letters_retained=sum(a==b for a,b in zip(values,sum(base,[]))),physical_reencryption=True)
    write(op,out)
if __name__=='__main__':main(sys.argv[1],sys.argv[2])
