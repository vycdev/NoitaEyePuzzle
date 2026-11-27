"""Scope and test the two-direction, shared-cycle Noita puzzle design."""

from collections import Counter, defaultdict
from itertools import combinations
from random import Random
import sys

from cz1759_model import signature_hits
from nc1957_decks import domains, exact_deck, exact_key
from nc1957_geometry import WindowModel, profile
from nc1957_model import CARDS, audit
from nc1957_run import EYE, LAWS, NULL_CAP, NULL_N, OUT, OWN_CODE, PRACTICE_N, ROOT, WINDOWS, FRAME
from nc1957_run import checkpoint, digest, disk_usage, file_hash, frame, on_origin, parse, read, seed, tick

THIS = "scripts/nc1957_voices.py"
FIRST_RESULT = "results/newclass_1957_20261127/STAGE1.json"
VOICE_FREEZE = "results/newclass_1957_20261127/VOICES_FREEZE.json"
VOICE_RESULT = "results/newclass_1957_20261127/VOICES_PILOT.json"
VOICE_EYE = "results/newclass_1957_20261127/VOICES_EYE_FREEZE.json"
CERTIFIED_LAWS = ("W4", "Separator16", "suffix-relabel")
RESET = (0, 41)
SIGN = (1, -1)
SOURCE_SIZE = 26


def delta(previous, following, rail):
    return ((following - previous) * SIGN[rail]) % CARDS


def legal_steps(own, other, rail):
    return [step for step in range(1, SOURCE_SIZE + 2) if step != delta(own, other, rail)][:SOURCE_SIZE]


def transform(rows, order, *, inverse):
    positions = {glyph: p for p, glyph in enumerate(order)}
    output = []
    for body in rows:
        states = list(RESET)
        converted = []
        for t, item in enumerate(body):
            rail = t % 2
            previous = states[rail]
            moves = legal_steps(previous, states[1 - rail], rail)
            if inverse:
                states[rail] = positions[item]
                converted.append(moves.index(delta(previous, states[rail], rail)))
            else:
                states[rail] = (previous + SIGN[rail] * moves[item]) % CARDS
                converted.append(order[states[rail]])
        output.append(converted)
    return output


def cycle_counts(panel):
    """Count distinct directed simple cycles on each rail, quotiented by rotation."""
    rails = []
    for rail in range(2):
        edges = [set() for _ in range(CARDS)]
        for body in panel:
            line = body[rail::2]
            for a, b in zip(line, line[1:]):
                edges[a].add(b)
        loops = pairs = triples = 0
        for a, targets in enumerate(edges):
            loops += a in targets
            for b in targets:
                if b <= a:
                    continue
                pairs += a in edges[b]
                triples += sum(c > a and c != b and a in edges[c] for c in edges[b])
        rails.append([loops, pairs, triples])
    return rails


def brute_counts(panel):
    """Independent edge-set census used on the practice and once-read Eye sheet."""
    result = []
    for rail in range(2):
        edges = {(body[t], body[t + 2]) for body in panel for t in range(rail, len(body) - 2, 2)}
        vertices = sorted({g for a, b in edges for g in (a, b)})
        loops = sum((a, a) in edges for a in vertices)
        pairs = sum((a, b) in edges and (b, a) in edges for a, b in combinations(vertices, 2))
        triples = sum(all(pair in edges for pair in ((u, v), (v, w), (w, u)))
                      for a, b, c in combinations(vertices, 3) for u, v, w in ((a, b, c), (a, c, b)))
        result.append([loops, pairs, triples])
    return result


def weight(counts):
    return sum(map(sum, counts))


class VoiceWindows(WindowModel):
    def __init__(self, f, seed_value):
        super().__init__(f, seed_value, {cell: range(CARDS) for cell in f.cells()})
        transitions = set()
        for i, t in f.cells():
            rail = t % 2
            target = self.roots[(i, t)]
            parent = self.roots[(i, t - 2)] if t >= 2 else RESET[rail]
            transitions.add((target, parent, rail))
        for target, parent, rail in sorted(transitions, key=lambda item: item[0]):
            old = parent if isinstance(parent, int) else self.values[parent]
            wrap = self.model.new_bool_var("")
            step = SIGN[rail] * (self.values[target] - old) + CARDS * wrap
            self.model.add_linear_constraint(step, 1, SOURCE_SIZE)
        for i in range(len(f.lengths)):
            self.model.add(self.at((i, 0)) != RESET[1])
        self.solver.parameters.max_time_in_seconds = 120
        self.solver.parameters.max_deterministic_time = 20

    def fill(self, sheet, rng):
        return sheet


