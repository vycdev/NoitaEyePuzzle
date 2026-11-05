"""Second exact block checker: reduced transported-pair CNF, Glucose4.
No import or execution of previous marathon screen implementations.
"""
from rt1065_common import *
def solve_partition(maps,b,seconds=60):
    import threading
    from pysat.solvers import Solver
    from pysat.card import CardEnc,EncType
    forced={v for f in maps for a,c in f.items() if a!=c for v in [a,c]}
    if len(forced)>81:return dict(status='UNSAT',reason='forced active size>81')
    reports=[]
    for inactive in itertools.combinations(sorted(set(range(83))-forced),2):
        active=sorted(set(range(83))-set(inactive));ps=list(itertools.combinations(active,2));ix={p:k for k,p in enumerate(ps)};parent=list(range(len(ps)))
        def root(i):
            while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
            return i
        def pair(a,c):return ix[(min(a,c),max(a,c))]
        for f in maps:
            for a,c in itertools.combinations(sorted(set(f)&set(active)),2):parent[root(pair(a,c))]=root(pair(f[a],f[c]))
        roots=sorted({root(i) for i in range(len(ps))});ids={r:k+1 for k,r in enumerate(roots)};eq={p:ids[root(i)] for p,i in ix.items()}
        rows=[[eq[(min(a,c),max(a,c))] for c in active if a!=c] for a in active]
        false={v for row in rows for v,n in collections.Counter(row).items() if n>b-1}
        clauses=[[-v] for v in sorted(false)];top=len(roots)
        if any(sum(v not in false for v in row)<b-1 for row in rows):reports.append(dict(status='UNSAT',inactive=inactive,reason='row capacity'));continue
        for row in rows:
            enc=CardEnc.equals(lits=[v for v in row if v not in false],bound=b-1,top_id=top,encoding=EncType.seqcounter);top=enc.nv;clauses.extend(enc.clauses)
        trans=set()
        for a,c,d in itertools.combinations(active,3):
            x,y,z=[eq[(min(i,j),max(i,j))] for i,j in [(a,c),(a,d),(c,d)]]
            for p,q,r in [(x,y,z),(x,z,y),(y,z,x)]:
                if p in false or q in false or r in [p,q]:continue
                trans.add((-min(p,q),-max(p,q),r))
        clauses.extend(sorted(trans));t=time.monotonic()
        # The timer sleeps; one numerical SAT worker only. It interrupts this
        # owned solver through its documented API and never touches processes.
        with Solver(name='g4',bootstrap_with=clauses,use_timer=True) as solver:
            timer=threading.Timer(seconds,solver.interrupt);timer.daemon=True;timer.start()
            try:status=solver.solve_limited(expect_interrupt=True)
            finally:timer.cancel()
            out=dict(status='SAT' if status is True else 'UNSAT' if status is False else 'UNKNOWN',inactive=list(inactive),seconds=time.monotonic()-t,clauses=len(clauses),variables=top,pair_classes=len(roots),stats=solver.accum_stats())
            if status:
                chosen={v for v in solver.get_model() if v>0};blocks=[];seen=set()
                for a in active:
                    if a in seen:continue
                    block=[a]+[c for c in active if a!=c and eq[(min(a,c),max(a,c))] in chosen];assert len(block)==b;blocks.append(sorted(block));seen.update(block)
                label={x:k for k,block in enumerate(blocks) for x in block};assert len(seen)==81
                assert all((label[a]==label[c])==(label[f[a]]==label[f[c]]) for f in maps for a,c in itertools.combinations(sorted(set(f)&set(active)),2))
                out['blocks']=blocks;return out
        reports.append(out)
    return dict(status='UNSAT' if all(r['status']=='UNSAT' for r in reports) else 'UNKNOWN',choices=reports)
if __name__=='__main__':
    from rt1065_screen import getmaps
    clock('sat_followup_start');hits=read(R/'MAPS1065.json');rows=[]
    for removed in [[0],[10]]:
        r=solve_partition(getmaps([h for k,h in enumerate(hits) if k not in removed]),3,120);rows.append(dict(removed=removed,result=r));print(removed,r['status'],flush=True)
    write(R/'SAT_FOLLOWUP1065.json',dict(rows=rows));clock('sat_followup_checkpoint')
