"""Generate W316's synthetic-only, phase-histogram-matched tickets."""

from collections import Counter
from itertools import combinations, pairwise, product
from pathlib import Path
from random import Random
import secrets
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W298"))

from fixtures import ANCHOR, CHOICES, LABELS, PHASES, TRIM, digest, dump, prior, qualify_split, read, utc

GEN = ROOT / "generated/work_W316"
RESULTS = ROOT / "results/work/W316"
ANSWERS = GEN / "evaluator/answers.json"
INPUTS = GEN / "packets.json"
COMMIT = GEN / "commitment.json"
NATIVE = GEN / "witness_search"
NOTE = ROOT / "notes/work/WORK_W316.md"
DOC_FREEZE = GEN / "protocol.md"
TICKETS = 24
PROPOSALS = 128
METHODS = ("unsplit", "partitioned", "reject")


def template(kind, labels):
    if kind == "two":
        a, b = labels
        return [a, b, a, b, a, b] * 3
    cells = []
    for group in combinations(labels, 3):
        triple = list(group)
        if cells and triple[0] == cells[-1]:
            triple = triple[1:] + triple[:1]
        for offset in range(3):
            cells.extend(triple[offset:] + triple[:offset])
    return cells


def phase_sites(body):
    stop = len(body) - (len(body) - TRIM) % 3
    return tuple(tuple(range(TRIM + phase, stop, 3)) for phase in PHASES)


def nominal(seed, phase_mode, plant_type):
    rng = Random(seed)
    generator = prior.w049()
    inventory = list(LABELS)
    rng.shuffle(inventory)
    groups = [inventory[:28], inventory[28:56], inventory[56:]]
    anchored = next(i for i, group in enumerate(groups) if ANCHOR in group)
    groups[0], groups[anchored] = groups[anchored], groups[0]
    chart = {g: c for c, group in enumerate(groups) for g in group}
    phases = (0,) * len(CHOICES)
    if phase_mode == "independent":
        phases = (0, *(rng.randrange(3) for _ in CHOICES[1:]))
        if not any(phases):
            phases = (0, 1, *phases[2:])
    selected = rng.randrange(1, len(phases)) if plant_type == "reset" else None
    bodies, cuts = [], []
    for panel, (phase, length) in enumerate(zip(phases, generator.LENGTHS, strict=True)):
        cut, continuous, reset = qualify_split.paired_panel(rng, generator, groups, phase, length, None)
        bodies.append(reset if panel == selected else continuous)
        cuts.append(cut if panel == selected else None)
    if not valid(bodies):
        raise ValueError("nominal generator left the W298 framing")
    return bodies, {"chart": sorted(chart.items()), "phases": phases, "cuts": cuts}


def valid(bodies):
    return (tuple(map(len, bodies)) == prior.w049().LENGTHS
            and set(g for body in bodies for g in body) == set(LABELS)
            and all(a != b for body in bodies for a, b in pairwise(body)))


def conditioning(body, chart, rng, kind):
    columns = phase_sites(body)
    groups = {c: [g for g in LABELS if chart[g] == c and g != ANCHOR] for c in PHASES}
    supply = [{c: [index for index in column if chart[body[index]] == c] for c in PHASES}
              for column in columns]
    menus = list(combinations(PHASES, 2)) if kind == "two" else [(c, c, *[d for d in PHASES if d != c])
                                                               for c in PHASES]
    eligible = [menu for menu in menus if all(len(phase[c]) >= 3 * menu.count(c)
                for phase in supply for c in PHASES)]
    if not eligible:
        return None, None
    menu = rng.choice(eligible)
    labels = []
    for color in menu:
        available = [g for g in groups[color] if g not in labels]
        rng.shuffle(available)
        labels.append(max(available, key=lambda g: sum(min(3, sum(body[i] == g for i in column))
                                                       for column in columns)))
    result = body.copy()
    for col in supply:
        for glyph in labels:
            positions = col[chart[glyph]]
            missing = 3 - sum(result[i] == glyph for i in positions)
            candidates = [i for i in positions if result[i] not in labels
                          and glyph not in (result[i - 1], result[i + 1])]
            if missing > len(candidates):
                return None, None
            for index in rng.sample(candidates, max(0, missing)):
                result[index] = glyph
    return result, labels


def swaps_for(body, first, cells, rng):
    output = body.copy()
    columns = phase_sites(body)
    goal = dict(enumerate(cells, start=TRIM + 3 * first))
    locked = {i for i, glyph in goal.items() if output[i] == glyph}
    targets = [i for i in goal if i not in locked]
    rng.shuffle(targets)
    swaps = []
    for target in targets:
        glyph = goal[target]
        if output[target] != glyph:
            donors = [i for i in columns[(target - TRIM) % 3]
                      if i not in locked and output[i] == glyph]
            if not donors:
                raise ValueError("conditioned phase column lacks the reserved multiset")
            donor = rng.choice(donors)
            output[donor], output[target] = output[target], output[donor]
            swaps.append((target, donor))
        locked.add(target)
    return output, swaps


