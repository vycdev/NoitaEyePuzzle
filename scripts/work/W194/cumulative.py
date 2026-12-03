"""Test literal table preservation under a supplied modulo-83 accumulator."""

from itertools import accumulate, product
import random
import time

from replay import independent_menu, replay, same
from screen import LENGTHS, MENU, flank_indices, no_doubles, run_menu, save, utc


FIELD_SUMS = tuple(product((False, True), repeat=2))


def background(length, rng, previous=None):
    row = []
    for _ in range(length):
        labels = [x for x in range(1, 83) if x != previous]
        previous = rng.choice(labels)
        row.append(previous)
    return tuple(row)


def alternative(word, before, after, equal_sum, rng):
    target = sum(word) % 83
    while True:
        candidate = tuple(rng.randrange(1, 83) for _ in word)
        if any(x == y for x, y in zip(word, candidate)):
            continue
        if no_doubles((before, *candidate, after)) and (sum(candidate) % 83 == target) == equal_sum:
            return candidate


def schedules(case, rng):
    counts = ((2, 2, 2), (3, 2, 1), (4, 1, 1))[case % 3]
    train = [corner for corner, count in enumerate(counts) for _ in range(count)]
    heldout = list(((3, 0, 1), (3, 3, 2), (3, 1, 1))[(case // 3) % 3])
    rng.shuffle(train)
    rng.shuffle(heldout)
    flip_left = rng.randrange(2)
    flip_right = rng.randrange(2)
    return [((corner >> 1) ^ flip_left, (corner & 1) ^ flip_right)
            for corner in (*train, *heldout)]


def render(case):
    rng = random.Random(f"W194|cumulative|{case}")
    layout = rng.choice(MENU)
    a, w, c, v = layout
    form = background(33, rng)
    tails = [background(length - len(form), rng, form[-1]) for length in LENGTHS]
    roles = schedules(case, rng)
    left = form[a:a + w]
    right = form[c:c + v]
    left_choices = {equal: alternative(left, form[a - 1], form[a + w], equal, rng) for equal in (False, True)}
    right_choices = {equal: alternative(right, form[c - 1], form[c + v], equal, rng) for equal in (False, True)}
    matrices = []
    for equal_left, equal_right in FIELD_SUMS:
        arm_left, arm_right = left_choices[equal_left], right_choices[equal_right]
        source = tuple(
            (*form[:a], *(arm_left if l else left), *form[a + w:c], *(arm_right if r else right),
             *form[c + v:], *tail)
            for (l, r), tail in zip(roles, tails)
        )
        output = tuple(tuple(value % 83 for value in accumulate(row)) for row in source)
        shift_a = (sum(arm_left) - sum(left)) % 83
        shift_b = (sum(arm_right) - sum(right)) % 83
        matrices.append(((equal_left, equal_right), source, output, shift_a, shift_b))
    return layout, roles, matrices


def audit_delimiters(source, output, layout, roles, shift_a, shift_b):
    indices = flank_indices(layout)
    train_cell_values = {role: row for role, row in zip(roles, output)}
    assert len(train_cell_values) == 4
    representative = train_cell_values[0, 0]
    for panel, (row, encoded) in enumerate(zip(source, output)):
        assert no_doubles(row) and no_doubles(encoded)
        decoded = tuple((right - left) % 83 for left, right in zip((0, *encoded), encoded))
        assert decoded == row
        a, b = roles[panel]
        actual = tuple((encoded[p] - representative[p]) % 83 for p in indices)
        predicted = (0, a * shift_a, a * shift_a, (a * shift_a + b * shift_b) % 83)
        assert actual == predicted


def main():
    started = utc()
    t = time.perf_counter()
    cpu = time.process_time()
    menu = independent_menu()
    rows = []
    for case in range(24):
        layout, roles, arms = render(case)
        for equal, source, output, shift_a, shift_b in arms:
            audit_delimiters(source, output, layout, roles, shift_a, shift_b)
            plain = run_menu(source)
            cipher = run_menu(output)
            planted_layout = run_menu(output, (layout,))
            same(replay(source, menu), plain)
            same(replay(output, menu), cipher)
            assert plain["pass"]
            assert planted_layout["pass"] == all(equal)
            rows.append({"case": case, "equal_sums": equal, "layout": layout, "roles": roles,
                         "left_delta": shift_a, "right_delta": shift_b,
                         "source_selected": plain["selected"]["layout"],
                         "cipher_selected": None if cipher["selected"] is None else cipher["selected"]["layout"],
                         "cipher_menu_pass": cipher["pass"], "cipher_true_layout_pass": planted_layout["pass"]})
    result = {"menu_count": len(MENU), "rows": rows,
              "roundtripped_glyphs": len(rows) * sum(LENGTHS),
              "run": {"start": started, "end": utc(), "seconds": time.perf_counter() - t,
                      "cpu_seconds": time.process_time() - cpu}}
    save("cumulative", result)
    print({"cipher_passes": {str(e): sum(r["cipher_menu_pass"] for r in rows if r["equal_sums"] == e)
                             for e in FIELD_SUMS},
           "replayed_body_values": result["roundtripped_glyphs"], "run": result["run"]})


if __name__ == "__main__":
    main()
