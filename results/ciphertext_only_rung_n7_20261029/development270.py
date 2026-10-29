"""Run all eight outputs, close seal, THEN evaluate against answers/oracle."""
import json,subprocess,sys,time
from fractions import Fraction as F
from common import ROOT,REPO,save,clock,digest,canon,history
from solver270 import aligned_distance,physical,legal

FILES=['search270.cpp','solver270.py','common.py']

def seal(name,paths):
    result=dict(files={str(p.relative_to(ROOT)):digest(p) for p in paths},checkpoint=clock(name))
    save(name+'.json',result);return result

def grade(packet,result,answer,post):
    p=packet['params'];ct=packet['ciphertext'];true=canon(x for row in answer['plaintext'] for x in row)
    assert physical(answer['key'],answer['plaintext'])==ct
    output=result['selected_text'];key=result['selected_key'];distance=None;accuracy=0.;certificate=False;returned=()
    if output is not None:
        assert legal(key) and physical(key,output)==ct
        returned=canon(x for row in output for x in row);distance=aligned_distance(true,returned,p['a']);accuracy=1-distance/len(true);certificate=True
    weights={tuple(w['plaintext']):F(w['posterior']) for w in post['normalized_weights']}
    planted=weights[true];rp=weights.get(returned,F(0));maximum=max(weights.values())
    maps=[x for x,v in weights.items() if v==maximum]
    row=dict(tag=packet['tag'],N=p['n'],accuracy=accuracy,distance=distance,exact_reencryption=certificate,
        residual_equivalence_certified=certificate,success=accuracy>=.98 and certificate,
        posterior_planted=str(planted),posterior_returned=str(rp),posterior_MAP=str(maximum),
        MAP_class_match=returned in maps,MAP_aligned_distance=min(aligned_distance(returned,x,p['a']) for x in maps) if returned else None,
        oracle_ball98=post['posterior98_attainable'],stats=result['stats'],seconds=result['seconds'],
        miss_cause=None if accuracy>=.98 and certificate else ('information' if rp>=planted else 'search'))
    return row

def main():
    clock('stage2_development_before');assert json.loads((ROOT/'CONTROLS.json').read_text())['status']=='PASS'
    save('DEVELOPMENT_PROTOCOL.json',dict(native_cap_seconds=60,whole_case_cap_seconds=180,
        cases=list(range(197450000,197450008)),seeds=list(range(270100000,270100008)),
        algorithm='Bounded iid draws of factorized TC prior conditional on first observed label in reader bank; full exact decode; group discovered unique factorized witnesses into global plaintext classes; sum exact nonuniform N7 prior mass over discovered witnesses; multiply unchanged exact rational source likelihood; choose lexicographically first supported center maximizing discovered radius9 posterior ball.',
        cost='No full S/action tuple enumeration. Each independent proposal uses O(A*N^2+N+decoded_prefix*N) work at m1; bounded duration independent of total tuple count. Discovery is incomplete and no posterior completeness is claimed.',
        source='Unchanged142 as157/197, exact source_probability.py; not fitted to development answers',
        null_rule='Accept iff at least one discovered complete legal exact-re-encrypting key has strictly positive exact source likelihood.',
        initial_seal={x:digest(ROOT/x) for x in FILES},checkpoint=clock('stage2_recipe_fixed')))
    for i,tag in enumerate(range(197450000,197450008)):
        clock(f'development_case{tag}_before')
        child=subprocess.run([sys.executable,'-B',str(ROOT/'solver270.py'),f'generated/solver/dev{tag}.input.json',f'dev{tag}','--cap','60','--seed',str(270100000+i)],capture_output=True,text=True,timeout=180)
        if child.returncode:raise RuntimeError(child.stderr)
        print(child.stdout.strip(),flush=True)
    paths=[ROOT/f'generated/solver/dev{tag}.output.json' for tag in range(197450000,197450008)]
    seal('DEVELOPMENT_OUTPUT_SEAL',paths)
    rows=[];oracle=history()
    for tag in range(197450000,197450008):
        packet=json.loads((ROOT/f'generated/solver/dev{tag}.input.json').read_text())
        result=json.loads((ROOT/f'generated/solver/dev{tag}.output.json').read_text())
        answer=json.loads((ROOT/f'generated/evaluator/dev{tag}.answer.json').read_text())
        post=json.loads((REPO/f'results/full_partition_scaling_20261029/generated/posterior/case{tag}.json').read_text())
        rows.append(grade(packet,result,answer,post))
    k=sum(r['success'] for r in rows);save('DEVELOPMENT.json',dict(status='PASS' if k>=6 else 'SOLVER FAIL',successes=k,of=8,rows=rows,
        search_misses=sum(r['miss_cause']=='search' for r in rows),information_misses=sum(r['miss_cause']=='information' for r in rows),checkpoint=clock('stage2_checkpoint')))
    print(json.dumps(dict(status='PASS' if k>=6 else 'SOLVER FAIL',successes=k,of=8,rows=rows)),flush=True)
if __name__=='__main__':main()
