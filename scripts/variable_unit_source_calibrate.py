"""Frozen tiny-oracle and full-size synthetic calibration; no Eye input."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random
import subprocess
import sys
import time
import variable_unit_source_search as solver

ROOT=Path(__file__).resolve().parents[1]
LENGTHS=[98,102,117,101,136,123,118,119]
ALPHABET='ABCDEFGHIKLMNOPQRSTVXYZ'
OLD=ROOT/'results/variable_units_fullsize_control_v1/synthetic_case.json'


def save(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,indent=2)
        f.write('\n')


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def literal_oracle(bodies,texts,width):
    labels=sorted({c for body in bodies for c in body})
    units=[''.join(t) for n in range(1,width+1) for t in itertools.product('AB',repeat=n)]
    for candidate in itertools.product(units,repeat=len(labels)):
        key=dict(zip(labels,candidate))
        if all(''.join(key[c] for c in body) in text for body,text in zip(bodies,texts)):return True
    return False


def controls():
    rng=random.Random(2026100505)
    cases=[]
    for trial in range(180):
        width=3 if trial%9==0 else 2
        count=2 if width==3 else 3
        bodies=[[rng.randrange(count) for _ in range(rng.randrange(1,6))] for _ in range(1+trial%2)]
        if trial%3==0:
            key={c:''.join(rng.choice('AB') for _ in range(rng.randrange(1,width+1))) for c in range(count)}
            texts=['A'+''.join(key[c] for c in b)+'B' for b in bodies]
        else:texts=[''.join(rng.choice('AB') for _ in range(rng.randrange(1,9))) for _ in bodies]
        expected=literal_oracle(bodies,texts,width)
        got=solver.solve(bodies,texts,width,200000)
        solver.verify(bodies,texts,got,width)
        if got['status']=='UNKNOWN_NODE_CAP' or (got['status']=='MATCHED_FINITE_SOURCE')!=expected:
            raise ValueError(('tiny oracle mismatch',trial,expected,got))
        cases.append({'bodies':bodies,'texts':texts,'max_unit_length':width,'expected_match':expected,'result':got})
    neg=solver.solve([[0,0]],['ABCA'],3,200000)
    if neg['status']!='EXCLUDED_FINITE_SOURCE':raise ValueError('negative')
    cap=solver.solve([[0,1,0]],['ABABA'],3,1)
    if cap['status']!='UNKNOWN_NODE_CAP':raise ValueError('cap control')
    return {'status':'PASS','seed':2026100505,'oracle_cases':cases,'named_negative':neg,'node_cap_control':cap}


def fixture(key_seed,stream_seed):
    key_rng=random.Random(key_seed);rng=random.Random(stream_seed)
    key={c:''.join(key_rng.choice(ALPHABET) for _ in range(key_rng.randrange(1,4))) for c in range(83)}
    prefix=list(range(83));rng.shuffle(prefix)
    bodies=[]
    for bi,n in enumerate(LENGTHS):
        body=prefix.copy() if bi==0 else []
        while len(body)<n:
            x=rng.randrange(83)
            if not body or x!=body[-1]:body.append(x)
        bodies.append(body)
    plain=[''.join(key[c] for c in body) for body in bodies]
    fill_rng=random.Random(stream_seed+17)
    def filler(n):return ''.join(fill_rng.choice(ALPHABET) for _ in range(n))
    source=filler(257);starts=[]
    for i,text in enumerate(plain):
        starts.append(len(source));source+=text
        if i!=7:source+=filler(17)
    source+=filler(257)
    if len(source)>3000:raise ValueError('source cap')
    return {'synthetic_only':True,'key':list(key.items()),'cipher_bodies':bodies,
            'plaintext_bodies':plain,'known_source_offsets':starts,'source_text':source,
            'key_seed':key_seed,'stream_seed':stream_seed,'alphabet':ALPHABET}


def worker(case_path,result_path):
    sys.setrecursionlimit(10000)
    case=json.loads(case_path.read_text())
    bodies=case['cipher_bodies'];sources=[case['source_text']]*len(bodies)
    key=dict(case['key'])
    if any(''.join(key[c] for c in body)!=text for body,text in zip(bodies,case['plaintext_bodies'])):
        raise ValueError('plant key')
    if any(case['source_text'][at:at+len(text)]!=text for at,text in zip(case['known_source_offsets'],case['plaintext_bodies'])):
        raise ValueError('plant offset')
    start=time.monotonic();got=solver.solve(bodies,sources,3,200000);seconds=time.monotonic()-start
    solver.verify(bodies,sources,got)
    if got['status']=='EXCLUDED_FINITE_SOURCE':raise ValueError('false rejection of known plant')
    result={'case_sha256':sha(case_path),'known_plant_verified':True,'result':got,'seconds':seconds,
            'full_literal_witness_checked':got['status']=='MATCHED_FINITE_SOURCE','synthetic_only':True}
    if got['key'] is not None:
        result['original_key_entries_equal']=sum(got['key'].get(c)==u for c,u in key.items())
        result['plaintext_bodies']=[''.join(got['key'][c] for c in b) for b in bodies]
    save(result_path,result)
    print(json.dumps({'status':got['status'],'nodes':got['nodes'],'seconds':seconds}))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output-dir',type=Path)
    p.add_argument('--worker',nargs=2,type=Path)
    args=p.parse_args()
    if args.worker:return worker(*args.worker)
    if args.output_dir is None:raise ValueError('output required')
    out=args.output_dir;out.mkdir(parents=True,exist_ok=False)
    sources=[Path(__file__).resolve(),Path(solver.__file__).resolve()]
    spec={'sources':{str(s.relative_to(ROOT)):sha(s) for s in sources},
          'tiny_oracle_seed':2026100505,'tiny_oracle_cases':180,
          'fullsize_cases':['previous_known_positive',[2026100601,2026100602],[2026100603,2026100604]],
          'previous_positive_path':str(OLD.relative_to(ROOT)),
          'previous_positive_sha256':'e64464dd22175e74e891546feab61a08cdce1061ef5765ea6b57fb653f684149',
          'lengths':LENGTHS,'alphabet':ALPHABET,'unit_length_domain':[1,2,3],
          'all83_labels_in_first_body_prefix':True,'no_adjacent_equal_cipher':True,
          'node_cap':200000,'per_case_process_seconds':60,'node_definition':'calls to body selection or one anchored interval expansion; domain preprocessing counted separately',
          'cap_semantics':'UNKNOWN, never source exclusion; no cap increases.',
          'criterion':'Exact finite-source witness on all3 known positives, after complete agreement with tiny brute-force oracle. Known-positive rejection is a defect.',
          'eye_input_access':False,'corpora_access':False}
    save(out/'STARTED.json',spec)
    try:
        checked=controls();save(out/'controls.json',checked)
        if sha(OLD)!=spec['previous_positive_sha256']:raise ValueError('previous fixture digest')
        cases=[json.loads(OLD.read_text()),fixture(2026100601,2026100602),fixture(2026100603,2026100604)]
        results=[]
        for i,case in enumerate(cases):
            path=out/f'case_{i}.json';save(path,case)
            result=out/f'case_{i}_result.json'
            try:
                proc=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--worker',str(path.resolve()),str(result.resolve())],
                                    text=True,capture_output=True,timeout=60,check=True)
                record=json.loads(result.read_text())
                results.append({'case':i,'status':record['result']['status'],'nodes':record['result']['nodes'],
                                'result_sha256':sha(result),'stdout':proc.stdout,'stderr':proc.stderr})
            except subprocess.TimeoutExpired:
                save(out/f'case_{i}_TIMEOUT.json',{'status':'UNKNOWN_PROCESS_CAP','seconds':60})
                results.append({'case':i,'status':'UNKNOWN_PROCESS_CAP'})
        status='PASS_ALL_FULLSIZE' if all(r['status']=='MATCHED_FINITE_SOURCE' for r in results) else 'INCONCLUSIVE_CAPABILITY'
        save(out/'COMPLETION.json',{'status':status,'cases':results,'synthetic_only':True})
        print(json.dumps({'status':status,'cases':results}))
    except Exception as exc:
        save(out/'FAILURE.json',{'status':'FAILURE','exception':type(exc).__name__,'detail':str(exc)})
        raise


if __name__=='__main__':main()
