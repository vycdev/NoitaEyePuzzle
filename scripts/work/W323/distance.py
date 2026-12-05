"""Minimum substitutions to aligned or clipped repeated bags, with certificates."""
import itertools
import json
import time
from collections import Counter, defaultdict
from random import Random

from clipped import phase_grid
from screen import ATTEMPT_CAP, RESULTS, ROOT, load_eye, no_doubles, utc, write_json
from verify import annotated_eye_spans, read_physical_bodies

BULK = ROOT / "generated/work_W323"
SEED = "W323|repair|coherent"
DRAWS = 399


def parts_at(word, width, head, full, tail):
    pieces = [word[lo:lo + width] for lo in range(head, head + full * width, width)]
    if head:
        pieces.insert(0, word[:head])
    if tail:
        pieces.append(word[len(word) - tail:])
    return pieces


def optimize(parts, width):
    gains = Counter()
    for part in parts:
        for glyph, copies in Counter(part).items():
            gains.update((glyph, rank) for rank in range(1, copies + 1))
    candidates = sorted(gains, key=lambda copy: (-gains[copy], copy))
    taken = candidates[:width]
    assert len(taken) == width
    bag = Counter(glyph for glyph, _ in taken)
    return sum(gains[item] for item in taken), bag, gains[taken[-1]]


def run_profiles(parts):
    """Independently collect occurrence multiplicities by sorting each piece."""
    profiles = defaultdict(list)
    for part in parts:
        for glyph, run in itertools.groupby(sorted(part)):
            profiles[glyph].append(sum(1 for _ in run))
    return profiles.values(), profiles


def verify_price(parts, width, kept, bag, price):
    profiles, by_glyph = run_profiles(parts)
    assert sum(bag.values()) == width and price >= 1
    assert kept == sum(sum(min(bag[glyph], c) for c in counts)
                       for glyph, counts in by_glyph.items())
    upper = price * width
    for counts in profiles:
        upper += max(sum(min(c, r) for c in counts) - price * r
                     for r in range(max(counts) + 1))
    assert upper == kept


def exact_dp(parts, width):
    profiles, _ = run_profiles(parts)
    best = [0]
    for counts in profiles:
        max_count = min(max(counts), width)
        increments = [sum(min(count, r) for count in counts) for r in range(max_count + 1)]
        updated = [-1] * min(width + 1, len(best) + max_count)
        for size, old in enumerate(best):
            for r in range(min(max_count, width - size) + 1):
                credit = old + increments[r]
                if credit > updated[size + r]:
                    updated[size + r] = credit
        best = updated
    return best[width]


def repair_witness(parts, bag):
    changes = []
    offset = 0
    repaired = []
    for part in parts:
        left = bag.copy()
        changed = []
        output = list(part)
        for i, glyph in enumerate(part):
            if left[glyph] > 0:
                left[glyph] -= 1
            else:
                changed.append(i)
        for i, glyph in zip(changed, sorted(left.elements())):
            changes.append([offset + i, part[i], glyph])
            output[i] = glyph
        repaired.append(output)
        offset += len(part)
    return changes, repaired


def verify_witness(word, placement, bag, expected_edits):
    p, h, k, t = placement
    parts = parts_at(word, p, h, k, t)
    changes, repaired = repair_witness(parts, bag)
    output = list(itertools.chain.from_iterable(repaired))
    direct = [[i, a, b] for i, (a, b) in enumerate(zip(word, output)) if a != b]
    assert len(output) == len(word) and direct == changes and len(direct) == expected_edits
    canonical = sorted(bag.elements())
    full = repaired[1:1 + k] if h else repaired[:k]
    assert len(canonical) == p
    assert all(sorted(piece) == canonical for piece in full)
    for fringe in ([repaired[0]] if h else []) + ([repaired[-1]] if t else []):
        available = iter(canonical)
        assert all(any(obj == glyph for obj in available) for glyph in sorted(fringe))
    return {"phase": placement, "bag": sorted(bag.items()), "changes": changes,
            "no_doubles": no_doubles(output), "reordered": any(piece != full[0] for piece in full)}


