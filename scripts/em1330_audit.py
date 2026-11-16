"""Closeout receipts for the gated EXACTMOVES synthetic development run."""
import datetime as dt
import sys
sys.dont_write_bytecode = True
from em1330_run import ROOT, G, R, read, write, pin, utc, clock, certificate


def main():
    clock('closeout_before')
    protocol = read(R/'PROTOCOL.json')
    for p in protocol['solver_pins']:
        assert pin(ROOT/p['path']) == p, ('solver changed', p['path'])
    stage0, stage1 = read(R/'STAGE0.json'), read(R/'STAGE1.json')
    assert stage0['pass_all']
    plants = read(ROOT/'results/assignround_1325_20261116/PLANTS_pilot.json')['plants']
    for p in plants:
        for kind in ('input','answer'):
            assert pin(ROOT/p[kind]['path']) == p[kind]
        packet, answer = read(ROOT/p['input']['path']), read(ROOT/p['answer']['path'])
        cert = certificate(packet, answer['key'], p['law'])
        assert all(cert[k] for k in ('legal','exact_encrypt','exact_decrypt'))
    assert not stage1['passes'], 'Successful stage1 requires subsequent stages before closeout'
    assert len(stage1['records']) == 4
    assert all(r['status'] in ('SAT','UNSAT','CAPPED') for r in stage1['records'])
    assert all(r['child_returncode'] == 0 or
               (r['child_returncode'] == -9 and r['outer_timeout'] and r['status'] == 'CAPPED')
               for r in stage1['records'])
    # Names supplied is the explicit prerequisite for names-unknown and nulls.
    write(R/'LATER_STAGES.json', dict(
        stage2=dict(status='SKIPPED_RULE', names_unknown_plants=0, nulls_run=0,
                    reason='Stage1 failed the required 3/4 names-supplied gate; no conclusion about unknown names or null satisfiability.'),
        fresh=dict(status='SKIPPED_RULE', plants_run=0, reason='Stage2 not passed'),
        stage3=dict(status='SKIPPED_RULE', plants_run=0, reason='Fresh Stage2 not passed'),
        owner_recovery_gate_credit=0, eye_runs=0, language_model=False))
    events = [__import__('json').loads(line) for line in (R/'CHILDREN.jsonl').read_text().splitlines()]
    active = set()
    peak = 0
    for e in events:
        if e['event'] == 'launch':
            assert e['pid'] not in active
            active.add(e['pid'])
            peak = max(peak, len(active))
        elif e['event'] in ('reap','exception_reap'):
            assert e['reaped'] and e['pid'] in active
            active.remove(e['pid'])
    assert not active and peak <= 2
    clocks = [__import__('json').loads(line) for line in (R/'CLOCK.jsonl').read_text().splitlines()]
    assert all(e['free_bytes'] >= 6*1024**3 for e in clocks if e['stage'].startswith('launch_'))
    metrics = []
    timing = []
    for p in stage1['records']:
        metrics.append(dict(tag=p['tag'], status=p['status'],
                            seconds=p.get('elapsed_seconds'), outer_seconds=p['launch_to_reap_seconds'],
                            fixed_move_entries_lower_bound=p['model']['fixed_move_entries_lower_bound'],
                            max_boolean_decision_depth=p['model']['max_decision_depth'],
                            conflicts=p['model']['sat']['conflicts'], decisions=p['model']['sat']['decisions']))
        timing.append(dict(tag=p['tag'], outer_timeout=p['outer_timeout'],
                           launch_to_reap_seconds=p['launch_to_reap_seconds'],
                           last_checkpoint_since_launch_seconds=(dt.datetime.fromisoformat(p['utc'])-dt.datetime.fromisoformat(p['launch_utc'])).total_seconds(),
                           over_1200_seconds=max(0, p['launch_to_reap_seconds']-1200),
                           complete_key_found=p['status'] == 'SAT'))
    write(R/'BUDGET_AUDIT.json', dict(records=timing,
          finding='Free EN was hard-killed and reaped at1201.254s (1.254s over nominal launch-to-reap cap); last saved checkpoint at1187.890s. No key found and no recovery credit. Other three children exited normally before1200s. Kill-signal instant was not separately logged; do not claim stricter timing.'))
    write(R/'AUDIT.json', dict(utc=utc(), pass_all=True, peak_workers=peak, all_children_reaped=True,
          source_1325_pins_preserved=True, solver_pins_preserved=True,
          minimum_recorded_free_bytes=min(e['free_bytes'] for e in clocks),
          max_observed_solver_rss_bytes=max(r['peak_rss_bytes'] for r in stage1['records']),
          metrics=metrics, scope='Synthetic development only; no novel readable recovery or cipher SIGNAL.'))
    files = [pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    write(R/'BULK_MANIFEST.json', dict(utc=utc(), files=files,
          regeneration=["mkdir -p generated/em1330 && printf '*\\n' > generated/em1330/.gitignore",
                        'PYTHONPATH=/Users/vycdev/eyeloop/venv/lib/python3.12/site-packages generated/as1325/python/bin/python3 -B scripts/em1330_run.py stage0',
                        'PYTHONPATH=/Users/vycdev/eyeloop/venv/lib/python3.12/site-packages generated/as1325/python/bin/python3 -B scripts/em1330_run.py stage1',
                        'PYTHONPATH=/Users/vycdev/eyeloop/venv/lib/python3.12/site-packages generated/as1325/python/bin/python3 -B scripts/em1330_audit.py'],
          dependencies='Python3.12.16, python-sat1.9.dev17 bundled CaDiCaL1.9.5; no installation needed; local1325 runtime reused read-only.',
          seeds=dict(tiny=133000, solver=1330),
          input_manifest='results/assignround_1325_20261116/PLANTS_pilot.json',
          exact_model='scripts/em1330_model.py'))
    elapsed = clock('checkpoint_closeout')
    write(R/'CLOSE.json', dict(utc=utc(), elapsed_awake_seconds=elapsed,
          hard_awake_seconds=10800, all_children_reaped=True,
          status='stage1 fails; subsequent stages skipped by task rule'))
    print('PASS: correctness, input/solver preservation, two-worker cap, child reaping, disk, gated closeout')


if __name__ == '__main__':
    main()
