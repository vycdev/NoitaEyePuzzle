"""W174's sealed radius-two repair screen and independent deck replay."""

from collections import Counter, defaultdict
import hashlib
from itertools import permutations, product
import random
import resource
import signal
import subprocess
import sys
import unicodedata
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "W153"))

from screen import BOOKS, ROOT, Problem, consensus, cpu_seconds, digest, draw_windows
from screen import dump, independent_menu, load, make_plant, menu, packet, physical_replay
from full_disclosure import chart_transport, forward_action
from reset_compensation import compensated_reset

WORK = ROOT / "generated/work_W174"
RESULTS = ROOT / "results/work/W174"
ENGINE = WORK / "forward"
PUBLIC = WORK / "public.json"
ANSWERS = WORK / "evaluator.json"
SEALED_OUTPUT = WORK / "words_and_forecasts.json"
SEAL = WORK / "seal.json"
RECEIPT = RESULTS / "main.json"
ARMS = {"clean": 0, "two": 2, "three": 3}
SETTINGS = ("unknown", "true", "plus_one")
EN_RUNES = "XLI XLII XLIII XLIV XLV XLVI XLVII XLVIII XLIX L".split()
FI_RUNES = (
    "Yhdesviidettä Kahdesviidettä Kolmasviidettä Neljäsviidettä Viidesviidettä "
    "Kuudesviidettä Seitsemäsviidettä Kahdeksasviidettä Yhdeksäsviidettä Viideskymmenes"
).split()
CPU_CAP = 2400


class Budget:
    def __init__(self, charged=0):
        self.started = cpu_seconds()
        self.charged = charged
        self.wall_started = perf_counter()
        signal.signal(signal.SIGPROF, self.expire)
        signal.setitimer(signal.ITIMER_PROF, self.remaining())

    @staticmethod
    def expire(*_):
        raise TimeoutError("W174 aggregate CPU cap")

    def elapsed(self):
        return cpu_seconds() - self.started

    def remaining(self):
        remaining = CPU_CAP - self.charged - self.elapsed()
        if remaining < 2:
            raise TimeoutError("W174 aggregate CPU cap")
        return remaining

    def child(self, arguments, **options):
        cap = int(self.remaining()) - 1

        def limit_child():
            resource.setrlimit(resource.RLIMIT_CPU, (cap, cap))

        result = subprocess.run(arguments, preexec_fn=limit_child, check=True, **options)
        signal.setitimer(signal.ITIMER_PROF, self.remaining())
        return result

    def timing(self):
        self.remaining()
        return {"cpu_seconds": self.elapsed(), "wall_seconds": perf_counter() - self.wall_started}


def rng_for(*parts):
    seed = hashlib.sha256("/".join(map(str, ("W174", *parts))).encode("ascii")).digest()
    return random.Random(int.from_bytes(seed, "big"))


def read_book(edition):
    filename, expected_hash, alphabet = BOOKS[edition]
    raw = (ROOT / "data/reference_texts" / filename).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected_hash
    lines = unicodedata.normalize("NFC", raw.decode("utf-8")).splitlines()
    headings = ([f"RUNE {name}." for name in EN_RUNES] if edition == "EN"
                else [f"{name} runo" for name in FI_RUNES])
    boundaries = [next(i for i, line in enumerate(lines) if line.strip() == heading)
                  for heading in headings]
    assert boundaries == sorted(set(boundaries))
    digits = {letter: i % 4 for i, letter in enumerate(alphabet)}
    runes = {}
    for rune, (lo, hi) in enumerate(zip(boundaries, boundaries[1:]), 41):
        body = lo + 1
        if edition == "EN":
            body = next(i for i in range(body, hi) if lines[i].strip()) + 1
        runes[rune] = [(digits[letter], i + 1)
                       for i in range(body, hi) for letter in lines[i].upper() if letter in digits]
    return runes


def width_for(q):
    return 20 if q == 83 else 5


def word(actions):
    return "".join(str(action) for action in actions)


def actions_from(text):
    return list(map(int, text))


