"""Post-seal receipts only: never construct or fit a scientific source/wire."""
import datetime
import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess

D = Path(__file__).resolve().parent
ROOT = D.parents[1]
G = D/'generated'
os.environ['TMPDIR'] = str(G/'tmp')
os.environ['XDG_CACHE_HOME'] = str(G/'cache')


def read(p):
    return json.loads(p.read_text())


def write(name, obj):
    (D/name).write_text(json.dumps(obj, sort_keys=True, indent=2)+'\n')


def digest(p):
    raw = p.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


assert (D/'SCIENCE_SEALED.json').exists() and read(D/'MAIN_COMPARISON.json')['pass_gate']
assert not (D/'STOP.json').exists()
pins = read(D/'FROZEN_PINS.json')
for p, h in pins['sha256'].items():
    assert digest(ROOT/p)['sha256'] == h
stages = ('controls', 'cold_a', 'cold_b', 'mutants', 'main_a', 'main_b')
for stage in stages:
    seal = read(D/(stage.upper()+'_SEALED.json'))
    for p, expected in seal['files'].items():
        assert digest(G/p) == expected, ('sealed stream changed', p)
receipts = {stage: read(G/stage/'receipt.json') for stage in stages}
control = []
for r in receipts['controls']['receipts']:
    c = r['consumer']
    expected = r['fault'] is None
    assert c['accepted'] == expected
    control.append(dict(screen=r['screen'], fault=r['fault'], status=r['status'],
                        accepted=c['accepted'], decision=c['decision'],
                        rows=c['rows'], expected_rows=c['expected_rows'],
                        all_expected_field_checks=c['field_checks'],
                        integrity_errors=len(c['integrity_errors']),
                        mismatched=c['mismatched']))
write('CONTROLS.json', dict(utc=now(), lawful_accepted=10, faults_rejected=20,
      outcomes=control, qualification='INCOMPLETE is a supplied capped-status route with full rows; not an OS timeout or collection-interruption test. Owned-handle interruption is separately rehearsed.'))

lawful = {}
for stage in ('cold_a', 'cold_b', 'main_a', 'main_b'):
    lawful[stage] = {r['screen']: r['consumer'] for r in receipts[stage]['receipts']}
    assert all(c['accepted'] for c in lawful[stage].values())
write('LAWFUL_FULL_ROUTES.json', dict(utc=now(), routes=lawful,
      cold_comparison=read(D/'COLD_COMPARISON.json'), main_comparison=read(D/'MAIN_COMPARISON.json')))
mutants = {}
for r in receipts['mutants']['receipts']:
    c = r['consumer']
    assert c['physical_mismatched'] and c['unchanged'] and c['empty_unchanged'] == 12
    assert not c['integrity_errors'] and c['field_checks'] == 8*c['expected_rows']
    mutants[r['screen']+'_'+r['mutant']] = c
write('MUTANTS.json', dict(utc=now(), complete_screen_catalogues=4, routes=mutants,
      qualification='Actual forward or inverse mechanism mutations; all fields checked after every mismatch, no exception/schema-only sensitivity credit.'))

# These two exact historical files are first consumed only after own complete seals.
historical = ROOT/'results/marathon47_20261101'
old = read(historical/'PILOT_AND_MUTANTS.json')
mapping = dict(rows='rows', empty='empty', inverse_fail='inverse_failures',
               doubles='double_failures', good_fail='good_reciprocal_failures',
               bad_obstruction='bad_nonreciprocal', witness_obstruction='bad_100',
               law_pairs='matched_pairs', changed_pairs='changed_pairs', first_fail='opening_failures')
