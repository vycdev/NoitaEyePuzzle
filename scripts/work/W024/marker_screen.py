"""Screen the complete W024 menu on toy encoders, Eye bodies, and nulls."""

import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from itertools import groupby, permutations, product
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, load as load_corpus
from fa2101_glyphs import CSV_PATH, JSON_PATH, published_sheet
from work.W007.delayed_parity import MAX_SHUFFLES, no_doubles, shuffled_body

OUTPUT = ROOT / "results/work/W024/marker_screen.json"
ORDER = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
STAGES = (
    "possible_support", "alternating", "nonabutting", "completed_support",
    "ordinary_headers", "equal_headers",
)
MARKERS = {"S": 14, "R": 15}
TOY_SEEDS = range(24024010, 24024013)
NULL_COUNT = 399
NULL_SEED = 24024013


def read_bodies():
    sheet = published_sheet()
    companion = load_corpus()
    assert tuple(sheet) == tuple(NAMES)
    assert all(sheet[name] == companion[name]["values"] for name in NAMES)
    bodies = tuple(tuple(sheet[name][1:]) for name in NAMES)
    assert tuple(map(len, bodies)) == LENGTHS
    assert len({glyph for body in bodies for glyph in body}) == 83
    assert all(map(no_doubles, bodies))
    return bodies


def indexed_pair(bodies, positions, save, restore):
    """Return the number of criteria passed and any complete witnesses."""
    marks = [(panel.get(save, ()), panel.get(restore, ())) for panel in positions]
    capacities = [min(len(starts), len(stops)) for starts, stops in marks]
    if sum(capacities) < 3 or sum(count > 0 for count in capacities) < 2:
        return 0, ()

    for starts, stops in marks:
        if len(starts) - len(stops) not in (0, 1):
            return 1, ()
        if any(start >= stop for start, stop in zip(starts, stops)):
            return 1, ()
        if any(stop >= start for stop, start in zip(stops, starts[1:])):
            return 1, ()

    for starts, stops in marks:
        if any(stop - start == 1 for start, stop in zip(starts, stops)):
            return 2, ()
        if any(start - stop == 1 for stop, start in zip(stops, starts[1:])):
            return 2, ()

    events = [
        (panel, start, stop)
        for panel, (starts, stops) in enumerate(marks)
        for start, stop in zip(starts, stops)
    ]
    if len(events) < 3 or len({panel for panel, _, _ in events}) < 2:
        return 3, ()

    witnesses = []
    equal = True
    for panel, start, stop in events:
        body = bodies[panel]
        after_save = body[start + 1:start + 3]
        after_restore = body[stop + 1:stop + 3]
        if len(after_save) != 2 or len(after_restore) != 2:
            return 4, ()
        if any(glyph in (save, restore) for glyph in after_save + after_restore):
            return 4, ()
        equal &= after_save == after_restore
        witnesses.append((panel, start, stop, after_save))
    return (6, tuple(witnesses)) if equal else (5, ())


def projected_pair(bodies, save, restore):
    """Independent scan using complete marker strings and direct cell slices."""
    marker = {save: "S", restore: "R"}
    projections = [
        [(index, marker[glyph]) for index, glyph in enumerate(body) if glyph in marker]
        for body in bodies
    ]
    words = ["".join(kind for _, kind in panel) for panel in projections]
    capacities = [min(word.count("S"), word.count("R")) for word in words]
    if sum(capacities) < 3 or len([count for count in capacities if count]) < 2:
        return 0, ()
    if any(re.fullmatch(r"(?:SR)*S?", word) is None for word in words):
        return 1, ()
    for panel in projections:
        if any(right[0] == left[0] + 1 for left, right in zip(panel, panel[1:])):
            return 2, ()
    matches = [
        (panel, left[0], right[0])
        for panel, marks in enumerate(projections)
        for left, right in zip(marks[::2], marks[1::2])
    ]
    if len(matches) < 3 or len({panel for panel, _, _ in matches}) < 2:
        return 3, ()
    headers = []
    for panel, left, right in matches:
        body = bodies[panel]
        if right + 2 >= len(body):
            return 4, ()
        first = (body[left + 1], body[left + 2])
        second = (body[right + 1], body[right + 2])
        if marker.keys() & set(first + second):
            return 4, ()
        headers.append((first, second))
    if any(first != second for first, second in headers):
        return 5, ()
    return 6, tuple((*match, first) for match, (first, _) in zip(matches, headers))


