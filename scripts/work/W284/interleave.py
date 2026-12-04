"""Resolve the row-reset inventory fits while preserving both lane orders."""

import json
import random
from itertools import combinations, product

from replay import physical_panels, signature
from safety import chart
from safety_replay import matches, physical_row_paths, tracks
from screen import RESULTS, load_csv, write_receipt

LANES = ("up", "down")
DIRECTIONS = tuple(product((False, True), repeat=2))
DFS_CAP = 5_000_000
MASK_CAP = 20_000_000
TINY_DRAWS = 128
TINY_SEED = 28407


def forward_search(text, up, down):
    letters, glyphs = ({}, {}), ({}, {})
    lanes = (up, down)
    chosen = []
    visits = 0

    def search(depth, starts):
        nonlocal visits
        visits += 1
        if visits > DFS_CAP:
            raise TimeoutError("interleaving traversal cap")
        if depth == len(text):
            return tuple(chosen)
        slack = sum(len(lanes[lane]) - start for lane, start in enumerate(starts)) - (len(text) - depth)
        letter = text[depth]
        for lane, start in enumerate(starts):
            stop = min(len(lanes[lane]), start + slack + 1)
            known, seen = letters[lane], glyphs[lane]
            for position in range(start, stop):
                index, glyph = lanes[lane][position]
                if known.get(letter, glyph) != glyph or seen.get(glyph, letter) != letter:
                    continue
                new = letter not in known
                known[letter], seen[glyph] = glyph, letter
                chosen.append((lane, index, glyph))
                next_starts = list(starts)
                next_starts[lane] = position + 1
                answer = search(depth + 1, tuple(next_starts))
                if answer is not None:
                    return answer
                chosen.pop()
                if new:
                    del known[letter]
                    del seen[glyph]
        return None

    try:
        return search(0, (0, 0)), visits, False
    except TimeoutError:
        return None, visits, True


def lane_lookup(path, size):
    return {signature(tuple(value for _, value in candidate)): candidate
            for candidate in combinations(path, size)}


def independent_join(text, up, down):
    """Split quote positions and join equality signatures on their complements."""
    whole = tuple(range(len(text)))
    widths = range(max(0, len(text) - len(down)), min(len(text), len(up)) + 1)
    lane_orders = ((up, tuple(reversed(up))), (down, tuple(reversed(down))))
    checked = 0
    witnesses = {}
    for size in widths:
        first = [lane_lookup(path, size) for path in lane_orders[0]]
        second = [lane_lookup(path, len(text) - size) for path in lane_orders[1]]
        legal_up_signatures = set(first[0]) | set(first[1])
        for positions in combinations(whole, size):
            checked += 1
            if checked > MASK_CAP:
                return witnesses, checked, True
            key = signature(tuple(text[index] for index in positions))
            if key not in legal_up_signatures:
                continue
            subset = set(positions)
            other_positions = tuple(index for index in whole if index not in subset)
            other_key = signature(tuple(text[index] for index in other_positions))
            for reverse_up, reverse_down in DIRECTIONS:
                if (reverse_up, reverse_down) in witnesses:
                    continue
                selected_up, selected_down = first[reverse_up].get(key), second[reverse_down].get(other_key)
                if selected_up is None or selected_down is None:
                    continue
                options = [(position, 0, index, glyph)
                           for position, (index, glyph) in zip(positions, selected_up)]
                options += [(position, 1, index, glyph)
                            for position, (index, glyph) in zip(other_positions, selected_down)]
                witnesses[reverse_up, reverse_down] = tuple(item[1:] for item in sorted(options))
            if len(witnesses) == len(DIRECTIONS):
                return witnesses, checked, False
    return witnesses, checked, False


def orient(up, down, directions):
    return tuple(tuple(reversed(lane)) if reverse else lane
                 for lane, reverse in zip((up, down), directions))


def render(text, witness, paths):
    assert len(text) == len(witness)
    for track, path in enumerate(paths):
        subset = tuple((index, glyph) for lane, index, glyph in witness if lane == track)
        positions = [path.index(site) for site in subset]
        assert positions == sorted(set(positions))
    slots, symbols = tuple(item[0] for item in witness), tuple(item[2] for item in witness)
    assert matches(symbols, tracks(text, slots))
    forward = dict(zip(zip(slots, text), symbols))
    assert tuple(forward[slot, letter] for slot, letter in zip(slots, text)) == symbols


def brute(text, up, down):
    positions = tuple(range(len(text)))
    for count in range(max(0, len(text) - len(down)), min(len(text), len(up)) + 1):
        for left_positions in combinations(positions, count):
            right_positions = tuple(index for index in positions if index not in left_positions)
            for left, right in product(combinations(up, count), combinations(down, len(text) - count)):
                compatible = True
                for track, path in ((left_positions, left), (right_positions, right)):
                    for first, last in combinations(range(len(track)), 2):
                        compatible &= (text[track[first]] == text[track[last]]) == (
                            path[first][1] == path[last][1])
                if compatible:
                    return True
    return False


def fixed_orders(text, cells, physical, paths, replay_paths):
    out = {}
    for order, path in paths.items():
        replay_path = replay_paths[order]
        assert path == replay_path
        direct, replayed = [], []
        for subset in combinations(path, len(text)):
            slots = tuple(cells[index][1] for index in subset)
            values = tuple(cells[index][3] for index in subset)
            if chart(slots, text, values) is not None:
                direct.append(subset)
        for omitted in combinations(replay_path, len(replay_path) - len(text)):
            keep = tuple(index for index in replay_path if index not in omitted)
            slots = tuple(physical[index][1] for index in keep)
            values = tuple(physical[index][3] for index in keep)
            if matches(values, tracks(text, slots)):
                replayed.append(keep)
        assert set(direct) == set(replayed)
        out[order] = {"tested": sum(1 for _ in combinations(path, len(text))), "compatible": direct}
    return out


