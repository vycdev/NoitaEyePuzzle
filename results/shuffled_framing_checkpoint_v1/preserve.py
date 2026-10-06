"""Preserve the explicit shuffled-pool and body-local-framing checkpoint files."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tarfile

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
FILES=['README.md','notes/HOMOPHONES.md','notes/BREADTH_SCREEN.md',
       'notes/SCIENTIFIC_RESEARCH_DIRECTION.md','data/research-map.json','research-map.html',
       'scripts/shuffled_pool_pair_bound.py','scripts/body_local_fractionation_audit.py',
       'results/shuffled_framing_checkpoint_v1/preserve.py',
       'results/shuffled_framing_checkpoint_v1/verify.py']
DIRECTORIES=['framing_body_local_actual_v1','framing_body_local_root_actual_v1',
             'framing_body_local_root_controls_v1','framing_next_rule_v1',
             'historical_rule_next_v1','pool_opcode_budget_v1','shuffled_pool_design_v1',
             'shuffled_pool_independent_v1','shuffled_pool_pair_actual_v1',
             'shuffled_pool_pair_controls_v1','shuffled_pool_source_review_v1']


def sha(raw):return hashlib.sha256(raw).hexdigest()


def write(name,obj):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2);f.write('\n')


def main():
    write('STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),
        'purpose':'Preserve exact original bytes of explicitly named current artifacts.',
        'files':FILES,'directories':DIRECTORIES,'exclude':['__pycache__','*.pyc'],
        'actual_input_access':False})
    paths=set(FILES)
    for name in DIRECTORIES:
        base=ROOT/'results'/name
        assert base.is_dir(),name
        paths.update(p.relative_to(ROOT).as_posix() for p in base.rglob('*')
                     if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc')
    rows=[]
    with tarfile.open(OUT/'original_bytes.tar','x') as archive:
        for name in sorted(paths):
            raw=(ROOT/name).read_bytes()
            archive.add(ROOT/name,arcname=name,recursive=False)
            rows.append({'path':name,'bytes':len(raw),'local_sha256':sha(raw),
                         'git_lf_sha256':sha(raw.replace(b'\r\n',b'\n'))})
    with tarfile.open(OUT/'original_bytes.tar') as archive:
        assert sorted(archive.getnames())==sorted(paths)
        for row in rows:assert sha(archive.extractfile(row['path']).read())==row['local_sha256']
    write('manifest.json',{'members':len(rows),'files':rows,
        'archive_sha256':sha((OUT/'original_bytes.tar').read_bytes())})
    write('PRESERVATION_NOTE.json',{
        'policy':'Preserve current original bytes, including failed attempts and separately corrected receipts; Git LF digests are recorded separately.',
        'raw_or_private_input_archived':False,
        'caveats':[
            'Independent shuffled-pool graph was correct, but its first certificate used the conflict graph and gave size1. The original remains; a separately derived compatibility-graph certificate gives33.',
            'Independent comparison v4 did not verify each right coordinate or uniqueness/completeness. Fresh v5 checks both coordinates and all528 unique pairs; earlier retries remain.',
            'Independent shuffled attempt03 STARTED pins attempt02 control-summary bytes, not its own receipt. The actual source hash matches; an explicit post-actual8191-case source-control rerun passes. Separate theoretical controls and direct528-witness replay remain verified. The provenance gap is disclosed, not silently repaired.',
            'Malformed INDEPENDENT_REVIEW.json with missing values is retained as failed output; v2 supersedes it.',
            'Independent width-two prefix-walk proof said two levels instead of three; a separate proof erratum corrects the wording.',
            'Shuffled source-review first marker had a transcribed hash error. Its corrected review still described a nonexistent module digest constant; a separate addendum records the actual frozen-brief digest gate.',
            'The first framing positive used the complete ternary cube and was too permissive. New720-case full-vector controls and independent3660-case controls across all125 triples passed before their respective actual runs.',
            'Framing producer first marker referenced missing control paths and stopped before input access. Corrected attempt02 froze the same menu before actual reading.',
            'Root received framing producer minima after root source/menu freeze but before root execution. Independent frozen source was unchanged; disclosed before execution.',
            'Root shuffled receipt audit first assumed the wrong comparison filename; it was corrected without actual input access.',
        ]})
    ledger=json.loads((ROOT/'data/research-map.json').read_bytes())
    pools=json.loads((ROOT/'results/shuffled_pool_pair_actual_v1/ROOT_ACCEPTANCE.json').read_bytes())
    framing=json.loads((ROOT/'results/framing_body_local_root_actual_v1/COMPARISON.json').read_bytes())
    assert pools['status']=='PASS_INDEPENDENTLY_VERIFIED'
    assert framing['status']=='PASS_INDEPENDENT_FULL_VECTOR_COMPARISON'
    summary={
        'status':'PROGRESS_UNSOLVED','goal_status':'ACTIVE','previous_goal_turn':'PROGRESS',
        'tree':{'nodes':len(ledger['nodes']),'routes':sum(n['kind']=='route' for n in ledger['nodes']),
                'scoped_exclusions':sum(n['status']=='excluded' for n in ledger['nodes']),
                'explicit_entry_conditions':sum(bool(n.get('entryCondition')) for n in ledger['nodes'])},
        'shuffled_pools':{'model':'Fixed disjoint pools; each member emitted once per bag; arbitrary reshuffle after exhaustion; arbitrary partial endpoint bags.',
            'pairs_compared':3403,'compatible_pairs':876,'conflicting_pairs':2527,
            'required_pools_at_least':33,'unique_selected_pair_witnesses_replayed':528,
            'optimality_claimed':False,'exclusion':'At most32 pools under the declared model.',
            'root_tiny_binary_controls':2047,'independent_tiny_binary_controls':8191,
            'independent_cycle_word_controls':25380,'scope':'Reused first8,914events,83labels,markers omitted.'},
        'opcode_extension':{'necessary_rule':'K+q>=33','one_opcode_requires_ordinary_pools_at_least':32,
            'premise':'At most q fixed labels are non-pool opcodes; their emissions do not consume, skip or reset ordinary bag members.',
            'synthetic_interleavings_per_rule':6317,'new_actual_input_run':False},
        'body_local_framing':{'menu':'Per-body input-digit-slot permutation, whole-digit direction and reset period1..body_length; actual-width final block.',
            'settings':10968,'per_body_minima':[56,56,61,55,67,65,61,63],
            'common_support_lower_bound':67,'preregistered_support_limit':30,'survivors':0,
            'independent_comparison':'All supports and full ordered-vector hashes equal.',
            'producer_full_vector_controls':720,'root_full_vector_controls':3660,
            'larger_periods':'Equivalent to a whole-body block; no carried phase in this model.'},
        'historical_review':'Bounded archival nomenclator review selected no new finite Eye-facing rule; no historical or language exclusion.',
        'key_or_plaintext':False,'ninth_or_marker_explanation':False,
        'checks':{'page_build':'PASS','page_tests':'8 PASS','page_freshness':'PASS','original_archive':'PASS'},
        'archive_members':len(rows),'utc':datetime.now(timezone.utc).isoformat(),
        'next':'Avoid small fixed-cycle or shuffled-bag variants, including bounded inert-opcode budgets, and the completed body-local reset-framing menu. General homophones with replacement, specified state-changing operators, larger units and other framing rules remain open. Existing shuffled-bag language plants no longer supply a structurally matched generator for these data.'}
    write('summary.json',summary)
    print(json.dumps({'status':summary['status'],'archive_members':len(rows),
                      'archive_bytes':(OUT/'original_bytes.tar').stat().st_size}))


if __name__=='__main__':main()
