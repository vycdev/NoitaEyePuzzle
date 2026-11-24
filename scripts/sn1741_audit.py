"""Independently recount the shared-naming puzzle controls and exact rejection certificates."""
from collections import Counter
from itertools import permutations

from digitmap_1740 import BANK
from sn1741_run import (
    OLD, OUT, check_freeze, checkpoint, digest, draw, fixed_roles, group_tables,
    guard, previous, read, shape_null, write,
)
from sn1741_solver import direct_action, shape_fits, solve


def sorted_lengths(action):
    remaining = set(range(len(action)))
    lengths = []
    while remaining:
        x = min(remaining)
        size = 0
        while x in remaining:
            remaining.remove(x)
            size += 1
            x = action[x]
        lengths.append(size)
    return tuple(sorted(lengths))


def brute_shape_audit():
    def describe(arrows):
        sources = dict(arrows)
        incoming = {b for _, b in arrows}
        paths, cycles = [], []
        for a in sorted(sources.keys() - incoming):
            length = 0
            while a in sources:
                a = sources.pop(a)
                length += 1
            paths.append(length)
        while sources:
            a = min(sources)
            length = 0
            while a in sources:
                a = sources.pop(a)
                length += 1
            cycles.append(length)
        return dict(cycle_lengths=cycles, open_path_arrows=paths)

    count = 0
    partial_count = 0
    for n in range(1, 6):
        menus = {}
        for p in permutations(range(n)):
            part = menus.setdefault(sorted_lengths(p), set())
            for mask in range(1 << n):
                part.add(tuple((i, p[i]) for i in range(n) if mask >> i & 1))
        partials = set.union(*menus.values())
        partial_count += len(partials)
        for arrows in partials:
            for cycle, feasible in menus.items():
                assert shape_fits(describe(arrows), cycle) == (arrows in feasible)
                count += 1
    return dict(cards=[1, 2, 3, 4, 5], distinct_partials=partial_count, exact_checks=count)


def independently_connected(maps, start):
    component = {start}
    edges = [set(edge) for arrows in maps for edge in arrows]
    previous_size = 0
    while len(component) > previous_size:
        previous_size = len(component)
        for edge in edges:
            if component & edge:
                component |= edge
    return sorted(component)


def recount_named_verdict(group, maps, row, counter):
    if row['status'] == 'SAT':
        naming, actions = row['naming'], row['elements']
        assert sorted(naming) == list(BANK)
        assert set(maps) == set(actions)
        for w, arrows in maps.items():
            action = group.actions[actions[w]]
            for a, b in arrows:
                assert action[naming[a]] == naming[b]
                assert direct_action(group.name, action, naming[a]) == naming[b]
        counter['sat_arrows'] += sum(map(len, maps.values()))
    elif row['status'] == 'UNSAT' and row['reason'] == 'orbit_size':
        got = independently_connected(maps.values(), row['component'][0])
        assert got == row['component'] and len(got) > row['maximum_orbit']
        assert row['maximum_orbit'] == max(len(orbit) for orbit in group.orbits)
        counter['orbit_certificates'] += 1
    elif row['status'] == 'UNSAT' and row['reason'] == 'cycle_type':
        # Shape algorithm was independently exhausted on every reduced input above.
        assert row['windows'] and all(not group.allowed(maps[str(w)]) for w in row['windows'])
        counter['shape_certificates'] += 1
    else:
        counter[f"{row['reason']}_{row['status']}"] += 1