def scan(bodies, menu, replay=False):
    positions = []
    for body in bodies:
        index = defaultdict(list)
        for i, glyph in enumerate(body):
            index[glyph].append(i)
        positions.append(index)

    terminal = Counter()
    survivors = []
    for save, restore in menu:
        stage, witness = indexed_pair(bodies, positions, save, restore)
        if replay:
            assert (stage, witness) == projected_pair(bodies, save, restore), (save, restore)
        terminal[stage] += 1
        if stage == len(STAGES):
            survivors.append({"save": save, "restore": restore, "events": witness})
    counts = {
        name: sum(terminal[passed] for passed in range(stage, len(STAGES) + 1))
        for stage, name in enumerate(STAGES, start=1)
    }
    return counts, survivors


def toy_programs(seed):
    rng = random.Random(seed)
    resets = [(rng.randrange(8), rng.randrange(7)) for _ in range(3)]
    headers = rng.sample(list(product(range(7), repeat=2)), 3)

    def ordinary(length):
        return tuple(rng.randrange(7) for _ in range(length))

    def event(header):
        spacer = (6 - sum(header)) % 7
        return ("S", *header, spacer, "R", *header)

    programs = (
        ordinary(4) + event(headers[0]) + ordinary(3) + event(headers[1]) + ("S",),
        ordinary(5) + event(headers[2]) + ordinary(2),
        ordinary(11),
    )
    return tuple(zip(resets, programs))


