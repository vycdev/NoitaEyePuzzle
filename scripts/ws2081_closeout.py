"""Verify the retained synthetic results and record the Gate W stop."""

from collections import Counter
from fractions import Fraction
from math import factorial

from dr2012_model import CELLS, LENGTHS, N, SPACE, make_key, replay, trace
from ft1578_runtime import pin, verify
from ws2081_generator import geometry
from ws2081_runtime import OUT, ROOT, WORK, begin, checkpoint, check, read, write
from ws2081_seed import observations


def fixed_point_tail(hits):
    """Exact tail for the total number of matches in independent uniform decks."""
    mass = [Fraction(sum(Fraction((-1) ** j, factorial(j)) for j in range(N - k + 1)),
                     factorial(k)) for k in range(hits + 1)]
    below = [Fraction(1), *([Fraction(0)] * hits)]
    for _ in range(8):
        below = [sum(below[k] * mass[i - k] for k in range(i + 1)) for i in range(hits + 1)]
    return float(1 - sum(below[:hits]))


def known_reader():
    sheet = read(WORK / 'sheets/step2081-preflight-en1.json')
    planted = sheet['known_key']
    lines = (WORK / 'roundtrip.out').read_text().splitlines()
    named = [i for i, line in enumerate(lines) if line.startswith('exact ')]
    index = named[-1]
    deck, sites, move = [list(map(int, line.split())) for line in lines[index + 2:index + 5]]
    assert deck == planted['q'] and move == planted['moves'][SPACE]
    assert sites[SPACE] == planted['readers'][SPACE]
    key = make_key(deck, 1, sites, move)
    plain = trace(key, sheet['ciphertext'])
    assert plain == sheet['plaintext'] and replay(key, plain, sheet['ciphertext']) == LENGTHS
    cpu = sum(map(float, lines[-1].split()[1:]))
    return dict(correct_chars=CELLS, exact_replayed_bodies=len(LENGTHS), deck_edits=0,
                witnesses=len(named), native_recorded_phase_cpu_s=round(cpu, 6), native_cpu_cap=20,
                output=pin(WORK / 'roundtrip.out'))


def audit_retention(stage):
    rows = observations(geometry()['windows'])
    totals = Counter()
    sources = sorted((ROOT / 'scripts').glob('ws2081_*.py'))
    for label in stage['cases']:
        check()
        case = read(OUT / f'STAGE1_{label}.json')
        for field in ('sheet', 'outputs'):
            verify(case[field])
        fitted = read(ROOT / case['outputs']['path'])
        for arm, output in fitted['outputs'].items():
            deck = output['deck']
            assert sorted(deck) == list(range(N))
            pos = {a: i for i, a in enumerate(deck)}
            glyphs = fitted['solver_inputs'][arm]['glyphs']
            assert len(output['kept']) == len(set(output['kept'])) == case[arm]['kept']
            for index in output['kept']:
                (i, s), (j, t), _ = rows[index]
                assert (pos[glyphs[j][t]] - pos[glyphs[i][s]]) % N == (t - s) % N
            totals[arm] += len(output['kept'])
    return dict(verified_seeds=24, seed_constraints_checked=dict(totals),
                solver='wsd2081-v1', sources=list(map(pin, sources)), known_reader=known_reader())


def main():
    begin('CLOSEOUT')
    stage = read(OUT / 'STAGE1.json')
    assert stage['status'] == 'GATE_W_FAIL'
    audit = audit_retention(stage)
    directory = WORK / 'sheets'
    paths = [*directory.glob('step2081-*.json'), *(WORK / 'gate_w').glob('*.json'),
             *(WORK / 'build').iterdir(), WORK / 'roundtrip.in', WORK / 'roundtrip.out']
    archived = read(OUT / 'STAGE0.json')['builds']['files']['da2046-v1.dylib']
    paths.append(ROOT / archived['path'])
    paths.append(WORK / 'rebuild2046/scripts/da2046_v1.cpp')
    files = [pin(path) for path in sorted(paths)]
    write(OUT / 'RETAINED.json', dict(files=files, bytes=sum(x['bytes'] for x in files), sheets=10,
                                     seed_decks=24, postrepair_decks=0))
    checkpoint('CLOSEOUT', status='GATE_W_FAIL', **audit,
               control_fixed_point_tails={name: fixed_point_tail(8 * N - sum(x['wrong_cards']))
                                          for name, x in stage['controls'].items()},
               stages={str(n): dict(status='CLOSED', reason='Gate W failed', solver_cpu_s=0)
                       for n in (2, 3, 4)}, actual_eye_glyphs_loaded=0)


if __name__ == '__main__':
    main()