def positive(base, f, random_seed):
    rng = Random(random_seed)
    protected = f.protected()
    required = set(f.windows)
    order = rng.sample(range(CARDS), CARDS)
    for attempt in range(1, NULL_CAP + 1):
        tick()
        rows = [body.copy() for body in base]
        for i, body in enumerate(rows):
            for t in range(len(body)):
                if (i, t) in protected:
                    continue
                rail = t % 2
                previous = body[t - 2] if t >= 2 else RESET[rail]
                following = body[t + 2] if t + 2 < len(body) else None
                forbidden = {body[t - 1] if t else RESET[1]}
                if t + 1 < len(body):
                    forbidden.add(body[t + 1])
                possible = [(previous + SIGN[rail] * step) % CARDS for step in range(1, SOURCE_SIZE + 1)]
                body[t] = rng.choice([g for g in possible if g not in forbidden and (
                    following is None or 1 <= delta(g, following, rail) <= SOURCE_SIZE)])
        panel = [[order[p] for p in body] for body in rows]
        if not required <= set(signature_hits(panel)):
            continue
        audit(panel, f, "anchors")
        text = transform(panel, order, inverse=True)
        assert transform(text, order, inverse=False) == panel
        for body in rows:
            for t, glyph in enumerate(body):
                predecessor = body[t - 2] if t >= 2 else RESET[t % 2]
                assert 1 <= delta(predecessor, glyph, t % 2) <= SOURCE_SIZE
        return panel, attempt
    raise TimeoutError("Voice practice refill did not preserve all anchors")


def suffix_null(panel, f, rng, *, full_profile):
    """Hold exact fork cells fixed. Independently permute the entire suffix alphabet."""
    target = set(signature_hits(panel)) if full_profile else set(f.windows)
    assert set(f.windows) <= target
    cuts = f.cuts(True)
    for attempt in range(1, NULL_CAP + 1):
        tick()
        trial = []
        for body, cut in zip(panel, cuts, strict=True):
            image = rng.sample(range(CARDS), CARDS)
            trial.append(body[:cut] + [image[g] for g in body[cut:]])
        if any(0 < cut < len(row) and row[cut - 1] == row[cut]
               for row, cut in zip(trial, cuts, strict=True)):
            continue
        found = set(signature_hits(trial))
        if found == target or (not full_profile and target <= found):
            return trial, attempt
    raise TimeoutError("Suffix relabel did not preserve the selected window profile")


def seeds():
    labels = ("plant", *CERTIFIED_LAWS)
    return {**{label: [seed(f"voices/{label}/{index}") for index in range(PRACTICE_N)] for label in labels},
            "profile": [19570101, 19570102, 19570103], "frozen_null_stream": seed("voices/eye-nulls")}


def freeze():
    tick()
    assert disk_usage(ROOT).free >= 6 * 2**30
    result = read(ROOT / FIRST_RESULT)
    assert result["status"] == "FAIL" and result["raw_eye_reads"] == 0
    files = (THIS, FIRST_RESULT, *OWN_CODE, "scripts/cz1759_model.py", "scripts/fm1577_common.py",
             "scripts/ra1941_model.py", "scripts/nj1775_model.py", "scripts/el1774_model.py", FRAME, WINDOWS)
    checkpoint("VOICES_FREEZE", status="FROZEN_BEFORE_PILOT", raw_eye_reads=0, cases=PRACTICE_N,
               seeds=seeds(), require_all_plants_zero=True, minimum_plant_acceptances=18,
               minimum_control_rejections=10, threshold=0, maximum_exploratory_flag_tail=.01,
               code={path: file_hash(path) for path in files}, nulls=NULL_N, cap=NULL_CAP,
               input=EYE, exact_control_profile="Reuse the initial control templates, with new resets and refill seeds.",
               structural_frame="Each scored practice arm keeps all 18 maximal windows at their nominated starts/widths. "
                                "The suffix control fixes the fork cells and permutes every suffix label independently per body. "
                                "The Eye null keeps the whole detected window list. Extra practice windows are recorded.",
               statistic="Sum distinct directed cycles of length one, two and three in both rail graphs. "
                         "Each graph pools observed adjacent-in-rail steps from the nine bodies. Orientations are distinct.")


def verify_freeze():
    origin = on_origin(THIS, VOICE_FREEZE, FIRST_RESULT)
    config = read(ROOT / VOICE_FREEZE)
    assert all(file_hash(path) == expected for path, expected in config["code"].items())
    return origin, config


def plant_profile(f, options):
    diagnostics = []
    for value in options:
        tick()
        print("Voice profile seed", value, flush=True)
        try:
            row, metadata = VoiceWindows(f, value).solve(tick, Random(value))
            return row, dict(metadata, seed=value, abandoned=diagnostics, sha256=digest(row))
        except TimeoutError as error:
            diagnostics.append([value, str(error)])
    raise TimeoutError(f"Voice geometry templates unavailable: {diagnostics}")


