"""Preserve this checkpoint's explicitly selected source, results and corrections."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tarfile

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
FILES=['README.md','notes/HOMOPHONES.md','notes/SCIENTIFIC_RESEARCH_DIRECTION.md',
       'data/research-map.json','research-map.html','scripts/recency_complement_audit.py',
       'scripts/recency_packing_dual_audit.py']
FILES+=['results/partition_rotor_checkpoint_v1/'+name for name in
        ('review.py','REVIEW_STARTED.json','REVIEW_RESULT.json','REVIEW_COMPLETION.json','preserve.py','verify.py')]
DIRECTORIES=['independent_mechanism_gate_v1','periodic_rotor_gate_v2','periodic_rotor_gate_v3',
    'decoder_gate_review_v1','recency_complement_actual_v1','recency_complement_certificate_review_v1',
    'recency_complement_design_v1','recency_complement_packing_v1','recency_complement_root_v1',
    'recency_decoder_controls_v1','recency_decoder_controls_v2','recency_decoder_moves_v1',
    'recency_packing_actual_v1','recency_packing_certificate_v1','recency_packing_dual_v1']


def sha(raw):return hashlib.sha256(raw).hexdigest()
def save(name,obj):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2);f.write('\n')


def main():
    save('STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'files':FILES,
        'directories':DIRECTORIES,'exclude':['__pycache__','*.pyc'],
        'scope':'Archive explicit new experiment directories and maintained files only. No corpus/private/raw/ninth input access.'})
    names=set(FILES)
    for directory in DIRECTORIES:
        base=ROOT/'results'/directory
        assert base.is_dir()
        names.update(p.relative_to(ROOT).as_posix() for p in base.rglob('*')
                     if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc')
    rows=[]
    with tarfile.open(OUT/'original_bytes.tar','x') as saved:
        for name in sorted(names):
            raw=(ROOT/name).read_bytes()
            saved.add(ROOT/name,arcname=name,recursive=False)
            rows.append({'path':name,'bytes':len(raw),'local_sha256':sha(raw),
                         'git_lf_sha256':sha(raw.replace(b'\r\n',b'\n'))})
    with tarfile.open(OUT/'original_bytes.tar') as saved:
        assert sorted(saved.getnames())==sorted(names)
        for row in rows:assert sha(saved.extractfile(row['path']).read())==row['local_sha256']
    save('manifest.json',{'members':len(rows),'files':rows,
                         'archive_sha256':sha((OUT/'original_bytes.tar').read_bytes())})
    review=json.loads((OUT/'REVIEW_RESULT.json').read_bytes())
    assert review['status']=='PASS_INDEPENDENT_VERDICTS_CLOSURE_AND_OPTIMALITY_CERTIFICATE'
    ledger=json.loads((ROOT/'data/research-map.json').read_bytes())
    result={'status':'PROGRESS_UNSOLVED','goal_status':'ACTIVE','previous_goal_turn':'PROGRESS',
        'tree':{'nodes':len(ledger['nodes']),'routes':sum(n['kind']=='route' for n in ledger['nodes']),
                'scoped_exclusions':sum(n['status']=='excluded' for n in ledger['nodes']),
                'entry_conditions':sum(bool(n.get('entryCondition')) for n in ledger['nodes']),
                'revisit_gates':sum(bool(n.get('revisitWhen')) for n in ledger['nodes'])},
        'recency':{'unfiltered_packing_W':18,'unfiltered_class_bound':25,
            'complete_partition_candidates_tested':95367,'eligible_counts':{'1':2,'2':7,'3':52},
            'eligible_candidate_count':61,'filtered_packing_W':15,'observed_class_upper_bound':24,
            'certificate':'An integral disjoint packing attains15; nonnegative label weights totaling15 cover every eligible small pool. Two implementations match all candidate verdicts; peer and root independently check the certificate.',
            'closure':'Five original ABA merges only;78 forced components, no new equality from propagation.',
            'attainability':False,'scope':review['scope']},
        'decoder_gate':{'status':'SYNTHETIC_ONLY','corrected_projection_vs_incremental_edits':145200,
            'independent_memory_simulator_cases':29484,
            'move_finding':'One-pool feasible initialization can be isolated under legal single-label reassignment; class-ID swaps there are no-ops. Supplied legal batch splits prove reachability only when target subsets are known.',
            'recovery_claim':False},
        'rotor_gate':{'status':'SYNTHETIC_ONLY','model':'c_i=pi^(i modT)(E(p_i));83-label permutation with order dividingT; shared injective E; body reset tophase0.',
            'counterexample':'T27,pi order3,K2,two bodies yield three phase supports forming a triangle. Static shared-decoder-map coloring would falsely reject this valid output-side rotor.',
            'limit':'No Eye key inference or new actual period screen. Previous valid phase-support exclusions remain unchanged.'},
        'provenance':review['provenance']+[
            'The old complement producer result did not save the full eligible pool family; its aggregate correction uses the explicitly pinned root catalog.',
            'Independent mechanism review initially treated unavailable lane input as a global blocker; its correction retracts that interpretation and any provenance prerequisite for a finite mathematical model.'],
        'checks':{'page_tests':'9 PASS','page_freshness':'PASS','rotor_control_replay':'PASS','original_archive':'PASS'},
        'archive_members':len(rows),'archive_bytes':(OUT/'original_bytes.tar').stat().st_size,
        'plaintext_or_key':False,'all_nine_mechanism':False,
        'next':'Demonstrate discoverable coordinated recency-pool moves and complete known-text recovery before a constrained actual language search. Alternatively calibrate exact ciphertext-side rotor inference. Do not repeat the completed size1..3 census or treat invalid maximum-L aggregation as evidence.'}
    save('summary.json',result)
    print(json.dumps({'status':result['status'],'tree':result['tree'],
        'archive_members':len(rows),'archive_bytes':result['archive_bytes']}))


if __name__=='__main__':main()
