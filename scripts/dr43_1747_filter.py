"""Choose suspect rows from puzzle inputs, then filter entire legal row sets."""
from collections import Counter
import ctypes
from functools import cache
from itertools import chain
from pathlib import Path
from time import process_time

import dr43_1747_runtime as rt
from fm1577_common import decrypt, encrypt, legal

LADDER = (2, 3, 4, 5, 6)
CPU_PER_RUNG = 210
AWAKE_PER_RUNG = 255


def minimum_cover(masks, preference):
    """A fixed-row reset contradiction can disappear only if its scope is reopened."""
    if 0 in masks:
        return None
    minimal = []
    for mask in sorted(masks, key=lambda m: (m.bit_count(), m)):
        if not any(mask & small == small for small in minimal):
            minimal.append(mask)
    covered = {x: sum(1 << i for i, mask in enumerate(minimal) if mask & (1 << x))
               for x in preference}

    @cache
    def search(todo, left):
        if not todo:
            return []
        if not left:
            return None
        pivot = minimal[(todo & -todo).bit_length()-1]
        for x in preference:
            if pivot & (1 << x):
                suffix = search(todo & ~covered[x], left-1)
                if suffix is not None:
                    return [x, *suffix]
        return None

    for k in range(max(LADDER)+1):
        solution = search((1 << len(minimal))-1, k)
        if solution is not None:
            return solution
    return None


def signature(row):
    n = len(row)
    push = [row.index(src) for src in range(n)]
    edits = [(src, dst) for src, dst in enumerate(push) if src != dst]
    value = 0
    for src, dst in edits + [(127, 127)]*(4-len(edits)):
        value = (value << 14) | (src << 7) | dst
    return value


def pull(n, value):
    row = list(range(n))
    for shift in (42, 28, 14, 0):
        src, dst = (value >> (shift+7)) & 127, (value >> shift) & 127
        if src != 127:
            row[dst] = src
    return row


