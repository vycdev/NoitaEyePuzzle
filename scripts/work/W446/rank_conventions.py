"""W446 follow-up on mixed directions and rank-array convention."""

import json
import random
from collections import Counter, defaultdict
from time import perf_counter

import trial


SEED = 20261204446


def rank_array(key):
    ordered = sorted(key)
    return tuple(ordered.index(letter) for letter in key)


def expanded_menu():
    outer = trial.alphabetical(trial.OUTER)
    inner = trial.alphabetical(trial.INNER)
    outer_ranks, inner_ranks = rank_array(trial.OUTER), rank_array(trial.INNER)
    assert tuple(outer[i] for i in outer_ranks) == trial.NATURAL_ROWS
    assert tuple(inner[i] for i in inner_ranks) == trial.NATURAL_COLUMNS
    alternatives = (
        ("outer_forward_inner_reverse", outer, inner[::-1]),
        ("outer_reverse_inner_forward", outer[::-1], inner),
        ("ordinal_printed", outer_ranks, inner_ranks),
        ("ordinal_reversed", outer_ranks[::-1], inner_ranks[::-1]),
        ("neither", trial.NATURAL_ROWS, trial.NATURAL_COLUMNS),
    )
    return trial.MENU + tuple(trial.Setting(f"{layout}_{name}", layout, rows, columns)
                              for layout in trial.LAYOUTS for name, rows, columns in alternatives)


def route_aliases(menu, widths):
    partitions = defaultdict(list)
    for setting in menu:
        signature = tuple(trial.block_map(width, setting) for width in widths)
        partitions[signature].append(setting.name)
    return {"widths": widths, "distinct": len(partitions),
            "aliases": [group for group in partitions.values() if len(group) > 1]}


def tile_twin(panel, rng):
    windows = [(first, min(first + 30, len(panel))) for first in range(trial.FRAME_LEN, len(panel), 30)]
    shuffled = [list(panel[max(first, trial.PREFIX_END):end]) for first, end in windows]
    for attempt in range(1, 10_001):
        target = list(panel)
        for (first, end), deck in zip(windows, shuffled):
            rng.shuffle(deck)
            target[max(first, trial.PREFIX_END):end] = deck
        if trial.no_doubles(target[1:]):
            return tuple(target), attempt
    raise RuntimeError("Tile histogram cap reached")


def controls(eyes, previous):
    for arm, draw, packet, metadata in trial.sample_controls(eyes):
        original = previous[arm][draw - 1]
        assert all(original[key] == value for key, value in metadata.items())
        yield arm, draw, packet, metadata

    master = random.Random(SEED)
    seen = {eyes}
    for draw in range(1, trial.DRAWS + 1):
        seed = master.getrandbits(64)
        rng = random.Random(seed)
        packet, attempts, changed = [], [], []
        for panel in eyes:
            twin, tries = tile_twin(panel, rng)
            trial.audit_twin(panel, twin, "tile")
            indexed = Counter((i // 30, label) for i, label in enumerate(panel[trial.FRAME_LEN:]))
            assert indexed == Counter((i // 30, label) for i, label in enumerate(twin[trial.FRAME_LEN:]))
            packet.append(twin)
            attempts.append(tries)
            changed.append(sum(a != b for a, b in zip(panel, twin)))
        packet = tuple(packet)
        assert packet not in seen
        seen.add(packet)
        yield "tile", draw, packet, {"seed": seed, "attempts": attempts, "changed": changed,
                                     "wire_sha256": trial.digest(b"".join(map(bytes, packet)))}


def main():
    started, start = trial.utc(), perf_counter()
    protocol = trial.followup_protocol(1)
    previous = json.loads((trial.RESULTS / "primary.json").read_text())
    menu = expanded_menu()
    tables, independent, heldout, pins = trial.models()
    tests = trial.preflight(tables, independent, heldout, menu)
    panels, chart = trial.load_eyes()
    eyes = tuple(panel.values for panel in panels)
    aliases = {"all": route_aliases(menu, tuple(range(1, 31))),
               "panel": route_aliases(menu, tuple(sorted({(n - 1) % 30 + 1 for n in trial.LENGTHS} | {30})))}
    result = trial.run_menu(panels, chart, menu, tables, independent,
                            controls(eyes, previous["draws"]), "rank_conventions")
    assert all(result["eye"][name] == record for name, record in previous["eye"].items())
    for arm, draws in previous["draws"].items():
        for old, new in zip(draws, result["draws"][arm]):
            assert all(new["scores"][name] == value for name, value in old["scores"].items())
    trial.write_json(trial.RESULTS / "rank_conventions.json", {"start_utc": started, "end_utc": trial.utc(),
                     "wall_seconds": perf_counter() - start, "protocol_section_sha256": trial.digest(protocol.encode()),
                     "code": [trial.pin(trial.HERE / filename) for filename in
                              ("rank_conventions.py", "trial.py", "coordinate_replay.py")],
                     "menu": [vars(setting) for setting in menu], "aliases": aliases,
                     "score_models": pins, "preflight": tests, **result})


if __name__ == "__main__":
    main()