def brute_credit(parts, alphabet, width):
    return max(sum(len(piece) - sum((Counter(piece) - Counter(proposed)).values()) for piece in parts)
               for proposed in itertools.combinations_with_replacement(range(alphabet + 1), width))


def tiny_controls():
    totals = {}
    for q, high in ((2, 9), (3, 6)):
        count, open_cases = 0, 0
        for n in range(high + 1):
            for word in itertools.product(range(q), repeat=n):
                for phase in phase_grid(n):
                    width = phase[0]
                    parts = parts_at(word, *phase)
                    kept, bag, price = optimize(parts, width)
                    assert kept == exact_dp(parts, width) == brute_credit(parts, q, width)
                    verify_price(parts, width, kept, bag, price)
                    verify_witness(word, phase, bag, n - kept)
                    count += 1
                    open_cases += bool(phase[1] or phase[3])
        totals[f"alphabet{q}"] = {"placements": count, "with_fragments": open_cases}
    return totals


def plant_controls():
    base = json.loads((RESULTS / "plants.json").read_text())
    clipped = json.loads((RESULTS / "clipped.json").read_text())["plants"]
    assert len(base) == len(clipped) == 24
    for pair, clip in zip(base, clipped):
        p, h, k, t, _ = clip["target"]
        assert p == pair["width"] and k == pair["k"]
        pos = pair["positive"]
        clipped_positive = pos[-h:] + pos + pos[:t]
        clipped_negative = [clip["inserted_glyph"], *clipped_positive[1:]]
        for word, phase, target in (
            (pos, (p, 0, k, 0), 0),
            (pair["near"], (p, 0, k, 0), 2),
            (clipped_positive, (p, h, k, t), 0),
            (clipped_negative, (p, h, k, t), 1),
        ):
            parts = parts_at(word, *phase)
            kept, bag, price = optimize(parts, p)
            assert target == len(word) - kept == len(word) - exact_dp(parts, p)
            verify_price(parts, p, kept, bag, price)
            verify_witness(word, phase, bag, target)
    return len(base) * 4


def eye_distances(bodies, physical, spans):
    results = {}
    for name, (panel, lo, hi) in spans.items():
        word = bodies[panel][lo:hi]
        native = physical[panel][lo:hi]
        n = len(word)
        profile = []
        winners = {}
        for phase in phase_grid(n):
            width, head, _, tail = phase
            kept, bag, price = optimize(parts_at(word, *phase), width)
            verify_price(parts_at(native, *phase), width, kept, bag, price)
            edits = n - kept
            profile.append([*phase, edits, price])
            arms = ("clipped",) if head or tail else ("clipped", "aligned")
            for kind in arms:
                if kind not in winners or edits < winners[kind][0]:
                    winners[kind] = (edits, phase, bag)
        rows = {}
        for kind, (edits, phase, bag) in winners.items():
            assert exact_dp(parts_at(native, *phase), phase[0]) == n - edits
            rows[kind] = {"edits": edits, **verify_witness(native, phase, bag, edits)}
        results[name] = {"profile": profile, "nearest": rows}
    return results


def family(name):
    if ":" not in name:
        return "atlas"
    return name.split(":")[1]


def grouped_totals(edited):
    result = Counter()
    for name, edits in edited.items():
        result[family(name)] += edits
    return dict(result)


def atoms_for(bodies, spans):
    endpoints = {panel: {24, len(body)} for panel, body in bodies.items()}
    for panel, lo, hi in spans.values():
        for point in (lo, hi):
            if point >= 24:
                endpoints[panel].add(point)
    return {panel: list(zip(sorted(points), sorted(points)[1:]))
            for panel, points in endpoints.items()}


def shuffled_panel(body, atoms, rng):
    for attempt in range(1, ATTEMPT_CAP + 1):
        output = body[:24]
        for lo, hi in atoms:
            piece = body[lo:hi]
            rng.shuffle(piece)
            output.extend(piece)
        if no_doubles(output):
            return output, attempt
    raise TimeoutError("coherent atom shuffle failed")