def plant_cases(q, prefix, actions, sources):
    key = rng_for(*prefix, "key")
    chart = key.sample(range(q), q)
    slopes = key.sample(range(1, q), 4) if q == 83 else [key.randrange(1, q) for _ in range(4)]
    selectors = key.sample(range(1, q), 4)
    resets = [key.randrange(q) for _ in range(2)]
    truth = make_plant(q, slopes, chart, selectors, resets, actions)
    truth.update(actions=actions, sources=sources, packets={})
    first, second = truth["emissions"][0][:2]
    scale = pow((chart[second] - chart[first]) % q, -1, q)
    hint = scale * (resets[1] - resets[0]) % q
    width = width_for(q)
    disclosed = 26 if q == 83 else 7
    openings = []
    for arm, errors in ARMS.items():
        reported = list(actions[1])
        rng = rng_for(*prefix, arm)
        damaged = sorted(rng.sample(range(width), errors))
        for site in damaged:
            reported[site] = rng.choice([j for j in range(4) if j != reported[site]])
        ident = hashlib.sha256(repr(("W174", prefix, arm)).encode("ascii")).hexdigest()[:20]
        entry = packet(ident, "input", q, slopes, [actions[0], reported], truth["emissions"], width)
        entry["windows"][1]["seen"] = truth["emissions"][1][:disclosed]
        entry["relative_reset"] = hint
        openings.append(entry)
        truth["packets"][arm] = {"id": ident, "sites": damaged}
    return openings, truth


def generate():
    public = []
    answers = {}
    for edition in BOOKS:
        sources = list(draw_windows(read_book(edition), 32, rng_for(edition, "source")))
        for i in range(16):
            pair = sources[2 * i:2 * i + 2]
            packets, truth = plant_cases(83, (edition, i), [source["actions"] for source in pair], pair)
            public.extend(packets)
            answers[f"{edition}{i:02}"] = truth
    for i in range(16):
        rng = rng_for("F5", i, "actions")
        actions = [[rng.randrange(4) for _ in range(10)] for _ in range(2)]
        packets, truth = plant_cases(5, ("F5", i), actions, [])
        public.extend(packets)
        answers[f"F5/{i:02}"] = truth
    assert len({entry["case"] for entry in public}) == 144
    dump(PUBLIC, sorted(public, key=lambda entry: entry["case"]))
    dump(ANSWERS, answers)


def explicit_forecast(q, bindings, coordinates):
    unused = set(range(q)) - set(bindings.values())
    fallback = next(iter(unused)) if len(unused) == 1 else None
    return [bindings.get(coordinate, fallback) for coordinate in coordinates]


def summarized_settings(entry, fits):
    q = entry["q"]
    width = len(entry["windows"][1]["actions"]) - len(entry["windows"][1]["seen"])
    hint = entry["relative_reset"]
    output = {}
    for name, offset in zip(SETTINGS, (None, hint, (hint + 1) % q)):
        words = []
        forecasts = []
        model_count = 0
        for candidate, models in sorted(fits.items()):
            applicable = [fit for fit in models if offset is None or fit["delta"] == offset]
            if applicable:
                words.append(candidate)
                model_count += len(applicable)
                forecasts.extend(fit["forecast"] for fit in applicable)
        output[name] = {"words": words, "forecast": consensus(forecasts, width), "models": model_count}
    return output


def solve_entry(entry, radius=2):
    q = entry["q"]
    left, right = entry["windows"]
    width = width_for(q)
    candidates = sorted(menu(right["actions"], width, radius))
    if radius == 2:
        assert len(candidates) == (1771 if q == 83 else 106)
        assert candidates == independent_menu(right["actions"], width)
    fits = {}
    for candidate in candidates:
        revised = {**entry, "windows": [left, {**right, "actions": candidate}]}
        problem = Problem(revised, (0, 1))
        models = []
        for fit in problem.census():
            *selectors, left_reset, right_reset = fit["selectors_and_resets"]
            assert left_reset == -selectors[left["actions"][0]] % q
            coords = fit["emitted_coordinates"][1][len(right["seen"]):]
            bindings = {coordinate: glyph for glyph, coordinate in fit["partial_chart"]}
            models.append({
                "key": [*selectors, right_reset],
                "delta": (right_reset - left_reset) % q,
                "forecast": explicit_forecast(q, bindings, coords),
            })
        if models:
            fits[word(candidate)] = sorted(models, key=lambda fit: fit["key"])
    return fits


def engine_input(specifications):
    lines = []
    for entry, radius, minimum in specifications:
        q = entry["q"]
        lines.append(f"{q} {width_for(q)} {radius} {minimum}")
        lines.append(" ".join(map(str, entry["slopes"])))
        for segment in entry["windows"]:
            actions, labels = segment["actions"], segment["seen"]
            lines.append(" ".join(map(str, [len(actions), len(labels), *actions, *labels])))
    return "\n".join(lines) + "\n"


