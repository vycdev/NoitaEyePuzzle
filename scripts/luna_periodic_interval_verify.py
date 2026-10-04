"""Necessary bounds for periodic F83 keys with independent message phases."""
import argparse
import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'results/breadth_first_eight_v1.json'
DIGEST = 'f4a6ab935b5b2265ff66f834e94deba57128d28c5719e953d5bd51a333a077b3'


def arc(values):
    p = sorted(set(values))
    if not p:
        return 0
    gaps = [b-a for a,b in zip(p,p[1:])] + [83+p[0]-p[-1]]
    return 84-max(gaps)


def worst(seq, period, scale):
    transformed = [(scale*c) % 83 for c in seq]
    return max(arc(transformed[j::period]) for j in range(period))


def controls():
    for values, expected in (([],0), ([0],1), ([82,0],2), ([0,30],31), (list(range(83)),83)):
        if arc(values) != expected:
            raise RuntimeError('arc boundary control failed')
    rng = random.Random(850100)
    key = [12,80,5,29,46]
    seq = [((rng.randrange(30)+key[t%5])*pow(7,-1,83)) % 83 for t in range(180)]
    if worst(seq,5,7) > 30 or worst(seq,5,76) != worst(seq,5,7):
        raise RuntimeError('planted periodic scale control failed')
    for period in (1,5,13,64):
        for a in range(1,42):
            if worst(seq,period,a) != worst(seq,period,83-a):
                raise RuntimeError('sign quotient invalid')
    if any(worst(list(range(83)),1,a) <= 30 for a in range(1,42)):
        raise RuntimeError('full-residue negative accepted')
    return {'arc_boundaries':5, 'planted_periodic_case':1,
            'sign_equivalence_comparisons':164, 'full_residue_negative_scales':41}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output-dir', type=Path, required=True)
    args = ap.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=False)
    spec = {'input':str(INPUT.relative_to(ROOT)), 'input_sha256':DIGEST,
            'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'periods':[1,64], 'scale_representatives':[1,41], 'plaintext_rank_count':30,
            'model':'c_mt = a_inverse*p_mt + k[(t+phase_m) mod T], plaintext ranks0..29',
            'relaxation':'Each body may select its own additive key, scale, and phase; phase only relabels its residue classes.',
            'decision':'For each body/period/scale every residue class must fit a translated cyclic interval of30 ranks.',
            'ninth_read':False, 'independent_implementation':True}
    with (args.output_dir/'STARTED.json').open('x',encoding='utf-8') as f:
        json.dump(spec,f,indent=2)
    checked = controls()
    raw = INPUT.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise RuntimeError('pinned input changed')
    rows = json.loads(raw)['body_rows']
    if len(rows)!=8 or sum(len(v) for _,v in rows)!=914:
        raise RuntimeError('unexpected projection')
    results=[]
    for period in range(1,65):
        per_body=[]
        common=set(range(1,42))
        for name,seq in rows:
            spans=[worst(seq,period,a) for a in range(1,42)]
            allowed=[a for a,span in enumerate(spans,1) if span<=30]
            common.intersection_update(allowed)
            per_body.append({'body':name,'minimum_worst_arc':min(spans),
                             'worst_arc_by_scale':spans,'surviving_scale_representatives':allowed})
        results.append({'period':period,'bodies':per_body,
                        'all_bodies_have_some_scale':all(b['surviving_scale_representatives'] for b in per_body),
                        'shared_scale_necessary_survivors':sorted(common)})
    out={'spec':spec,'controls':checked,'period_results':results,
         'limits':'A pass is only necessary compatibility; shared-key/relative-phase feasibility and text are not solved. Nonconsecutive codebooks and other periods/readings are outside scope.'}
    with (args.output_dir/'result.json').open('x',encoding='utf-8') as f:
        json.dump(out,f,indent=2)
    print(json.dumps({'periods':64,'body_period_scale_cases':8*64*41,
                      'periods_with_independent_scale_survivors':[x['period'] for x in results if x['all_bodies_have_some_scale']],
                      'periods_with_shared_scale_necessary_survivors':[x['period'] for x in results if x['shared_scale_necessary_survivors']]}))


if __name__=='__main__':
    main()
