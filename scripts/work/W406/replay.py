"""Rebuild W406 carriers and checks without the corpus triangle implementation."""

import csv
import hashlib
import json
import re
from itertools import combinations, groupby, product, zip_longest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RECEIPTS = ROOT / "results/work/W406"
ORDER = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
EAST = ORDER[::2]
BASE5 = tuple("".join(digits) for digits in product("01234", repeat=3))


def quote_bytes():
    source = (ROOT / "notes/gather/GATHER_2248.md").read_bytes()
    pattern = rb'(?m)^\| F2248-3 \|[^\n]+decode as "([^\n]+)" and calls it '
    matches = re.findall(pattern, source)
    quote, = matches
    return quote


def pack_rows(rows):
    values = []
    for upper, lower in zip(rows[::2], rows[1::2]):
        for column in range(0, max(len(upper), len(lower)), 3):
            top = upper[column:column + 3]
            bottom = lower[column:column + 3]
            for digits in (top[:2] + bottom[:1], bottom[1:][::-1] + top[2:]):
                if digits:
                    assert len(digits) == 3
                    values.append(int(digits, 5))
    assert 3 * len(values) == sum(map(len, rows))
    return values


def source_data():
    stored = json.loads((ROOT / "data/derived/messages.json").read_bytes())["messages"]
    physical = {}
    for name in ORDER:
        *rows, end = stored[name]["rendered_stream"].split("5")
        assert end == "" and len(rows) % 2 == 0
        physical[name] = rows
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="ascii") as stream:
        records = csv.reader(stream)
        assert next(records) == ["message", "index", "row_pair", "type", "digits_base5", "value"]
        wire = {}
        for name, records_for_panel in groupby(records, lambda row: row[0]):
            assert name not in wire
            wire[name] = []
            for index, (_, offset, _, _, digits, value) in enumerate(records_for_panel):
                number = int(value)
                assert index == int(offset) and digits == BASE5[number]
                wire[name].append(number)
    assert tuple(wire) == ORDER
    assert all(wire[name] == pack_rows(physical[name]) for name in ORDER)
    return physical, wire


def render_menu(wire, translation=32):
    carriers = {}
    for name, numbers in wire.items():
        raw = "".join(chr(number + translation) for number in numbers).encode("latin-1")
        carriers[name + "/raw"] = raw
        carriers[name + "/body"] = raw[1:]
    return carriers


def direction_vectors(wire):
    panels = {}
    for name, values in wire.items():
        digits = [BASE5[value] for value in values]
        scopes = {"raw": "".join(digits), "frame": digits[0], "body": "".join(digits[1:])}
        panels[name] = {
            scope: [stream.count(d) for d in "01234"] for scope, stream in scopes.items()
        }
    return panels


def replays(physical, wire):
    yield "offset_31", render_menu(wire, 31), wire

    e1 = physical["east1"]
    new_pupil = str((int(e1[0][0]) + 1) % 5)
    rows = [new_pupil + e1[0][1:], *e1[1:]]
    framed = {**wire, "east1": pack_rows(rows)}
    yield "east1_frame_pupil", render_menu(framed), framed

    transposed = {**wire, "east1": pack_rows([*e1[:2], e1[3], e1[2], *e1[4:]])}
    yield "east1_rows_3_4", render_menu(transposed), transposed

    for a, b in combinations("01234", 2):
        labels = str.maketrans(a + b, b + a)
        relabel = [int(digits.translate(labels), 5) for digits in BASE5]
        mutated = {name: [relabel[v] for v in values] for name, values in wire.items()}
        yield f"directions_{a}_{b}", render_menu(mutated), mutated


def longest_shared_windows(quote, carrier):
    """Intersect the dictionaries of exact windows at each length, largest first."""
    for size in range(min(len(quote), len(carrier)), 0, -1):
        windows = {}
        for c in range(len(carrier) - size + 1):
            windows.setdefault(carrier[c:c + size], []).append(c)
        starts = [
            [q, c]
            for q in range(len(quote) - size + 1)
            for c in windows.get(quote[q:q + size], ())
        ]
        if starts:
            return {"length": size, "starts_quote_carrier": starts}
    return {"length": 0, "starts_quote_carrier": []}