def audit_pilot(groups, counter):
    raw = read(OUT / 'PILOT.json')
    _, windows, ordered, maps, _, background = previous.window_data()
    roles = previous.source_classes(windows, background)
    colors = fixed_roles(roles, windows, ordered, maps)
    template = dict(enumerate(maps))
    counts = {w: len(arrows) for w, arrows in template.items()}
    generic = {}
    for name, group in groups.items():
        for key in ('positives', 'generic', 'shape_null'):
            for row in raw[name][key]:
                seed = row['seed']
                if key == 'shape_null':
                    test_maps = shape_null(seed, template)
                else:
                    if key == 'positives':
                        test_maps, _, receipt = draw(seed, windows, background, roles, colors,
                                                     counts, group)
                    else:
                        if seed not in generic:
                            generic[seed] = draw(seed, windows, background, roles, colors, counts)
                        test_maps, _, receipt = generic[seed]
                    assert all(row[field] == receipt[field]
                               for field in ('attempts', 'packet_sha256', 'maps_sha256'))
                assert {w: len(arrows) for w, arrows in test_maps.items()} == counts
                assert digest(test_maps) == row['maps_sha256']
                recount_named_verdict(group, {str(w): a for w, a in test_maps.items()},
                                      row['solved'], counter)
                counter['pilot_packet_checks'] += 1


def main():
    guard()
    checkpoint('stage3_audit_start')
    check_freeze()
    groups, _, _ = group_tables()
    tested = read(OUT / 'EYE.json')
    frozen = read(OLD / 'STAGE0.json')
    primary = {str(r['id']): tuple(map(tuple, r['arrows'])) for r in frozen['candidates']}
    backbone = {str(w): primary[str(w)] for w in frozen['backbone_ids']}
    repaired = {str(r['id']): tuple(map(tuple, r['explicit_arrows'])) for r in tested['repaired_windows']}
    counter = Counter()
    shape_audit = brute_shape_audit()
    audit_pilot(groups, counter)
    orbit_audit = {}
    disjoint_cores = []
    for pair in (('0', '4'), ('5', '6')):
        maps = [primary[w] for w in pair]
        component = max((independently_connected(maps, v) for v in BANK), key=len)
        assert len(component) > max(len(g.orbits[0]) for g in groups.values())
        disjoint_cores.append(dict(windows=pair, component=component))
    for name, group in groups.items():
        orbits = {tuple(independently_connected([tuple(enumerate(g)) for g in group.generators], i))
                  for i in BANK}
        assert orbits == set(group.orbits)
        menu = Counter(sorted_lengths(g) for g in group.actions)
        assert menu == {cycle: len(ids) for cycle, ids in group.cycles.items()}
        orbit_audit[name] = dict(orbits=len(orbits), cycle_types=len(menu))
        # A supplied inequivalent reflection-pairing witness exercises the
        # blocker in the other direction. A mere different naming is insufficient.
        if name == 'G4-125':
            first = list(BANK)
            second = first[:]
            second[1], second[2] = second[2], second[1]
            assert not group.equivalent(first, second)
            witness = solve(group, {}, cap=30, hint=(second, {}), blocked=[first])
            assert witness['status'] == 'SAT'
            assert not group.equivalent(first, witness['naming'])
            counter['inequivalent_blocker_controls'] += 1
        if name not in tested['groups']:
            continue
        row = tested['groups'][name]
        for branch, maps in [('primary', primary), ('backbone', backbone), ('repaired', repaired)]:
            recount_named_verdict(group, maps, row[branch], counter)
        if 'core' not in row:
            continue
        proof = row['core']
        core = {str(w): primary[str(w)] for w in proof['windows']}
        recount_named_verdict(group, core, proof['certificate'], counter)
        for w, item in proof['drop_from_core'].items():
            recount_named_verdict(group, {k: a for k, a in core.items() if k != w}, item, counter)
        for w, item in proof['drop_from_full'].items():
            recount_named_verdict(group, {k: a for k, a in primary.items() if k != w}, item, counter)
        for item in proof['steps']:
            recount_named_verdict(group, {str(w): primary[str(w)] for w in item['subset']}, item, counter)
    write(OUT / 'AUDIT.json', dict(shape=shape_audit, orbits_and_cycle_types=orbit_audit,
                                  certificates=counter, disjoint_conflicts=disjoint_cores))
    checkpoint('stage3_audit_complete', status='COMPLETE')


if __name__ == '__main__':
    main()
