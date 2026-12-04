"""Find certified positive control paths inside the pooled shuffle component."""

from collections import Counter, defaultdict
from itertools import combinations
import json
import random
import time

from inventory import HEAD, geometry
from plants import verify
from pooled import checks_for, exchange, tail_sites, valid_local, validate
from protocol import CLASSES, COORDINATES, FLANK, GREETING, HELD, NAMES, OUT, depths, utc
from run import checked, disjoint, input_and_walk, menu, score


FORKS = COORDINATES["published"]
LAYOUTS = 5
ATTEMPTS = 30


def needed_groups(model, layout, prefix_groups):
    letters = set(GREETING + "".join(trial.term for trial in layout))
    named = {letter: model.find(model.names[letter]) for letter in sorted(letters)}
    roots = set(named.values())
    for trial in layout:
        start = trial.fork + len(trial.term)
        roots.update(model.find(model.cells[trial.long][p]) for p in range(start, start + FLANK))
    groups = defaultdict(list)
    all_groups = list(prefix_groups)
    all_groups.extend((p, (i,), ()) for p in range(max(FORKS) + 1, HEAD) for i in range(len(NAMES)))
    for p, members, siblings in all_groups:
        group_roots = {model.find(model.cells[i][p]) for i in members}
        assert len(group_roots) == 1
        root = next(iter(group_roots))
        if root in roots:
            groups[root].append((p, members, siblings))
    assert set(groups) == roots
    return named, dict(groups)


def replay_move(rows, move):
    p, members, donors, _, _ = move
    exchange(rows, tuple((i, p) for i in members), donors)


def recolor(rows, group, new, donors, rng):
    p, members, siblings = group
    old = rows[members[0]][p]
    if old == new:
        return ()
    if any(rows[i][p] == new for i in siblings):
        return None
    if any(rows[i][p - 1] == new or rows[i][p + 1] == new for i in members):
        return None
    available = [
        (i, q) for i, q in donors if rows[i][q] == new and rows[i][q - 1] != old
        and (q + 1 == len(rows[i]) or rows[i][q + 1] != old)
    ]
    if len(available) < len(members):
        return None
    chosen = tuple(sorted(rng.sample(available, len(members))))
    move = p, members, chosen, old, new
    replay_move(rows, move)
    assert valid_local(rows, tuple((i, p) for i in members) + chosen)
    return move


def assign_class(rows, groups, label, donors, rng):
    changes = []
    for group in groups:
        move = recolor(rows, group, label, donors, rng)
        if move is None:
            for undo in reversed(changes):
                replay_move(rows, undo)
            return None
        if move:
            changes.append(move)
    return changes


def find_path(packet, layout, prefix_groups, index, attempt):
    rng = random.Random(f"W226|pool-support|{index}|{attempt}")
    model, graph, usage = geometry(layout)
    named, groups = needed_groups(model, layout, prefix_groups)
    active = list(groups)
    rng.shuffle(active)
    active.sort(key=lambda root: sum(usage[root].values()), reverse=True)

    donors = tail_sites(packet, HEAD - 1)
    total = Counter(glyph for row in packet for glyph in row)
    rows = [list(row) for row in packet]
    path = []
    colors = {}
    for root in active:
        forbidden = {colors[neighbor] for neighbor in graph[root] if neighbor in colors}
        enough = sum(usage[root].values())
        labels = [label for label in range(CLASSES) if total[label] >= enough and label not in forbidden]
        rng.shuffle(labels)
        children = groups[root][:]
        rng.shuffle(children)
        for label in labels:
            moves = assign_class(rows, children, label, donors, rng)
            if moves is not None:
                colors[root] = label
                path.extend(moves)
                break
        else:
            return None
    chart = {letter: colors[root] for letter, root in named.items()}
    return tuple(map(tuple, rows)), tuple(path), chart


def independent_path(original, final, path):
    expected = checks_for(original)
    rows = [list(row) for row in original]
    max_fork = max(FORKS)
    for steps, backwards in ((path, False), (reversed(path), True)):
        for p, members, donors, old, new in steps:
            source, replacement = (new, old) if backwards else (old, new)
            assert source != replacement and len(donors) == len(set(donors)) == len(members)
            assert tuple(sorted(donors)) == donors and all(q >= HEAD for _, q in donors)
            if p <= max_fork:
                assert members == tuple(i for i, row in enumerate(rows)
                                        if row[:p + 1] == rows[members[0]][:p + 1])
                siblings = [i for i, row in enumerate(rows)
                            if row[:p] == rows[members[0]][:p] and i not in members]
                assert all(rows[i][p] != replacement for i in siblings)
                tail_label_count = sum(row[replacement] for row in (
                    Counter(row[max_fork + 1:]) for row in rows
                ))
                assert tail_label_count >= len(members)
            else:
                assert len(members) == 1
            for i, (body, q) in zip(members, donors):
                assert rows[i][p] == source and rows[body][q] == replacement
                rows[i][p], rows[body][q] = replacement, source
            validate(rows, expected)
        assert tuple(map(tuple, rows)) == (original if backwards else final)


def main():
    started, elapsed, cpu = utc(), time.monotonic(), time.process_time()
    original, prefix_groups, _, _ = input_and_walk()
    pair_depths = depths(original)
    groups = prefix_groups(original, 2, max(FORKS))
    trials = menu(original, FORKS, pair_depths)
    supports = defaultdict(list)
    for i, layout in enumerate(combinations(trials, 2)):
        if disjoint(*layout) and len(set(HELD[layout[0].term]).union(HELD[layout[1].term])) >= 2:
            supports[tuple(sorted(trial.fork for trial in layout))].append((i, layout))

    receipts = []
    for forks, candidates in sorted(supports.items()):
        record = {"forks": forks, "menu": len(candidates), "attempted_layouts": []}
        for i, layout in candidates[:LAYOUTS]:
            attempted = {"index": i, "trials": [trial.row() for trial in layout]}
            record["attempted_layouts"].append(attempted)
            for attempt in range(ATTEMPTS):
                result = find_path(original, layout, groups, i, attempt)
                if result is None:
                    continue
                shuffled, path, chart = result
                independent_path(original, shuffled, path)
                used = [(trial.long, trial.short, trial.fork, trial.term) for trial in layout]
                verify(shuffled, chart, used, FORKS, "insertion")
                _, local, joint = checked(shuffled, trials, FORKS)
                assert score(joint) >= 2 and set(layout).issubset(local)
                attempted["attempt"] = attempt
                record["witness"] = {
                    "score": score(joint), "local": len(local), "moves": len(path),
                    "path": [[p, [NAMES[i] for i in members], [[NAMES[i], q] for i, q in donors], old, new]
                             for p, members, donors, old, new in path],
                }
                break
            else:
                attempted["capped"] = ATTEMPTS
            if "witness" in record:
                break
        receipts.append(record)
    result = {
        "start": started, "end": utc(), "seconds": time.monotonic() - elapsed,
        "cpu_seconds": time.process_time() - cpu, "fork_pairs": receipts,
    }
    (OUT / "pooled_support.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps([
        {
            "forks": row["forks"], "layout_attempts": len(row["attempted_layouts"]),
            "moves": row.get("witness", {}).get("moves"),
        }
        for row in receipts
    ]))


if __name__ == "__main__":
    main()
