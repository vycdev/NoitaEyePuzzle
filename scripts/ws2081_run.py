"""Run the archived-puzzle verification and the window seed preflight."""

import argparse
from collections import Counter
from statistics import mean
import subprocess
from time import process_time

from br2061_grade import literal
from dr2012_model import LENGTHS, N, SPACE
from ft1578_runtime import free_disk, pin
from md2062_model import Native
from sd2065_descent import load_scorer
from ws2081_generator import Generator, draw, geometry, shuffle_windows, tz, verify_recipe
from ws2081_repair import MODELS, REPAIR, SCORER, prepare_builds, wire
from ws2081_runtime import OUT, WORK, begin, check, checkpoint, environment, read, rng, seed, write
from ws2081_seed import cycle_support, filter_windows, observations, place


BANDS = ((0, 31), (32, 47), (48, 63), (64, 79), (80, 95), (96, 120))
TAGS = tuple(f'{lang}{i}' for lang in ('en', 'fi') for i in range(1, 5))


def band(clock):
    return next(f'{a}-{b}' for a, b in BANDS if a <= clock <= b)


def oracle(case, rows):
    key, plain, glyphs = (case[field] for field in ('key', 'plain', 'glyphs'))
    q, move, sites = (key[field] for field in ('physical', 'row', 'sites'))
    reset_pos = {a: i for i, a in enumerate(q)}
    origin = []
    for body, ciphertext in zip(plain, glyphs, strict=True):
        deck = q[:]
        line = []
        for t, (letter, glyph) in enumerate(zip(body, ciphertext, strict=True)):
            slot = sites[letter]
            assert deck[slot] == glyph
            line.append(reset_pos[glyph] == (slot + t) % N)
            deck = deck[1:] + deck[:1]
            if letter == SPACE:
                deck = [deck[i] for i in move]
        origin.append(line)

    counts = {f'{lo}-{hi}': Counter(pairs=0, both_at_reset=0, true_offsets=0) for lo, hi in BANDS}
    flags = []
    true_positions = set()
    for (a, s), (b, t), _ in rows:
        assert plain[a][s] == plain[b][t]
        u, v = glyphs[a][s], glyphs[b][t]
        clean = origin[a][s] and origin[b][t]
        true = (reset_pos[v] - reset_pos[u] - (t - s)) % N == 0
        assert not clean or true
        if true:
            true_positions.update((u, v))
        bucket = counts[band(max(s, t))]
        bucket.update(dict(pairs=1, both_at_reset=int(clean), true_offsets=int(true)))
        flags.append(true)
    return dict(by_later_clock=counts, both_at_reset=sum(x['both_at_reset'] for x in counts.values()),
                true_offsets=sum(flags), glyphs_in_true_offsets=len(true_positions)), flags


def stage0():
    begin('STAGE0')
    builds = prepare_builds()
    recipe = verify_recipe()
    layout = geometry()
    rows = observations(layout['windows'])
    trial = Generator('step2081-preflight', 'intake')
    dll = load_scorer(SCORER)
    result = {}
    for tag in ('en1', 'fi1'):
        check()
        packet, case, sheet = draw(trial, tag, 16)
        deck = case['key']['physical']
        audit, _ = oracle(case, rows)
        with Native(dll, packet['glyphs'], N, packet['site']) as native:
            score = native.score(deck, packet['move'])
            assert score == literal(packet['glyphs'], deck, packet['move'], packet['site'])[0] == 0
            sample = []
            for i in range(8):
                shuffled = rng('stage0', tag, i).sample(range(N), N)
                got = native.score(shuffled, packet['move'])
                assert got == literal(packet['glyphs'], shuffled, packet['move'], packet['site'])[0]
                sample.append(got)
        result[tag] = dict(sheet=sheet, oracle=audit, known_score=score,
                           reencrypted_bodies=len(LENGTHS), random_score_checks=sample)
        if tag == 'en1':
            packet_in = WORK / 'roundtrip.in'
            packet_out = WORK / 'roundtrip.out'
            packet_in.write_text(wire(packet, deck, seed('stage0', 'reader'), 20))
            with packet_in.open() as source, packet_out.open('w') as output:
                subprocess.run([str(REPAIR), *map(str, MODELS)], stdin=source, stdout=output,
                               check=True, timeout=min(check(), 90))
            lines = packet_out.read_text().splitlines()
            assert lines[0].startswith('basin 0 score-zero 0 ') and lines[1].startswith('final 0 1027 ')
            assert list(map(int, lines[2].split()[1:])) == deck
            result[tag]['known_repair'] = [pin(packet_in), pin(packet_out)]
    checkpoint('STAGE0', status='PASS', free_bytes=free_disk(), geometry=dict(windows=18, pairs=len(rows),
               signed_offsets=dict(Counter(t - s for (_, s), (_, t), _ in rows))),
               builds=builds, generator=recipe, cases=result)


def wrong(deck, target):
    return sum(a != b for a, b in zip(deck, target, strict=True))


def fit(dll, label, packet, rows):
    glyphs, move, site = (packet[field] for field in ('glyphs', 'move', 'site'))
    before = process_time()
    structure = filter_windows(glyphs, rows)
    with Native(dll, glyphs, N, site) as native:
        selected = place(structure['components'], lambda deck: native.score(deck, move), rng(label, 'place'))
    deck = selected['deck']
    assert literal(glyphs, deck, move, site)[0] == selected['score']
    positions = {a: i for i, a in enumerate(deck)}
    for index in structure['kept']:
        (a, s), (b, t), _ = rows[index]
        assert (positions[glyphs[b][t]] - positions[glyphs[a][s]] - t + s) % N == 0
    return dict(**structure, **selected, cpu_s=round(process_time() - before, 6))


