"""Check every excluded width with an independently compiled covering verifier."""
from itertools import permutations, product
from pathlib import Path
import hashlib
import json
import subprocess

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
RUN=ROOT/'results/coordinate_prefix_eye_v1'
EXE=OUT/'prefix_cover.exe'
AXES=list(permutations(range(3)))


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_bytes())
def save(name,obj):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2); f.write('\n')


def payload(bodies,widths,cap):
    lines=[f'{len(bodies)} {len(widths)} {cap} 2000000']
    lines.extend(str(len(b))+' '+' '.join(map(str,b)) for b in bodies)
    lines.append(' '.join(map(str,widths)))
    return ('\n'.join(lines)+'\n').encode('ascii')


def run(bodies,widths,cap):
    proc=subprocess.run([str(EXE)],input=payload(bodies,widths,cap),capture_output=True,timeout=60)
    assert proc.returncode==0,proc.stderr
    rows=[list(map(int,line.split())) for line in proc.stdout.splitlines()]
    assert len(rows)==len(widths) and [r[0] for r in rows]==widths
    return rows


def brute(bodies,width):
    best=126
    for order in permutations(range(len(bodies))):
        for axes in product(AXES,repeat=len(bodies)):
            flat=[]
            for b,axis in zip(order,axes):
                for v in bodies[b]:
                    d=(v//25,v//5%5,v%5);flat.extend(d[k] for k in axis)
            vals=[]
            for k in range(len(flat)//(3*width)):
                block=flat[3*width*k:3*width*(k+1)]
                vals.extend(25*a+5*b+c for a,b,c in zip(block[:width],block[width:2*width],block[2*width:]))
            best=min(best,len(set(vals)))
    return best


def main():
    protocol=read(RUN/'STARTED.json')
    for rel,value in protocol['pins'].items(): assert sha(ROOT/rel)==value,rel
    expected=read(ROOT/'results/coordinate_order_eye_v1/RESULT.json')['representation_sha256']
    assert expected==protocol['expected_representation_sha256']
    save('PREFIX_REVIEW_STARTED.json',{'status':'FROZEN_BEFORE_CONTROLS_AND_SAVED_INPUT',
        'source_sha256':sha(OUT/'prefix_cover.cpp'),'binary_sha256':sha(EXE),
        'review_source_sha256':sha(Path(__file__)), 'representation_sha256':expected,
        'widths':protocol['widths'],'method':'Scalar block slicing controls, then native fresh support recomputation at every prefix and complete assignment-cover count. No production search imported.',
        'synthetic_menu':{'body_lengths':[3,4,5],'widths':[1,2,4],'value_rule':'(11+19*b+7*i+i*i)%125','caps':'exact minimum and minimum-1'}})
    bodies=[[(11+19*b+7*i+i*i)%125 for i in range(n)] for b,n in enumerate([3,4,5])]
    controls=[]
    for width in [1,2,4]:
        minimum=brute(bodies,width)
        for cap in [minimum-1,minimum]:
            row=run(bodies,[width],cap)[0]
            _,nodes,prunes,covered,terminals,capped,_,total=row
            assert not capped and covered==total==1296
            assert (terminals>0)==(cap>=minimum)
            controls.append({'width':width,'cap':cap,'exact_minimum':minimum,'nodes':nodes,'covered':covered,'accepted_terminals':terminals})
    save('PREFIX_REVIEW_CONTROLS.json',{'status':'PASS','controls':controls,'brute_assignments':3*1296})
    save('PREFIX_REVIEW_EXECUTION.json',{'status':'BEFORE_SAVED_REPRESENTATION_OPEN','expected_representation_sha256':expected})
    raw=(ROOT/'results/coordinate_order_eye_v1/REPRESENTATION.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==expected
    rows=json.loads(raw)['body_rows']; bodies=[r[1] for r in rows]
    assert list(map(len,bodies))==[98,102,117,101,136,123,118,119]
    widths=protocol['widths']; assert widths==list(range(131,135))+list(range(140,301))
    result=read(RUN/'RESULT.json')
    proofs=[]
    for row in run(bodies,widths,30):
        width,nodes,prunes,covered,terminals,capped,smallest,total=row
        actual=read(RUN/'per_width'/f'B{width:03d}.json')
        assert sha(RUN/'per_width'/f'B{width:03d}.json')==result['per_width_sha256'][f'B{width:03d}.json']
        assert actual['status']=='EXCLUDED_CAP30'
        assert not capped and terminals==0 and covered==total==67722117120
        assert smallest>30
        # Independently calculated node/prune counts also agree with the production traversal.
        assert nodes==actual['stats']['nodes'] and prunes==actual['stats']['pruned']
        proofs.append({'B':width,'nodes':nodes,'pruned_prefixes':prunes,'assignments_covered':covered,'surviving_terminals':0,'minimum_pruned_support':smallest})
    save('PREFIX_REVIEW_RESULT.json',{'status':'PASS','width_count':len(proofs),'excluded_widths_at_cap30':widths,
        'assignment_space_per_width':67722117120,'certificate':'Every pruned prefix has independently recomputed support >30 and accounts for (8-depth)!*6^(8-depth) distinct completions. Sum equals8!*6^8 at each width; no surviving terminal or cap.',
        'scalar_control_assignments':3*1296,'proofs':proofs,
        'scope':'First-eight saved streams reused; unknown whole-body order, forward global phase zero, six axes per body, omitted markers, injective output cap30, final incomplete global block omitted. Full coordinate-output support bound, not a language/key/phase-general exclusion; no ninth raw read.'})
    print(json.dumps({'status':'PASS','widths':len(proofs),'assignments_covered_per_width':67722117120,'node_total':sum(p['nodes'] for p in proofs)}))


if __name__=='__main__': main()
