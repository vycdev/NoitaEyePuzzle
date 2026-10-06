"""Publish the reviewed rotor bound and distinguish solver/fixture gates."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
review = json.loads((Path(__file__).parent/'REVIEW_RESULT.json').read_bytes())
assert review['status'] == 'PASS'
path = ROOT/'data/research-map.json'
data = json.loads(path.read_text(encoding='utf-8-sig'))
by_id = {n['id']:n for n in data['nodes']}
assert 'clocked-83-cycle' not in by_id

def evidence(path, label):
    return {'path':path, 'label':label}

data['history'].insert(0, {'date':'2026-10-06', 'summary':
    'A shared 83-position output rotor needs at least 37 code symbols under the declared common-reset rule. Independent implementations agree on all selected occurrence sets and 538,002 settings. A corrected split solver escapes a synthetic one-pool trap, and fixed English/Finnish fixtures replay correctly; neither demonstrates unknown-text recovery. The first eight bodies are reused, markers omitted, and no ninth was accessed. The Eye messages remain unsolved.'})

by_id['recency-small-pool-packing-gate']['description'] = 'Exact disjoint small-pool packing strengthens a complete-pool census; the recorded actual bounds are complete and independently certified.'
trap = by_id['recency-single-label-move-trap']
trap['focus'] = False
trap['next'] = 'The new coordinated split gate discovers legal subsets without the target key and escapes this trap. Full natural-text recovery still needs demonstration before an actual constrained language search.'
trap['revisitVia'] = ['recency-discoverable-split']
by_id['recency-depth-one']['next'] = 'Retain the at-most-24 used-class constraint and all five equal-character triples. Discoverable splits now pass synthetic checks; demonstrate complete text recovery with a frozen objective and budget before another actual language search.'

data['nodes'].extend([
    {'id':'recency-discoverable-split','parent':'recency-text-constraint-gate','kind':'gate','status':'calibration',
     'title':'Discover legal coordinated splits without a target key',
     'description':'A bounded constraint solver can generate a nontrivial legal split, overcoming the demonstrated single-label move trap.',
     'entryCondition':'A valid depth-one pool must be divided into two nonempty valid pools without being supplied the desired subsets.',
     'rule':'For each consecutive A...A return in the current pool projection, some interior label must share A\'s binary class. Try opposite label anchors to prevent the trivial one-class assignment; charge every search node to one global budget. A cap returns UNKNOWN.',
     'observed':'Corrected attempt05 passes 3,536 small cases: 458 SAT and 3,078 UNSAT. An independent event-memory oracle agrees on 12,800 mapping/fixture comparisons. It discovers the four-label trap split in two cumulative nodes and a legal split of a 914-event, 83-label synthetic plant in 78 nodes. Root and peer verify global caps.',
     'limits':'This discovers a legal binary split, not a semantic partition, plaintext or full key. No language objective was optimized. Attempt03 prose and budget accounting were wrong; attempt04 changed after its pin and is not the accepted run. The verified run is attempt05.',
     'next':'Use discoverable split/merge proposals with a fixed language objective. Recover every observed key entry and complete constructed text under a frozen budget, using only sanitized solver input, before an Eye-data run.',
     'evidence':[evidence('results/recency_split_solver_v1/attempt_05/result.json','Corrected solver and synthetic results'),
                 evidence('results/recency_split_independent_review_v1/attempt_05_INDEPENDENT_REVIEW.json','Independent solver and global-budget review'),
                 evidence('results/recency_split_independent_review_v1/recency_split_independent_review_v1_RESULT.json','Physical event-memory oracle'),
                 evidence('results/recency_split_solver_v1/addendum_attempt_03.md','Preserved errors and corrections')],
     'related':[{'id':'recency-single-label-move-trap','label':'The search trap this proposal escapes'}], 'focus':True},
    {'id':'recency-natural-recovery-fixture','parent':'recency-discoverable-split','kind':'gate','status':'calibration',
     'title':'Complete natural-text fixtures exist; recovery is untested',
     'description':'Fixed English and Finnish targets provide full-size physical controls for a future constrained decoder.',
     'entryCondition':'A decoder is being evaluated for unknown-key recovery under fixed depth-one homophone pools.',
     'rule':'Use fixed 914-character targets and eight body lengths, a shared 83-label key and independently reset last-output memory per pool. Verify every target character and every observed label after the solver finishes; keep source offsets, counts, seeds and true keys out of solver input.',
     'observed':'Both fixed targets expose all 83 labels and pass literal saved-key replay and independent per-class memory simulation. A sanitized input now contains only opaque case IDs, alphabets and ciphertext bodies. No key search has run on either target.',
     'limits':'Known-key encoder feasibility only. The original public file reveals exact source offsets, character counts and pool sizes, so it is unsuitable as blinded solver input. The source hashes and target recipe preceded reads, but the executed builder was not STARTED-pinned; parser repairs are disclosed. Fit/holdout labels alone do not establish independence.',
     'next':'Freeze solver code, objective and budget before opening sanitized input. Supply no truth or reconstructable metadata; then evaluate saved final candidates against complete targets without picking a new winner after scoring.',
     'evidence':[evidence('results/recency_natural_plant_v1/recency_natural_plant_v1_SCOPE_ADDENDUM.json','Fixture leakage and provenance correction'),
                 evidence('results/recency_natural_plant_v1/recency_natural_plant_v1_SOLVER_INPUT.json','Sanitized ciphertext input'),
                 evidence('results/clocked_split_checkpoint_v1/REVIEW_RESULT.json','Root literal replay and physical memory checks')]},
    {'id':'clocked-83-cycle','parent':'arithmetic','kind':'method','status':'open',
     'title':'One unknown 83-position wheel advances with every symbol',
     'description':'An unknown order of all 83 labels rotates one position per emitted symbol; a shared codebook identifies plaintext symbols before rotation.',
     'entryCondition':'The encoder uses one shared 83-cycle output permutation and the same initial clock phase for every body.',
     'rule':'Choose a bijection x from ciphertext labels to residues modulo 83 and shared injective codebook q. At body-relative position i, emit c_i=x^-1(i+q(p_i) mod83). Every occurrence of label a requires -i+x(a) to belong to the codebook.',
     'observed':'The complete translated-support test requires at least 37 codebook residues for the reused first eight bodies. The unknown wheel order is allowed to be any bijection, not just numeric-affine coordinates. Larger codebooks remain untested.',
     'limits':'This covers a single 83-cycle with common reset, including any fixed common nonzero clock step after coordinate rescaling. It does not cover arbitrary permutation cycle structure, body-specific starting offsets or input-dependent steps. No wheel, full key or text is recovered.',
     'next':'Use the child result to stop the codebook-at-most-36 variant. Any changed reset or state rule needs a separate finite prediction; repeating numeric slope searches does not address the remaining variants.',
     'evidence':[evidence('results/clocked_rotor_peer_v1/DESIGN.md','Finite wheel model and translated supports'),
                 evidence('results/clocked_split_checkpoint_v1/REVIEW_RESULT.json','Independent input and bound comparison')],
     'related':[{'id':'periodic-ciphertext-rotor-gate','label':'Other output-side permutation cycles require their own conditions'},
                {'id':'hidden-additive-wheel','label':'Input-dependent wheel steps are a different model'}]},
    {'id':'clocked-83-cycle-small-codebook','parent':'clocked-83-cycle','kind':'test','status':'excluded',
     'title':'The common-reset 83-cycle needs at least 37 code symbols',
     'description':'Four labels\' occurrence positions already contradict every codebook of size at most 36 in this exact model.',
     'entryCondition':'The shared common-reset 83-cycle is proposed with at most 36 distinct plaintext code symbols.',
     'rule':'For each label form R_a={-i mod83 at its within-body occurrences}. Select four labels by descending |R_a|, breaking ties by numeric label. Translate the first set by zero and minimize the union over all distinct nonzero coordinates for the others. Every valid shared codebook must contain this union.',
     'observed':'Two independent extractions agree on all 83 residual cardinalities and selected labels 13,64,26,60. Exact triple enumeration gives minimum 32 over 6,642 settings; the four-label minimum is 37 over 531,360 settings. Bitset rotations and literal modular-set unions agree on the minima and witnesses. Full-coordinate synthetic oracles and positive plants pass.',
     'limits':'The codebook lower bound is necessary only; 37 is not proven attainable for the full messages. This uses the heavily reused first eight bodies, with markers omitted and no ninth accessed. Body-specific clock offsets, other cycle structures or different state transitions are outside the exclusion. No language is identified or excluded as a whole.',
     'next':'Keep this codebook-at-most-36 variant closed. A changed model must state exactly which shared-clock or codebook premise changes before a new test.',
     'revisitWhen':'A different reset policy, permutation cycle structure, hidden-output rule, codebook definition or observed representation is explicitly specified. A codebook of at least 37 residues is outside this scoped exclusion.',
     'evidence':[evidence('results/clocked_split_checkpoint_v1/REVIEW_RESULT.json','Root comparison of both complete actual runs'),
                 evidence('results/clocked_rotor_union_root_v1/actual/result.json','Bitset bound, selected sets and witnesses'),
                 evidence('results/clocked_rotor_peer_v1/actual/result.json','Independent literal-set scan'),
                 evidence('results/clocked_rotor_peer_v1/controls/result.json','Full-coordinate synthetic oracle'),
                 evidence('results/clocked_rotor_peer_v1/ADDENDUM.md','Count and oracle corrections')]}
])
path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
print(json.dumps({'nodes':len(data['nodes']), 'scoped_exclusions':sum(n['status']=='excluded' for n in data['nodes'])}))