def suspect_order(packet, incumbent):
    """Interleave prefix contradiction coverage, rare rows and hidden block routes."""
    n, rows, sites = packet["n"], incumbent["T"], packet["sites"]
    variable = set(range(1, packet["a"])) - set(dict(packet["moves"]))
    readers = {loc: x for x, loc in enumerate(sites)}
    pulls = [[(i+1) % n for i in row] for row in rows]
    support, hidden, blocked = Counter(), Counter(), Counter()
    # Each conflict can be resolved only if a letter on at least one disagreeing
    # incumbent path is reopened. The reset deck is shared, including across messages.
    footprints = []
    for crib, cipher in zip(packet["crib"], packet["ciphertext"], strict=True):
        cut = next((i for i, value in enumerate(crib) if value is None), len(crib))
        support.update(crib[:max(0, cut-1)])
        labels = list(crib[:cut])
        locations = list(range(n))
        source_masks = [0]*n
        for x, glyph in zip(labels, cipher[:cut], strict=True):
            site = sites[x]
            footprints.append((glyph, locations[site], source_masks[site]))
            locations = [locations[s] for s in pulls[x]]
            source_masks = [source_masks[s] | (1 << x) for s in pulls[x]]
        deck = [incumbent["q"][loc] for loc in locations]
        for glyph in cipher[cut:]:
            position = deck.index(glyph)
            x = readers.get(position)
            if x is None:
                for d, acted in enumerate(reversed(labels[-16:])):
                    # A legal move with sparse support may change this blocked path.
                    fallback = (position + 1) % n
                    origin = pulls[acted][position]
                    blocked[acted] += (16-d) * (2 if origin != fallback else 1)
                    position = origin
                break
            hidden[x] += 1
            labels.append(x)
            deck = [deck[s] for s in pulls[x]]
    by_glyph, by_origin = {}, {}
    conflicts = Counter()
    for glyph, origin, mask in footprints:
        for observations, key, value in ((by_glyph, glyph, origin), (by_origin, origin, glyph)):
            earlier = observations.setdefault(key, {})
            for other, masks in earlier.items():
                if other != value:
                    for old, multiplicity in masks.items():
                        conflicts[old | mask] += multiplicity
            earlier.setdefault(value, Counter())[mask] += 1
    variable_bits = sum(1 << x for x in variable)
    possible_conflicts = Counter()
    for mask, count in conflicts.items():
        possible_conflicts[mask & variable_bits] += count
    rare = sorted(variable, key=lambda x: (support[x], not hidden[x], -blocked[x], -hidden[x], x))
    routes = sorted(variable, key=lambda x: (-blocked[x], support[x], -hidden[x], x))
    order = []
    for pick in ("rare", "conflict", "rare", "routes", "conflict", "rare"):
        candidates = variable - set(order)
        if not candidates:
            break
        if pick == "conflict":
            covered = sum(1 << x for x in order)
            weights = Counter()
            for mask, count in possible_conflicts.items():
                if not mask or mask & covered:
                    continue
                # A shorter disagreeing path has fewer alternative blame assignments.
                weight = count * (128 // mask.bit_count())
                for x in candidates:
                    if mask & (1 << x):
                        weights[x] += weight
            chosen = min(candidates, key=lambda x: (-weights[x], support[x], -blocked[x], x))
        else:
            chosen = next(x for x in (rare if pick == "rare" else routes) if x in candidates)
        order.append(chosen)
    preference = order + [x for x in rare if x not in order]
    cover = minimum_cover(possible_conflicts, preference)
    if cover is not None:
        order = sorted(cover, key=preference.index) + [x for x in preference if x not in cover]
        order = order[:max(LADDER)]
    return order, dict(supplied_support=dict(support), hidden_replay=dict(hidden),
                       blocked_route_weight=dict(blocked), reset_path_conflicts=sum(conflicts.values()),
                       irreparable_fixed_path_conflicts=possible_conflicts[0],
                       minimum_reset_conflict_cover_through_six=cover)


def save_model(path, packet, incumbent, opened, mode):
    n, a, sites = (packet[field] for field in ("n", "a", "sites"))
    names, moves = packet["names"], dict(packet["moves"])
    rows, q = incumbent["T"], incumbent["q"]
    assert 4 <= n <= 83 and a == len(sites) == len(set(sites)) and len(rows) == a
    assert sorted(q) == list(range(n))
    assert len(opened) == len(set(opened)) and not set(opened) & (moves.keys() | {0})
    assert all(legal(row, x, sites, "L1249", n) for x, row in enumerate(rows))
    assert all(rows[x] == row for x, row in moves.items())
    with path.open("w") as stream:
        def line(values):
            print(*values, file=stream)
        line((n, a, len(packet["crib"]), len(opened), len(names), mode))
        line(sites)
        line(q.index(glyph) for glyph in range(n))
        line(chain.from_iterable((glyph, site) for site, glyph in names))
        line(opened)
        for row in rows:
            line(row)
        for crib, cipher in zip(packet["crib"], packet["ciphertext"], strict=True):
            assert len(crib) == len(cipher)
            line((len(crib),))
            line(chain.from_iterable((glyph, -1 if letter is None else letter)
                                     for letter, glyph in zip(crib, cipher, strict=True)))


def solve(packet, incumbent, opened, base, cpu=CPU_PER_RUNG, awake=AWAKE_PER_RUNG-12, mode=0):
    model = base.with_suffix(".model")
    results = base.with_suffix(".native")
    save_model(model, packet, incumbent, opened, mode)
    entry = ctypes.CDLL(str(rt.NATIVE)).dr43_run
    entry.argtypes = (ctypes.c_char_p, ctypes.c_char_p, ctypes.c_double, ctypes.c_double)
    entry.restype = ctypes.c_int
    started = process_time()
    code = entry(bytes(model), bytes(results), cpu, awake)
    elapsed = process_time()-started
    if code != 0:
        if code == 2:
            return dict(status="CATALOGUE_CAPPED", opened=opened, native_cpu_s=elapsed)
        detail = results.with_name(results.name+".error")
        raise RuntimeError(detail.read_text() if detail.exists() else f"Worker status {code}")
    with results.open() as stream:
        name, *counts = stream.readline().split()
        assert name == "initial"
        output = dict(opened=opened, initial=dict(zip(opened, map(int, counts), strict=True)),
                      native_cpu_s=elapsed)
        for state in (("prefix", "full") if mode == 0 else ("full",)):
            label, status, *values = stream.readline().split()
            assert label == state
            stats = dict(zip(("sweeps", "nodes", "rejects", "arc_tests", "location", "keys"),
                             map(int, values), strict=True))
            domains = {}
            for x in opened:
                actual, count = map(int, stream.readline().split())
                assert actual == x
                spec = rt.pin(results.with_name(f"{results.name}.{state}.{x}"))
                assert spec["bytes"] == count*8
                domains[x] = dict(count=count, rows=spec)
            output[state] = dict(status=status, domains=domains, **stats)
        label, status, *values = stream.readline().split()
        assert label == "finish"
        output.update(status=status, **dict(zip(("nodes", "rejects", "sweeps", "keys"),
                                                map(int, values), strict=True)))
        if mode == 1:
            exact = {}
            for x in opened:
                label, *rows = stream.readline().split()
                assert label == "exact"
                exact[x] = list(map(int, rows))
            output["exact"] = exact
        if status == "REPLAY":
            q = list(map(int, stream.readline().split()))
            rows = [pull(packet["n"], int(s)) for s in stream.readline().split()]
            text = decrypt(packet["ciphertext"], q, rows, packet["sites"])
            assert text is not None and encrypt(text, q, rows, packet["sites"]) == packet["ciphertext"]
            assert all(v is None or v == x for crib, body in zip(packet["crib"], text, strict=True)
                       for v, x in zip(crib, body, strict=True))
            assert all(legal(row, x, packet["sites"], "L1249", packet["n"])
                       for x, row in enumerate(rows))
            assert all(q[i] == g for i, g in packet["names"])
            assert all(rows[x] == row for x, row in packet["moves"])
            key = base.with_suffix(".key.json")
            rt.write(key, dict(q=q, T=rows, plaintext=text))
            output["key"] = rt.pin(key)
        assert not stream.read().strip()
    return output


def member(domain, value):
    if not domain["count"]:
        return False
    pattern = value.to_bytes(8, "little")
    data = rt.at(domain["rows"]).read_bytes()
    i = data.find(pattern)
    while i >= 0 and i % 8:
        i = data.find(pattern, i+1)
    return i >= 0


def run(packet_path, incumbent_path, dest, k, control="plant"):
    packet, incumbent = rt.read(packet_path), rt.read(incumbent_path)
    order, evidence = suspect_order(packet, incumbent)
    opened = order[:int(k)]
    out = Path(dest)
    answer_free = solve(packet, incumbent, opened, out,
                        awake=AWAKE_PER_RUNG-(30 if control == "shuffle" else 12))
    if control == "shuffle":
        cuts = [next((i for i, x in enumerate(line) if x is None), len(line))
                for line in packet["crib"]]
        only = packet | {key: [line[:cut] for line, cut in zip(packet[key], cuts, strict=True)]
                         for key in ("ciphertext", "crib")}
        independent = solve(only, incumbent, opened, out.with_name(out.stem + "-prefix.json"),
                            cpu=20, awake=20, mode=2)
        answer_free["prefix_only_replay"] = independent
        if answer_free.get("prefix", {}).get("status") in ("OPEN", "EMPTY"):
            assert independent["full"]["status"] == answer_free["prefix"]["status"]
            for x, row in answer_free["prefix"]["domains"].items():
                baseline = independent["full"]["domains"][x]
                assert row["count"] == baseline["count"]
                assert row["rows"]["sha256"] == baseline["rows"]["sha256"]
    rt.write(out, answer_free | dict(order=order, choice_evidence=evidence))
