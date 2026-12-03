"""Independent audit of signed equations, legal keys and withheld-cell proofs."""

from collections import Counter
from itertools import product
from time import process_time
import sys

from settings import ROOT, chart_rows, corrected_chart

sys.path.insert(0, str(ROOT / "scripts"))
from work.W013.qualify import orthomorphism_completion


class AuditLimit(Exception):
    """The independent audit did not finish in its assigned budget."""


def physical_tables(chart, ranks, key):
    """Tabulate direct and reverse physical moves using explicit inverse projections."""
    p = len(chart)
    assert sorted(chart) == sorted(key) == list(range(p))
    assert len(set(ranks.values())) == len(ranks)
    glyph_of = {rank: glyph for glyph, rank in enumerate(chart)}
    d_of_reduced = {(delta - d) % p: d for d, delta in enumerate(key)}
    assert len(d_of_reduced) == p
    direct, reverse = {}, {}
    for name, letter in ranks.items():
        direct[name] = [
            glyph_of[(state + key[(letter - state) % p]) % p] for state in chart
        ]
        reverse[name] = [
            glyph_of[(letter - d_of_reduced[(state - letter) % p]) % p] for state in chart
        ]
        assert all(reverse[name][target] == start for start, target in enumerate(direct[name]))
    return direct, reverse


def unpack(record):
    ranks = dict(record["ranks"])
    assert len(ranks) == len(record["ranks"])
    return ranks, tuple(bytes.fromhex(record["key"]))


def replay_physical(chart, windows, witness, suffix=False):
    ranks, key = unpack(witness)
    p = len(chart)
    if suffix:
        unplaced = sorted({name for w in windows for name in w["names"]} - set(ranks))
        available = sorted(set(range(p)) - set(ranks.values()))
        ranks.update(zip(unplaced, available))
    forward, inverse = physical_tables(chart, ranks, key)
    trails = []
    for window in windows:
        state = window["glyphs"][0]
        trail = [state]
        names = window["names"] if suffix else window["names"][:len(window["glyphs"]) - 1]
        for name in names:
            following = forward[name][state]
            assert inverse[name][following] == state
            trail.append(following)
            state = following
        assert trail[:len(window["glyphs"])] == window["glyphs"]
        trails.append(trail[len(window["glyphs"]):])
    return trails


def verify_separate(rows, witness, p, keys):
    """Verify all tested physical moves using cached independent inverse field tables."""
    ranks, key = unpack(witness)
    signature = tuple(key)
    if signature not in keys:
        inverse_d = {(y - d) % p: d for d, y in enumerate(key)}
        assert len(inverse_d) == p and sorted(key) == list(range(p))
        keys[signature] = inverse_d
    inverse_d = keys[signature]
    assert len(set(ranks.values())) == len(ranks) and ranks[min(ranks)] == 0
    for start, name, end in rows:
        letter = ranks[name]
        assert (start + key[(letter - start) % p]) % p == end
        assert (letter - inverse_d[(end - letter) % p]) % p == start


def rank_groups(rows, p):
    """Eliminate increment equations with weighted union-find."""
    names = {name for _, name, _ in rows}
    parent = {name: name for name in names}
    weight = dict.fromkeys(names, 0)

    def locate(name):
        link = parent[name]
        if link == name:
            return name, 0
        root, offset = locate(link)
        weight[name] = (weight[name] + offset) % p
        parent[name] = root
        return root, weight[name]

    increments = {}
    for left, name, right in rows:
        y = (right - left) % p
        old_left, old_name = increments.setdefault(y, (left, name))
        root_a, offset_a = locate(old_name)
        root_b, offset_b = locate(name)
        required = (left - old_left + offset_a - offset_b) % p
        if root_a == root_b:
            if required:
                return None, "increment_cycle"
        else:
            parent[root_b] = root_a
            weight[root_b] = required

    groups, observations = {}, {}
    for name in sorted(names):
        root, offset = locate(name)
        groups.setdefault(root, {})[name] = offset
    for y, (left, name) in increments.items():
        root, offset = locate(name)
        observations.setdefault(root, []).append(((offset - left) % p, y))

    partition = []
    gauge_root, gauge_offset = locate(min(names))
    for root, values in groups.items():
        tuples = observations[root]
        ds = {d for d, _ in tuples}
        zs = {(y - d) % p for d, y in tuples}
        rs = set(values.values())
        if len(ds) != len(tuples) or len(zs) != len(tuples) or len(rs) != len(values):
            return None, "within_component_collision"
        options = [(-gauge_offset) % p] if root == gauge_root else range(p)
        placements = [
            ({name: (offset + jump) % p for name, offset in values.items()},
             {(r + jump) % p for r in rs},
             {(d + jump) % p for d in ds},
             {(z - jump) % p for z in zs})
            for jump in options
        ]
        partition.append(placements)
    return sorted(partition, key=lambda group: (len(group), -len(group[0][2]))), None


