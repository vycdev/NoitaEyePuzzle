"""Measure what exact synthetic copy maps force about Separator16 cycle order."""

from collections import Counter, defaultdict
from itertools import permutations
from random import Random

from ft1578_runtime import ROOT, environment, read, verify
from ic1943_inputs import N, OUT, WORK, begin, check_clock, checkpoint, cpu, load_packet


def compose(a, b):
    return tuple(a[x] for x in b)


def invert(p):
    q = [None] * len(p)
    for i, x in enumerate(p):
        q[x] = i
    return tuple(q)


def state_words(plain, rows):
    steps = [tuple((x + 1) % N for x in row) for row in rows]
    paths = []
    for body in plain:
        path = [tuple(range(N))]
        for x in body:
            path.append(compose(path[-1], steps[x]))
        paths.append(path)
    return paths


def cycles(word):
    unseen = set(range(len(word)))
    lengths = []
    while unseen:
        x = min(unseen)
        size = 0
        while x in unseen:
            unseen.remove(x)
            size += 1
            x = word[x]
        lengths.append(size)
    return dict(sorted(Counter(lengths).items()))


def shift_in(word, frame):
    """Return the power of the advance circle in this frame, or None."""
    shift = frame.index(word[frame[0]])
    return shift if all(word[x] == frame[(k + shift) % N] for k, x in enumerate(frame)) else None


def word_label(shift):
    if shift == 0:
        return "identity"
    return "space-move word" if shift is None else f"rotation {shift} mod 83"


def classify(plain, key, cipher, windows, geometry):
    paths = state_words(plain, key["rows"])
    reset, sites = key["reset"], key["sites"]
    labels = {}
    classes, representatives = [], []
    for body, path in enumerate(paths):
        class_path = []
        for t, p in enumerate(path):
            if t < len(plain[body]):
                assert reset[p[sites[plain[body][t]]]] == cipher[body][t]
            anchor = p.index(0)
            cycle = p[anchor:] + p[:anchor]
            if cycle not in labels:
                labels[cycle] = len(representatives)
                representatives.append((body, t))
            class_path.append(labels[cycle])
        classes.append(class_path)

    representatives_words = [paths[i][t] for i, t in representatives]
    skeleton, anatomy = [], []
    for index, ((i, s, j, t, width), source) in enumerate(zip(windows, geometry, strict=True)):
        left, right = paths[i][s], paths[j][t]
        word = compose(right, invert(left))
        # Verify the whole action map across the copied text, not just observed cards.
        for k in range(width + 1):
            assert compose(word, paths[i][s + k]) == paths[j][t + k]
        identity = all(x == y for x, y in enumerate(word))
        anchors = {c: d for c, frame in enumerate(representatives_words)
                   if (d := shift_in(word, frame))} if not identity else {}
        transports = {(classes[i][s + k], classes[j][t + k]) for k in range(width + 1)}
        common = paths[i][source["common_plain_clock"]]
        assert common == paths[j][source["common_plain_clock"]]
        bideck = compose(reset, compose(word, invert(reset)))
        assert all(bideck[g] == h for g, h in zip(cipher[i][s:s + width], cipher[j][t:t + width], strict=True))
        report = dict(index=index + 1, **source, reset_class=word_label(shift_in(word, paths[0][0])),
                      shared_prefix_class=word_label(shift_in(word, common)),
                      entry_class=word_label(shift_in(word, left)),
                      word_support=sum(x != y for x, y in enumerate(word)), cycle_shape=cycles(word),
                      rotation_frames=[dict(state=representatives[c], stride=d) for c, d in sorted(anchors.items())],
                      state_class_pairs=len(transports))
        skeleton.append((identity, anchors, transports))
        anatomy.append(report)
    # Only the classifications go into propagation. Keep the real order for audit.
    orders = [compose(reset, p) for p in representatives_words]
    return skeleton, representatives, orders, anatomy


def relative_components(relations, n):
    """Close modular distance equations and reject collisions within each component."""
    edges = [[] for _ in range(n)]
    for g, h, stride in relations:
        edges[g].append((h, stride))
        edges[h].append((g, -stride))
    offsets = [None] * n
    groups = []
    for g in range(n):
        if offsets[g] is not None:
            continue
        offsets[g] = 0
        stack = [g]
        group = {}
        while stack:
            u = stack.pop()
            if offsets[u] in group.values():
                return None
            group[u] = offsets[u]
            for v, delta in edges[u]:
                offset = (offsets[u] + delta) % n
                if offsets[v] is None:
                    offsets[v] = offset
                    stack.append(v)
                elif offsets[v] != offset:
                    return None
        groups.append(group)
    return groups


