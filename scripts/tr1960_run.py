"""Frozen synthetic and one-read stages for the step 1960 Noita trailer test."""

from collections import Counter
from fractions import Fraction
from hashlib import sha1, sha256
from random import Random
from shutil import disk_usage
from sys import argv
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time

from nc1957_model import audit
from nc1957_run import EYE, FRAME, PRACTICE_FILES, ROOT, WINDOWS, digest, file_hash
from nc1957_run import frame, git, on_origin, parse, read, utc, write
from tr1960_checker import CARDS, VARIANTS, decode, encode, from_ranks, reference_trailer
from tr1960_checker import score, tail, terminal_domain, to_ranks, trailer

OUT = ROOT / "results/trailer_1960_20261128"
OWN = ("scripts/tr1960_checker.py", "scripts/tr1960_run.py")
PRIOR = "results/newclass_1957_20261127/"
LAW_RECEIPT = PRIOR + "STAGE1.json"
LAWS = ("W4", "Separator16")
N = 20
MIN_PLANTS = 19
MIN_REJECTIONS = 18
NULL_DRAWS = 999
ALPHA = Fraction(1, 100)
ARM_ALPHA = ALPHA / len(VARIANTS)
CAP = 200
PLANT_CAP = 2000
PACKET_COMMIT = "9982ebdf2"
START = read(OUT / "START.json")


def awake():
    return clock_gettime(CLOCK_UPTIME_RAW) - START["start_awake"]


def tick():
    if awake() >= START["hard_awake_seconds"] or process_time() >= 1400:
        raise TimeoutError("Step 1960 awake or pilot CPU cap")


def disk_check():
    assert disk_usage(ROOT).free >= 6 * 2**30


def checkpoint(name, **fields):
    receipt = dict(utc=utc(), awake_seconds=round(awake(), 3),
                   cpu_seconds=round(process_time(), 6), **fields)
    write(OUT / (name + ".json"), receipt)
    print(name, receipt.get("status", ""), receipt["awake_seconds"], receipt["cpu_seconds"], flush=True)


def rel(name):
    return str((OUT / name).relative_to(ROOT))


def seed(label):
    return int.from_bytes(sha256(f"NOITA-TRAILER-1960/v1/{label}".encode()).digest()[:8], "big")


def freeze():
    tick()
    disk_check()
    f = frame()
    prior = read(ROOT / LAW_RECEIPT)["profiles"]
    access = read(ROOT / (PRIOR + "EYE_ACCESS.json"))
    historical_result = read(ROOT / (PRIOR + "STAGE2.json"))
    assert access["path"] == EYE and historical_result["raw_eye_reads"] == 1
    paths = (*OWN, *PRACTICE_FILES, PRIOR + "SHORTLIST.md", PRIOR + "STAGE2.json",
             PRIOR + "EYE_ACCESS.json", LAW_RECEIPT)
    checkpoint("STAGE0", status="FROZEN", raw_eye_reads=0, source_hashes={p: file_hash(p) for p in paths},
               input=dict(path=EYE, prior_commit=PACKET_COMMIT,
                          frozen_blob=git("rev-parse", f"{PACKET_COMMIT}:{EYE}"),
                          input_receipt=PRIOR + "EYE_ACCESS.json"),
               geometry=dict(lengths=f.lengths, forks=f.forks, windows=f.windows),
               seeds={**{arm: [seed(f"{arm}/{i}") for i in range(N)]
                         for arm in ("plant", *LAWS, "terminal-redraw")},
                      "known_key": seed("known-key"), "eye_draws": seed("eye-draws")},
               control_profiles={law: [[prior[law]["key_seed"], prior[law]["profile_seed"]],
                                       [seed(law + "/backup-key"), seed(law + "/backup-profile")]]
                                 for law in LAWS},
               variants=VARIANTS, framing="Strip one frame glyph. The last body glyph is the observed trailer.",
               rule="Discovery order over the payload, excluding the predecessor glyph entirely. For physical "
                    "zero-based payload positions i and f_i, use sum((i+offset)*(i-f_i)) modulo list length. "
                    "An eligible body has length >=3 and a nonempty list; require 9 eligible bodies and 9/9.",
               plants="Use fresh keyed rank payloads and frozen window templates. To test both interpretations "
                      "on the same 20 decks, resample unprotected tails until their checksums coincide. "
                      "Additionally use 100 unconditional supplied-key messages per variant and require exact replay.",
               controls="20 matched W4, Separator16 and terminal-redraw decks. W4 and Separator16 reuse the "
                        "1957 geometry recipe and get fresh resets and background ranks. Terminal redraw keeps "
                        "each prefix and samples uniformly over 83 names excluding the predecessor, constrained "
                        "by the endpoint equality pattern within every protected span and its one-cell halo. "
                        "All 18 listed windows, exact fork depths and no doubles must survive.",
               cases=N, min_plants_per_variant=MIN_PLANTS, min_rejections_per_control_per_variant=MIN_REJECTIONS,
               attempts_cap=CAP, plant_attempts_cap_per_body=PLANT_CAP, null_draws=NULL_DRAWS, family_alpha=str(ALPHA), per_variant_alpha=str(ARM_ALPHA),
               exact_chance="Poisson-binomial tail under independent uniform choices from each discovery list "
                            "(1/list length). Also report exact conditional terminal-domain tails and an inclusive "
                            "add-one Monte Carlo upper tail for the maximum match count over the variants.",
               eye_decision="Best variant by smallest discovery-list tail, ties in frozen variant order. "
                            "Any mismatch excludes that variant as a universal rule. Partial matches are notable "
                            "only at the Bonferroni bar and matched family tail <= family alpha. A full match "
                            "is an exploratory framing flag subject to those same two reference bars.",
               one_worker=True)


