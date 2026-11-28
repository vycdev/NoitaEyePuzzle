"""Replay the published step 2030 tie-graph objectives on three sealed inputs."""

from time import process_time

from tr2030_model import minimum_cut, repairs, window_pairs, supports, witness

from tz2034_runtime import ROOT, checkpoint, read, remaining, verified_json

TRIM = ROOT / 'results/spacetrim_2030_20261128'
TIES = ROOT / 'results/schedprice_2027_20261128/TIES.json'
TAGS = ('price-en1', 'price-fi1')


def run():
    started = process_time()
    old_freeze = read(TRIM / 'FREEZE.json')
    for pin in old_freeze['script_pins']:
        assert verified_json(pin, decode=False) is None
    replay_stage = read(TRIM / 'STAGE0.json')
    old_pilot = read(TRIM / 'STAGE1.json')
    old_eye = read(TRIM / 'STAGE2.json')
    old_connected = read(TRIM / 'CONNECTED_CUT.json')
    eye = verified_json(replay_stage['eye_cache'])
    practice = verified_json(old_freeze['practice_pins']['PRACTICE_INPUTS.json'])
    ties = read(TIES)
    windows = window_pairs(ties['trim_windows'])
    pairs = list(supports(windows))
    assert len(windows) == 18 and len(pairs) == 246 and sum(map(len, windows)) == 281
    assert [[list(a), list(b)] for a, b in pairs] == ties['trim_edges']
    outcomes = {}
    for case, bodies in [('eyes', eye), *((tag, practice[tag]['separator']) for tag in TAGS)]:
        case_start = process_time()
        if case == 'eyes':
            planned = old_eye['outcomes']
            old_cut = old_eye['cuts']['eye']
        else:
            planned = old_pilot['rows'][case]['separator']
            old_cut = old_eye['cuts']['separator'][case]
        values = {}
        for mode in ('A', 'C'):
            result = repairs(bodies, windows, mode, remaining, cap=1)
            value = result['minimum']
            assert value == planned[mode]['minimum']
            assert len(result['classes']) == 1
            witness(bodies, windows, mode, result['classes'][0], value)
            values[mode] = value
        cut = minimum_cut(bodies, pairs, remaining)
        for key in ('component_sizes', 'minimum', 'global_zero_cost_partition'):
            assert cut[key] == old_cut[key]
        sizes = cut['component_sizes']
        values.update(cut=cut['minimum'], component_sizes=sizes, largest=sizes[0],
                      singletons=sizes.count(1), B=planned['B']['minimum'],
                      connected=old_connected['cuts']['eye' if case == 'eyes' else case]['minimum'],
                      cpu_s=process_time() - case_start)
        outcomes[case] = values
        print('replay', case, values, flush=True)
    assert outcomes['eyes']['component_sizes'] == [78, 1, 1, 1, 1, 1]
    assert [outcomes['eyes'][k] for k in ('A', 'B', 'C', 'cut', 'connected')] == [31, 143, 11, 11, 14]
    checkpoint('REPLAY', status='PASS', cases=outcomes, windows=18, occurrences=281, pairs=246,
               reoptimized=['A', 'C', 'cut'], transcribed=['B', 'connected'],
               stage_cpu_s=process_time() - started, raw_eye_reads=0,
               eye_cache=replay_stage['eye_cache'],
               practice_pin=old_freeze['practice_pins']['PRACTICE_INPUTS.json'])
