"""Independent joint-menu replay using the separately implemented interval cache."""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import re
import time
import fractionation_gap_independent as engine

ROOT=Path(__file__).resolve().parents[1]
INPUT=ROOT/'scratch/luna_first_eight_input_v1.json'
PRODUCER=ROOT/'scratch/fractionation_joint_phase_axes_v1'
OUT=ROOT/'results/fractionation_joint_independent_v1'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,indent=2);f.write('\n')


def reorder(value,perm):
    ds=engine.digits(value);out=0
    for i in perm:out=5*out+ds[i]
    return out


def main():
    OUT.mkdir(exist_ok=False)
    expected=re.search(r'^SHA256: ([0-9a-f]{64})$',(ROOT/'scratch/luna_breadth_brief_v3.md').read_text(),re.M)[1]
    perms=[p for p in itertools.permutations(range(3)) if p!=(0,1,2)]
    sources=[Path(__file__).resolve(),Path(engine.__file__).resolve()]
    save(OUT/'STARTED.json',{'sources':{str(s.relative_to(ROOT)):sha(s) for s in sources},
          'input_sha256':expected,'input_path':str(INPUT.relative_to(ROOT)),
          'producer_directory':str(PRODUCER.relative_to(ROOT)),
          'menu':'5 nonidentity commoncipheraxis permutations, eachbody complete-digitforward/reverse; T1..914 allphases; T>914 no-cut/oneinteriorcut quotient; phasecarries bypayloadlength withtruncationatbodyboundaries.',
          'cases_expected':4190620,'support_cap':30,'outer_process_cap_seconds':60,
          'criterion':'Independent exhaustive histogram equality in all10 groups; producer vector length, groups and result/receipt hashes; minimumsupport>30.',
          'limit':'Histogram comparison, not a per-case support join. Reused first8, no ninth. No plaintext claim.'})
    try:
        controls=engine.controls()
        checks=0
        for p in perms:
            inverse=tuple(p.index(i) for i in range(3))
            for x in range(125):
                if reorder(reorder(x,p),inverse)!=x:raise ValueError('coordinate permutation roundtrip')
                checks+=1
        controls['extra_permutation_roundtrips']=checks
        save(OUT/'controls.json',controls)
        raw=INPUT.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=expected:raise ValueError('input digest')
        rows=json.loads(raw)['body_rows']
        if [len(c) for _,c in rows]!=engine.LENGTHS:raise ValueError('lengths')
        if any(type(c)!=int or not 0<=c<83 for _,body in rows for c in body):raise ValueError('canonical input')
        started=time.monotonic();groups=[]
        for p in perms:
            permuted=[[name,[reorder(c,p) for c in body]] for name,body in rows]
            for got in engine.carried_phase(permuted):
                hist=Counter({int(k):v for k,v in got['finite_histogram'].items()})
                hist.update({int(k):v for k,v in got['long_histogram'].items()})
                groups.append({'permutation':list(p),'direction':'reverse' if got['reverse'] else 'forward',
                               'cases':sum(hist.values()),'histogram':dict(sorted(hist.items())),
                               'minimum_support':min(hist),'compatible_cases':got['compatible_cases']})
        producer=json.loads((PRODUCER/'result.json').read_text())
        receipt=json.loads((PRODUCER/'COMPLETION.json').read_text())
        vector=(PRODUCER/'support_rows.u8').read_bytes()
        if sha(PRODUCER/'STARTED.json')!=receipt['started_sha256']:raise ValueError('producer start')
        if sha(PRODUCER/'result.json')!=receipt['result']['sha256']:raise ValueError('producer result')
        if hashlib.sha256(vector).hexdigest()!=receipt['support_vector']['sha256']:raise ValueError('producer vector')
        if len(vector)!=4190620 or producer['status']!='EXACT_COMPLETED':raise ValueError('incomplete producer')
        if len(producer['per_permutation_direction'])!=len(groups):raise ValueError('group count')
        for i,(ours,theirs) in enumerate(zip(groups,producer['per_permutation_direction'])):
            if ours['permutation']!=theirs['permutation'] or ours['direction']!=theirs['direction']:
                raise ValueError('group order')
            for key in ('cases','minimum_support'):
                if ours[key]!=theirs[key]:raise ValueError('group scalar '+key)
            expected_hist={int(k):v for k,v in theirs['histogram'].items()}
            if ours['histogram']!=expected_hist or Counter(vector[i*419062:(i+1)*419062])!=expected_hist:
                raise ValueError('histogram')
        result={'status':'PASS','groups':groups,'independently_enumerated_cases':sum(g['cases'] for g in groups),
                'producer_result_sha256':sha(PRODUCER/'result.json'),'producer_vector_sha256':sha(PRODUCER/'support_rows.u8'),
                'seconds':time.monotonic()-started,'scope':'Joint scoped support model only; first8 reused; no key or plaintext.'}
        save(OUT/'result.json',result)
        save(OUT/'COMPLETION.json',{'status':'PASS','result_sha256':sha(OUT/'result.json')})
        print(json.dumps({'status':'PASS','cases':result['independently_enumerated_cases'],
                          'minimum_support':min(g['minimum_support'] for g in groups),'seconds':result['seconds']}))
    except Exception as exc:
        save(OUT/'FAILURE.json',{'status':'UNKNOWN','error':type(exc).__name__,'detail':str(exc)})
        raise


if __name__=='__main__':main()