def verified():
    origin = on_origin(rel("START.json"), rel("STAGE0.json"), *OWN)
    frozen = read(OUT / "STAGE0.json")
    assert all(file_hash(path) == sha for path, sha in frozen["source_hashes"].items())
    return origin, frozen


def spans(f):
    protected = [[] for _ in f.lengths]
    for i, s, j, t, w in f.windows:
        protected[i].append((max(0, s - 1), min(f.lengths[i], s + w + 1)))
        protected[j].append((max(0, t - 1), min(f.lengths[j], t + w + 1)))
    return protected


def terminal_domains(panel, f):
    assert all(cut < len(body) for cut, body in zip(f.cuts(True), panel, strict=True))
    local_spans = spans(f)
    # On this frozen geometry the last cells cannot change any detector guard or fork.
    assert all(stop < n for n, ranges in zip(f.lengths, local_spans, strict=True) for _, stop in ranges)
    return [terminal_domain(body, ranges) for body, ranges in zip(panel, local_spans, strict=True)]


def combined_plant(base, f, seed_value):
    rng = Random(seed_value)
    order = rng.sample(range(CARDS), CARDS)
    naming = rng.sample(range(CARDS), CARDS)
    pinned = f.protected()
    panel = []
    attempts = []
    for i, source in enumerate(base):
        for attempt in range(1, PLANT_CAP + 1):
            tick()
            row = [naming[glyph] for glyph in source[:-1]]
            for t in range(len(row)):
                if (i, t) in pinned:
                    continue
                neighbors = row[max(0, t - 1):t] + row[t + 1:t + 2]
                row[t] = rng.choice([glyph for glyph in range(CARDS) if glyph not in neighbors])
            if len({reference_trailer(row, offset) for offset in VARIANTS.values()}) == 1:
                break
        else:
            raise TimeoutError(f"No shared-checksum practice payload for body {i + 1} in {PLANT_CAP} proposals")
        ranks = to_ranks(row, order)
        body = encode(ranks, order, VARIANTS["zero-based"])
        assert body[:-1] == row
        for offset in VARIANTS.values():
            assert encode(ranks, order, offset) == body
            assert decode(body, order, offset) == ranks
        panel.append(body)
        attempts.append(attempt)
    audit(panel, f, "anchors")
    return panel, attempts


