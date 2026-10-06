"""Independent synthetic sensitivity and valid-encoder controls; no Eye input."""
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import random

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent


def sha(raw):return hashlib.sha256(raw).hexdigest()


def save(name,obj):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2);f.write('\n')


def load_module(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


def main():
    files=['results/rotor_offset_bound_v1/controls.py','results/rotor_offset_bound_v1/nullcal.py',
           'results/rotor_offset_bound_v1/REPORT.md','scripts/clocked_rotor_union.py']
    save('OFFSET_REVIEW_STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),
         'source_sha256':sha(Path(__file__).read_bytes()),
         'pins':{p:sha((ROOT/p).read_bytes()) for p in files},
         'scope':'Synthetic only; reproduce eight fixed surrogates and add true bijective-encoder positives. No actual-input read.'})
    helper=load_module('union_bound','scripts/clocked_rotor_union.py')
    peer=load_module('offset_controls','results/rotor_offset_bound_v1/controls.py')
    rng=random.Random(2026100607);nulls=[]
    for replicate in range(8):
        bodies=[[rng.randrange(83) for _ in range(length)] for length in [98,102,117,101,136,123,118,119]]
        first=helper.residues([bodies[0]],83);second=helper.residues([bodies[1]],83)
        labels=sorted(range(83),key=lambda a:(-len(first[a])-len(second[a]),a))[:4]
        sets=[first[a]|second[a] for a in labels]
        bounds=[helper.union_bound(sets[:width],83) for width in (3,4)]
        assert all(b['status']=='COMPLETE' for b in bounds)
        nulls.append({'replicate':replicate,'labels':labels,
                      'd0_bounds':[b['lower_bound'] for b in bounds]})
    assert min(c['d0_bounds'][1] for c in nulls)==12 and max(c['d0_bounds'][1] for c in nulls)==17
    rng=random.Random(2026100611);positives=[]
    for replicate in range(20):
        n=7;x=list(range(n));rng.shuffle(x)
        inv=[x.index(v) for v in range(n)];q=rng.sample(range(n),3)
        delta=rng.randrange(n)
        bodies=[[inv[(i+shift+rng.choice(q))%n] for i in range(length)]
                for shift,length in [(0,18),(delta,16)]]
        first=helper.residues([bodies[0]],n);second=helper.residues([bodies[1]],n)
        chosen=sorted(range(n),key=lambda a:(-len(first[a])-len(second[a]),a))[:4]
        support={(x[label]-i-shift)%n for body,shift in zip(bodies,[0,delta])
                 for i,label in enumerate(body)}
        assert support<=set(q)
        bound=peer.offset_bound(first,second,chosen,n)
        assert bound<=len(q)
        positives.append({'replicate':replicate,'delta':delta,'codebook_size':len(q),'bound':bound})
    result={'status':'PASS_SYNTHETIC_ONLY','surrogate_seed':2026100607,'surrogates':nulls,
            'sensitivity':'The minimum over body offsets is no greater than the d=0 bound. Every one of these eight fixed surrogates therefore has a bound at most17 and cannot reject K<=30. No claim about the actual statistic follows.',
            'positive_seed':2026100611,'valid_bijective_encoder_controls':positives,
            'corrections':['The producer REPORT contains a malformed/truncated digest for the earlier checkpoint; the current review pins exact local files instead.',
                           'The producer n11 planted_support construction does not specify distinct coordinates and is not accepted as a physical encoder positive. This review supplies20 actual bijective-encoder positives.'],
            'decision':'Do not promote the pair-only top4 menu to Eye input. A stronger test must first demonstrate useful discrimination and valid controls.',
            'actual_input_access':False,'plaintext_or_key':False}
    save('OFFSET_REVIEW_RESULT.json',result)
    print(json.dumps({'status':result['status'],'surrogate_quad_range':[12,17],
                      'bijective_positives':len(positives),'actual_input_access':False}))


if __name__=='__main__':main()
