"""Replay step 2049's synthetic packets and sealed pilot without opening the Eyes."""

import argparse
from collections import Counter

import os2049_run as experiment
from os2049_practice import N, SIZES, digest, inverse, mask_cells, read


def replay_packets(phase, manifest, deadline, restore):
    regenerated = 0
    for packet, row in zip(experiment.draws(phase, deadline), manifest, strict=True):
        assert (packet['label'], digest(packet['glyphs'])) == (row['label'], row['glyph_sha256'])
        path = experiment.packet_path(packet['label'])
        if restore and not path.exists():
            experiment.save(path, packet)
        assert experiment.pin(path) == row['file']
        assert digest(packet) == digest(read(path))
        regenerated += 1
    return regenerated


def check_pilot(plan, deadline):
    out = experiment.OUT
    work = experiment.WORK
    config = plan['config']
    cutoff = plan['threshold']
    report = read(out / 'STAGE2.json')
    receipt = read(out / 'PILOT_SCORES.json')
    assert experiment.pin(out / 'PILOT_SCORES.json') == report['pilot_scores']
    fit_file = work / 'PILOT_FITS.json'
    fits = read(fit_file) if fit_file.exists() else None
    if fits is not None:
        assert experiment.pin(fit_file)['sha256'] == report['sealed_fit_sha256']
    mask = mask_cells()[0]
    counts = Counter()
    replays = []
    replayed = set()
    for index, row in enumerate(receipt):
        arm = row['size'] if row['arm'] == 'plant' else row['arm']
        assert row['detected'] == (row['score'] >= cutoff)
        counts[arm] += row['detected']
        packet = read(experiment.packet_path(row['label']))
        events = experiment.clock_glyphs(packet['glyphs'], mask)
        if row['arm'] == 'plant':
            assert row['true_score'] == experiment.score(events, inverse(packet['reset']), config)
        if fits is not None:
            fit = fits[index]
            assert fit['label'] == row['label'] and fit['score'] == row['score']
            assert digest(fit['positions']) == row['fit_sha256']
            assert experiment.score(events, fit['positions'], config) == row['score']
            if row['arm'] == 'plant':
                true_next = dict(zip(packet['reset'], packet['reset'][1:] + packet['reset'][:1], strict=True))
                deck = sorted(range(N), key=fit['positions'].__getitem__)
                assert sum(a == true_next[b] for b, a in zip(deck, deck[1:] + deck[:1], strict=True)) == row['correct_neighbors']
        if arm not in replayed:
            # Use the exact sealed trial count to remove any CPU-timer jitter from this audit.
            replay_config = dict(config, cpu_budget_s=20)
            rebuilt = experiment.native(events, replay_config, deadline, proposals=row['proposals'])
            assert rebuilt['score'] == row['score'] and digest(rebuilt['positions']) == row['fit_sha256']
            assert rebuilt['proposals'] == row['proposals']
            replays.append(dict(label=row['label'], proposals=rebuilt['proposals'], cpu_s=rebuilt['cpu_s']))
            replayed.add(arm)
    assert all(counts[arm] == report['summary'][str(arm)]['hits'] for arm in (*SIZES, 'shuffle', 'W4'))
    powered = [m for m in SIZES if counts[m] >= 16]
    controls = counts['shuffle'] <= 2 and counts['W4'] <= 2
    assert powered == report['powered'] and controls == report['control_caps_met']
    assert (controls and any(m > 0 for m in powered)) == report['passed']
    return dict(pilot_outputs_recounted=len(receipt), full_fit_orders_checked=len(fits) if fits else None,
                exact_proposal_replays=replays, detects={str(k): v for k, v in counts.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--restore-sheets', action='store_true', help='Restore ignored practice sheets from their frozen seeds')
    parser.add_argument('--reproduce', action='store_true', help='Use a fresh clock for a later practice-only reproduction')
    args = parser.parse_args()
    if args.reproduce:
        experiment.STOP = experiment.now() + 9000
    deadline = experiment.STOP
    plan = experiment.verified_freeze()
    out = experiment.OUT
    if args.restore_sheets:
        for m, packet in zip(SIZES, intake_packets(deadline), strict=True):
            path = experiment.WORK / 'sheets' / f'intake-{m}.json'
            if not path.exists():
                experiment.save(path, packet)
    for phase, name in (('development', 'DEV_INPUTS.json'), ('pilot', 'PILOT_INPUTS.json')):
        number = replay_packets(phase, read(out / name), deadline, args.restore_sheets)
        print(f'{phase}: {number} packet digests replayed', flush=True)
    proof = check_pilot(plan, deadline)
    if not args.reproduce:
        experiment.save(out / 'VERIFY.json', proof)
        experiment.checkpoint('verify', 'complete', pilot_outputs_recounted=proof['pilot_outputs_recounted'])
    print(proof)


def intake_packets(deadline):
    from os2049_practice import Practice
    factory = Practice('intake', lambda: experiment.check(deadline))
    for m in SIZES:
        yield factory.plant(f'intake/{m}/en/0', 'en', m)


if __name__ == '__main__':
    main()