def roundtrips(seed_value, f):
    rng = Random(seed_value)
    separate = {name: 0 for name in VARIANTS}
    for name, offset in VARIANTS.items():
        for case in range(100):
            tick()
            length = f.lengths[case % len(f.lengths)]
            order = rng.sample(range(CARDS), CARDS)
            ranks = [rng.randrange(CARDS)] + [rng.randrange(CARDS - 1) for _ in range(length - 2)]
            body = encode(ranks, order, offset)
            assert from_ranks(ranks, order) == body[:-1]
            assert decode(body, order, offset) == ranks
            assert all(a != b for a, b in zip(body, body[1:]))
            rename = rng.sample(range(CARDS), CARDS)
            image = [rename[glyph] for glyph in body]
            assert trailer(image[:-1], offset)[0] == image[-1]
            corrupt = body[:-1] + [next(g for g in order if g not in body[-2:])]
            assert decode(corrupt, order, offset) is None
            other = next(value for value in VARIANTS.values() if offset != value)
            separate[name] += trailer(body[:-1], other)[0] != body[-1]
    assert min(separate.values()) > 0
    assert terminal_domain([0, 1, 0, 2, 0], [(0, 5)]) == [0]
    assert len(terminal_domain([0, 1, 0, 2, 3], [(0, 5)])) == 80
    return separate


def profiles(f, frozen):
    from nc1957_decks import domains, exact_key
    from nc1957_geometry import profile

    sheets = {}
    receipts = {}
    for law in LAWS:
        failures = []
        for key_seed, profile_seed in frozen["control_profiles"][law]:
            tick()
            print("Rebuilding geometry", law, profile_seed, flush=True)
            key = exact_key(law, key_seed, tick)
            try:
                base, meta = profile(f, profile_seed, tick, domains(law, f, key))
            except TimeoutError as error:
                failures.append(str(error))
                continue
            receipts[law] = dict(meta, key_seed=key_seed, profile_seed=profile_seed,
                                 sha256=digest(base), key_sha256=digest(key), failures=failures)
            sheets[law] = base, key
            break
        else:
            raise TimeoutError(f"{law} exhausted frozen geometry recipes: {failures}")
    return sheets, receipts


def redraw(panel, domains, rng):
    return [body[:-1] + [rng.choice(domain)] for body, domain in zip(panel, domains, strict=True)]


def count(rows):
    return sum(row["match"] for row in rows)


def practice():
    from nc1957_decks import exact_deck

    tick()
    disk_check()
    origin, frozen = verified()
    f = frame()
    checkpoint("STAGE1_START", status="AFTER_FREEZE_PUSH", raw_eye_reads=0, origin=origin)
    separate = roundtrips(frozen["seeds"]["known_key"], f)
    matched, metadata = profiles(f, frozen)
    cases = []
    for i in range(N):
        tick()
        plant, proposals = combined_plant(matched["W4"][0], f, frozen["seeds"]["plant"][i])
        rng = Random(frozen["seeds"]["terminal-redraw"][i])
        null = redraw(plant, terminal_domains(plant, f), rng)
        arms = [("plant", plant, proposals), ("terminal-redraw", null, 1)]
        for law in LAWS:
            base, key = matched[law]
            panel, attempts = exact_deck(base, f, key, law, frozen["seeds"][law][i], tick, CAP)
            arms.append((law, panel, attempts))
        for arm, panel, attempts in arms:
            audit(panel, f, "anchors")
            hits = {name: count(rows) for name, rows in score(panel).items()}
            cases.append(dict(case=i + 1, arm=arm, hits=hits, proposals=attempts, sha256=digest(panel)))

    def total(arm, name, passed):
        return sum((row["hits"][name] == 9) == passed for row in cases if row["arm"] == arm)

    gates = {name: dict(plant=total("plant", name, True),
                        **{law: total(law, name, False) for law in (*LAWS, "terminal-redraw")})
             for name in VARIANTS}
    passed = all(cell["plant"] >= MIN_PLANTS and all(
        cell[law] >= MIN_REJECTIONS for law in (*LAWS, "terminal-redraw")) for cell in gates.values())
    checkpoint("STAGE1", status="PASS" if passed else "FAIL", raw_eye_reads=0, counts=gates,
               cases=N, rows=cases, known_key_distinct_trailer_messages=200 + 9 * N,
               law_roundtrips=2 * 9 * N, known_key_ranks_reject_single_mutated_trailer=200,
               independent_variant_disagreements=separate, geometry_profiles=metadata, origin=origin)