def independent_assignments(groups, deadline):
    def visit(index, ranks, used_r, used_d, used_z):
        if process_time() >= deadline:
            raise AuditLimit
        if index == len(groups):
            yield ranks
            return
        for labels, rs, ds, zs in groups[index]:
            if used_r.isdisjoint(rs) and used_d.isdisjoint(ds) and used_z.isdisjoint(zs):
                yield from visit(index + 1, ranks | labels, used_r | rs, used_d | ds, used_z | zs)

    yield from visit(0, {}, set(), set(), set())


def direct_partial(rows, ranks, p):
    return {(ranks[name] - left) % p: (right - left) % p for left, name, right in rows}


def local_path_domains(partial, p, start, names, ranks):
    """Compute attainable sets after dropping collisions among new table entries."""
    all_ranks = set(range(p))
    free_y = all_ranks - set(partial.values())
    free_z = all_ranks - {(y - d) % p for d, y in partial.items()}
    free_r = all_ranks - set(ranks.values())
    allowed = {
        d: {partial[d]} if d in partial else {y for y in free_y if (y - d) % p in free_z}
        for d in all_ranks
    }
    states = {start}
    for name in names:
        letters = {ranks[name]} if name in ranks else free_r
        states = {
            (state + y) % p
            for state, letter in product(states, letters)
            for y in allowed[(letter - state) % p]
        }
    return states


def independent_alternative(p, partial, initial, names, ranks, target, deadline):
    """Independent literal path traversal and W013 exact cover on terminal branches."""
    def traverse(state, index, assignments, used_y, used_z, letters):
        if process_time() >= deadline:
            raise AuditLimit
        if index == len(names):
            if state == target:
                return False
            status, _, _ = orthomorphism_completion(assignments, p)
            if status == "UNKNOWN":
                raise AuditLimit
            return status == "SAT"
        name = names[index]
        options = [letters[name]] if name in letters else sorted(set(range(p)) - set(letters.values()))
        for letter in options:
            d = (letter - state) % p
            mapping = letters | {name: letter}
            if d in assignments:
                step = (state + assignments[d]) % p
                if traverse(step, index + 1, assignments, used_y, used_z, mapping):
                    return True
                continue
            for y in range(p):
                z = (y - d) % p
                if y not in used_y and z not in used_z:
                    if traverse((state + y) % p, index + 1, assignments | {d: y},
                                used_y | {y}, used_z | {z}, mapping):
                        return True
        return False

    return traverse(initial, 0, partial, set(partial.values()),
                    {(y - d) % p for d, y in partial.items()}, ranks)


def verify_corner(rows, groups, p, record, deadline):
    if record["status"] != "UNSAT" or record["reason"] != "complete_search":
        return
    for ranks in independent_assignments(groups, deadline):
        status, _, _ = orthomorphism_completion(direct_partial(rows, ranks, p), p)
        if status == "UNKNOWN":
            raise AuditLimit
        assert status == "UNSAT"