def pilot():
    origin, config = verify_freeze()
    assert disk_usage(ROOT).free >= 6 * 2**30
    checkpoint("VOICES_PILOT_START", origin=origin, raw_eye_reads=0)
    f = frame()
    base, packed = plant_profile(f, config["seeds"]["profile"])
    matched = {}
    prior = read(ROOT / FIRST_RESULT)
    for law in LAWS:
        spec = prior["profiles"][law]
        key = exact_key(law, spec["key_seed"], tick)
        sheet, _ = profile(f, spec["profile_seed"], tick, domains(law, f, key))
        assert digest(sheet) == spec["sha256"] and digest(key) == spec["physical_key_sha256"]
        matched[law] = (sheet, key)
    simulations = defaultdict(list)
    for index in range(PRACTICE_N):
        p, tries = positive(base, f, config["seeds"]["plant"][index])
        arms = [("plant", p, tries)]
        for law, (profile_sheet, key) in matched.items():
            deck, tries = exact_deck(profile_sheet, f, key, law, config["seeds"][law][index], tick, NULL_CAP)
            arms.append((law, deck, tries))
        control, tries = suffix_null(p, f, Random(config["seeds"]["suffix-relabel"][index]), full_profile=False)
        arms.append(("suffix-relabel", control, tries))
        for arm, deck, retries in arms:
            audit(deck, f, "anchors")
            counts = cycle_counts(deck)
            if index < 2:
                assert counts == brute_counts(deck)
            simulations[arm].append(dict(sha256=digest(deck), cycles=counts, score=weight(counts),
                                          total_windows=len(signature_hits(deck)), proposals=retries))
    rejected = {arm: sum(row["score"] > 0 for row in rows) for arm, rows in simulations.items()}
    passed = rejected["plant"] == 0 and all(rejected[arm] >= 10 for arm in CERTIFIED_LAWS)
    checkpoint("VOICES_PILOT", status="PASS" if passed else "FAIL", rejections=rejected, cases=PRACTICE_N,
               rows=simulations, raw_eye_reads=0, known_key_message_roundtrips=3 * PRACTICE_N * len(f.lengths),
               exact_windows_per_case=len(f.windows), independent_cycle_censuses=8, profile=packed)


def freeze_eye():
    verify_freeze()
    assert read(ROOT / VOICE_RESULT)["status"] == "PASS"
    checkpoint("VOICES_EYE_FREEZE", status="GATE_PASSED", raw_eye_reads=0, path=EYE,
               protocol=file_hash(VOICE_FREEZE), pilot=file_hash(VOICE_RESULT), checker=file_hash(THIS))


def eye():
    _, config = verify_freeze()
    origin = on_origin(VOICE_EYE, VOICE_RESULT)
    bound = read(ROOT / VOICE_EYE)
    assert bound["protocol"] == file_hash(VOICE_FREEZE) and bound["pilot"] == file_hash(VOICE_RESULT)
    assert bound["checker"] == file_hash(THIS) and read(ROOT / VOICE_RESULT)["status"] == "PASS"
    assert not (OUT / "EYE_ACCESS.json").exists()
    assert disk_usage(ROOT).free >= 6 * 2**30
    tick()
    f = frame()
    checkpoint("STAGE2_START", status="BEFORE_FROZEN_READ", freeze_origin=origin)
    checkpoint("EYE_ACCESS", status="SINGLE_FROZEN_READ", path=EYE, design="two directional accumulators")
    panel = parse((ROOT / EYE).read_bytes(), f)
    audit(panel, f, True)
    counts = cycle_counts(panel)
    assert counts == brute_counts(panel)
    observed = weight(counts)
    checkpoint("EYE_SCORE", status="SCORED_ONCE", raw_eye_reads=1, cycle_counts=counts, score=observed)
    rng = Random(config["seeds"]["frozen_null_stream"])
    attempts = 0
    null_values = []
    for _ in range(config["nulls"]):
        control, tries = suffix_null(panel, f, rng, full_profile=True)
        null_values.append(weight(cycle_counts(control)))
        attempts += tries
    lower = sum(v <= observed for v in null_values)
    upper = sum(v >= observed for v in null_values)
    n = len(null_values)
    verdict = "EXCLUDED" if observed else (
        "FLAGGED" if (lower + 1) / (n + 1) <= config["maximum_exploratory_flag_tail"] else "COMPATIBLE_UNFLAGGED")
    checkpoint("STAGE2", status=verdict, tier="EXPLORATORY", cycles=counts, score=observed,
               null_histogram=dict(Counter(null_values)), matched_draws=n, attempts=attempts,
               lower_tail=(lower + 1) / (n + 1), upper_tail=(upper + 1) / (n + 1),
               inclusive_lower=lower, inclusive_upper=upper, raw_eye_reads=1, readable_text=False,
               freeze_origin=origin)


if __name__ == "__main__":
    actions = {"freeze": freeze, "pilot": pilot, "freeze-eye": freeze_eye, "eye": eye}
    actions[sys.argv[1]]()
