"""Static decoder equivalence and exact C12 source-contract verification."""
from cb1236_common import *

def main():
    clock('adapter_audit');tests=[]
    targets={'model':{'config','draw','legal','T','encode','replay','result_key','check'},'runtime':{'vec','rows','serialize','Native','fullcrib'},'prefilter':{'prefilter'},'sources':{'source_packet','Corpus'}}
    for module,names in targets.items():
        def selected(p):return {n.name:ast.unparse(n)for n in ast.parse(p.read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names}
        old=selected(ROOT/f'scripts/cr1235_{module}.py');new=selected(ROOT/f'scripts/cb1236_{module}.py');assert set(old)==set(new)==names
        for n in names:
            assert old[n].replace('SOURCES1235.json','SOURCES1236.json')==new[n],(module,n)
        tests.append(dict(module=module,functions=sorted(names),unchanged_scientific_AST=True))
    from cb1236_collect import summary
    prefix=[]
    for n,cap,want in[(4,None,'MENU_EXCESS'),(3,None,'NO_MENU_EXCESS'),(4,2,'NO_MENU_EXCESS')]:
        rows={f'{kind}_{i}':dict(kind=kind,index=i,status='SAT'if kind=='real'else'CAPPED'if i==cap else'UNSAT')for i in range(n)for kind in('real','decoy')};x=summary(rows);assert x['MENU_EXCESS']==want;prefix.append(x)
    from cb1236_bank import tie_classes,tie_filter
    s3=read(G/'S3.json');projected=[c for c in s3['classes']if sum(t<12 for b,t in c)>1];opening=tie_classes();tuples=[]
    # Symbolic equality support, not a source/key recovery plant.
    text=[[f'{b}:{t}'for t in range(12)]for b in range(9)]
    for cl in projected:
        present=[(b,t)for b,t in cl if t<12];a=present[0];label=text[a[0]][a[1]]
        for b,t in present:text[b][t]=label
    assert tie_filter(text)['kept']
    for cl in projected[:8]:
        b,t=next((b,t)for b,t in cl if t<12);bad=[r[:]for r in text];bad[b][t]='fault';assert not tie_filter(bad)['kept'];tuples.append(dict(cell=[b,t],caught=True))
    dump('ADAPTER_AUDIT1236',dict(utc=utc(),status='PASS',scientific_ASTs=tests,summary_source=pin(ROOT/'scripts/cf1232_job.py'),prefix_checks=prefix,C12_S3_symbolic_support=True,projected_rank=sum(sum(t<12 for b,t in c)-1 for c in projected),symbolic_tie_faults=tuples,no_fresh_recovery_plants=True,no_Eye_input=True))

if __name__=='__main__':main()