def sealed_audit(public, seal, deadline):
    totals = Counter()
    seen_rows, inverse_cache = set(), {}
    p = len(next(iter(public["packets"].values()))["chart"])
    for label, record in seal["packets"].items():
        packet = public["packets"][label]
        windows = packet["windows"]
        for index, correction in enumerate(record["menu"]):
            chart = corrected_chart(packet["chart"], correction)
            joined = record["joined"][index]
            rows = chart_rows(windows, chart)
            groups, reason = rank_groups(rows, p)
            if joined["reason"] in ("increment_cycle", "within_component_collision"):
                assert reason == joined["reason"]
                totals["joined_local_refutations"] += 1
            try:
                verify_corner(rows, groups, p, joined, min(deadline, process_time() + .2))
            except AuditLimit:
                totals["joined_unconfirmed_exhaustion"] += 1
            else:
                totals["joined_confirmed_exhaustion"] += joined["status"] == "UNSAT" and groups is not None
            if joined["status"] == "SAT":
                assert groups is not None
                projection = joined.get("projection")
                if projection is None:
                    assert "separate" not in record
                    replay_physical(chart, windows, joined["witness"])
                    totals["joined_physical_paths"] += len(windows)
                    totals["joined_physical_moves"] += sum(len(w["glyphs"]) - 1 for w in windows)
                    continue
                witnesses = [joined["witness"], *projection["other_witnesses"]]
                if projection["ranks"]["state"] == "multiple_observed":
                    witnesses.append(projection["ranks"]["alternative"])
                paths = [replay_physical(chart, windows, witness, suffix=True) for witness in witnesses]
                totals["joined_physical_paths"] += len(paths) * len(windows)
                totals["joined_physical_moves"] += len(paths) * sum(len(w["names"]) for w in windows)
                reference_ranks, _ = unpack(witnesses[0])
                try:
                    rank_maps = list(independent_assignments(groups, min(deadline, process_time() + .5)))
                except AuditLimit:
                    rank_maps = None
                if projection["ranks"]["state"].startswith("unique") and rank_maps is not None:
                    try:
                        for ranks in rank_maps:
                            if ranks != reference_ranks:
                                if process_time() >= deadline:
                                    raise AuditLimit
                                status, _, _ = orthomorphism_completion(direct_partial(rows, ranks, p), p)
                                if status == "UNKNOWN":
                                    raise AuditLimit
                                assert status == "UNSAT"
                    except AuditLimit:
                        totals["rank_uniqueness_audit_unknown"] += 1
                    else:
                        totals["rank_uniqueness_audited"] += 1
                for i, calls in enumerate(projection["cells"]):
                    reset = chart[windows[i]["glyphs"][-1]]
                    suffix = windows[i]["names"][len(windows[i]["glyphs"]) - 1:]
                    for j, (status, glyph) in enumerate(calls):
                        values = {output[i][j] for output in paths}
                        if status == "multiple":
                            assert len(values) > 1
                            totals["ambiguity_calls_replayed"] += 1
                        if status != "unanimous":
                            continue
                        assert values == {glyph}
                        try:
                            if rank_maps is None:
                                raise AuditLimit
                            query_deadline = min(deadline, process_time() + .3)
                            for ranks in rank_maps:
                                if process_time() >= query_deadline:
                                    raise AuditLimit
                                partial = direct_partial(rows, ranks, p)
                                domain = local_path_domains(partial, p, reset, suffix[:j + 1], ranks)
                                if domain == {chart[glyph]}:
                                    continue
                                assert not independent_alternative(
                                    p, partial, reset, suffix[:j + 1], ranks, chart[glyph], query_deadline
                                )
                        except AuditLimit:
                            totals["unanimity_audit_unknown"] += 1
                        else:
                            totals["unanimity_audited"] += 1
            for w, separate in zip(windows, record.get("separate", [])):
                trial = separate[index]
                window_rows = chart_rows([w], chart)
                if window_rows in seen_rows:
                    continue
                seen_rows.add(window_rows)
                if trial["status"] == "SAT":
                    witness = seal["separate_witnesses"][trial["witness_index"]]
                    verify_separate(window_rows, witness, p, inverse_cache)
                    totals["separate_witnesses_replayed"] += 1
                elif trial["reason"] in ("increment_cycle", "within_component_collision"):
                    _, local_reason = rank_groups(window_rows, p)
                    assert trial["reason"] == local_reason
                    totals["separate_local_refutations"] += 1
                elif trial["status"] == "UNSAT":
                    groups, _ = rank_groups(window_rows, p)
                    try:
                        verify_corner(window_rows, groups, p, trial, min(deadline, process_time() + .2))
                    except AuditLimit:
                        totals["separate_unconfirmed_exhaustion"] += 1
                    else:
                        totals["separate_confirmed_exhaustion"] += 1
    return dict(totals)