def deletion_paths(longer, shorter):
    """Generate exact deletion witnesses from the reachable subsequence states."""
    budget = len(longer) - len(shorter)
    if budget < 0:
        return []
    paths = {(0, ())}
    for index, byte in enumerate(longer):
        next_paths = set()
        for matched, deleted in paths:
            if matched < len(shorter) and byte == shorter[matched]:
                next_paths.add((matched + 1, deleted))
            if len(deleted) < budget:
                next_paths.add((matched, (*deleted, index)))
        paths = next_paths
    return sorted(deleted for matched, deleted in paths if matched == len(shorter))


def replay_discrepancies(quote, carrier):
    first = None
    for i, (q, c) in enumerate(zip_longest(quote, carrier)):
        if q != c:
            first = {"offset": i, "quote": None if q is None else chr(q),
                     "carrier": None if c is None else chr(c)}
            break
    single = []
    if abs(len(quote) - len(carrier)) == 1:
        longer, shorter = sorted((quote, carrier), key=len, reverse=True)
        side = "quote" if len(quote) > len(carrier) else "carrier"
        single = [{"side": side, "offset": i, "byte": chr(longer[i])}
                  for i, in deletion_paths(longer, shorter)]
    return {
        "length": len(carrier),
        "first_left_aligned_discrepancy": first,
        "longest_exact_span": longest_shared_windows(quote, carrier),
        "exact_single_deletion_witnesses": single,
    }


def verify_primary(quote, physical, wire, canonical, controls, primary):
    assert quote.hex() == primary["quote"]["hex"]
    assert hashlib.sha256(quote).hexdigest() == primary["quote"]["sha256"]
    assert [k for k, s in canonical.items() if s == quote] == primary["canonical"]["exact_matches"]
    assert {k: replay_discrepancies(quote, s) for k, s in canonical.items()} == (
        primary["canonical"]["diagnostics"]
    )
    assert {k: hashlib.sha256(s).hexdigest() for k, s in canonical.items()} == (
        primary["canonical"]["carrier_sha256"]
    )
    baseline = direction_vectors(wire)
    for name in ORDER:
        digit_stream = "".join(physical[name])
        assert baseline[name]["raw"] == [digit_stream.count(d) for d in "01234"]
        assert baseline[name] == primary["census"]["panels"][name]["json"]
        assert baseline[name] == primary["census"]["panels"][name]["csv"]
    no_change = {
        scope: [sum(baseline[name][scope][i] for name in EAST) for i in range(5)]
        for scope in ("raw", "frame", "body")
    }
    assert no_change == primary["census"]["east_totals"]
    sizes = [sum(baseline[name]["raw"]) for name in EAST]
    assert sizes == primary["census"]["actual_east_sizes"]
    assert primary["census"]["raw_agrees"] == (
        sizes == primary["census"]["reported_sizes"]
        and no_change["raw"] == primary["census"]["reported_raw"]
    )

    for setting, (carriers, digits) in controls.items():
        observed = primary["controls"][setting]
        vectors = direction_vectors(digits)
        assert {k: hashlib.sha256(s).hexdigest() for k, s in carriers.items()} == (
            observed["carrier_sha256"]
        )
        assert [k for k, s in carriers.items() if s != canonical[k]] == observed["changed_carriers"]
        assert [k for k, s in carriers.items() if s == quote] == observed["quote_exact_matches"]
        for scope in ("raw", "frame", "body"):
            total = [sum(vectors[name][scope][i] for name in EAST) for i in range(5)]
            changed = [name for name in EAST if vectors[name][scope] != baseline[name][scope]]
            assert total == observed["east_totals"][scope]
            assert (total != no_change[scope]) == observed["east_scope_changed"][scope]
            assert changed == observed["east_panels_changed"][scope]
    assert len(controls) == len(primary["controls"]) == 13
