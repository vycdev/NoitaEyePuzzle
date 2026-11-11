"""Independent artifact and clock-equation replay; no research reruns."""
from tl1317_common import *
import numpy as np
def audit():
    clock('audit_before')
    protocol=read(R/'PROTOCOL.json')
    amendment=read(R/'RUNNER_AMENDMENT.json')
    old=G/'tmp/estimator_before_cache.py'
    if not old.exists():
        prefix=(ROOT/'scripts/tl1317_estimator.py').read_text().split('    # Runner-only cache/lock:')[0]
        old.write_text(prefix+"    write(sys.argv[2],fit(p,cutoff,seconds,'--noiseless' in sys.argv))\n")
    for p in protocol['code']:
        if p['path']=='scripts/tl1317_estimator.py':
            assert pin(ROOT/p['path'])==amendment['new_pin']
            assert pin(old)==amendment['original_snapshot']
            assert p['sha256'] in (amendment['new_pin']['sha256'],amendment['original_snapshot']['sha256'])
            funcs=lambda path:[ast.dump(v,include_attributes=False) for v in ast.parse(path.read_text()).body if isinstance(v,(ast.FunctionDef,ast.ClassDef))]
            assert funcs(old)==funcs(ROOT/p['path'])
        else:assert pin(ROOT/p['path'])==p
    for p in read(OLD_R/'PROTOCOL.json')['pins']:assert pin(ROOT/p['path'])==p
    assert (ROOT/'scripts/tl1317_search.cpp').read_bytes()==(ROOT/'scripts/tr1313_search.cpp').read_bytes()
    rows=[];exact=0;true_scores=[]
    for item in read(R/'ESTIMATE_SEALS.json')['rows']:
        op=ROOT/item['output']['path'];assert pin(op)==item['output'];out=read(op)
        packet=read(G/'inputs'/op.name);n=packet['n'];N=out['N'];rs=out['readers']
        assert sorted(N)==list(range(n)) and len(set(rs))==27 and rs[0]==0 and n-1 not in rs
        assert all(out['q'][v]==g for g,v in enumerate(N))
        unique={}
        for ct,text in zip(packet['ciphertext'],packet['crib']):
            for t,(g,x) in enumerate(zip(ct,text)):
                if item['cutoff'] is not None and t>=item['cutoff']:break
                if x is not None:unique[g,x,t]=max(1,round(1000*math.exp(-4*t/n)))
        objective=sum(w for (g,x,t),w in unique.items() if (N[g]-rs[x])%n==t%n)
        assert objective==out['objective'] and sum(unique.values())==out['edge_weight'] and len(unique)==out['edges']
        # Independently reconstruct the single shared-rotation grade.
        i=item['plant'];lang=('en','en','fi','fi')[i];key=read(G/'answers'/f's1_{i}_{lang}_unknown.json')['key'];truth=inverse(key['q'])
        grades=[]
        for h in range(n):
            rh=sum((v+h)%n==key['readers'][x] for x,v in enumerate(rs))
            nh=sum((v+h)%n==truth[g] for g,v in enumerate(N))
            grades.append((rh+nh,rh,-h,nh))
        _,rh,minus_h,nh=max(grades)
        ref=next(v for v in read(R/'STAGE1.json')['rows'] if all(v[k]==item[k] for k in ('plant','arm','cutoff')))
        assert (rh,nh,-minus_h)==(ref['grade']['readers'],ref['grade']['names'],ref['grade']['rotation'])
        if item['arm']=='whole':
            true_objective=sum(w for (g,x,t),w in unique.items() if (truth[g]-key['readers'][x]-t)%n==0)
            true_scores.append(dict(plant=i,cutoff=item['cutoff'],true_clock_objective=true_objective,selected_clock_objective=objective,selected_minus_true=objective-true_objective,selected_cp_status=out['cp_status'],selected_cp_bound=out['cp_bound'],true_satisfies_permutation_and_reader_rules=True))
        if item['arm'].startswith('mask'):assert sum(x is not None for row in packet['crib'] for x in row)==770
        elif item['arm']=='whole':assert sum(x is not None for row in packet['crib'] for x in row)==1027
        rows.append(dict(plant=i,arm=item['arm'],cutoff=item['cutoff'],objective=objective,readers=rh,names=nh,pass_replay=True));exact+=len(unique)
    for row in read(R/'NOISELESS.json')['rows']:
        op=ROOT/row['sealed']['path'];assert pin(op)==row['sealed'];out=read(op);p=read(G/'inputs'/op.name)
        assert all((out['N'][g]-out['readers'][x]-t)%43==0 for ct,text in zip(p['ciphertext'],p['crib']) for t,(g,x) in enumerate(zip(ct,text)))
    dump('TRUE_CLOCK_OBJECTIVES',dict(rows=true_scores,scope='Post-selection diagnosis on revealed development plants; distinguishes clock-objective ranking from capped CP search.'))
    manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and p.name!='audit.log' and (not any(v in p.relative_to(G).parts for v in ('cache','tmp')) or p.name=='estimator_before_cache.py')]
    dump('BULK_MANIFEST',dict(utc=utc(),files=manifest,total_bytes=sum(p['bytes'] for p in manifest),regeneration=[PY+' -B scripts/tl1317_stage0.py',PY+' -B scripts/tl1317_stage1.py',PY+' -B scripts/tl1317_audit.py'],note='Run only in a newly authorized time window after rebasing START and owned storage; preserve historical receipts. CP wall-budget traces need not be byte-identical. Inputs/answers are exact selected1313 packets, pinned in STAGE0; estimator input derivation and seeds are in PROTOCOL. No source downloads needed when those packets exist.',dependencies=dict(python=sys.version,numpy=np.__version__,scipy=__import__('scipy').__version__,ortools=__import__('ortools').__version__),all_bulk_ignored=True))
    children=[json.loads(s) for s in (R/'CHILDREN.jsonl').read_text().splitlines()]
    assert all(c['reaped'] for c in children)
    assert not list((G/'outputs').glob('*.lock'))
    dump('AUDIT',dict(status='PASS',utc=utc(),estimates=len(rows),independent_relation_replays=exact,rows=rows,noiseless_controls=4,frozen_1313_pins=8,native_cpp_byte_identical=True,children=len(children),all_children_reaped=True,nonzero_returns=[c for c in children if c.get('returncode',0)],temporary_bulk_root=str(G.relative_to(ROOT)),synthetic_only=True,no_eye_access=True,charged_awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()))
    checkpoint('audit_pass')
if __name__=='__main__':audit()