def order_blocks(groups, n):
    """Find a stride in which every connected component fills one interval."""
    by_offset = [{d: g for g, d in group.items()} for group in groups]
    for stride in range(1, n):
        blocks = []
        for at in by_offset:
            starts = [d for d in at if (d - stride) % n not in at]
            if len(at) == n:
                starts = [0]
            if len(starts) != 1:
                break
            blocks.append([at[(starts[0] + k * stride) % n] for k in range(len(at))])
        else:
            return blocks, stride
    return None


def forced_at_distance(blocks, stride, n, target):
    """Intersect the directed links over all cyclic arrangements of these blocks."""
    distance = (target * pow(stride, -1, n)) % n
    if distance == 1:
        adjacent = {(g, h) for block in blocks for g, h in zip(block, block[1:])}
        if len(blocks) <= 2:
            adjacent.update((block[-1], blocks[(i + 1) % len(blocks)][0]) for i, block in enumerate(blocks))
        return adjacent

    # A different block can follow any subset of the intervening blocks. The
    # bitset represents all possible total lengths of such a subset.
    result = set()
    for i, origin in enumerate(blocks):
        for offset, g in enumerate(origin):
            at = offset + distance
            if at < len(origin) or at >= n:
                result.add((g, origin[at % n]))
                continue
            possible = set()
            remaining = at - len(origin)
            for j, destination in enumerate(blocks):
                if i == j:
                    continue
                sums = 1
                for k, gap in enumerate(blocks):
                    if k not in (i, j):
                        sums |= sums << len(gap)
                for step, h in enumerate(destination[:remaining + 1]):
                    if sums & (1 << (remaining - step)):
                        possible.add(h)
                if len(possible) > 1:
                    break
            assert possible
            if len(possible) == 1:
                result.add((g, possible.pop()))
    return result


def close_relations(relations, n):
    groups = relative_components(relations, n)
    if groups is None:
        return None, False
    closure = {(a, b, (db - da) % n) for group in groups for a, da in group.items()
               for b, db in group.items() if a != b}
    packing = order_blocks(groups, n)
    if packing is not None:
        blocks, stride = packing
        targets = {1, *(d for _, _, d in relations)}
        for d in targets:
            closure.update((a, b, d) for a, b in forced_at_distance(blocks, stride, n, d))
    return closure, packing is not None


def toy_checks():
    rng = Random(1943)
    checked = 0
    for n in (5, 7):
        orders = [(0, *tail) for tail in permutations(range(1, n))]
        for _ in range(40):
            order = rng.choice(orders)
            deltas = (rng.randrange(1, n),) if checked % 2 else (1, 2)
            rel = {(order[k], order[(k + stride) % n], stride)
                   for k, stride in ((rng.randrange(n), rng.choice(deltas)) for _ in range(rng.randrange(n)))}
            proper = [(p, invert(p)) for p in orders]
            legal = [p for p, inv in proper if all(p[(inv[a] + d) % n] == b for a, b, d in rel)]
            closure, exact = close_relations(rel, n)
            assert legal and closure is not None
            true_links = set.intersection(*[{(p[k], p[(k + 1) % n], 1) for k in range(n)} for p in legal])
            links = {r for r in closure if r[-1] == 1}
            assert links <= true_links and (not exact or links == true_links)
            checked += 1
    assert close_relations({(0, 1, 1), (1, 0, 1)}, N)[0] is None
    assert close_relations({(0, 1, 1), (0, 2, 1)}, N)[0] is None
    for d in (1, 2, 82):
        closed, exact = close_relations({(g, (g + d) % N, d) for g in range(N)}, N)
        assert exact and sum(delta == 1 for _, _, delta in closed) == N
    return dict(exhaustive_small_cases=checked, impossible_cycles=2, full_order_controls=3)


def support(relations):
    counts = Counter(d for _, _, d in relations)
    return dict(adjacent=counts[1], best_stride=max(counts.values(), default=0))