def forward_enumeration(specifications, budget):
    proc = budget.child([ENGINE], input=engine_input(specifications), text=True, capture_output=True)
    lines = iter(proc.stdout.splitlines())
    for entry, _, minimum in specifications:
        width = width_for(entry["q"])
        right = entry["windows"][1]
        suffix = word(right["actions"][width:])
        rows = defaultdict(list)
        for line in lines:
            if line == ".":
                break
            prefix, deepest, reset, *selectors = line.split()
            assert len(prefix) == width
            assert minimum <= int(deepest) <= len(right["seen"])
            rows[prefix + suffix].append((int(deepest), [*map(int, selectors), int(reset)]))
        else:
            raise ValueError(f"Truncated forward enumeration for {entry['case']}")
        yield dict(rows)
    assert next(lines, None) is None


def replay_model(entry, candidate, key):
    """Infer a chart by card motion and verify it after completing the deck."""
    q = entry["q"]
    left, right = entry["windows"]
    selectors = key[:4]
    assert len(set(selectors)) == 4 and all(0 < selector < q for selector in selectors)
    resets = [-selectors[left["actions"][0]] % q, key[-1]]
    assert all(0 <= reset < q for reset in resets)
    actions = [left["actions"], actions_from(candidate)]
    coordinates = [
        physical_replay(q, entry["slopes"], selectors, list(range(q)), seq, reset)
        for seq, reset in zip(actions, resets)
    ]
    assert coordinates[0][:2] == [0, 1]
    chart = {}
    coord_names = {}
    for segment, positions in zip(entry["windows"], coordinates):
        for glyph, coordinate in zip(segment["seen"], positions):
            assert chart.get(glyph, coordinate) == coordinate
            assert coord_names.get(coordinate, glyph) == glyph
            chart[glyph] = coordinate
            coord_names[coordinate] = glyph
    spare_names = sorted(set(range(q)) - set(chart))
    spare_coords = sorted(set(range(q)) - set(coord_names))
    chart.update(zip(spare_names, spare_coords))
    for segment, seq, reset, positions in zip(entry["windows"], actions, resets, coordinates):
        labels = physical_replay(q, entry["slopes"], selectors, [chart[glyph] for glyph in range(q)], seq, reset)
        assert labels[:len(segment["seen"])] == segment["seen"]
        assert [chart[glyph] for glyph in labels] == positions
    return {
        "key": key,
        "delta": (resets[1] - resets[0]) % q,
        "forecast": explicit_forecast(q, coord_names, coordinates[1][len(right["seen"]):]),
    }


def literal_join(q, labels, coordinates):
    pairs = list(zip(labels, coordinates))
    return len(set(pairs)) == len(set(labels)) == len(set(coordinates))


def tiny_census(entry):
    q = entry["q"]
    left, right = entry["windows"]
    width = width_for(q)
    rows = defaultdict(list)
    left_models = []
    for selectors in permutations(range(1, q), 4):
        for reset in range(q):
            coords = physical_replay(q, entry["slopes"], selectors, list(range(q)), left["actions"], reset)
            observed = coords[:len(left["seen"])]
            if observed[:2] == [0, 1] and literal_join(q, left["seen"], observed):
                left_models.append((selectors, observed))
    labels = left["seen"] + right["seen"]
    for prefix in product(range(4), repeat=width):
        if sum(a != b for a, b in zip(prefix, right["actions"])) > 2:
            continue
        candidate = [*prefix, *right["actions"][width:]]
        for selectors, left_coords in left_models:
            for reset in range(q):
                right_coords = physical_replay(q, entry["slopes"], selectors, list(range(q)), candidate, reset)
                if literal_join(q, labels, left_coords + right_coords[:len(right["seen"])]):
                    rows[word(candidate)].append((len(right["seen"]), [*selectors, reset]))
    return dict(rows)


def replay_menu(entry, candidates):
    fits = {}
    for candidate, models in candidates.items():
        assert sum(a != b for a, b in zip(actions_from(candidate), entry["windows"][1]["actions"])) <= 2
        keys = [key for _, key in models]
        assert len({tuple(key) for key in keys}) == len(keys)
        fits[candidate] = [replay_model(entry, candidate, key) for key in sorted(keys)]
    return fits


