"""Try new exact-copy certificate covers after the four critical omissions."""

import argparse
import json
import random
import signal
import time

import audit_cover
import copies
import projected_swaps
import trial

CAP = 150
SEED = 20261203232
OMISSIONS = (((1, 63), (2, 38)), ((1, 64), (2, 39)), ((1, 33), (2, 38)), ((1, 34), (2, 39)))


def qualify(geometry, pooled, shapes, seed=SEED):
    rng = random.Random(seed)
    lengths = [len(item['body']) for item in geometry]
    pairs = [[(a, b) for a, b, _, _ in item['pairs']] for item in geometry]
    verified = 0
    for _ in range(8):
        flips = copies.flipped_positions(lengths, pairs, rng)
        origins = [rng.randrange(copies.FIELD) for _ in lengths]
        physical = copies.true_copy_packet(pooled, lengths, flips, origins, copies.FIELD, rng, True)
        for shape in shapes.values():
            truth = sum(1 << i for i, ((body, a), (_, b)) in enumerate(shape.selected) if flips[body][a] == b)
            changed = projected_swaps.swapped_bodies(physical, shape.selected, truth)
            prep = projected_swaps.prepared(shape, physical)
            assert projected_swaps.check_point(shape, prep, changed, range(copies.FIELD)) is None
            assert copies.reference_kind(shape.equations, changed, True, copies.FIELD) == 'open'
            verified += 1
    return verified


def verify_partial(shape, proof_blocks, observed, independent_mates):
    goal, columns = audit_cover.indicator_table(len(shape.selected))
    recognized = []
    for block in proof_blocks:
        support = audit_cover.replay_block(block, shape.selected, shape.edges, observed, independent_mates)
        recognized.append((support, audit_cover.indicator(block['mask'], block['value'], goal, columns)))
    return audit_cover.count_union(recognized)


def indexed_blocks(proofs, edges, selected, original_indices, observed, mates):
    full, columns = audit_cover.indicator_table(len(selected))
    indexed = []
    for block in proofs:
        present = audit_cover.replay_block(block, selected, edges, observed, mates)
        support = frozenset(original_indices[edges[i]] for i in present)
        bitmap = audit_cover.indicator(block['mask'], block['value'], full, columns)
        indexed.append((support, bitmap))
    return indexed