def conflicts(word):
    labels = sorted(set(word))
    trials = []
    for bits in product((0, 1), repeat=len(labels)):
        membership = dict(zip(labels, bits, strict=True))
        events = [(i // 3, sum(membership[g] for g in word[i:i + 3]))
                  for i in range(0, len(word), 3)]
        illegal = [i for i, c in events if c == 3]
        signs = [(i, c) for i, c in events if c in (0, 2)]
        requires = [[i + 1, j] for (i, c), (j, d) in pairwise(signs) if c == d]
        lower = max((lo for lo, _ in requires), default=0)
        upper = min((hi for _, hi in requires), default=len(events))
        if not illegal and lower <= upper:
            return None
        trials.append({"bits": bits, "illegal": illegal, "required_intervals": requires})
    return {"labels": labels, "trials": trials}


def ticket(spec):
    bodies, witness = nominal(spec["seed"], spec["phase_mode"], spec["type"])
    rng = Random(spec["matching_seed"])
    for conditioning_draw in range(1, PROPOSALS + 1):
        replacement, labels = conditioning(bodies[0], dict(witness["chart"]), rng, spec["kind"])
        if replacement is not None and valid([replacement, *bodies[1:]]):
            break
    else:
        return None, None, {"missing": "conditioning", "conditioning_draws": PROPOSALS}
    positive = [replacement, *bodies[1:]]
    word = template(spec["kind"], labels)
    width = len(word) // 3
    certificate = conflicts(word)
    if certificate is None:
        raise ValueError("negative template is not an all-membership obstruction")
    for attempt in range(1, PROPOSALS + 1):
        first = rng.randrange(len(phase_sites(replacement)[0]) - width + 1)
        changed, swaps = swaps_for(replacement, first, word, rng)
        negative = [changed, *positive[1:]]
        if valid(negative):
            if changed[TRIM + 3 * first:TRIM + 3 * (first + width)] != word:
                raise ValueError("the exchanges did not install the verified obstruction")
            return positive, negative, {"witness": witness, "conditioned_labels": labels,
                    "conditioning_draws": conditioning_draw, "first": first, "width": width,
                    "certificate": certificate, "swaps": swaps, "negative_draws": attempt}
    return positive, None, {"missing": "negative", "witness": witness,
                            "conditioning_draws": conditioning_draw, "negative_draws": PROPOSALS}


def specs(seed):
    rng = Random(int(seed, 16))
    menus = []
    for i in range(TICKETS):
        rows = [{"id": f"{rng.getrandbits(64):016x}", "slot_seeds": [rng.getrandbits(64) for _ in range(9)]}
                for _ in range(2)]
        menus.append({"ticket": i, "phase_mode": "zero" if i % 12 < 6 else "independent",
                      "type": "continuous" if i < 12 else "reset",
                      "kind": "two" if i % 2 == 0 else "four",
                      "seed": rng.getrandbits(128), "matching_seed": rng.getrandbits(128),
                      "packets": rows})
    order = [row["id"] for spec in menus for row in spec["packets"]]
    if len(set(order)) != len(order):
        raise ValueError("opaque packet ID collision")
    rng.shuffle(order)
    return menus, order


def draw(seed):
    menus, order = specs(seed)
    answers, packets = [], {}
    for spec in menus:
        positive, negative, metadata = ticket(spec)
        answers.append({**spec, **metadata})
        for row, bodies in zip(spec["packets"], (positive, negative), strict=True):
            if bodies is not None:
                packets[row["id"]] = {**row, "bodies": bodies}
    return [packets[key] for key in order if key in packets], {"seed": seed, "tickets": answers}


def create():
    if COMMIT.exists():
        raise FileExistsError("the W316 cohort is frozen")
    paths = [*sorted(Path(__file__).parent.glob("*.py")), ROOT / "scripts/work/W236/witness.cpp",
             *(Path(sys.modules[name].__file__) for name in (
                 "fixtures", "qualify_split", "split_reset", "interval_branch", "full_prefix",
                 "screen_branch", "model", "audit", "models", "full_links", "cut_controls", "sign",
                 "proof_audit", "witness_benchmark", "lift_benchmark", "benchmark"))]
    paths.append(Path(prior.w049().__file__))
    sources = {str(path.relative_to(ROOT)): digest(path) for path in paths}
    if not NATIVE.exists():
        raise FileNotFoundError("compile the frozen native kernel before sealing")
    DOC_FREEZE.write_bytes(NOTE.read_bytes())
    registered = utc()
    packets, truth = draw(secrets.token_hex(32))
    dump(INPUTS, packets)
    dump(ANSWERS, truth)
    dump(COMMIT, {"registered_utc": registered, "sealed_utc": utc(), "source_sha256": sources,
                  "note_sha256": digest(DOC_FREEZE), "inputs_sha256": digest(INPUTS),
                  "answers_sha256": digest(ANSWERS), "native_sha256": digest(NATIVE),
                  "packets": len(packets), "tickets": TICKETS})
    print(f"sealed {len(packets)} opaque packets", flush=True)


def inputs():
    commitment = read(COMMIT)
    if digest(INPUTS) != commitment["inputs_sha256"] or digest(NATIVE) != commitment["native_sha256"]:
        raise ValueError("sealed packet data or native executable changed")
    return read(INPUTS)
