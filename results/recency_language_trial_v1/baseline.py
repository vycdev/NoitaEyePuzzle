"""A frozen unconstrained capability reference; no truth or source text access."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import time
import sys

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
FIXTURE=ROOT/'results/recency_natural_plant_v1/recency_natural_plant_v1_SOLVER_INPUT.json'
EXPECTED='9af956e5397cad3e852121422a728ddf79d5f05a50160fab0149aca129e38801'
SEEDS={'case_01':10061001,'case_02':10061101}


def sha(raw):return hashlib.sha256(raw).hexdigest()


def save(name,obj):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2);f.write('\n')


def main():
    mode=sys.argv[1]
    if mode=='initialize':
        paths=[Path(__file__),ROOT/'scripts/homophonic_anneal.cpp',OUT/'baseline.exe',OUT/'MODELS.json',
               OUT/'case_01.weights.txt',OUT/'case_02.weights.txt']
        save('BASELINE_STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),
             'pins':{p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in paths},
             'fixture_sha256':EXPECTED,'seeds':SEEDS,'restarts':12,'proposals_per_restart':200000,
             'temperature':[20,0.05],'swap_probability':0.2,'body_split':'8 fitted,0 withheld',
             'process_seconds':55,'selection':'The old kernel chooses its best fitting objective over12restarts; known answers remain unopened until these two fixed runs finish.',
             'reason':'Diagnose search capability on the same fixed fixtures using the established unconstrained optimizer.',
             'limits':'Different move rules and a larger proposal budget; not a fair speed comparison. No new Eye trial, no physically constrained acceptance, no objective tuning after truth.'})
        print('BASELINE_READY');return
    assert mode in SEEDS
    started=json.loads((OUT/'BASELINE_STARTED.json').read_bytes())
    for path,digest in started['pins'].items():assert sha((ROOT/path).read_bytes())==digest
    save('BASELINE_EXECUTION_'+mode+'.json',{'utc':datetime.now(timezone.utc).isoformat(),'case_id':mode,'seed':SEEDS[mode]})
    raw=FIXTURE.read_bytes();assert sha(raw)==EXPECTED
    case=next(c for c in json.loads(raw)['cases'] if c['case_id']==mode)
    size=len(case['alphabet']);bodies=case['ciphertext_bodies']
    payload=(f'HOMOPHONIC_ANNEAL_V1\n{size}\n{SEEDS[mode]} 12 200000\n20 0.05 0.2\n'+
             (OUT/(mode+'.weights.txt')).read_text(encoding='ascii')+'8 0\n'+
             ''.join(str(len(b))+' '+' '.join(map(str,b))+'\n' for b in bodies)).encode('ascii')
    start=time.monotonic()
    try:
        p=subprocess.run([str(OUT/'baseline.exe')],input=payload,capture_output=True,timeout=55,cwd=ROOT)
        result={'status':'COMPLETE' if p.returncode==0 else 'UNKNOWN_EXECUTION_ERROR',
                'returncode':p.returncode,'stderr':p.stderr.decode('utf-8',errors='replace')}
        if p.returncode==0:
            result['candidate']=json.loads(p.stdout)
            assert len(result['candidate']['restart_results'])==12
        else:result['stdout']=p.stdout.decode('utf-8',errors='replace')
    except subprocess.TimeoutExpired:
        result={'status':'UNKNOWN_TIME_CAP'}
    result.update(case_id=mode,seed=SEEDS[mode],elapsed_seconds=time.monotonic()-start,
                  stdin_sha256=sha(payload))
    save('baseline_'+mode+'.json',result)
    print(json.dumps({'case_id':mode,'status':result['status'],'elapsed_seconds':result['elapsed_seconds'],
                      'score':result.get('candidate',{}).get('train_score')}))


if __name__=='__main__':main()