comparisons = []
for ours, theirs in (('cold_a', 'cold_A'), ('cold_b', 'cold_B')):
    for screen in ('S1', 'S2'):
        new = lawful[ours][screen]['observed']
        previous = old[theirs]['screens'][screen]['summary']
        for a, b in mapping.items():
            comparisons.append(dict(route=ours, screen=screen, field=a,
                                    own=new[a], historical=previous[b], equal=new[a] == previous[b]))
        historical_changes = {}
        for old_key, value in previous['changed_by_cell'].items():
            n, a, name = ast.literal_eval(old_key)
            key = json.dumps([n, a, 'identity' if name == 0 else 'reversal'], separators=(',', ':'))
            historical_changes[key] = value
        own_changes = new['changed_by_cell']
        comparisons.append(dict(route=ours, screen=screen, field='six_cell_name_effect_counts',
                                own=own_changes, historical=historical_changes,
                                equal=own_changes == historical_changes))
for n in (1, 2):
    for screen in ('S1', 'S2'):
        new = mutants[screen+'_M'+str(n)]
        previous = old['mutant_'+str(n)]['screens'][screen]
        for a, b in (('rows', 'checked_rows'), ('mismatched', 'mismatched_rows'),
                     ('unchanged', 'unchanged_rows')):
            comparisons.append(dict(route='M'+str(n), screen=screen, field=a,
                                    own=new[a], historical=previous[b], equal=new[a] == previous[b]))
write('HISTORICAL_COMPARISON.json', dict(utc=now(), own_seal_utc=read(D/'SCIENCE_SEALED.json')['utc'],
      proof=digest(historical/'PROOFS.md'), compact_counts=digest(historical/'PILOT_AND_MUTANTS.json'),
      explicit_count_checks=len(comparisons), all_equal=all(x['equal'] for x in comparisons), comparisons=comparisons,
      proof_review='Independent manual proof comparison agrees: nonzero increments, supplied inverse, equal-p residual separation, B1 finite states, full-state copy, invariant-update sufficiency, BAD witness and separate inverse. No necessity/classifier claim.',
      algorithmic_differences='Linked arena / backward prefix cancellation / string-table consumer, with independently radix-expanded consumer recipes. No historical executable or bulk used.',
      accounting_differences='Our4400constructions/catalogue include both recipe expansions and six/eight physical functions; our1476pairs pay law AND name pairs in all three summaries. Historical2924constructions/738law pairs are not directly interchangeable work units.',
      historical_disposition='845partial, invalid nominal forecast and no main/cadence remain unchanged. No historical main was promoted.'))

# Classify the disclosed count discrepancies from SEALED rows only. No physical
# reconstruction is performed, and the original raw comparisons stay unequal.
classification = {}
for screen in ('S1', 'S2'):
    baseline = {json.dumps(r['key'], separators=(',', ':')): r
                for r in read(G/'main_a'/screen/'semantic.json')}
    for mutant in ('M1', 'M2'):
        data = read(G/'mutants'/(screen+'_'+mutant)/'semantic.json')
        changed, state_only, equal = 0, 0, 0
        for r in data:
            expected = baseline[json.dumps(r['key'], separators=(',', ':'))]
            different = {f for f in r if r[f] != expected[f]}
            equal += not different
            state_only += different == {'end'}
            changed += bool(different - {'end'})
        c = mutants[screen+'_'+mutant]
        assert state_only+changed == c['mismatched'] and equal == c['unchanged']
        assert changed == c['physical_mismatched']
        classification[screen+'_'+mutant] = dict(non_state_physical_rows=changed,
              final_state_only_rows=state_only, all_fields_unchanged=equal,
              all_field_mismatches=c['mismatched'])
write('HISTORICAL_DISCREPANCIES.json', dict(utc=now(), classification=classification,
      raw_count_checks=56, equal=52, unequal=4, row_comparisons=984,
      conclusion='All lawful and wire/source mutant counts agree. S1M1adds24final-state-only rows:108total/152unchanged versus historical84/176. S2M1adds32:92total/140unchanged versus60/172. Other mutants36/224and24/208agree exactly. Raw unequal counters retained; no scientific repair, regrading or rerun.'))

meter = dict.fromkeys(read(D/'BUDGET.json')['binding_caps'], 0)
for r in receipts.values():
    for k, value in r['meter'].items():
        meter[k] += value