def extend_cover():
    began = time.monotonic()
    geometry = list(trial.read_eyes().values())
    independent, mates = audit_cover.read_physical_corpus()
    observed = list(independent.values())
    assert observed == [item['body'] for item in geometry]
    windows, scopes = audit_cover.read_windows()
    pooled = scopes['pooled']
    original_indices = {edge: i for i, edge in enumerate(pooled)}
    reference = json.loads((trial.RECEIPTS / 'projected_swaps_anchored.json').read_text(encoding='utf-8'))
    selected = tuple((tuple(a), tuple(b)) for a, b in reference['eye']['pooled']['pairs'])
    first = json.loads((trial.ROOT / reference['proofs']['path']).read_text(encoding='utf-8'))['pooled']
    retry = json.loads((trial.RECEIPTS / 'omissions.json').read_text(encoding='utf-8'))
    second = json.loads((trial.ROOT / retry['proofs']['path']).read_text(encoding='utf-8'))['all-four']
    omitted = tuple(edge for edge in pooled if edge not in OMISSIONS)
    target = 1 << len(selected)
    current = indexed_blocks(first, pooled, selected, original_indices, observed, mates)
    added = indexed_blocks(second, omitted, selected, original_indices, observed, mates)
    assert audit_cover.count_union(current) == audit_cover.count_union(added) == target
    current.extend(added)

    def missing_single(cover):
        return [i for i in range(len(pooled)) if audit_cover.count_union(cover, {i}) < target]

    initial = missing_single(current)
    incomplete = initial
    log, later = [], {}
    signal.signal(signal.SIGALRM, projected_swaps.stop_at_cap)
    for round_index in range(3):
        if not incomplete:
            break
        removals = incomplete[:24]
        cut = set(removals)
        remaining = tuple(edge for i, edge in enumerate(pooled) if i not in cut)
        shape = projected_swaps.projection(remaining, mates, selected)
        verified = qualify(geometry, pooled, {'merged': shape}, seed=20261203233 + round_index)
        progress, fresh = {}, []
        started = time.monotonic()
        signal.alarm(CAP)
        try:
            projected_swaps.classify(shape, observed, progress=progress, proofs=fresh)
        except projected_swaps.WallLimitReached:
            capped = True
        else:
            capped = False
        finally:
            signal.alarm(0)
        checked = indexed_blocks(fresh, remaining, selected, original_indices, observed, mates)
        coverage = audit_cover.count_union(checked)
        if not capped:
            assert coverage == progress['rejected'] and progress['union_replayed']
        current.extend(checked)
        updated = missing_single(current)
        assert set(updated).issubset(incomplete)
        log.append({'round': round_index + 1, 'removed_edge_ids': removals, 'capped': capped,
                    'coverage_without_removed': coverage, 'checked_open': progress.get('open', 0),
                    'unchecked': progress.get('unchecked', target), 'new_blocks': len(fresh),
                    'supplied_true_projections_open': verified, 'single_omissions_incomplete_after': len(updated),
                    'wall_seconds': round(time.monotonic() - started, 6)})
        later[str(round_index + 1)] = {'removed_edge_ids': removals, 'proofs': fresh}
        print(f'Round {round_index + 1}: {len(updated)} singleton omissions remain incomplete', flush=True)
        if updated == incomplete:
            break
        incomplete = updated
    sensitivity = audit_cover.sensitivity(windows, pooled, current, mates, target)
    assert incomplete == [i for i, count in enumerate(sensitivity['single_edge']) if count < target]
    bulk = trial.OUT / 'merged_cover_additions.json'
    trial.write_json(bulk, later)
    result = {'command': 'python3 -B scripts/work/W222/omissions.py --merge-cover', 'initial_incomplete': initial,
              'final_incomplete': incomplete, 'rounds': log, 'sensitivity': sensitivity,
              'bulk_additions': trial.manifest(bulk), 'wall_seconds': round(time.monotonic() - began, 6)}
    trial.write_json(trial.RECEIPTS / 'merged_cover.json', result)
    print(f'{len(pooled) - len(incomplete)} of {len(pooled)} single omissions are completely certified')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--merge-cover', action='store_true')
    if parser.parse_args().merge_cover:
        extend_cover()
        return
    started = time.monotonic()
    eyes = trial.read_eyes()
    geometry = list(eyes.values())
    observed = [item['body'] for item in geometry]
    independent, independent_mates = audit_cover.read_physical_corpus()
    assert list(independent.values()) == observed
    pooled = copies.get_atlas(observed)['pooled']
    _, independent_scopes = audit_cover.read_windows()
    assert pooled == independent_scopes['pooled']
    receipt = json.loads((trial.RECEIPTS / 'projected_swaps_anchored.json').read_text(encoding='utf-8'))
    selected = tuple((tuple(a), tuple(b)) for a, b in receipt['eye']['pooled']['pairs'])
    assert len(selected) == 17 and set(OMISSIONS).issubset(pooled)
    cases = {'all-four': OMISSIONS} | {f'edge-{i}': (edge,) for i, edge in enumerate(OMISSIONS, 1)}
    shapes = {name: projected_swaps.projection(tuple(edge for edge in pooled if edge not in removed),
                                               independent_mates, selected)
              for name, removed in cases.items()}
    verified = qualify(geometry, pooled, shapes)
    summaries, proofs = {}, {}
    signal.signal(signal.SIGALRM, projected_swaps.stop_at_cap)
    use_implication = False
    for name, shape in shapes.items():
        if use_implication:
            summaries[name] = {'full_cover_by_implication': True, 'removed': cases[name]}
            continue
        current, blocks = {}, []
        began = time.monotonic()
        signal.alarm(CAP)
        try:
            projected_swaps.classify(shape, observed, progress=current, proofs=blocks)
        except projected_swaps.WallLimitReached:
            capped = True
        else:
            capped = False
        finally:
            signal.alarm(0)
        coverage = verify_partial(shape, blocks, independent, independent_mates)
        assert current.get('rejected', 0) <= coverage
        if not capped:
            assert coverage == current['rejected'] and current['union_replayed']
        current.update({'capped': capped, 'verified_coverage': coverage, 'removed': cases[name],
                        'proof_blocks': len(blocks), 'independent_equation_gain': len(shape.additional),
                        'wall_seconds': round(time.monotonic() - began, 6)})
        summaries[name] = current
        proofs[name] = blocks
        print(name, f'certificates cover {coverage}', f'checked open {current.get("open", 0)}', f'cap {capped}',
              flush=True)
        use_implication = name == 'all-four' and not capped and coverage == current['patterns']
    path = trial.OUT / 'omission_certificates.json'
    trial.write_json(path, proofs)
    result = {'command': 'python3 -B scripts/work/W222/omissions.py', 'cap_each_wall_seconds': CAP,
              'plant_seed': SEED, 'supplied_true_projections_open': verified, 'proofs': trial.manifest(path),
              'scopes': summaries, 'wall_seconds': round(time.monotonic() - started, 6)}
    trial.write_json(trial.RECEIPTS / 'omissions.json', result)


if __name__ == '__main__':
    main()
