"""Execute and select fixed solver trials without reading any known answers."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import time

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
SOLVER=ROOT/'results/recency_text_solver_v1/recency_text_solver_v1.exe'
SOURCE=SOLVER.with_suffix('.cpp')
FIXTURE=ROOT/'results/recency_natural_plant_v1/recency_natural_plant_v1_SOLVER_INPUT.json'
FIXTURE_SHA='9af956e5397cad3e852121422a728ddf79d5f05a50160fab0149aca129e38801'
SEEDS={'case_01':[10061001,10061002,10061003],'case_02':[10061101,10061102,10061103]}


def sha(raw):return hashlib.sha256(raw).hexdigest()


def save(name,obj):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2);f.write('\n')


def physical(bodies,mapping):
    for body in bodies:
        last={}
        for label in body:
            char=mapping[label]
            if last.get(char)==label:return False
            last[char]=label
    return True


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['initialize','run','select'])
    parser.add_argument('--case')
    parser.add_argument('--seed',type=int)
    args=parser.parse_args()
    if args.mode=='initialize':
        models=json.loads((OUT/'MODELS.json').read_bytes())
        native=json.loads((OUT/'NATIVE_CONTROL_REPLAY.json').read_bytes())
        assert native['status']=='PASS'
        assert sha(SOURCE.read_bytes())==native['solver_source_sha256']
        assert sha(SOLVER.read_bytes())==native['solver_binary_sha256']
        pins={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in
              (SOURCE,SOLVER,Path(__file__),OUT/'MODELS.json',OUT/'NATIVE_CONTROL_REPLAY.json')}
        for row in models['cases']:
            path=OUT/row['weights_file']
            assert sha(path.read_bytes())==row['weights_sha256']
            pins[str(path.relative_to(ROOT))]=row['weights_sha256']
        save('RUN_STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'pins':pins,
             'fixture_expected_sha256':FIXTURE_SHA,'seeds':SEEDS,'proposals':50000,
             'dpll_node_cap':500000,'process_seconds':55,
             'selection':'Highest final language objective among completed legal maps per case, earliest fixed seed breaks ties; freeze both selections before reading known answers.',
             'acceptance':'Exact914characters and83observed key entries, evaluated after all fixed runs and selection.',
             'scope':'Constructed ciphertext only; every body fitted; no statistical holdout or Eye result.'})
        (OUT/'runs').mkdir(exist_ok=False)
        print('READY')
        return
    started=json.loads((OUT/'RUN_STARTED.json').read_bytes())
    for path,expected in started['pins'].items():assert sha((ROOT/path).read_bytes())==expected,path
    if args.mode=='select':
        selected=[]
        for case_id,seeds in SEEDS.items():
            rows=[]
            for seed in seeds:
                path=OUT/'runs'/f'{case_id}_{seed}.json'
                record=json.loads(path.read_bytes())
                assert record['case_id']==case_id and record['seed']==seed
                rows.append(record)
            candidates=[r for r in rows if r['status']=='COMPLETE_LEGAL']
            winner=max(candidates,key=lambda r:r['candidate']['score']) if candidates else None
            selected.append({'case_id':case_id,'run_statuses':[{k:r[k] for k in ('seed','status')} for r in rows],
                             'selected_seed':winner['seed'] if winner else None,
                             'candidate':winner['candidate'] if winner else None})
        save('SELECTION.json',{'status':'FROZEN_BEFORE_KNOWN_ANSWER_EVALUATION','selected':selected,
                               'runs':{p.name:sha(p.read_bytes()) for p in sorted((OUT/'runs').glob('*.json'))}})
        print(json.dumps({'status':'SELECTION_FROZEN','cases':[{k:c[k] for k in ('case_id','selected_seed')} for c in selected]}))
        return
    case_id,seed=args.case,args.seed
    assert case_id in SEEDS and seed in SEEDS[case_id]
    stem=f'{case_id}_{seed}'
    save('EXECUTION_'+stem+'.json',{'utc':datetime.now(timezone.utc).isoformat(),
         'case_id':case_id,'seed':seed,'source_and_binary_pins':started['pins']})
    raw=FIXTURE.read_bytes()
    assert sha(raw)==FIXTURE_SHA
    fixture=json.loads(raw)
    case=next(c for c in fixture['cases'] if c['case_id']==case_id)
    alphabet=case['alphabet'];bodies=case['ciphertext_bodies']
    weights=(OUT/(case_id+'.weights.txt')).read_text(encoding='ascii')
    payload=(f'RECENCY_TEXT_SOLVER_V1\n{len(alphabet)} {seed} 50000 500000\n'+weights+
             str(len(bodies))+'\n'+''.join(str(len(b))+' '+' '.join(map(str,b))+'\n' for b in bodies)).encode('ascii')
    begin=time.monotonic()
    try:
        proc=subprocess.run([str(SOLVER)],input=payload,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=55,cwd=ROOT)
        result={'status':'UNKNOWN_EXECUTION_ERROR','returncode':proc.returncode,
                'stdout':proc.stdout.decode('utf-8',errors='replace'),
                'stderr':proc.stderr.decode('utf-8',errors='replace')}
        if proc.returncode==0:
            candidate=json.loads(proc.stdout)
            mapping=candidate['map']
            assert len(mapping)==83 and all(type(c)==int and 0<=c<len(alphabet) for c in mapping)
            assert candidate['seed']==seed and candidate['proposals_completed']==50000
            assert candidate['dpll_nodes']<=500000
            assert physical(bodies,mapping)
            result.update(status='COMPLETE_LEGAL',candidate=candidate)
    except subprocess.TimeoutExpired as error:
        result={'status':'UNKNOWN_TIME_CAP','stdout':(error.stdout or b'').decode('utf-8',errors='replace'),
                'stderr':(error.stderr or b'').decode('utf-8',errors='replace')}
    result.update(case_id=case_id,seed=seed,elapsed_seconds=time.monotonic()-begin,
                  solver_stdin_sha256=sha(payload),fixture_sha256=FIXTURE_SHA)
    save('runs/'+stem+'.json',result)
    print(json.dumps({k:result[k] for k in ('case_id','seed','status','elapsed_seconds')} |
                     {'score':result.get('candidate',{}).get('score')}))


if __name__=='__main__':main()
