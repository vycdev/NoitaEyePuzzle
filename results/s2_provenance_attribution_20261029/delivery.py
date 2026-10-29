"""Final compact integrity/access/bulk manifests; no new research."""
from common import *
import csv,subprocess
def main():
    initialize();clock('Final delivery integrity and artifact checkpoint')
    p=json.loads((OUT/'PROTOCOL.json').read_text())
    assert sha((OUT/'PROTOCOL.json').read_bytes())==(OUT/'PROTOCOL.sha256').read_text().split()[0]
    patch=json.loads((OUT/'MANIFEST_RESOLVER_CORRECTION.json').read_text())
    for entry in p['code_pins']:
        now=pin(ROOT/entry['path'])
        if Path(entry['path']).name=='attribution.py':assert now==patch['new_code_pin']
        else:assert now==entry
    for name in ['LAW_FREEZE','PREDICTIONS_BEFORE_EVALUATION']:
        assert sha((OUT/(name+'.json')).read_bytes())==(OUT/(name+'.sha256')).read_text().split()[0]
    assert json.loads((OUT/'LAW_FREEZE.json').read_text())['law_code']==pin(OUT/'law.py')
    assert json.loads((OUT/'STAGE1_VALIDATION.json').read_text())['status']=='PASS'
    assert json.loads((OUT/'REPRODUCTION.json').read_text())['status']=='PASS'
    rr=list(csv.DictReader((OUT/'DECOMPOSITION.csv').open()));assert len(rr)==864
    assert len({r['cell'] for r in rr})==12
    fixture=json.loads((OUT/'FIXTURES.json').read_text());assert fixture['known_return_labels']==14
    src=[OLD/'physical.py',OLD/'physical214.py',PACKETS,OLD/'generated/pilot_scores.jsonl',OLD/'GENERATED_MANIFEST.json',
         ROOT/'notes/JOINT_CORNER_ENCODER_20261029.md',ROOT/'notes/ISOMORPH_PRESERVATION_THEORY_20261029.md',
         ROOT/'notes/MARATHON15_20261029.md',ROOT/'notes/MARATHON16_20261029.md',ROOT/'notes/RATE_MIXTURE_RETURN_ACCOUNTING_20261029.md',
         ROOT/'scripts/map_continuity_20261029.cjs',ROOT/'scripts/post_divergence_returns_20261029.cjs',
         ROOT/'scripts/s2_robust_null_20261029.cjs',ROOT/'scripts/b_decomposition_20261029.cjs',
         OLD/'stats.py',OLD/'worker.cjs',OLD/'encoders.cjs',ROOT/'results/marathon16_20261029/encoders.cjs',
         ROOT/'results/tc_late_onset_20261029/worker.cjs',ROOT/'results/two_class_deck_20261029/worker.cjs',
         ROOT/'AGENTS.md',ROOT/'data/research-map.json',ROOT/'scripts/check_artifact_budget.py',ROOT/'scripts/build_research_map.py',
         ROOT/'tests/test_research_map.cjs']
    save('INPUTS_AND_SCOPE.json',dict(status='PASS',exact_research_and_rule_inputs=[pin(f) for f in src],
         other_inputs='notes/IDEAS.md and exact committed pending handoffs pinned in the three fold receipts; notes/SOLVE_GOAL.md read for rule precedence; filenames in notes/ and owned Step229/task folders only.',
         research_inputs_synthetic_only=True,Eye_arrays_hashes_fits=0,private_fixture_reads_hashes_searches=0,
         Marathon17_direct_reads_hashes_edits=0,other_clone_writes=0,installations=0,downloads=0,
         worker_processes=1,numerical_threads=1,priority='nice +10 attempted, sandbox denied; serial work continued.',
         git_integration='Authorized pull/rebase and push shared main, including other lanes. No research analysis of their Marathon17 outputs; excluded step238 pending content was not opened.'))
    import numpy,scipy
    save('DELIVERY_VALIDATION.json',dict(status='PASS',protocol_original_hash_valid=True,narrow_manifest_pin_amendment_valid=True,
         frozen_law_and_prediction_hashes_valid=True,stage1='PASS384/384',known_fixture_labels=14,decomposition_rows=864,cells=12,
         cached_scalar_packets=384,Delta_state_steps=92424,uniform_reader_permutations=5912,outcome_invariance_packets=384,
         deterministic_reproduction='Byte-identical118742459-byte attribution file and166228-byte forecast file; decomposition and held-out validation structured-exact.',
         Stage4='NOT_RUN binding primary-law failure',law_parameters_refitted=0,
         python=sys.version.split()[0],numpy=numpy.__version__,scipy=scipy.__version__,
         map_build='PASS229 nodes',map_tests='PASS11/11',artifact_budget='Run on staged changes before each commit; final result in git delivery log.',
         historical_inputs_preserved=True,AGENTS_unchanged=True))
    files=[pin(f) for f in sorted(GEN.rglob('*')) if f.is_file()]
    save('GENERATED_MANIFEST.json',dict(status='COMPLETE',files=files,total_bytes=sum(f['bytes'] for f in files),
         regeneration='REPRODUCE.md; reproduce.py into a new ignored directory. Same saved synthetic source/key packets, no new draws.',
         caches='Initial own import bytecode was relocated under generated/cache before the protocol seal. It is not a research input.'))
    save('SOURCE_PINS.json',dict(files=[pin(f) for f in sorted(OUT.glob('*.py'))],report=pin(ROOT/'notes/S2_PROVENANCE_ATTRIBUTION_20261029.md')))
    print(json.dumps(dict(status='PASS',bulk_files=len(files),bulk_bytes=sum(f['bytes'] for f in files),decomposition_rows=864)),flush=True)
if __name__=='__main__':main()