def freeze_eye():
    tick()
    origin, frozen = verified()
    pilot = read(OUT / "STAGE1.json")
    assert pilot["status"] == "PASS" and pilot["raw_eye_reads"] == 0
    checkpoint("EYE_FREEZE", status="GATE_PASSED", raw_eye_reads=0, origin=origin,
               input=frozen["input"], bindings={p: file_hash(OUT / p) for p in ("STAGE0.json", "STAGE1.json")})


def fraction(value):
    return dict(exact=str(value), probability=float(value))


def eye():
    tick()
    disk_check()
    _, frozen = verified()
    origin = on_origin(rel("EYE_FREEZE.json"), rel("STAGE1.json"))
    bound = read(OUT / "EYE_FREEZE.json")
    assert all(file_hash(OUT / p) == val for p, val in bound["bindings"].items())
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    f = frame()
    checkpoint("EYE_ACCESS", status="SINGLE_FROZEN_READ", input=bound["input"], origin=origin)
    payload = (ROOT / EYE).read_bytes()
    assert sha1(f"blob {len(payload)}\0".encode() + payload).hexdigest() == bound["input"]["frozen_blob"]
    panel = parse(payload, f)
    audit(panel, f, True)
    observed = score(panel)
    domains = terminal_domains(panel, f)
    details = {}
    reference = {}
    for name, rows in observed.items():
        hits = count(rows)
        probs = [Fraction(1, row["list_length"]) for row in rows]
        terminal_probs = [Fraction(int(row["predicted"] in domain), len(domain))
                          for row, domain in zip(rows, domains, strict=True)]
        reference[name] = exact = tail(probs, hits)
        details[name] = dict(bodies=rows, matches=hits, decision="COMPATIBLE" if hits == 9 else "EXCLUDED",
                             discovery_tail=fraction(exact), discovery_bonferroni=fraction(min(1, exact * len(VARIANTS))),
                             terminal_exact_tail=fraction(tail(terminal_probs, hits)),
                             discovery_minimum_notable_matches=next(
                                 (k for k in range(10) if tail(probs, k) <= ARM_ALPHA), None))
    best = min(VARIANTS, key=lambda name: reference[name])
    maximum = max(d["matches"] for d in details.values())
    rng = Random(frozen["seeds"]["eye_draws"])
    max_hist = Counter()
    best_hist = Counter()
    for _ in range(NULL_DRAWS):
        tick()
        null = redraw(panel, domains, rng)
        hits = {name: sum(body[-1] == row["predicted"] for body, row in zip(null, rows, strict=True))
                for name, rows in observed.items()}
        max_hist[max(hits.values())] += 1
        best_hist[hits[best]] += 1
    matched_ge = sum(n for k, n in max_hist.items() if k >= maximum)
    best_ge = sum(n for k, n in best_hist.items() if k >= details[best]["matches"])
    matched_p = Fraction(matched_ge + 1, NULL_DRAWS + 1)
    notable = reference[best] <= ARM_ALPHA and matched_p <= ALPHA
    verdict = "FLAGGED" if maximum == 9 and notable else (
        "COMPATIBLE_UNFLAGGED" if maximum == 9 else "EXCLUDED")
    checkpoint("STAGE2", status=verdict, tier="EXPLORATORY", raw_eye_reads=1,
               readable_text=False, variants=details, best_variant=best, matches=maximum,
               family_alpha=str(ALPHA), per_variant_alpha=str(ARM_ALPHA), notable=notable,
               terminal_domain_sizes=list(map(len, domains)), null_draws=NULL_DRAWS,
               null_maximum_histogram=dict(max_hist), null_best_variant_histogram=dict(best_hist),
               null_maximum_at_least_observed=matched_ge, null_best_at_least_observed=best_ge,
               null_maximum_tail=fraction(matched_p),
               null_best_variant_tail=fraction(Fraction(best_ge + 1, NULL_DRAWS + 1)), origin=origin)


if __name__ == "__main__":
    actions = {"freeze": freeze, "practice": practice, "freeze-eye": freeze_eye, "eye": eye}
    actions[argv[1]]()
