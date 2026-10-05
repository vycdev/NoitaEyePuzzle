"""Independent literal audit of the explicitly authorized synthetic calibration outputs."""
from itertools import product
import hashlib, json
from pathlib import Path

ROOT=Path.cwd()
OUT=ROOT/'scratch/variable_units_constraint_design_v1'
RUN=ROOT/'results/variable_unit_bidirectional_calibration_v1'
OLD=ROOT/'results/variable_units_fullsize_control_v1/synthetic_case.json'


def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def need(ok,msg):
    if not ok: raise RuntimeError(msg)

def oracle(bodies,texts,width):
    labels=sorted({c for b in bodies for c in b})
    units=[''.join(t) for n in range(1,width+1) for t in product('AB',repeat=n)]
    for assigned in product(units,repeat=len(labels)):
        key=dict(zip(labels,assigned))
        if all(''.join(key[c] for c in body) in text for body,text in zip(bodies,texts)):
            return True
    return False

def main():
    started=json.loads((RUN/'STARTED.json').read_text(encoding='utf-8'))
    completion=json.loads((RUN/'COMPLETION.json').read_text(encoding='utf-8'))
    controls=json.loads((RUN/'controls.json').read_text(encoding='utf-8'))
    need(started['sources']['scripts\\variable_unit_source_search.py']==digest(ROOT/'scripts/variable_unit_source_search.py'),'search source binding mismatch')
    need(started['sources']['scripts\\variable_unit_source_calibrate.py']==digest(ROOT/'scripts/variable_unit_source_calibrate.py'),'calibration source binding mismatch')
    need(digest(OLD)==started['previous_positive_sha256'],'old synthetic case digest mismatch')
    need(digest(RUN/'case_0.json')==digest(OLD),'case 0 not byte-identical to prior planted synthetic case')
    need(completion['status']=='PASS_ALL_FULLSIZE' and completion['synthetic_only'] is True,'unexpected completion status')
    need(len(controls['oracle_cases'])==180 and controls['status']=='PASS','tiny controls count/status')
    oracle_checked=0
    for i,case in enumerate(controls['oracle_cases']):
        exp=oracle(case['bodies'],case['texts'],case['max_unit_length'])
        rec=case['result']
        need(exp==case['expected_match'],f'producer expected outcome mismatch {i}')
        need(rec['status']==('MATCHED_FINITE_SOURCE' if exp else 'EXCLUDED_FINITE_SOURCE'),f'solver result mismatch {i}')
        if exp:
            key=rec['key']
            need(key is not None,'positive tiny case lacks key')
            for b,t in zip(case['bodies'],case['texts']):
                need(''.join(key[str(c)] if str(c) in key else key[c] for c in b) in t, f'tiny witness invalid {i}')
        oracle_checked+=1
    need(controls['named_negative']['status']=='EXCLUDED_FINITE_SOURCE','named negative status')
    need(controls['node_cap_control']['status']=='UNKNOWN_NODE_CAP','cap control status')
    full=[]
    for i in range(3):
        case_path=RUN/f'case_{i}.json'; result_path=RUN/f'case_{i}_result.json'
        case=json.loads(case_path.read_text(encoding='utf-8'))
        envelope=json.loads(result_path.read_text(encoding='utf-8'))
        result=envelope['result']
        completion_case=completion['cases'][i]
        need(completion_case['status']==result['status']=='MATCHED_FINITE_SOURCE',f'full-size status case{i}')
        need(completion_case['result_sha256']==digest(result_path),'completion result hash mismatch')
        need(envelope['case_sha256']==digest(case_path),'result/case hash mismatch')
        need(envelope['known_plant_verified'] is True,'synthetic planted witness not verified')
        need(len(case['cipher_bodies'])==8 and [len(b) for b in case['cipher_bodies']]==started['lengths'],'case body lengths')
        need(len(case['source_text'])<=3000,'source length cap')
        plant=dict(case['key']); key=result['key']; places=result['placements']
        need(set(map(str,range(83)))==set(key),'returned key coverage')
        need(all(1<=len(unit)<=3 for unit in key.values()),'returned unit width')
        need(all(len(b[0:])==len(b) and all(a!=b for a,b in zip(b,b[1:])) for b in case['cipher_bodies']),'cipher body shape')
        need(set(case['cipher_bodies'][0][:83])==set(range(83)),'body0 coverage prefix')
        need(len(places)==8,'placement coverage')
        verified=[]
        for bi,body in enumerate(case['cipher_bodies']):
            lo,hi=places[str(bi)]
            plain=''.join(key[str(c)] for c in body)
            need(0<=lo<hi<=len(case['source_text']),'placement bounds')
            need(hi-lo==len(plain),'placement length')
            need(case['source_text'][lo:hi]==plain,'returned key/placement literal mismatch')
            verified.append({'body_index':bi,'start':lo,'end':hi,'decoded_chars':len(plain)})
        known=all(case['source_text'][at:at+len(text)]==text for at,text in zip(case['known_source_offsets'],case['plaintext_bodies']))
        need(known,'planted exact source offsets mismatch')
        equal=sum(key[str(c)]==u for c,u in plant.items())
        need(envelope.get('original_key_entries_equal')==equal,'reported planted-key equality mismatch')
        full.append({'case':i,'nodes':result['nodes'],'source_chars':len(case['source_text']),
                     'returned_entries_equal_to_plant':equal,'returned_key_entries':len(key),
                     'placements':verified,'known_plant_source_offsets_valid':known,
                     'case_sha256':digest(case_path),'result_sha256':digest(result_path)})
    receipt={'status':'INDEPENDENT_SYNTHETIC_AUDIT_PASS','actual_or_corpus_data_read':False,
             'tiny_cases_independently_bruteforced':oracle_checked,
             'fullsize_cases_literal_shared_key_and_placements_verified':full,
             'old_case_byte_identity_verified':True,
             'calibration_source_hashes_verified':True,
             'scope_limit':'Synthetic capability and finite-source witness checks only; no actual-data evidence.'}
    out=OUT/'independent_calibration_audit.json'
    with out.open('x',encoding='utf-8',newline='\n') as f: json.dump(receipt,f,indent=2,sort_keys=True);f.write('\n')
    print(json.dumps({'status':receipt['status'],'tiny':oracle_checked,'fullsize':len(full),'audit_sha256':digest(out)}))

if __name__=='__main__': main()