def grade(label, fitted, packet, target, rows):
    glyphs = packet['glyphs']
    indices = {a: i for i, a in enumerate(target)}
    flags = [(indices[glyphs[b][t]] - indices[glyphs[a][s]] - t + s) % N == 0
             for (a, s), (b, t), _ in rows]
    kept = fitted['kept']
    correct = sum(flags[i] for i in kept)
    errors = wrong(fitted['deck'], target)
    random = rng(label, 'uniform-reference')
    unmatched = [wrong(random.sample(range(N), N), target) for _ in range(256)]
    sizes = [len(g) for g in fitted['components']]
    return dict(oracle_true_offsets=sum(flags), correct_kept=correct, kept=len(kept),
                precision=correct / len(kept) if kept else None, wrong_cards=errors,
                random_reference=dict(draws=len(unmatched), mean=mean(unmatched), minimum=min(unmatched),
                    inclusive_lower_tail=sum(n <= errors for n in unmatched) / len(unmatched)),
                score=fitted['score'], evaluations=fitted['score_evaluations'], cpu_s=fitted['cpu_s'],
                component_sizes=sizes, supported_equations=fitted['supported'],
                kept_equations=fitted['kept_equations'],
                passes=bool(kept and correct * 10 >= len(kept) * 7 and errors <= 40))


def check_filter():
    # The first three clocks telescope even when the glyphs are unrelated.
    a, b, c = (0, 32), (1, 35), (2, 36)
    ab, bc, ac = (0, 1, 3), (1, 2, 1), (0, 2, 4)
    triangle = {ab: [(a, b, {0})], bc: [(b, c, {1})], ac: [(a, c, {2})]}
    assert all(v == [0, 0, 0] for v in cycle_support(triangle).values())
    triangle[ac] = [((0, 40), (2, 44), {2})]
    assert all(v == [0, 1, 0] for v in cycle_support(triangle).values())
    triangle[ac] = [((0, 40), (2, 44), {1})]
    assert all(v == [0, 0, 0] for v in cycle_support(triangle).values())
    same = {ab: [(a, b, {0}), ((0, 40), (1, 43), {1})]}
    assert cycle_support(same)[ab] == [1, 0, 0]


def stage1():
    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    begin('STAGE1')
    check_filter()
    layout = geometry()
    edges = observations(layout['windows'])
    generator = Generator('step2081-dev', 'pilot')
    dll = load_scorer(SCORER)
    group = {}
    folder = WORK / 'gate_w'
    folder.mkdir(exist_ok=True)
    for tag in TAGS:
        check()
        packet, case, sheet = draw(generator, tag, 16)
        deck = case['key']['physical']
        evidence, _ = oracle(case, edges)
        random_key, _ = tz.deck_key('SEP16', f'step2081-independent-key-{tag}')
        null_packet = dict(packet, move=random_key['moves'][SPACE], site=random_key['readers'][SPACE])
        shuffled = shuffle_windows(packet['glyphs'], layout, rng(tag, 'shuffle-windows'))
        cohorts = {
            'plant': (packet, deck),
            'window_shuffle': (dict(packet, glyphs=shuffled), deck),
            'random_key': (null_packet, random_key['q']),
        }
        fits = {name: fit(dll, f'{tag}/{name}', inp, edges) for name, (inp, _) in cohorts.items()}
        kept_file = folder / f'{tag}.json'
        write(kept_file, dict(solver_inputs={name: inp for name, (inp, _) in cohorts.items()},
                              outputs=fits))
        grades = {name: grade(f'{tag}/{name}', fits[name], inp, target, edges)
                  for name, (inp, target) in cohorts.items()}
        assert grades['plant']['oracle_true_offsets'] == evidence['true_offsets']
        group[tag] = dict(sheet=sheet, outputs=pin(kept_file), oracle=evidence, **grades)
        checkpoint(f'STAGE1_{tag}', status='GRADED', **group[tag])

    plants = [row['plant'] for row in group.values()]
    passing = sum(row['passes'] for row in plants)
    controls = {}
    for name in ('window_shuffle', 'random_key'):
        nulls = [row[name] for row in group.values()]
        controls[name] = dict(wrong_cards=[x['wrong_cards'] for x in nulls],
                              cases_40_or_fewer=sum(x['wrong_cards'] <= 40 for x in nulls),
                              kept=sum(x['kept'] for x in nulls), true_kept=sum(x['correct_kept'] for x in nulls),
                              mean_wrong=mean(x['wrong_cards'] for x in nulls),
                              random_mean_wrong=mean(x['random_reference']['mean'] for x in nulls),
                              cases_better_than_all_uniform=sum(x['wrong_cards'] < x['random_reference']['minimum']
                                                               for x in nulls))
    controls_pass = all(x['cases_40_or_fewer'] == x['cases_better_than_all_uniform'] == 0
                        for x in controls.values())
    checkpoint('STAGE1', status='PASS' if passing >= 6 and controls_pass else 'GATE_W_FAIL',
               passing=passing, required=6, controls_pass=controls_pass, controls=controls,
               cases=list(group), correct_kept=sum(x['correct_kept'] for x in plants),
               kept=sum(x['kept'] for x in plants), small_cycle_checks=4)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('stage0', 'stage1'))
    stage = parser.parse_args().stage
    environment(WORK / 'tmp')
    try:
        {'stage0': stage0, 'stage1': stage1}[stage]()
    except TimeoutError as exc:
        checkpoint(stage.upper(), status='TIME_LIMIT', reason=str(exc))
        raise


if __name__ == '__main__':
    main()