def audit(entries, rows, budget):
    large = [(entry, 2, len(entry["windows"][1]["seen"])) for entry in entries if entry["q"] == 83]
    candidates = iter(forward_enumeration(large, budget))
    models = Counter()
    finalists = Counter()
    for entry in entries:
        found = next(candidates) if entry["q"] == 83 else tiny_census(entry)
        replayed = replay_menu(entry, found)
        wanted = rows[entry["case"]]
        assert replayed == wanted["fits"], entry["case"]
        assert summarized_settings(entry, replayed) == wanted["settings"]
        field = str(entry["q"])
        models[field] += sum(len(choices) for choices in replayed.values())
        finalists[field] += len(replayed)
    assert next(candidates, None) is None
    return {"models_physically_replayed": dict(models), "finalist_words_replayed": dict(finalists)}


def offsets_in(entry, candidate, truth, site):
    """Check a surviving swap against the planted book and physical maps."""
    q, slopes = entry["q"], entry["slopes"]
    actual_left, actual_right = truth["actions"]
    alternative = actions_from(candidate)
    selectors, resets, chart = [truth[name] for name in ("selectors", "resets", "chart")]
    commutes = forward_action(actual_right[site:site + 2], 2, slopes, selectors, q) == (
        forward_action(alternative[site:site + 2], 2, slopes, selectors, q)
    )
    left_len, right_len = (len(seg["seen"]) for seg in entry["windows"])
    coords = [
        physical_replay(q, slopes, selectors, list(range(q)), seq, reset)
        for seq, reset in zip(truth["actions"], resets)
    ]
    original = coords[0][:left_len] + coords[1][:right_len]
    alternatives = {"unchanged_reset": resets[1]}
    if site == 0:
        i, j = actual_right[:2]
        shifted, first_delta = compensated_reset(q, slopes[i], slopes[j], selectors[i], selectors[j], resets[1])
        alternatives["compensated_leading"] = shifted
    witnesses = {}
    for name, reset in alternatives.items():
        updated = physical_replay(q, slopes, selectors, list(range(q)), alternative, reset)
        if name == "compensated_leading":
            assert updated[1:] == coords[1][1:]
            assert (updated[0] - coords[1][0]) % q == first_delta
        elif commutes:
            assert updated[:site] == coords[1][:site] and updated[site + 1:] == coords[1][site + 1:]
        transport = chart_transport(original, coords[0][:left_len] + updated[:right_len], q)
        if transport is None:
            continue
        new_chart = [transport[x] for x in chart]
        for idx, (seq, v) in enumerate(((actual_left, resets[0]), (alternative, reset))):
            labels = physical_replay(q, slopes, selectors, new_chart, seq, v)
            assert labels[:len(entry["windows"][idx]["seen"])] == entry["windows"][idx]["seen"]
        witnesses[name] = {"right_reset": reset, "chart": new_chart}
    return {"site": site, "planted_actions_commute": commutes, "transport_witnesses": witnesses}


def swap_site(candidate, expected, width):
    differences = [i for i, (a, b) in enumerate(zip(candidate, expected)) if a != b]
    if len(differences) != 2:
        return None
    lo, hi = differences
    if hi < width and hi == lo + 1 and candidate[lo:hi + 1] == expected[lo:hi + 1][::-1]:
        return lo
    return None