def encode(program, reset, exact):
    clock, register = reset
    out = []
    for token in program:
        if token == "S":
            saved_clock, saved_register = clock, register
            out.append(MARKERS[token])
        elif token == "R":
            clock = saved_clock
            if exact:
                register = saved_register
            out.append(MARKERS[token])
        else:
            out.append(2 * ((register + clock // 2 + token) % 7) + clock % 2)
            clock = (clock + 1) % 8
            register = (register + 2 * token + 1) % 7
    return tuple(out)


def replay_encoder(program, reset, exact):
    tick, memory = reset
    out = []
    for ordinary, run in groupby(program, key=lambda token: isinstance(token, int)):
        if not ordinary:
            for command in run:
                if command == "S":
                    snapshot = tick, memory
                else:
                    tick, memory = snapshot[0], snapshot[1] if exact else memory
                out.append(MARKERS[command])
            continue
        tokens = tuple(run)
        for i, token in enumerate(tokens):
            phase = (tick + i) % 8
            prior_sum = sum(tokens[:i])
            band = (memory + 2 * prior_sum + i + phase // 2 + token) % 7
            out.append(band * 2 + (phase & 1))
        tick = (tick + len(tokens)) % 8
        memory = (memory + 2 * sum(tokens) + len(tokens)) % 7
    return tuple(out)


def check_boundaries():
    save, restore = MARKERS.values()
    one = (save, 0, 1, restore, 0, 1)
    two = one + (2,) + one
    minimum = (two + (save,), one, ())
    examples = {
        "trailing_save_and_marker_free_panel": (minimum, 6),
        "only_two_events": ((one, one), 0),
        "three_events_in_one_panel": ((two + one, ()), 0),
        "starts_with_restore": (minimum + ((restore,),), 1),
        "consecutive_saves_in_projection": (minimum + ((save, 0, save),), 1),
        "abutting_matched_markers": (minimum + ((save, restore, 0, 1),), 2),
        "abutting_trailing_save": (minimum + ((save, 0, 1, restore, save),), 2),
        "restore_with_one_cell_left": ((two, one[:-1]), 4),
        "save_header_includes_restore": ((two, (save, 0, restore, 0, 1)), 4),
        "restore_header_includes_trailing_save": ((two, one[:-1] + (save,)), 4),
        "second_header_cell_differs": ((two, one[:-1] + (2,)), 5),
    }
    for name, (packet, expected) in examples.items():
        stages, _ = scan(packet, [(save, restore)], replay=True)
        assert sum(stages.values()) == expected, name
    return {name: expected for name, (_, expected) in examples.items()}


def check_toys():
    save, restore = MARKERS.values()
    report = []
    for seed in TOY_SEEDS:
        programs = toy_programs(seed)
        for exact in (True, False):
            bodies = tuple(encode(program, reset, exact) for reset, program in programs)
            assert bodies == tuple(
                replay_encoder(program, reset, exact) for reset, program in programs
            )
            assert all(map(no_doubles, bodies))
            labels = sorted({glyph for body in bodies for glyph in body})
            menu = tuple(permutations(labels, 2))
            stages, survivors = scan(bodies, menu, replay=True)
            planted_stage, events = projected_pair(bodies, save, restore)
            assert planted_stage == (6 if exact else 5)
            headers_by_event = []
            for body in bodies:
                starts = [i for i, glyph in enumerate(body) if glyph == save]
                stops = [i for i, glyph in enumerate(body) if glyph == restore]
                headers_by_event.extend(
                    (body[start + 1:start + 3], body[stop + 1:stop + 3])
                    for start, stop in zip(starts, stops)
                )
            assert len(headers_by_event) == 3
            assert all((first == second) == exact for first, second in headers_by_event)
            assert len({first for first, _ in headers_by_event}) >= 2
            if exact:
                assert len(events) == 3 and {panel for panel, *_ in events} == {0, 1}
            report.append({
                "seed": seed, "restore": "exact" if exact else "clock_only",
                "menu_size": len(menu), "stage_counts": stages, "survivors": survivors,
                "planted_marker_stage": planted_stage, "planted_headers": headers_by_event,
                "emissions_replayed": sum(map(len, bodies)),
            })
    return report


def null_trials(bodies, menu):
    rng = random.Random(NULL_SEED)
    counts = []
    attempts_by_panel = [0] * len(bodies)
    max_attempts = 0
    histograms = tuple(map(Counter, bodies))
    for i in range(NULL_COUNT):
        packet = []
        for panel, body in enumerate(bodies):
            proposal, attempts = shuffled_body(body, rng)
            attempts_by_panel[panel] += attempts
            max_attempts = max(max_attempts, attempts)
            if proposal is None:
                return counts, attempts_by_panel, max_attempts, [i + 1, ORDER[panel]]
            assert Counter(proposal) == histograms[panel] and no_doubles(proposal)
            packet.append(tuple(proposal))
        stages, _ = scan(packet, menu, replay=i in (0, NULL_COUNT - 1))
        counts.append(stages)
    return counts, attempts_by_panel, max_attempts, None


def main():
    started = perf_counter()
    boundary = check_boundaries()
    toys = check_toys()
    controls_done = perf_counter()

    bodies = read_bodies()
    labels = sorted({glyph for body in bodies for glyph in body})
    menu = tuple(permutations(labels, 2))
    eye_counts, survivors = scan(bodies, menu, replay=True)
    eye_done = perf_counter()

    null_counts, attempts, max_attempts, cap = null_trials(bodies, menu)
    null_done = perf_counter()
    eye_score = len(survivors)
    exceed = sum(row["equal_headers"] >= eye_score for row in null_counts)
    tail = (1 + exceed) / (NULL_COUNT + 1) if cap is None else None
    if cap is not None:
        verdict = "UNCLEAR"
    elif eye_score == 0:
        verdict = "NOTHING"
    else:
        verdict = "SIGNAL" if tail <= 0.05 else "UNCLEAR"
    witnesses = [
        {
            "save": row["save"], "restore": row["restore"],
            "events": [
                {"panel": ORDER[panel], "save_index": start + 1, "restore_index": stop + 1,
                 "header": header}
                for panel, start, stop, header in row["events"]
            ],
        }
        for row in survivors
    ]
    report = {
        "verdict": verdict,
        "input_sha256": {
            str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (CSV_PATH, JSON_PATH)
        },
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "python": sys.version.split()[0], "body_lengths": dict(zip(ORDER, LENGTHS)),
        "labels": labels, "ordered_pair_menu": len(menu), "stage_order": STAGES,
        "controls": {"boundaries_expected_stages": boundary, "toy_encoders": toys},
        "eye": {"stage_counts": eye_counts, "survivors": witnesses},
        "null": {
            "seed": NULL_SEED, "required": NULL_COUNT, "completed": len(null_counts),
            "stage_counts_by_replicate": [tuple(row.values()) for row in null_counts],
            "menu_tail": tail, "scores_at_least_eye": exceed,
            "proposals_by_panel": dict(zip(ORDER, attempts)),
            "largest_single_draw_proposal_count": max_attempts,
            "proposal_cap": MAX_SHUFFLES, "first_uncompleted_draw": cap,
        },
        "seconds": {
            "controls": controls_done - started, "eye": eye_done - controls_done,
            "nulls": null_done - eye_done, "total": null_done - started,
        },
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{verdict}: Eye stage counts {eye_counts}, nulls {len(null_counts)}, p {tail}")


if __name__ == "__main__":
    main()
