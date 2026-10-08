"""Replay one frozen synthetic prefix under pair and corrected domain bounds."""
import importlib.util,json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PAIR=HERE/'pair_projection_gate.py'
DOMAIN=ROOT/'results/coordinate_largeblock_design_v1/domain_bound_v2/domain_bound_coordinate_dfs.py'
MENU=HERE/'V2_COMPARE_MENU.json'
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    start=json.loads((HERE/'V2_COMPARE_STARTED.json').read_text())
    for rel,h in start['pins'].items():assert sha(ROOT/rel)==h,rel
    execution=json.loads((HERE/'V2_COMPARE_EXECUTION.json').read_text())
    assert execution['started_sha256']==sha(HERE/'V2_COMPARE_STARTED.json')
    menu=json.loads(MENU.read_text())
    pair=load('pair_projection_gate',PAIR);dom=load('corrected_domain_bound',DOMAIN)
    scalar=[0]*18
    for i,v in enumerate([0,0,0,1,1,1,2]):scalar[i]=v
    for i,v in enumerate([0,1,2,0,1,2,0]):scalar[7+i]=v
    for i in range(4):scalar[14+i]=0
    body0=[tuple(scalar[i:i+3]) for i in range(0,18,3)]
    bodies=[body0]
    for b in range(1,4):bodies.append([((v:=((19*b+31*i+7)%125))//25,(v//5)%5,v%5) for i in range([6,5,5,5][b])])
    width=menu['width'];total=3*sum(map(len,bodies));triples=pair.triples_for(total,width)
    digits=[-1]*total;seq=pair.flatten(pair.transform(bodies[0],pair.AXES[0]));digits[:len(seq)]=seq
    left=len(seq);right=total;decoded=0;mandatory=0;support=[]
    for ti,(q0,q1,q2) in enumerate(triples):
        if all(q<left or q>=right for q in (q0,q1,q2)):
            value=25*digits[q0]+5*digits[q1]+digits[q2];decoded|=1<<ti;mandatory|=1<<value;support.append(value)
    pair_lb,pairs=pair.pair_projection_bound(triples,digits,left,right,set(support))
    domain_lb=dom.domain_lower_bound(triples,digits,left,right,decoded,mandatory)
    assert sorted(set(support))==menu['mandatory_support_expected']
    assert pair_lb==menu['pair_projection_bound_expected']
    result={'width':width,'prefix':menu['prefix'],'mandatory_support':sorted(set(support)),
        'mandatory_count':len(set(support)),'pair_projection_lb':pair_lb,'per_pair':pairs,
        'corrected_domain_packing_lb':domain_lb,'pair_rule_exceeds_domain_bound':pair_lb>domain_lb,
        'pins':start['pins'],'actual_input_read':False}
    (HERE/'V2_COMPARE_RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
