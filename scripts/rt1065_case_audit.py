from rt1065_common import *
def graph(maps):
    adj=[set() for _ in range(83)]
    for f in maps:
        for a,b in f.items():adj[a].add(b);adj[b].add(a)
    out=[];seen=set()
    for a in range(83):
        if a in seen:continue
        todo=[a];seen.add(a)
        for x in todo:
            for y in adj[x]-seen:todo.append(y);seen.add(y)
        out.append(sorted(todo))
    return sorted(out,key=lambda p:(-len(p),p))
def main():
    clock('robustness_receipt_audit_start');hits=read(R/'MAPS1065.json');rows=read(G/'removal_1_details1065.json')+read(G/'removal_2_details1065.json')
    assert {tuple(r['removed']) for r in rows}==set(itertools.combinations(range(18),1))|set(itertools.combinations(range(18),2))
    counters=collections.Counter();lost=[];witnesses=[]
    for row in rows:
        kept=[i for i in range(18) if i not in row['removed']];assert row['original_indices']==kept;maps=[dict(hits[i]['arrows']) for i in kept];cc=graph(maps);forced={a for p in cc if len(p)>1 for a in p}
        for machine,r in row['models'].items():
            counters['model_cases']+=1
            if not r['refuted']:
                p=r.get('partition');status=p.get('status') if p else 'NO_OBSTRUCTION';lost.append(dict(machine=machine,removed=row['removed'],status=status))
                if p and 'blocks' in p:
                    label={a:i for i,b in enumerate(p['blocks']) for a in b};assert len(label)==81;inactive=set(p['inactive']);assert set(range(83))-set(label)==inactive
                    assert all((label[a]==label[c])==(label[f[a]]==label[f[c]]) for f in maps for a,c in itertools.combinations(sorted(set(f)&set(label)),2));witnesses.append(dict(machine=machine,removed=row['removed'],blocks=p['blocks'],inactive=p['inactive']))
                continue
            if r['method']=='orbit':assert len(cc[0])==r['largest'] and r['largest']>r['limit'];counters['orbit_certificates']+=1
            c=r.get('certificate')
            if c and 'word' in c:
                image={x:x for x in range(83)}
                for code in c['word']:
                    f=maps[code//2] if code%2==0 else {b:a for a,b in maps[code//2].items()};image={x:f[y] for x,y in image.items() if y in f}
                assert len(c['fixed_active'])>c['bound'] and c['moved'];assert all(image[x]==x for x in c['fixed_active']);assert all(image[x]==y and x!=y for x,y in c['moved'])
                if 'forced' in r['method'] or 'max_two_fixed' in r['method']:assert all(x in forced for x in c['fixed_active'])
                counters['word_certificates']+=1
            elif c and 'path' in c:
                f=maps[c['map']];a,b,d=c['path'];assert f[a]==b and f[b]==d and a!=b and d!=a;assert all(x in forced and f[x]==x for x in c['fixed']);counters['dihedral_path_certificates']+=1
            if r['method']=='partition':assert r['partition']['status']=='INFEASIBLE';counters['solver_unsat_results']+=1
    assert counters['model_cases']==171*12
    write(R/'ROBUSTNESS_RECOUNT1065.json',dict(status='PASS',counters=dict(counters),lost_certificates=lost,explicit_partition_witnesses=witnesses,partition_witness_count=len(witnesses),scope='BFS arrow components, scalar word/path replay under each exact removal, complete removal-set coverage and direct validation of any SAT block witness. Solver UNSAT results are authenticated outputs, not separately DRAT-checked proofs.'))
    clock('robustness_receipt_audit_checkpoint',cases=counters['model_cases'],partition_witnesses=len(witnesses))
if __name__=='__main__':main()