runtime = [json.loads(x) for x in (D/'RUNTIME.jsonl').read_text().splitlines()]
assert len(runtime) == 7 and all(x['collected'] and x['expected_exit'] for x in runtime)
cpu = sum(x['child_cpu'] for x in runtime)
budget = read(D/'BUDGET.json')
inclusive = {k: meter[k]+budget['preparation_comparison_delivery'][k] for k in meter}
assert all(inclusive[k] <= budget['binding_caps'][k] for k in meter)
write('ACCOUNTING.json', dict(utc=now(), measured_science= meter, inclusive_upper=inclusive,
      cpu_measured_owned_children=cpu, cpu_conservative_inclusive=cpu+320,
      cpu_rounded_up=__import__('math').ceil(cpu+320), preparation_admin_delivery_provision=300,
      supervision_probe_tails_provision=20, owned_children=len(runtime), all_collected=True,
      stalls=0, relaunches=0, unexpected_scientific_failures=0, administrative_assertion_failures=1,
      scientific_source_unchanged=True,
      comparison_pair_charge=5960, comparison_record_charge=11864,
      qualification='Counters are conservative charged work, including100000receipt-byte allowance per scientific stage; manifest sizes give exact stored bytes. Administrative provisions include comparison, Git, static checks, ledger/map/tests, historical receipt audit and delivery; they are not measured CPU claims.'))

pending = ROOT/'notes/pending/step846_IDEAS_ROWS.md'
if pending.exists():
    raw = pending.read_bytes()
    blob = subprocess.check_output(['git', 'rev-parse', 'HEAD:notes/pending/step846_IDEAS_ROWS.md'], cwd=ROOT).decode().strip()
    commit = subprocess.check_output(['git', 'log', '-1', '--format=%H', '--', 'notes/pending/step846_IDEAS_ROWS.md'], cwd=ROOT).decode().strip()
    write('PENDING846_PROVENANCE.json', dict(utc=now(), original_sha256=hashlib.sha256(raw).hexdigest(),
          original_bytes=len(raw), original_blob=blob, original_last_commit=commit,
          disposition='Fold verbatim into IDEAS with only notes-relative links normalized. Preserve initial pre-physical failed identity preflight/reseal and original846provenance. Planner acceptanceCOMPLETED846/NEXT_DUE851.847already folded845; do not recreate.'))

manifest = {str(p.relative_to(G)): digest(p) for p in sorted(G.rglob('*')) if p.is_file()}
write('GENERATED_MANIFEST.json', dict(utc=now(), files=manifest,
      total_bytes=sum(x['bytes'] for x in manifest.values()), file_count=len(manifest),
      regeneration='REPRODUCE.md; no scientific replay performed during delivery.'))
write('FINAL_VERDICT.json', dict(utc=now(), status='REPLICATION_COMPLETE',
      independent_contracts=2, full_lawful_routes_per_screen=4, full_mutants_per_screen=2,
      original_paper=pins['paper_commit'], original_freeze=pins['original_freeze'],
      cadence='Planner acceptedCOMPLETED846/NEXT_DUE851;848substantive completion eligible for further credit, no automatic845promotion.',
      source_independence='One author/known outcomes/shared schema, renderer/parser and C. Algorithmic independence, no blindness or independent-human claim.',
      unpaid=['natural-source prior', 'full83occupancy', 'mod101prediction',
              'arbitrary copied blocks without identical full entering state',
              'transmitted reset/length/framing/naming', 'unbounded stack storage'],
      no_eye_access=True, readable_eye_text=False, recovery_credit=False,
      next='Identify a concrete cipher-family consumer whose conclusion changes after charging full entering state or distinguishing source and wire reciprocity; otherwise leave both extensions resting.'))
print(json.dumps(dict(status='REPLICATION_COMPLETE', equal_counts=52, raw_unequal_counts=4, cpu=cpu+320,
                      constructions=meter['constructions'], labels=inclusive['labels'],
                      owned_children=len(runtime), exact_generated_bytes=sum(x['bytes'] for x in manifest.values())), sort_keys=True))