def main():
    panels = load_csv()
    physical, members = physical_panels()
    assert panels == physical
    by_row = physical_row_paths(members)
    previous = json.loads((RESULTS / "row_reset.json").read_text())
    spans = ("HEREIMSAFE", "IAMSAFE", "ILEFTTHEOTHERSBEHIND", "ANDIHAVELOCKEDMYRESEARCH")
    candidate_widths = tuple(map(len, spans))
    candidates = [
        label for label, records in previous["arms"]["four"]["layouts"].items()
        if tuple(record["orientation"]["retained"] for record in records) == candidate_widths
    ]
    assert candidates == ["E4/0,1,2,3/0", "E4/0,1,2,3/1"]
    row_grades = {}
    selected_layouts = {}
    for label in candidates:
        name, row_list, frame = label.split("/")
        rows = list(map(int, row_list.split(",")))
        skip = int(frame)
        active = set(DIRECTIONS)
        outcome = {}
        for index in sorted(range(len(spans)), key=lambda index: -len(spans[index])):
            if not active:
                break
            row, span = rows[index], spans[index]
            frame_skip = skip if row == 0 else 0
            key = f"{name}/{row}/{frame_skip}"
            if key not in row_grades:
                path = [index for index, cell in enumerate(panels[name]) if cell[0] == row][frame_skip:]
                tracks_csv = [tuple((index, panels[name][index][3]) for index in path
                                    if panels[name][index][1] == lane) for lane in LANES]
                readback = by_row[name]["canonical"][row][frame_skip:]
                tracks_json = [tuple((index, physical[name][index][3]) for index in readback
                                     if physical[name][index][1] == lane) for lane in LANES]
                assert tracks_csv == tracks_json
                matches_by_direction, distinct_masks, join_capped = independent_join(span, *tracks_json)
                grades = {}
                for directions in DIRECTIONS:
                    ordered = orient(*tracks_csv, directions)
                    witness, visits, capped = forward_search(span, *ordered)
                    other = matches_by_direction.get(directions)
                    if witness is not None:
                        render(span, witness, ordered)
                    if other is not None:
                        render(span, other, ordered)
                    if not capped and not join_capped:
                        assert (witness is None) == (other is None)
                    status = "UNKNOWN" if capped or join_capped else "SAT" if witness else "UNSAT"
                    code = "".join("R" if reverse else "F" for reverse in directions)
                    grades[code] = {"status": status, "visits": visits, "witness": witness,
                                    "replay_witness": other, "dfs_cap": capped}
                row_record = {"text": span, "direction_grades": grades,
                              "independent_masks": distinct_masks, "join_cap": join_capped}
                if index == len(spans) - 1:
                    replay_paths = {name: list(paths[row][frame_skip:]) for name, paths in by_row[name].items()}
                    alternate = [site for site, _ in tracks_csv[0]] + [
                        site for site, _ in reversed(tracks_csv[1])]
                    row_record["fixed_orders"] = fixed_orders(
                        span, panels[name], physical[name],
                        {"canonical": path, "W190": alternate}, replay_paths)
                row_grades[key] = row_record
            # A cap cannot exclude a layout. A later exact conflict can still decide it.
            statuses = row_grades[key]["direction_grades"]
            for directions in tuple(sorted(active)):
                code = "".join("R" if reverse else "F" for reverse in directions)
                state = statuses[code]["status"]
                outcome.setdefault(code, []).append([key, state])
                if state == "UNSAT":
                    active.remove(directions)
        selected_layouts[label] = outcome
    rng = random.Random(TINY_SEED)
    tiny = [("ABACDC", (7, 8, 7), (9, 10, 9), True),
            ("AACCBD", (7, 8, 7), (9, 10, 9), False),
            ("ABACDC", (7, 11, 8, 7), (9, 10, 9), True)]
    for _ in range(TINY_DRAWS):
        left, right = (tuple(rng.randrange(4) for _ in range(rng.randint(1, 4))) for _ in LANES)
        text = "".join(rng.choice("ABCD") for _ in range(rng.randint(1, min(7, len(left) + len(right)))))
        tiny.append((text, left, right, None))
    for text, first, second, expected in tiny:
        up, down = tuple(enumerate(first)), tuple(enumerate(second, start=len(first)))
        joined, _, join_cap = independent_join(text, up, down)
        assert not join_cap
        if expected is not None:
            assert ((False, False) in joined) == expected
        for directions in DIRECTIONS:
            paths = orient(up, down, directions)
            direct, _, cap = forward_search(text, *paths)
            assert not cap
            assert (direct is not None) == (directions in joined) == brute(text, *paths)
            if direct:
                render(text, direct, paths)
                render(text, joined[directions], paths)
    result = {"row_grades": row_grades, "layouts": selected_layouts, "tiny_checks": len(tiny)}
    write_receipt("interleave.json", result)
    print({"rows": {key: (record["independent_masks"], {
        order: (grade["status"], grade["visits"])
        for order, grade in record["direction_grades"].items()})
                    for key, record in row_grades.items()}, "tiny": len(tiny)})


if __name__ == "__main__":
    main()