def best_aligned(word, optimizer):
    n = len(word)
    return n - max(optimizer(parts_at(word, w, 0, n // w, 0), w)
                   for w in range(1, n // 2 + 1) if n % w == 0)


def fast_kept(parts, width):
    return optimize(parts, width)[0]


def draw_comparison(bodies, spans, observed_eye):
    rng = Random(SEED)
    atoms = atoms_for(bodies, spans)
    totals = grouped_totals({name: hi - lo for name, (_, lo, hi) in spans.items()})
    scale = 1
    for length in totals.values():
        scale *= length

    def score(edits):
        return sum(edits[key] * (scale // totals[key]) for key in totals)

    observed = grouped_totals({name: row["nearest"]["aligned"]["edits"]
                               for name, row in observed_eye.items()})
    observed_score = score(observed)
    proposals = Counter()
    histograms = {name: sorted(bodies[panel][lo:hi]) for name, (panel, lo, hi) in spans.items()}
    bank = []
    identities = 0
    unique = set()
    raw_draws = BULK / "repair_null_packets.jsonl"
    with raw_draws.open("w") as handle:
        for _ in range(DRAWS):
            packet = {}
            for panel, body in bodies.items():
                sample, count = shuffled_panel(body, atoms[panel], rng)
                assert sample[:24] == body[:24]
                assert all(sorted(sample[a:b]) == sorted(body[a:b]) for a, b in atoms[panel])
                packet[panel] = sample
                proposals[panel] += count
            keys = tuple(tuple(body) for body in packet.values())
            unique.add(keys)
            identities += packet == bodies
            values = {}
            for name, (panel, lo, hi) in spans.items():
                word = packet[panel][lo:hi]
                assert sorted(word) == histograms[name]
                values[name] = best_aligned(word, fast_kept)
            grouped = grouped_totals(values)
            bank.append({"edits": grouped, "score": score(grouped)})
            handle.write(json.dumps(packet, separators=(",", ":")) + "\n")

    replays = 0
    with raw_draws.open() as handle:
        for line, row in zip(handle, bank):
            packet = json.loads(line)
            values = {}
            for name, (panel, lo, hi) in spans.items():
                word = packet[panel][lo:hi]
                assert sorted(word) == histograms[name] and no_doubles(word)
                values[name] = best_aligned(word, exact_dp)
            check = grouped_totals(values)
            assert check == row["edits"] and score(check) == row["score"]
            replays += 1
    assert replays == DRAWS
    observed_direct = grouped_totals({name: best_aligned(bodies[panel][lo:hi], exact_dp)
                                      for name, (panel, lo, hi) in spans.items()})
    assert observed_direct == observed

    ge = sum(row["score"] <= observed_score for row in bank)
    return {"seed": SEED, "draws": bank, "stage_cell_totals": totals, "observed_edits": observed,
            "scale": scale, "observed_score": observed_score, "le_observed": ge,
            "proposals": dict(proposals), "identity": identities, "unique": len(unique),
            "replayed_packets": replays, "atoms": atoms}


def main():
    start = utc()
    t0 = time.perf_counter()
    tiny = tiny_controls()
    plants = plant_controls()
    t1 = time.perf_counter()
    bodies, spans = load_eye()
    physical, _ = read_physical_bodies()
    assert bodies == physical and spans == annotated_eye_spans(physical)
    results = eye_distances(bodies, physical, spans)
    t2 = time.perf_counter()
    bank = draw_comparison(physical, spans, results)
    end = time.perf_counter()
    write_json("distance.json", {"utc_start": start, "utc_end": utc(), "tiny": tiny, "plants": plants,
                                "control_seconds": t1 - t0, "distance_seconds": t2 - t1,
                                "comparison_seconds": end - t2, "eye": results})
    write_json("distance_null.json", bank)
    print("distance placements", sum(len(row["profile"]) for row in results.values()))
    print("aligned regional totals", bank["observed_edits"], "p numerator", bank["le_observed"] + 1)


if __name__ == "__main__":
    main()