def propagate(cipher, windows, skeleton, representatives, deadline, audit_orders=None):
    atoms, transport = defaultdict(set), defaultdict(list)
    details = []
    for (i, s, j, t, width), (identity, anchors, maps) in zip(windows, skeleton, strict=True):
        pairs = set(zip(cipher[i][s:s + width], cipher[j][t:t + width], strict=True))
        bijective = len(pairs) == len({a for a, _ in pairs}) == len({b for _, b in pairs})
        valid = bijective and (not identity or all(a == b for a, b in pairs))
        candidate = dict(adjacent=0, best_stride=0)
        broken_anchors = 0
        if valid and not identity:
            fwd = dict(pairs)
            rev = {b: a for a, b in pairs}
            for frame, d in anchors.items():
                relations = {(a, b, d) for a, b in pairs}
                closed, _ = close_relations(relations, N)
                if closed is None:
                    broken_anchors += 1
                    continue
                local = support(closed)
                candidate = {k: max(local[k], v) for k, v in candidate.items()}
                atoms[frame].update(relations)
            for a, b in sorted(maps):
                transport[a].append((b, fwd))
                transport[b].append((a, rev))
        details.append(dict(glyph_pairs=len(pairs), bijective=bijective, passes_identity_or_map=valid,
                            rejected_rotation_frames=broken_anchors, single_window=candidate))

    closure, exact, seen = {}, {}, set()
    while batch := {c for c, r in atoms.items() if (c, len(r)) not in seen}:
        check_clock(deadline)
        for c in sorted(batch):
            seen.add((c, len(atoms[c])))
            closed, exact[c] = close_relations(atoms[c], N)
            closure[c] = closed
            if closed is None:
                continue
            for destination, mapping in transport[c]:
                derived = {(mapping[a], mapping[b], d) for a, b, d in closed if a in mapping and b in mapping}
                atoms[destination].update(derived)

    if audit_orders is not None:
        for c, relations in closure.items():
            order = audit_orders[c]
            inv = invert(order)
            assert relations is not None
            assert all(order[(inv[a] + d) % N] == b for a, b, d in relations)
        assert all(row["passes_identity_or_map"] and row["rejected_rotation_frames"] == 0 for row in details)
    states = [dict(state=representatives[c], **support(r), exact_block_completions=exact[c])
              for c, r in sorted(closure.items()) if r]
    maxima = {k: max((row[k] for row in states), default=0) for k in ("adjacent", "best_stride")}
    local = {k: max(row["single_window"][k] for row in details) for k in maxima}
    return dict(maximum=maxima, single_window_maximum=local, active_states=states,
                contradictory_states=[representatives[c] for c, r in sorted(closure.items()) if r is None],
                nonbijective_windows=sum(not row["bijective"] for row in details), windows=details)


def pilot():
    started = cpu()
    deadline = begin("STAGE1", 3000)
    tests = toy_checks()
    stage = read(OUT / "STAGE0.json")
    cases = {}
    for tag, geometry in stage["opened_geometry"].items():
        check_clock(deadline)
        deck = stage["decks"][tag]
        assert not tag.startswith("T")
        truth = read(ROOT / verify(deck["answer"])["path"])
        windows = deck["windows"]
        variants = {k: load_packet(spec) for k, spec in deck["packets"].items()}
        n3 = read(ROOT / verify(deck["n3"])["path"])
        assert n3["ciphertext"] == deck["packets"]["plant"]
        skeleton, representatives, orders, anatomy = classify(truth["plaintext"], truth["keys"]["plant"],
                                                              variants["plant"], windows, geometry)
        _, _, _, null_anatomy = classify(truth["plaintext"], truth["keys"]["n1"], variants["n1"], windows, geometry)
        results = {}
        for kind, cipher in {**variants, "n3": variants["plant"]}.items():
            results[kind] = propagate(cipher, n3["windows"] if kind == "n3" else windows,
                                      skeleton, representatives, deadline, orders if kind == "plant" else None)
        n3_accidental_exact_windows = sum(truth["plaintext"][i][s:s + w] == truth["plaintext"][j][t:t + w]
                                          for i, s, j, t, w in n3["windows"])
        assert n3_accidental_exact_windows == 0
        plant_links = results["plant"]["maximum"]["adjacent"]
        null = results["n1"]
        null_links = max(null["maximum"]["adjacent"], null["single_window_maximum"]["adjacent"])
        cases[tag] = dict(state_classes=len(representatives), plant_links=plant_links, n1_links=null_links,
                          gate_pass=plant_links >= 60 and null_links <= 15, anatomy=anatomy,
                          l1249_own_word_anatomy=null_anatomy, results=results,
                          n3_accidental_exact_windows=n3_accidental_exact_windows)

    original_pass = all(cases[tag]["gate_pass"] for tag in ("D1", "D2"))
    shifted_pass = all(tag in cases and cases[tag]["gate_pass"] for tag in ("D1s", "D2s"))
    checkpoint("STAGE1", status="PASS" if original_pass else "STOP_LINK_GATE",
               cpu_seconds=round(cpu() - started, 6), cases=cases, implementation_checks=tests,
               original_gate_pass=original_pass, shifted_diagnostic_pass=shifted_pass,
               gate="At least 60 directed consecutive links in one physical order on both original decks, with at most 15 on each L1249 comparison. Also report the best decimated stride.",
               method="Use planted relative words to label rotation powers and identify which clocks share a circle. Impose only observed glyph pairs, then close exact modular constraints and transport them through copies. Compare nulls under identical Separator16 hypotheses. Report own L1249 word classes separately.")


if __name__ == "__main__":
    environment(WORK / "tmp")
    pilot()
