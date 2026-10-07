"""Frozen generated-only audit, corrected unit-width and assigned-unary controls."""
import hashlib, json, random, time
from pathlib import Path
from joint_motif_gate import (make_gate, regex_exists, literal_oracle,
                              tiny_oracle_suite, chain_possible)

ROOT=Path(__file__).resolve().parent
marker='STARTED_RETRY_2.json' if Path(__file__).name=='EXECUTION_3.py' else 'STARTED.json'
STARTED=json.loads((ROOT/marker).read_text(encoding='utf-8-sig'))
src=(ROOT/'joint_motif_gate.py').read_bytes()
if hashlib.sha256(src).hexdigest()!=STARTED['source_sha256']:
    raise RuntimeError('source pin mismatch')
if hashlib.sha256(Path(__file__).read_bytes()).hexdigest()!=STARTED['execution']['driver_sha256']:
    raise RuntimeError('execution driver pin mismatch')
if STARTED['execution']['seed']!=20261007:
    raise RuntimeError('menu mismatch')

def token(rng):
    return rng.choice(['A','E','I','O','U','TH','BR','ST','RA','MO','TI','SUN'])

def random_source(rng,n):
    atoms=[token(rng) for _ in range(n)]
    return ''.join(atoms)[:n]

def plant_case(seed, lengths, source_len=3200):
    rng=random.Random(seed)
    key={c:token(rng) for c in range(28)}
    bodies=[]
    for n in lengths:
        body=[rng.randrange(28) for _ in range(n)]
        for i in range(4,n,17): body[i]=body[i-2]
        bodies.append(body)
    sources=[random_source(rng,source_len) for _ in bodies]
    offsets=[]
    for bi,(body,source) in enumerate(zip(bodies,sources)):
        plain=''.join(key[c] for c in body)
        offset=source_len-len(plain)-(bi*3)
        if offset<0: raise AssertionError('source too short')
        sources[bi]=source[:offset]+plain+source[offset+len(plain):]
        offsets.append(offset)
    return bodies,sources,key,offsets

def assigned_unary_ok(bodies,sources,key):
    for body,text in zip(bodies,sources):
        positions={c:[i for i,x in enumerate(body) if x==c] for c in set(body)}
        for c,indices in positions.items():
            if c not in key:return False
            unit=key[c]
            if not 1<=len(unit)<=3:return False
            occ=[i for i in range(len(text)) if text.startswith(unit,i)]
            if not chain_possible(indices,occ,len(unit),len(body),len(text),3):return False
    return True

def run():
    started=time.perf_counter()
    tiny=tiny_oracle_suite()
    rng=random.Random(STARTED['execution']['seed'])
    lengths=[98,110,105,121,98,110,105,121]
    rows=[]
    for trial in range(6):
        bodies,sources,key,offsets=plant_case(STARTED['execution']['seed']+trial,lengths)
        motifs,gate,metrics=make_gate(bodies,sources)
        partial={}
        for c in sorted(key):
            partial[c]=key[c]
            if not gate(partial): raise AssertionError(('planted key rejected',trial,c))
        planted_eval=metrics['regex_evaluations']
        wrong={c:token(rng) for c in sorted(key)}
        unary=assigned_unary_ok(bodies,sources,wrong)
        accepted=gate(wrong)
        rows.append({'trial':trial,'body_lengths':lengths,'event_count':sum(lengths),
                     'label_count':len(key),'source_length':len(sources[0]),
                     'planted_offsets':offsets,'motifs':[list(m[2]) for m in motifs],
                     'planted_prefix_passed':True,'planted_regex_evaluations':planted_eval,
                     'wrong_shared_map_assigned_unary_capacity_all_bodies':unary,
                     'wrong_shared_map_joint_motif_accepted':accepted,
                     'wrong_map_regex_evaluations':metrics['regex_evaluations']-planted_eval,
                     'cache_hits':metrics['cache_hits'],'motif_rejects':metrics['motif_rejects'],
                     'regex_seconds':round(metrics['regex_seconds'],6)})
    body=[0,1,0]; source='aXabYa'; key={0:'a',1:'b'}
    if not assigned_unary_ok([body],[source],key):
        raise AssertionError('same-key counterexample lacks unary support')
    if regex_exists(tuple(body),source,key): raise AssertionError('joint counterexample accepted')
    if literal_oracle(tuple(body),source,key): raise AssertionError('literal oracle counterexample accepted')
    # Irrelevant malformed key entries must not contaminate or inherit a cached
    # answer. Replay each call order on a fresh gate.
    cache_body=[0,1,0,2]; cache_source='aba'
    valid={0:'a',1:'b'}; invalid={0:'a',1:'b',2:''}
    _,gate_forward,_=make_gate([cache_body],[cache_source])
    forward=[gate_forward(valid),gate_forward(invalid)]
    _,gate_reverse,_=make_gate([cache_body],[cache_source])
    reverse=[gate_reverse(invalid),gate_reverse(valid)]
    if forward!=[True,False] or reverse!=[False,True]:
        raise AssertionError(('cache call order',forward,reverse))
    # Public constructor validation rejects malformed dimensions and widths.
    validation=[]
    for args in [([],[]),([[0]],[]),([[]],['x']),([[0]],['x'],0),([[0]],['x'],4)]:
        try: make_gate(*args)
        except ValueError: validation.append(True)
        else: validation.append(False)
    if not all(validation): raise AssertionError(('input validation',validation))
    elapsed=time.perf_counter()-started
    if elapsed>55: raise RuntimeError(f'run exceeded 55 seconds: {elapsed:.3f}')
    return {'status':'PASS','scope':'generated synthetic data only; no books or puzzle bodies',
            'tiny_literal_comparisons':tiny,'large_positive_trials':rows,
            'same_key_unary_positive_joint_negative':{'body':body,'source':source,'key':key,
                'assigned_unary_domains_all_nonempty':True,'joint_motif_exists':False},
            'invalid_irrelevant_key_cache_controls':{'valid_then_invalid':forward,
                'invalid_then_valid':reverse,'expected':{'valid':True,'invalid':False},
                'constructor_validation_cases':len(validation)},
            'elapsed_seconds':round(elapsed,3),
            'limits':['local motif existence is necessary but does not enforce chosen whole-body offsets',
                      'regex backtracking can be exponential in template width; frozen width<=12',
                      'synthetic filtering is not evidence about source identity or Eye decoding']}

if __name__=='__main__':
    result=run()
    (ROOT/'COMPLETION.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,sort_keys=True))


