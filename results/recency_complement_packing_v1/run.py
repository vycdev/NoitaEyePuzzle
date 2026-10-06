"""Certify the packing bound after complete-partition complement filtering."""
from fractions import Fraction as F
import hashlib
import importlib.util
import json
from pathlib import Path

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
SOURCE=ROOT/'scripts/recency_packing_dual_audit.py'
CONTROL=ROOT/'results/recency_packing_dual_v1/controls/result.json'
CAT_COMPLETION=ROOT/'results/recency_complement_root_v1/actual/COMPLETION.json'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p):return {'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)}
def save(name,obj):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2);f.write('\n')


def main():
    metadata=json.loads(CAT_COMPLETION.read_bytes())
    assert metadata['status']=='COMPLETE'
    expected=metadata['result']
    controls=json.loads(CONTROL.read_bytes())
    assert controls['status']=='PASS' and controls['source']==pin(SOURCE)
    save('STARTED.json',{'source':pin(Path(__file__)),'lp_source':pin(SOURCE),
        'lp_controls':pin(CONTROL),'catalog_completion':pin(CAT_COMPLETION),'catalog':expected,
        'menu':{'labels':83,'candidate_family':'every catalog eligible_pools size1..3',
                'weight':'4-size','cap_seconds':55,'pivot_cap':4096,
                'certificate':'nonnegative label weights cover every eligible small pool; exact rational arithmetic',
                'integer_optimum':'claim only if an integer packing attains the dual upper bound'}})
    save('EXECUTION_STARTED.json',{'before_catalog_access':True,'catalog':expected})
    path=ROOT/expected['path'];assert sha(path)==expected['sha256']
    catalog=json.loads(path.read_bytes())
    assert catalog['status']=='COMPLETE' and catalog['tested']==95367
    pools=[tuple(s) for k in ('1','2','3') for s in catalog['eligible_pools'][k]]
    assert len(pools)==len(set(pools))
    spec=importlib.util.spec_from_file_location('lp_certificate',SOURCE)
    lp=importlib.util.module_from_spec(spec);spec.loader.exec_module(lp)
    try:
        objective,primal,dual,pivots,elapsed=lp.solve(83,pools)
        assert all(y>=0 for y in dual)
        assert all(sum((dual[a] for a in s),F())>=4-len(s) for s in pools)
        assert sum(dual,F())==objective
        integral=all(x in (0,1) for x in primal)
        witness=[]
        if integral:
            used=set();weight=0
            for s,x in zip(pools,primal):
                if x:
                    assert not used.intersection(s);used.update(s)
                    witness.append(list(s));weight+=4-len(s)
            assert weight==objective
        bound=(F(83)+objective)/4
        result={'status':'COMPLETE_EXACT_CERTIFICATE','catalog':expected,'candidate_count':len(pools),
            'dual':[str(y) for y in dual],'positive_dual':{str(i):str(y) for i,y in enumerate(dual) if y},
            'certified_packing_upper_bound':str(objective),'primal':[str(x) for x in primal],
            'pool_order':[list(s) for s in pools], 'integer_optimum_certified':integral,
            'packing_witness':witness,'observed_class_upper_bound':bound.numerator//bound.denominator,
            'pivots':pivots,'elapsed_seconds':elapsed,'full_partition_attainability':False,
            'plaintext_or_key':False,'scope':'Every full partition block has a legal complement, since unions of its other legal blocks are legal. The filtered catalog therefore contains every possible small block of a full partition.'}
    except lp.Cap:result={'status':'UNKNOWN_CAP','catalog':expected}
    save('RESULT.json',result)
    save('COMPLETION.json',{'status':result['status'],'result':pin(OUT/'RESULT.json')})
    print(json.dumps({k:v for k,v in result.items() if k not in ('dual','primal','pool_order','packing_witness')}))


if __name__=='__main__':main()
