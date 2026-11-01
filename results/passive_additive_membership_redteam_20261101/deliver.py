"""Delivery-only preservation/ledger packaging. No scientific construction."""
from pathlib import Path
import json,hashlib,datetime
D=Path(__file__).resolve().parent;ROOT=D.parents[1]
def read(name):return json.loads((D/(name+'.json')).read_text())
def put(name,value):(D/(name+'.json')).write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    now=datetime.datetime.now(datetime.timezone.utc).isoformat()
    with (D/'CHECKPOINTS.jsonl').open('a') as f:f.write(json.dumps(dict(stage='delivery',event='BEFORE',utc=now))+'\n')
    freeze=read('FREEZE');assert read('PARSER_BOUND_FAILURE')['status'].startswith('REQUIRED_')
    for name,pin in freeze['sources'].items():
        b=(D/name).read_bytes();assert sha(b)==pin['sha256']
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==pin['git_blob']
    history=read('HISTORICAL_READ_BEGIN');own=read('OWN_SCIENCE_SEAL');assert history['utc']>own['utc']
    historical=json.loads((ROOT/'results/passive_additive_membership_20261101/RESULTS.json').read_text())
    ownmain=read('mainA');matches=[]
    for ownw,old in zip(ownmain['distinct_witnesses'],historical['declared_01_distinct_mass_differences']):
        assert ownw['wire']==old['wire'] and ownw['ADD']==old['ADD'] and ownw['SWAP']==old['SWAP']
        matches.append(dict(own=ownw,historical=old,wire_and_two_exact_masses_equal=True))
    for name,oldname in [('suppress','mutant1'),('global12','mutant2')]:
        x=read(name);h=historical['mutants'][oldname]
        assert (x['summary']['rows'],x['summary']['source_fail'],x['consumer']['unchanged_rows'],x['epsilon_retained'])==(h['rows'],h['physical_source_changed'],h['unchanged'],h['epsilon'])
    put('HISTORICAL_COMPARISON',dict(status='MATHEMATICAL_AND_NUMERICAL_AGREEMENT_WITH_DISTINCT_SCHEMA_COUNTERS',own_seal_utc=own['utc'],historical_read_begin=history['utc'],proof='Same two-direction positive-prefix conditional-kernel theorem, reachable qualifier, inverse/no-doubles, source-action noninjectivity and scope exclusions',witnesses=matches,rows_events_epsilon_equal=[624,1392,36],mutant_changed_unchanged_equal=[[84,540],[528,96]],kernel_counter_units=dict(own_state_rows=2052,historical_paired_state_rows=1026,own_positive_actions_including_prior_and_law_copies=56952,historical_recipe_action_checks=9492,dense_probability_cells_both=165636),mass_counter_units=dict(own_selected_union_atoms=312,own_two_law_probability_cells=624,historical_union_atoms_including_impossible_wire_zeros=354,historical_additional_explicit_zero_atoms=42,own_zero_kernel_entries=108684,explanation='Our representation carries all dense zero transitions rather than an added repeated-reset wire per nonempty finite table. Neither312 nor624 is equated to354. Kernel diagonal zeros imply every such repeated-reset cylinder is zero.'),mutant_mass_counter_units=dict(own_scalar_mass_errors=[28,144],historical_atom_cell_errors=[28,76],own_probability_kernel_entry_errors=[12,1368],historical_paired_kernel_row_errors=[6,342],explanation='Scalar fields, atom pairs and paired state rows are distinct units. Unequal counts are retained; no historical code/bulk imported and no byte-schema matching attempted.'),stream_formats=dict(own_streams=8,own_bytes=4931653,historical_streams=6,historical_bytes=2188664),own_whole_task_completion=False,reason='Own required parser component authorization failed after numerical mains; agreement cannot repair it.',historical_credit_unchanged=True,bulk_access=False))
    runtime=[json.loads(x) for x in (D/'RUNTIME.jsonl').read_text().splitlines()]
    starts=[x for x in runtime if x['event']=='SPAWN'];ends=[x for x in runtime if x['event']=='COLLECTED']
    assert len(starts)==len(ends)==9 and {x['pid'] for x in starts}=={x['pid'] for x in ends}
    assert all(x['returncode']==(-15 if x['stage']=='interrupt' else 0) for x in ends)
    childcpu=sum(x['child_cpu'] for x in ends)
    schedule=read('schedule');full=schedule['full_bounds'];fixed={k:sum(v[k] for v in schedule['fixed_components'].values()) for k in full}
    put('ACCOUNTING',dict(status='ACTUAL_CPU_AND_NOMINAL_GLOBAL_FEES_FIT_BUT_REQUIRED_PARSER_AUTHORIZATION_FAILED',actual_full_catalogues=6,actual_physical_rows=3744,actual_source_events=8352,actual_epsilon=216,supervised_handles=len(starts),collected=len(ends),measured_child_cpu=childcpu,conservative_inclusive_cpu=620,cpu_definition='Entire500-second fixed preparation/control/admin/delivery provision plus SIX full20-second allowances; measured child CPU is also retained without refund.',nominal_paid_fees={k:fixed[k]+6*full[k] for k in full},unused_reserves=8,precheck_nominal=read('PRECHECK')['totals'],premain_nominal=read('PREMAIN_AUTHORIZATION')['totals'],required_parser_failure=read('PARSER_BOUND_FAILURE'),no_relaunch_or_unplanned_exception=True,expected_interrupt_returncode=-15,own_descendants=0,all_foreground_tool_commands_collected=True,no_eye_access=True))
    originals=[]
    entries=[(855,'88693f7be649ec43d8144a4df259bffa464fcefc','02ce05705c61b4edf41663c724ab4b58cd5963f4'),(856,'9cb6f5b01f6c630e63371e3570392549c6512066','892cdd20d41713d0c6ac9b2163aee7b193b70db7')]
    ledger=(ROOT/'notes/IDEAS.md').read_text()
    for step,commit,blob in entries:
        path=ROOT/f'notes/pending/step{step}_IDEAS_ROWS.md';source=path.read_bytes()
        assert hashlib.sha1(b'blob '+str(len(source)).encode()+b'\0'+source).hexdigest()==blob
        info=dict(step=step,path=str(path.relative_to(ROOT)),commit=commit,blob=blob,bytes=len(source),sha256=sha(source));originals.append(info)
        marker=f'<!-- step857 verbatim-handoff{step} begin -->'
        assert marker not in ledger
        ledger+='\n'+marker+'\n'+f'Committed step{step} handoff; original commit `{commit}`, blob `{blob}`, SHA256 `{info["sha256"]}`. Original text is retained verbatim below; the current report is linked in the step857 ledger above.\n\n```markdown\n'+source.decode()+'```\n'+f'<!-- step857 verbatim-handoff{step} end -->\n'
    # Own current ledger is supplied separately, replacing only the old daily
    # brief; all historical ledger content and verbatim folds are preserved.
    daily=(D/'DAILY_AND_ROWS.md').read_text();old_start=ledger.index('<!-- step854 shared-predecessor-redteam -->')
    ledger=daily+'\n'+ledger[old_start:]
    (ROOT/'notes/IDEAS.md').write_text(ledger)
    for step,commit,blob in entries:
        path=ROOT/f'notes/pending/step{step}_IDEAS_ROWS.md';source=path.read_bytes()
        start=ledger.index(f'<!-- step857 verbatim-handoff{step} begin -->');payload=ledger[start:].split('```markdown\n',1)[1].split('```\n',1)[0].encode();assert payload==source
        path.unlink()
    put('HANDOFF_PROVENANCE',dict(status='TWO_READY_COMMITTED_HANDOFFS_FOLDED_VERBATIM_ONLY',originals=originals,no_other_pending_fold=True))
    raw={name:dict(bytes=(D/'generated'/name).stat().st_size,sha256=sha((D/'generated'/name).read_bytes())) for name in ['scientific-freeze.commit','paper.commit']}
    put('LINEAGE',dict(start_utc='2026-11-01T21:39:45Z',paper_commit='dfb1d38b',sole_scientific_freeze='1753eb159944d498de79599a0d06846d3c81b5af',freeze_utc=freeze['utc'],own_numeric_seal_utc=own['utc'],raw_git_objects=raw,source_blobs_and_hashes_preserved=True,base_commit='2ea546ffcf294ff55eca8aea62469301c52b4112',delivery_rebase_lineage=[],scientific_edits_after_freeze=False,administrative_failure_audit_after_science=True))
    manifest=[]
    for path in sorted((D/'generated').rglob('*')):
        if path.is_file():
            data=path.read_bytes();manifest.append(dict(path=str(path.relative_to(D)),bytes=len(data),sha256=sha(data)))
    put('GENERATED_MANIFEST',dict(files=len(manifest),bytes=sum(x['bytes'] for x in manifest),entries=manifest,regeneration='REPRODUCE.md',no_bulk_historical_access=True))
    with (D/'CHECKPOINTS.jsonl').open('a') as f:f.write(json.dumps(dict(stage='delivery',event='PACKAGING_AFTER',utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))+'\n')
    print(json.dumps(dict(status='PACKAGED_PARTIAL_REQUIRED_ACCOUNTING_FAILURE',child_cpu=childcpu,bulk_files=len(manifest),bulk_bytes=sum(x['bytes'] for x in manifest),folds=originals),sort_keys=True))
if __name__=='__main__':main()
