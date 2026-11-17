"""Independent witness replay and post-result dependency-fiber diagnosis.

This does not tune or regrade the committed predictor.
"""
from ep1353_common import *
from ep1353_predict import options


def push_decode(ct, q, key, bank):
    n=len(q);reader={r:x for x,r in enumerate(bank)}
    push=[]
    for row in key:
        inverse=[-1]*n
        for r,v in enumerate(row):inverse[(v+1)%n]=r
        push.append(inverse)
    reset=[-1]*n
    for r,v in enumerate(q):reset[v]=r
    text=[]
    for message in ct:
        positions=reset[:];row=[]
        for glyph in message:
            x=reader[positions[glyph]];row.append(x)
            positions=[push[x][r] for r in positions]
        text.append(row)
    return text


def fiber(p, witness):
    n=p['n'];key=witness['key'];text=p['language'][witness['text_id']]
    query=[set() for _ in p['bank']];names=set()
    for message in text:
        for t,x in enumerate(message):
            site=p['bank'][x]
            for u in range(t-1,-1,-1):
                y=message[u];query[y].add(site);site=(key[y][site]+1)%n
            names.add(site)
    opts=options(n,p['law'],tuple(p['bank']))
    row_completions=[sum(all(row[r]==key[x][r] for r in query[x]) for row in opts[x])
                     for x in range(p['a'])]
    count=math.factorial(n-len(names))*math.prod(row_completions)
    assert count<=witness['keys']
    return dict(kind=witness['kind'],text_id=witness['text_id'],
                supporting_keys=witness['keys'],queried_move_sites=list(map(len,query)),
                queried_reset_sites=len(names),same_path_name_completions=math.factorial(n-len(names)),
                same_path_row_completions=row_completions,same_path_fiber_keys=count)


def run():
    clock('closeout_replay_before')
    cells=json.loads((R/'CENSUS.json').read_text())['cells'];rows=[];characters=0
    for c in cells:
        p=json.loads((ROOT/c['fixture']['path']).read_text())
        got=json.loads((ROOT/c['output']['path']).read_text())
        diag=[]
        for w in got['witnesses']:
            assert push_decode(p['ciphertexts'][w['kind']],w['q'],w['key'],p['bank'])==p['language'][w['text_id']]
            characters+=sum(p['lengths']);diag.append(fiber(p,w))
        rows.append(dict(cell=c['cell'],witnesses=diag))
    dump('FIBER_DIAGNOSIS',dict(post_result=True,predictor_unchanged=True,cells=rows,
         independently_decoded_characters=characters,
         conclusion='Same-read-path key fibers can contain multiple legal keys for one text even after the universal dependency closure charges all sites. This diagnostic does not replace the held-out score.'))
    summary=[]
    for c in cells:
        for r in c['rungs']:
            pr=r['prediction']
            summary.append(dict(cell=c['cell'],primary=c['primary'],n=c['n'],letters=c['a'],law=c['law'],
                lengths='/'.join(map(str,c['lengths'])),known_fraction=r['known_fraction'],
                allowed_texts=pr['language_choices'],mu=pr['accidental_alternative_texts'],
                predicted_pinned=pr['predicted_pinned'],plant_keys=r['plant']['keys'],
                plant_texts=r['plant']['texts'],null_keys=r['null']['keys'],null_texts=r['null']['texts'],
                matches=r['matches']))
    csvwrite('CENSUS_SUMMARY',summary)
    stage=json.loads((R/'STAGE2.json').read_text())
    assert stage['status']=='STOP', 'Only close out this branch after its frozen stop.'
    clock('stage3_before',prerequisite='FAILED')
    dump('STAGE3',dict(status='SKIPPED_RULE_CALIBRATION_FAILED',
         reason='Held-out score below9/10 and singleton finite-source nulls; no extrapolation is authorized.',
         margins83_released=False,known_letter_targets_released=False,
         random_tie_table_released=False,threshold29_released=False))
    clock('stage3_checkpoint',status='SKIPPED_RULE')
    clock('stage4_before',prerequisite='NO83_TABLE')
    dump('STAGE4',dict(status='SKIPPED_RULE_NO83_TABLE',EYE_FACTS_changed=False,
         solver_constraints_changed=False,reason='Task authorizes facts/constraints additions only if Stage3 runs.'))
    clock('stage4_checkpoint',status='SKIPPED_RULE')
    manifest=json.loads((R/'BULK_MANIFEST.json').read_text())
    extra=[G/'record_search.json']+sorted((G/'books').glob('*.txt'))+[G/'lm_en.bin',G/'lm_fi.bin']
    manifest['stage0_bulk']=[pin(p) for p in extra]
    manifest['stage0_regeneration']='/Users/vycdev/eyeloop/venv/bin/python -B scripts/ep1353_stage0.py; /Users/vycdev/eyeloop/venv/bin/python -B scripts/ep1353_record_check.py'
    manifest['post_result_diagnosis_regeneration']='/Users/vycdev/eyeloop/venv/bin/python -B scripts/ep1353_closeout.py'
    partition=json.loads((R/'PARTITION.json').read_text())
    manifest['partition_files']=[p[k] for p in partition['parts'] for k in ('input','output')]
    manifest['files'].extend(manifest['partition_files'])
    manifest['regeneration']='/Users/vycdev/eyeloop/venv/bin/python -B scripts/ep1353_reproduce.py --full'
    dump('BULK_MANIFEST',manifest)
    dump('CLOSEOUT',dict(status='STOP',start_utc=SCOPE['start_utc'],
         checkpoint_utc=dt.datetime.now(dt.timezone.utc).isoformat(),awake_seconds=time.monotonic()-SCOPE['start_monotonic'],cap_seconds=9000,
         freeze_commit='fe672d7f2',primary_correct=stage['primary_correct'],primary_total=10,
         prior_rows_and_LM_costs_exact=True,independent_witness_characters=characters,
         all_direct_children_reaped=True,numerical_workers=1,
         max_census_seconds=max(c['seconds'] for c in cells),
         max_completed_native_call_seconds=max(
             max(p['seconds'] for p in partition['parts']),
             max(c['seconds'] for c in cells if c['cell']!=7)),
         capped_call_count=1,capped_call_limit_seconds=285,
         historical_sources_preserved=True,venv_writes=False,forbidden_subtree_access=False,
         eyes_read_hash_fit=False,readable_text_recovered=False,owner_gate_credit=0,
         shared_ledger_map_AGENTS_changed=False,EYE_FACTS_changed=False,
         incomplete_external_stages=[],skipped_rule_stages=[3,4],
         execution_corrections=['The unqualified python command was unavailable; all computation used the existing absolute venv interpreter, with no venv edits.',
           'A relative-path metadata pin failed after numerical equality checks; pin now resolves paths. Record check reran before predictor freeze; no results changed.',
           'The first Stage0 invocation created one task-owned ep1353_common bytecode file under scripts/__pycache__; it was removed exactly. Subsequent invocations use -B; bulk/temp/cache remain under generated/ep1353.'],
         next='Derive a text-collision predictor from equivalence-class fibers and validate it on a new fixed finite-source cohort before any83-card extrapolation.'))
    clock('research_closeout_checkpoint')


if __name__=='__main__':
    run()
