"""Tiny exhaustive oracle and strict-gain fixture for the frozen pair bound."""
import itertools,json,hashlib,platform
from pathlib import Path
from pair_projection_gate import AXES,SCHEDULE,transform,flatten,triples_for,literal_decode,pair_projection_bound

HERE=Path(__file__).resolve().parent; MENU=json.loads((HERE/'frozen_menu.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def to_digits(v):return (v//25,(v//5)%5,v%5)

def make_bodies():
    lengths=MENU['body_lengths']; scalar=[0]*(3*lengths[0])
    for i,v in enumerate([0,0,0,1,1,1,2]):scalar[i]=v
    for i,v in enumerate([0,1,2,0,1,2,0]):scalar[7+i]=v
    for i in range(4):scalar[14+i]=0
    b0=[tuple(scalar[q:q+3]) for q in range(0,len(scalar),3)]
    bodies=[b0]
    for b in range(1,4):bodies.append([to_digits((19*b+31*i+7)%125) for i in range(lengths[b])])
    return bodies

def enumerate_assignments(bodies,width):
    records=[]; minimum=126
    for order in itertools.permutations(range(len(bodies))):
        for axes in itertools.product(range(6),repeat=len(bodies)):
            stream=[]
            for bi in order:stream.extend(flatten(transform(bodies[bi],AXES[axes[bi]])))
            support=set(literal_decode(stream,width)); minimum=min(minimum,len(support))
            li=0;ri=len(order)-1;path=[]
            for side in SCHEDULE[:len(bodies)]:
                if side=='L':bi=order[li];li+=1
                else:bi=order[ri];ri-=1
                path.append((bi,axes[bi]))
            records.append((tuple(path),len(support)))
    return records,minimum

def audit_prefixes(bodies,width):
    records,globalmin=enumerate_assignments(bodies,width)
    completion_min={}
    for path,score in records:
        for d in range(len(path)+1):
            key=path[:d];completion_min[key]=min(completion_min.get(key,126),score)
    total=3*sum(map(len,bodies));triples=triples_for(total,width);checked=0;strict=0;maxgap=0
    for path,min_completion in completion_min.items():
        digits=[-1]*total;left=0;right=total;mandatory=set()
        for depth,(bi,ai) in enumerate(path):
            seq=flatten(transform(bodies[bi],AXES[ai]));side=SCHEDULE[depth]
            if side=='L':nl=left+len(seq);nr=right;start=left
            else:nl=left;nr=right-len(seq);start=nr
            digits[start:start+len(seq)]=seq
            for q0,q1,q2 in triples:
                if all(q<nl or q>=nr for q in (q0,q1,q2)):
                    mandatory.add(25*digits[q0]+5*digits[q1]+digits[q2])
            left,right=nl,nr
        lb,_=pair_projection_bound(triples,digits,left,right,mandatory)
        assert lb<=min_completion,(width,path,lb,min_completion)
        checked+=1;strict+=lb<min_completion;maxgap=max(maxgap,min_completion-lb)
    return {'width':width,'full_assignments':len(records),'prefix_states_checked':checked,
            'global_min_support':globalmin,'strictly_below_exact_completion_min':strict,
            'maximum_slack':maxgap,'sound':True}

def gain_fixture(bodies):
    B=MENU['gain_fixture']['width'];n=sum(map(len,bodies));total=3*n
    triples=triples_for(total,B);digits=[-1]*total;seq=flatten(transform(bodies[0],AXES[0]));digits[:len(seq)]=seq
    left=len(seq);right=total;mandatory=set()
    for q0,q1,q2 in triples:
        if all(q<left or q>=right for q in (q0,q1,q2)):
            mandatory.add(25*digits[q0]+5*digits[q1]+digits[q2])
    lb,pairs=pair_projection_bound(triples,digits,left,right,mandatory)
    completion_min=126;count=0
    for tail_order in itertools.permutations((1,2,3)):
        order=(0,)+tail_order
        for tail_axes in itertools.product(range(6),repeat=3):
            axes=(0,)+tail_axes;stream=[]
            for bi in order:stream.extend(flatten(transform(bodies[bi],AXES[axes[bi]])))
            completion_min=min(completion_min,len(set(literal_decode(stream,B))));count+=1
    assert count==MENU['gain_fixture']['completion_count']
    assert len(mandatory)==MENU['gain_fixture']['expected_mandatory_support']
    assert lb==MENU['gain_fixture']['expected_pair_projection_lb']
    assert len(mandatory)<=MENU['gain_fixture']['cap']<lb<=completion_min
    return {'width':B,'prefix':[[0,0]],'mandatory_support':sorted(mandatory),'mandatory_count':len(mandatory),
            'per_pair_bounds':pairs,'pair_projection_bound':lb,'cap':MENU['gain_fixture']['cap'],
            'literal_completions':count,'literal_min_completion_support':completion_min,
            'baseline_support_prune':False,'pair_rule_prunes':True}

def main():
    pins={'source_sha256':sha(HERE/'pair_projection_gate.py'),'controls_sha256':sha(HERE/'frozen_controls.py'),
          'menu_sha256':sha(HERE/'frozen_menu.json'),'design_sha256':sha(HERE/'DESIGN.md'),
          'python':platform.python_version(),'frozen_before_controls':True}
    assert json.loads((HERE/'STARTED.json').read_text())==pins
    assert json.loads((HERE/'EXECUTION.json').read_text())['started_sha256']==sha(HERE/'STARTED.json')
    bodies=make_bodies(); audits=[audit_prefixes(bodies,B) for B in MENU['tiny_widths']]
    gain=gain_fixture(bodies)
    result={'pins':pins,'tiny_prefix_audits':audits,'strict_gain_fixture':gain,
            'synthetic_only':True,'actual_input_read':False}
    (HERE/'CONTROL_RESULTS.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'pins':pins,'audits':audits,'gain':gain},indent=2))
if __name__=='__main__':main()
