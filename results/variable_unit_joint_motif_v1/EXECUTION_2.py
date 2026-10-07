"""Frozen generated-only audit for joint motif propagation."""
import hashlib, json, random, string, time
from pathlib import Path
from joint_motif_gate import (make_gate, regex_exists, literal_oracle,
                              tiny_oracle_suite, unary_domains_nonempty)

ROOT=Path(__file__).resolve().parent
STARTED=json.loads((ROOT/'STARTED.json').read_text(encoding='utf-8-sig'))
src=(ROOT/'joint_motif_gate.py').read_bytes()
if hashlib.sha256(src).hexdigest()!=STARTED['source_sha256']:
    raise RuntimeError('source pin mismatch')
if STARTED['execution']['seed']!=20261007:
    raise RuntimeError('menu mismatch')

def token(rng):
    # small syllable-like alphabet; generated locally, no reference text
    onset=rng.choice(['BR','ST','M','L','TH','R','N'])
    vowel=rng.choice(['A','E','I','O','U'])
    coda=rng.choice(['','N','R','S','T'])
    return onset+vowel+coda

def random_source(rng,n):
    atoms=[token(rng) for _ in range((n+2)//3)]
    return ''.join(atoms)[:n]

def plant_case(seed, lengths, source_len=3200):
    rng=random.Random(seed)
    key={c:token(rng) for c in range(28)}
    bodies=[]
    for n in lengths:
        body=[rng.randrange(28) for _ in range(n)]
        # Force repeated local structure without changing the shared encoder.
        for i in range(4,n,17): body[i]=body[i-2]
        bodies.append(body)
    sources=[random_source(rng,source_len) for _ in bodies]
    offsets=[]
    for bi,(body,source) in enumerate(zip(bodies,sources)):
        plain=''.join(key[c] for c in body)
        # Pin placements near the end to include complete final-range offsets.
        offset=source_len-len(plain)-(bi*3)
        if offset<0: raise AssertionError('source too short')
        sources[bi]=source[:offset]+plain+source[offset+len(plain):]
        offsets.append(offset)
    return bodies,sources,key,offsets

def run():
    started=time.perf_counter()
    tiny=tiny_oracle_suite()
    rng=random.Random(STARTED['execution']['seed'])
    lengths=[98,110,105,121,98,110,105,121]
    rows=[]
    for trial in range(6):
        bodies,sources,key,offsets=plant_case(STARTED['execution']['seed']+trial,lengths)
        motifs,gate,metrics=make_gate(bodies,sources)
        # Full planted key and successively growing true partial keys must survive.
        partial={}
        for c in sorted(key):
            partial[c]=key[c]
            if not gate(partial): raise AssertionError(('planted key rejected',trial,c))
        planted_eval=metrics['regex_evaluations']
        # Fixed wrong shared assignments: retain label-local unary capacity where
        # possible, then record whether the stronger joint motif detects conflict.
        wrong={c:token(rng) for c in sorted(key)}
        unary=all(unary_domains_nonempty(bodies[bi],sources[bi]) for bi in range(len(bodies)))
        accepted=gate(wrong)
        rows.append({'trial':trial,'body_lengths':lengths,'source_length':len(sources[0]),
                     'planted_offsets':offsets,'motifs':[list(m[2]) for m in motifs],
                     'planted_prefix_passed':True,'planted_regex_evaluations':planted_eval,
                     'wrong_map_unary_capacity_all_bodies':unary,
                     'wrong_map_joint_motif_accepted':accepted,
                     'wrong_map_regex_evaluations':metrics['regex_evaluations']-planted_eval,
                     'cache_hits':metrics['cache_hits'],'motif_rejects':metrics['motif_rejects'],
                     'regex_seconds':round(metrics['regex_seconds'],6)})
    # Reproducible joint-vs-unary witness: both labels have nonempty individual
    # chain domains, while their shared assignment has no ABA source placement.
    body=[0,1,0]; source='aXab'; key={0:'a',1:'b'}
    if not unary_domains_nonempty(body,source): raise AssertionError('counterexample lost unary capacity')
    if regex_exists((0,1,0),source,key): raise AssertionError('joint counterexample accepted')
    if literal_oracle((0,1,0),source,key): raise AssertionError('oracle counterexample accepted')
    elapsed=time.perf_counter()-started
    if elapsed>55: raise RuntimeError(f'run exceeded 55 seconds: {elapsed:.3f}')
    return {'status':'PASS','scope':'generated synthetic data only; no books or puzzle bodies',
            'tiny_literal_comparisons':tiny,'large_positive_trials':rows,
            'unary_vs_joint_counterexample':{'body':body,'source':source,'key':key,
                'all_unary_domains_nonempty':True,'joint_motif_exists':False},
            'elapsed_seconds':round(elapsed,3),
            'limits':['local motif existence is necessary but does not enforce chosen whole-body offsets',
                      'regex backtracking can be exponential in template width; frozen width<=12',
                      'synthetic filtering is not evidence about source identity or Eye decoding']}

if __name__=='__main__':
    result=run()
    (ROOT/'COMPLETION.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,sort_keys=True))