def grade(entries, rows, sealed):
    assert sealed == {"public": digest(PUBLIC), "forecasts": digest(SEALED_OUTPUT)}
    answers = load(ANSWERS)
    by_id = {entry["case"]: entry for entry in entries}
    totals = defaultdict(Counter)
    details = {}
    paired = Counter()
    for name, truth in answers.items():
        edition = name[:2]
        expected = word(truth["actions"][1])
        details[name] = row = {"sources": truth["sources"], "arms": {}, "swaps": {}}
        for arm, record in truth["packets"].items():
            ident = record["id"]
            entry = by_id[ident]
            result = rows[ident]
            q, width = entry["q"], width_for(entry["q"])
            claimed = word(entry["windows"][1]["actions"])
            changed = [i for i, (a, b) in enumerate(zip(claimed, expected)) if a != b]
            assert changed == record["sites"] and len(changed) == ARMS[arm] and all(i < width for i in changed)
            for segment, actions, reset, emissions in zip(entry["windows"], truth["actions"], truth["resets"], truth["emissions"]):
                labels = physical_replay(q, entry["slopes"], truth["selectors"], truth["chart"], actions, reset)
                assert labels == emissions and labels[:len(segment["seen"])] == segment["seen"]
            a, b = [truth["chart"][glyph] for glyph in truth["emissions"][0][:2]]
            reset_delta = (truth["resets"][1] - truth["resets"][0]) * pow((b - a) % q, -1, q) % q
            assert reset_delta == entry["relative_reset"]
            right_seen = len(entry["windows"][1]["seen"])
            withheld = truth["emissions"][1][right_seen:]
            row["arms"][arm] = arm_row = {"repairs": {}, "expected": expected, "sites": changed,
                                            "relative_reset": reset_delta, "packet": ident}
            for setting, choice in result["settings"].items():
                words = choice["words"]
                forecast = choice["forecast"]
                true_survives = expected in words
                correct_unique = words == [expected]
                wrong_unique = len(words) == 1 and not correct_unique
                good = sum(got == want for got, want in zip(forecast, withheld))
                named = sum(got is not None for got in forecast)
                numbers = {
                    "pairs": 1, "words": len(words), "models": choice["models"],
                    "empty": not words, "true_survives": true_survives,
                    "correct_unique": correct_unique, "wrong_unique": wrong_unique,
                    "forecast_named": named, "forecast_correct": good,
                }
                for pool in (edition, "F83") if q == 83 else ("F5",):
                    totals[(pool, arm, setting)].update(numbers)
                arm_row["repairs"][setting] = {**numbers, "words": words, "forecast": forecast}
                for candidate in words:
                    site = swap_site(candidate, expected, width)
                    if site is None:
                        continue
                    if candidate not in row["swaps"]:
                        row["swaps"][candidate] = offsets_in(entry, candidate, truth, site)
                    row["swaps"][candidate].setdefault("presentations", []).append([arm, setting])
            if q == 83 and arm == "two":
                a = arm_row["repairs"]["unknown"]["correct_unique"]
                b = arm_row["repairs"]["true"]["correct_unique"]
                paired["gained"] += b and not a
                paired["lost"] += a and not b
    true_two = totals[("F83", "two", "true")]
    true_clean = totals[("F83", "clean", "true")]
    wrong_two = totals[("F83", "two", "plus_one")]
    checks = {
        "all_truths_retained": true_two["true_survives"] == true_clean["true_survives"] == 32,
        "at_least_24_true_unique": true_two["correct_unique"] >= 24,
        "gain_at_least_8": paired["gained"] - paired["lost"] >= 8,
        "no_wrong_unique_at_true_offset": true_two["wrong_unique"] == true_clean["wrong_unique"] == 0,
        "at_most_two_wrong_unique_at_plus_one": wrong_two["wrong_unique"] <= 2,
    }
    return {
        "grades": {"/".join(key): dict(counter) for key, counter in totals.items()},
        "paired": dict(paired), "checks": checks, "qualified": all(checks.values()),
        "answers_sha256": digest(ANSWERS), "cases": details,
    }


def main():
    budget = Budget()
    if any(path.exists() for path in (PUBLIC, ANSWERS, SEAL)):
        raise FileExistsError("Use a fresh W174 generated directory for a new sealed run")
    generate()
    timings = {"generate": budget.timing()}
    entries = load(PUBLIC)
    rows = {}
    for index, entry in enumerate(entries, start=1):
        fits = solve_entry(entry)
        rows[entry["case"]] = {"fits": fits, "settings": summarized_settings(entry, fits)}
        if index % 24 == 0:
            print(f"Solved {index}/144 menus", flush=True)
    dump(SEALED_OUTPUT, rows)
    sealed = {"public": digest(PUBLIC), "forecasts": digest(SEALED_OUTPUT)}
    dump(SEAL, sealed)
    timings["seal"] = budget.timing()
    print("All viable words and forecasts sealed.", flush=True)
    budget.child(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-pedantic", HERE / "forward.cpp", "-o", ENGINE])
    replay = audit(entries, load(SEALED_OUTPUT), budget)
    timings["audit"] = budget.timing()
    result = grade(entries, rows, load(SEAL))
    timings["grade"] = budget.timing()
    dump(RECEIPT, {**result, "seal": sealed, "replay": replay, "stages_cumulative": timings,
                   "timing": timings["grade"]})
    print(f"Grade {result['checks']}, paired {result['paired']}, replay {replay}", flush=True)
    print(f"CPU seconds {timings['grade']['cpu_seconds']:.3f}.", flush=True)


if __name__ == "__main__":
    main()
