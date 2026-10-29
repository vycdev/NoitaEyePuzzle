"""Close only completed stages, preserve conditional/broad-class distinctions."""
from common import *
from fractions import Fraction as F
import importlib.metadata as md
import platform

def decode(key,bodies):
    out=[];N=len(key['deck'])
    inverse_actions=[[u.index(i) for i in range(N)] for u in key['actions']]
    for cipher in bodies:
        location=[key['deck'].index(i) for i in range(N)]
        word=[]
        for label in cipher:
            site=location[label]
            assert site in key['read']
            a=key['read'].index(site);word.append(a)
            location=[inverse_actions[a][p] for p in location]
        out.append(word)
    return out

def encode(key,words):
    out=[]
    for word in words:
        D=key['deck'][:];cipher=[]
        for a in word:
            cipher.append(D[key['read'][a]])
            D=[D[i] for i in key['actions'][a]]
        out.append(cipher)
    return out

def main():
    clock('Stage2 before final scientific audit')
    required=['FINITE.json','ALGEBRA.json','RATIONAL_CHECKS.json','CARD_WORD_FINITE.json',
              'FULL_BANK_WITNESS.json','EVEN_FULL_BANK_WITNESS.json','VALIDATION.json',
              'REALIZATION_AUDIT.json','FINITE_NEGATIVE_AUDIT.json','BV_CONTROLS.json']
    for name in required:
        assert json.loads((OUT/name).read_text())['status']=='PASS',name
    for name in ('PROTOCOL_SEAL.json','PREDICTION_SEAL.json'):
        for p in json.loads((OUT/name).read_text())['pins']:assert pin(p['path'])==p
    pred=json.loads((OUT/'VALIDATION.json').read_text())
    assert pred['packets']==64 and pred['max_count_error']==pred['max_fraction_error']==0
    bounds=json.loads((OUT/'PARTITION_BOUND.json').read_text())
    assert bounds['maximum_F_late_fraction']==[1,1] and bounds['maximum_late_count_at_F1']==295
    assert json.loads((OUT/'COLOR_LIFT.json').read_text())['status']=='OPTIMAL'
    assert json.loads((OUT/'BV_REALIZE_color.json').read_text())['status']=='unsat'
    integer=json.loads((OUT/'ACTION_BOUND_0_31_17_33.json').read_text())
    finite=json.loads((OUT/'BV_ACTION_0_31_17_33.json').read_text())
    # Decode from ciphertext alone, rather than using supplied plaintext to
    # choose the inverse actions. Re-encode by an independent pull deck.
    ins=[json.loads(x) for x in (GEN/'inputs.jsonl').read_text().splitlines()]
    saved_pin=json.loads((OUT/'SAVED_INPUT.json').read_text())['packet_file']
    assert pin(SAVED/'generated/main_v2_packets.jsonl')==saved_pin
    assert pin(SAVED/'generated/main_v2_scores.jsonl')==pred['scores_input']
    ids={(x['id'],x['trial']):x for x in ins};chars=0;packets=0
    with (SAVED/'generated/main_v2_packets.jsonl').open() as f:
        for line in f:
            q=json.loads(line);ident=q['id'],q['trial']
            if ident not in ids:continue
            x=ids[ident];pt=decode(x['key'],q['S']);assert pt==x['pt']
            assert encode(x['key'],pt)==q['S']
            chars+=sum(map(len,pt));packets+=1
            if packets==64:break
    assert packets==64 and chars==65728
    dump('ROUNDTRIP.json',dict(status='PASS',packets=packets,characters=chars,
        decode='ciphertext alone chooses every action; inverse physical label locations',
        reencode='separate direct pull-deck implementation',supplied_plaintext_used_only_for_comparison=True))
    dump('VERDICT.json',dict(label='CAPABILITY FAIL',readable_plaintext_recovered=False,
        universal_monotonicity='REFUTED, including primitive N83 and exact m8/m16/m24 support',
        conditional_monotonicity='PROVED under exchangeable fixed-conjugacy-class/reader independence, fixed fraction>=1/83, non-increasing source agreement',
        nonincreasing_sequence_maximum=[1,2],collision_relaxation_maximum=[1,1],
        Eye_F_late=[17,33],relaxation_margin=[16,33],
        conditional_S0_maximum_certified=False,
        full_S0_action_law_maximum='UNRESOLVED;1 is only a containing-class upper bound',
        conditional_saved_bins=[x['predicted_total'] for x in pred['bin_intervals']],
        saved_population_forecast='NOT COMPUTED; sealed check conditions on complete supplied keys/source paths',
        integer_subproblem=dict(status=integer['status'],seconds=integer['elapsed_seconds']),
        finite_subproblem=dict(status=finite['status'],seconds=finite['seconds']),
        obstruction=False,escape=False,power_check='NOT RUN: no certified ESCAPE',
        paired32_pilot='NOT RUN: owner stage ordering requires certified ESCAPE and power first',
        blocker_scope='computational certificate gap, not absent public inputs or an unbuilt replay/helper; bounded exact oracles and relaxations do not certify the requested S0 optimum',
        owner_hard_cap_exhausted=False,
        gate_credit=0,Eye_reads=0,Eye_hashes=0,Eye_fits=0,
        next='Extract composed-word constraints that separate the rejected295-return coloring, and add them to a source-history-aware certified bound.'))
    clock('Stage2 final checkpoint CAPABILITY FAIL, exact S0 optimum unresolved')
    clock('Stage3 before conditional power/pilot decision')
    dump('STAGE3.json',dict(status='NOT_RUN',reason='no certified ESCAPE; explicit owner conditional rule',
        power_replicates=0,pilot_pairs=0,fresh_synthetic_packets=0))
    clock('Stage3 checkpoint skipped under owner rule')
    # Correctly label the unused, initially estimated monotonic start value.
    start=json.loads((OUT/'START.json').read_text())
    if 'start_monotonic_seconds' in start:
        start['estimated_start_monotonic_seconds']=start.pop('start_monotonic_seconds')
    start['monotonic_start_note']='rough estimate, unused; CLOCK charges UTC from exact recorded start'
    dump('START.json',start)
    dump('RUNTIME.json',dict(python=platform.python_version(),platform=platform.platform(),
        packages={p:md.version(p) for p in ('numpy','scipy','z3-solver','ortools')},
        workers=1,numerical_pools=1,nice='sandbox denied lower priority; no bypass'))
    clock('Stage4 before final handoff/provenance')
    assert (ROOT/'notes/pending/step256_IDEAS_ROWS.md').exists()
    generated=[]
    for p in sorted(GEN.rglob('*')):
        if p.is_file():generated.append(pin(p))
    dump('GENERATED_MANIFEST.json',dict(files=generated,
        regeneration='REPRODUCE.md; serial scientific dependency order, preserved historical paths',
        total_bytes=sum(x['bytes'] for x in generated)))
    dump('FINAL_AUDIT.json',dict(status='PASS',exact_frozen_pins_unchanged=True,
        scientific_checks=required,roundtrip_characters=chars,
        exact_S0_optimum_not_claimed=True,relaxation_not_promoted=True,
        no_power_or_pilot=True,own_helper_sessions_completed=True,
        owned_paths=['notes/LATE_RETURN_BOUND_20261029.md','notes/pending/step256_IDEAS_ROWS.md',
                     'results/late_return_bound_20261029/'],shared_ledger_map_readme_agents_untouched=True,
        no_research_map_build=True))
    clock('Stage4 final handoff checkpoint')

if __name__=='__main__':main()
