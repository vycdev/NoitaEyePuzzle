"""Run the five gated Site Anchor stages using repository-local receipts."""

import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import product
import json
from math import factorial, log2
import os
from random import Random
from time import process_time

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

RECORDED = ROOT / "results/siteanchor_1800_20261126"
WORK = ROOT / "generated/siteanchor_1800"
REPLAY = os.environ.get("SA1800_REPLAY") == "1"
OUT = WORK / "replay" if REPLAY else RECORDED
WORK.mkdir(parents=True, exist_ok=True)
if not (WORK / ".gitignore").exists():
    (WORK / ".gitignore").write_text("*\n")
environment(WORK / "tmp")

import numpy as np

from cz1759_model import prefix_lengths
from el1774_model import LANGUAGES, N, Practice, measure
from el1774_run import EYE_VALUES, FRAME
from gl1799_profile import by_residue, count_profile
from nj1775_model import bank, bank_count, practice_draw
from sa1800_model import check_move, check_signature, emitted_destination, full_moves, slow_profile
from sa1800_sources import git, read_book, select, split_book
from sa1800_stat import ALPHA, components, direction, placement, score

GL = ROOT / "results/gaplayout_1799_20261126"
ARCHIVED_PROFILE = GL / "EYE_PROFILE.json"
ARCHIVED_B4 = GL / "B4_CONTROLS.json"
OLD_1319 = ROOT / "results/idprior_1319_20261111/POWER.json"
LAYOUTS = ("random", "no-adjacent")
BASELINES = ("L1249", "W4")
STAGE1_COUNT = 20
PILOT_COUNT = 10
EYE_COMPARISON_COUNT = 200
ATTEMPTS = 4096
SHUFFLE_ATTEMPTS = 4096
SHAPES = tuple(read(RECORDED / "MENU.json")["members"])


@cache
def started():
    return read(OUT / "START.json")


def check():
    if awake() >= started()["deadline_awake"]:
        raise TimeoutError("Three-hour measured awake budget expired")


def checkpoint(name, status, **fields):
    check()
    path = OUT / f"{name}.json"
    if path.is_file():
        if name.endswith("_START"):
            return read(path)
        raise FileExistsError(path)
    entry = dict(status=status, utc=utc(), awake_seconds=round(awake() - started()["start_awake"], 3),
                 cpu_seconds=round(process_time(), 3), **fields)
    write(path, entry)
    print(f'{name} {status} at {entry["awake_seconds"]:.3f} awake seconds', flush=True)
    return entry


def seed(*parts, namespace="SITEANCHOR1800"):
    label = "/".join((namespace, *map(str, parts)))
    return int.from_bytes(sha256(label.encode()).digest()[:8], "big")


@cache
def frame():
    return read(FRAME)["framing"]


@cache
def archived_controls():
    cells = read(ARCHIVED_B4)
    assert cells["count"] == EYE_COMPARISON_COUNT
    by_key = {(row["law"], row["language"]): row for row in cells["cells"]}
    assert set(by_key) == set(product(BASELINES, LANGUAGES))
    return cells["possible"], by_key


def audit_archived_count():
    """Reconstruct the count from published gap bins and the public reset tree."""
    saved = read(ARCHIVED_PROFILE)
    lengths = frame()["lengths"]
    gap_counts = saved["equal_by_gap"]
    old = read(OLD_1319)["eye"]
    cuts = [0] * len(lengths)
    for left, right, depth in frame()["opening_pairs"]:
        cuts[max(left, right)] = max(cuts[max(left, right)], depth)
    opportunities = [0] * max(lengths)
    for length, cut in zip(lengths, cuts, strict=True):
        for later in range(max(cut, 1), length):
            for earlier in range(later):
                opportunities[later - earlier] += 1
    assert cuts == old["cuts"] == saved["cuts"]
    assert opportunities == saved["possible_by_gap"]
    assert {gap: gap_counts[int(gap)] for gap in old["by_gap"]} == old["by_gap"]
    for source_name, array in (("equal", gap_counts), ("possible", opportunities)):
        assert by_residue(np.asarray(array), N).tolist() == saved[source_name]
    assert (sum(gap_counts), sum(opportunities)) == (678, 57686)
    assert gap_counts[1] == 0
    return dict(returns=sum(gap_counts), opportunities=sum(opportunities),
                gap_bins=len(opportunities), residue_bins=N, overlap_cuts=cuts,
                legacy_bins_matched=len(old["by_gap"]), raw_eye_reads=0,
                reconstruction="Published gap counts, independent pair opportunities from opening frame. No glyph read.")


def stage0():
    revision = (read(RECORDED / "STAGE0_START.json")["repo_revision"]
                if REPLAY else git("rev-parse", "HEAD"))
    checkpoint("STAGE0_START", "RUNNING", repo_revision=revision, raw_eye_reads=0)
    pins = [FRAME, ARCHIVED_PROFILE, ARCHIVED_B4, OLD_1319, GL / "B4_PROTOCOL.json",
            GL / "PILOT_PROTOCOL.json", GL / "B4.json", OUT / "MENU.json",
            ROOT / "scripts/gl1799_profile.py", ROOT / "scripts/gl1799_eye.py",
            ROOT / "scripts/nj1775_model.py", ROOT / "scripts/el1774_model.py"]
    archive_replay = audit_archived_count()
    audits = {}
    for shape in SHAPES:
        check()
        audits[shape] = check_move(shape, seed)
    distinction = check_signature(SHAPES)
    rng = Random(seed("counter"))
    root = rng.choices(range(N), k=18)
    replay = slow_profile([root + rng.choices(range(N), k=size) for size in (32, 41, 35)], N)
    checkpoint("STAGE0", "PASS", audits=audits, short_return_laws=distinction,
               independent_counter=dict(returns=replay[0], opportunities=replay[1]),
               archive_replay=archive_replay, inputs=[pin(path) for path in pins])


@cache
def books():
    return read(OUT / "SOURCES.json")["selected"]


@cache
def practice(stage):
    bodies = {spec["id"]: split_book(read_book(spec, WORK), stage)
              for lang in LANGUAGES for spec in books()[lang]}
    return Practice(frame(), bodies)


@cache
def source(stage, lang, index):
    spec = books()[lang][index % len(books()[lang])]
    text, offsets = practice(stage).source(spec, seed(stage, lang, index, "prose"))
    return text, dict(book=spec["id"], offsets=offsets)


def member_draw(stage, shape, lang, index, layout, attempt, require_zero=False):
    check()
    text, source_id = source(stage, lang, index)
    readers = bank(layout, seed(stage, lang, layout, index, attempt, "bank"))
    destinations = [emitted_destination(shape, r) for r in readers]
    predicted = sum(destinations[a] == readers[b] for body in text for a, b in zip(body, body[1:]))
    if require_zero and predicted:
        return None, predicted, source_id
    reset = Random(seed(stage, lang, index, attempt, "naming")).sample(range(N), N)
    moves = full_moves(shape, readers)
    ciphertext = practice(stage).replay(text, reset, moves, readers)
    doubles = sum(a == b for body in ciphertext for a, b in zip(body, body[1:]))
    assert doubles == predicted
    return ciphertext, doubles, source_id


def cell_summary(metrics):
    by_key = {name: [row[name] for row in metrics] for name in EYE_VALUES}
    return dict(decks=len(metrics), zero_doubles=by_key["doubles"].count(0),
                ranges={name: [min(values), max(values)] for name, values in by_key.items()},
                medians={name: float(np.median(values)) for name, values in by_key.items()})


def b4_replay():
    """Recover flatness and domains for the exact retained 1799 B4 decks."""
    available, b4 = archived_controls()
    archived_specs = read(GL / "PILOT_PROTOCOL.json")["books"]["selected"]
    archived_books = {lang: archived_specs[lang]["plant"] for lang in LANGUAGES}
    corpus = {spec["id"]: read_book(spec, WORK) for spec in archived_books.values()}
    controls = Practice(frame(), corpus)
    reports = []
    for law, lang in product(BASELINES, LANGUAGES):
        row = b4[law, lang]
        spec = archived_books[lang]
        assert row["book"] == spec["id"]
        metrics = []
        for i, tries in enumerate(row["attempts"]):
            check()
            draw = ("B4", law, lang, i)
            text, _ = controls.source(spec, seed(*draw, "source", namespace="GAPLAYOUT1799"))
            readers = bank("no-adjacent", seed(*draw, tries - 1, "bank", namespace="GAPLAYOUT1799"))
            stats, cipher = practice_draw(controls, text, law, readers,
                                          seed(*draw, tries - 1, "key", namespace="GAPLAYOUT1799"))
            profile = count_profile(cipher, N)
            assert stats["doubles"] == 0 and profile["equal"].tolist() == row["profiles"][i]
            assert profile["possible"].tolist() == available
            metrics.append(stats)
        assert len(metrics) == EYE_COMPARISON_COUNT
        reports.append(dict(law=law, language=lang, book=spec["id"], exact_profile_replays=len(metrics),
                            archived_draws_until_200=sum(row["attempts"]), **cell_summary(metrics)))
    return reports


def stage1():
    precheck = read(OUT / "STAGE0.json")
    assert precheck["status"] == "PASS"
    for item in precheck["inputs"]:
        verify(item)
    checkpoint("STAGE1_START", "RUNNING", per_member_language_layout=STAGE1_COUNT, eye_values=EYE_VALUES,
               admission="Exclude when all 80 decks double or when neither layout covers the Eye flatness in either language.",
               stage2_layout="Prefer non-adjacent then unrestricted, requiring at least one zero-double deck per language in the chosen cell.",
               generation="20 paired prose/initial keys per language and layout; never condition Stage 1 on doubles.")
    revision = read(OUT / "STAGE0_START.json")["repo_revision"]
    if not (OUT / "SOURCES.json").exists():
        checkpoint("SOURCES", "AUDITED", **select(WORK, revision, check))
    else:
        assert read(OUT / "SOURCES.json")["audited_revision"] == revision
    opportunities, _ = archived_controls()
    cells, details = [], []
    for shape, lang, layout in product(SHAPES, LANGUAGES, LAYOUTS):
        metrics, short_training = [], []
        for i in range(STAGE1_COUNT):
            cipher, doubles, source_id = member_draw(1, shape, lang, i, layout, 0)
            stats, observed = measure(cipher, check_domains=(i == 0))
            assert stats["doubles"] == doubles and observed == 69
            metrics.append(stats)
            if doubles == 0:
                profile = count_profile(cipher, N)
                assert profile["possible"].tolist() == opportunities
                short_training.append(profile["equal"].tolist())
            details.append(dict(member=shape, language=lang, layout=layout, index=i, **stats, **source_id))
        zero = [row for row in metrics if row["doubles"] == 0]
        cells.append(dict(member=shape, language=lang, layout=layout, **cell_summary(metrics),
                          zero_double_summary=cell_summary(zero) if zero else None,
                          training_profiles=short_training))
    admission = {}
    for shape in SHAPES:
        visible = [cell for cell in cells if cell["member"] == shape]
        target = EYE_VALUES["flatness"]
        flat_matches = {lang: any(row["ranges"]["flatness"][0] <= target <= row["ranges"]["flatness"][1]
                                 for row in visible if row["language"] == lang)
                        for lang in LANGUAGES}
        all_double = not any(row["zero_doubles"] for row in visible)
        good_layouts = [layout for layout in reversed(LAYOUTS)
                        if all(any(row["zero_doubles"] and row["layout"] == layout and row["language"] == lang
                                   for row in visible) for lang in LANGUAGES)]
        train_layouts = {lang: next((row["layout"] for layout in reversed(LAYOUTS) for row in visible
                                     if row["layout"] == layout and row["language"] == lang
                                     and row["zero_doubles"]), None)
                         for lang in LANGUAGES}
        # A survivor can still have only one observed language with natural
        # zero doubles. The pilot must try both languages, with a fixed layout.
        selected_layout = good_layouts[0] if good_layouts else next(
            (layout for layout in reversed(LAYOUTS) if layout in train_layouts.values()), None)
        admission[shape] = dict(excluded=all_double or not any(flat_matches.values()),
                                all_80_had_doubles=all_double, flatness_covered_by_language=flat_matches,
                                selected_layout=selected_layout, training_layouts=train_layouts)
    checkpoint("STAGE1", "COMPLETE", cells=cells, admission=admission, decks=details,
               b4_exact_replay=b4_replay())


def accepted_member(stage, shape, lang, index, layout):
    for attempt in range(ATTEMPTS):
        cipher, doubles, source_id = member_draw(stage, shape, lang, index, layout, attempt, require_zero=True)
        if doubles == 0:
            return cipher, attempt + 1, source_id
    return None, ATTEMPTS, source_id


def shuffled(ciphertext, shuffle_seed):
    """Uniform suffix shuffles conditional on counts, opening tree and zero doubles."""
    rng = Random(shuffle_seed)
    prefixes = [0] * len(ciphertext)
    for i, j, depth in frame()["opening_pairs"]:
        prefixes[i] = max(prefixes[i], depth + 1)
        prefixes[j] = max(prefixes[j], depth + 1)
    result, tries = [], []
    for old, fixed in zip(ciphertext, prefixes, strict=True):
        head, tail = old[:fixed], old[fixed:]
        for attempt in range(1, SHUFFLE_ATTEMPTS + 1):
            check()
            rng.shuffle(tail)
            candidate = head + tail
            if all(a != b for a, b in zip(candidate, candidate[1:])):
                result.append(candidate)
                tries.append(attempt)
                break
        else:
            raise RuntimeError("Count-preserving zero-double shuffle exhausted")
    assert prefix_lengths(result) == prefix_lengths(ciphertext)
    assert all(Counter(old) == Counter(new) for old, new in zip(ciphertext, result, strict=True))
    return result, tries


def frozen_controls(signature, lang, opportunities, by_key):
    return {law: score(by_key[law, lang]["profiles"], opportunities, signature) for law in BASELINES}


def evaluate(cipher, opportunities, signature, controls):
    profile = count_profile(cipher, N)
    assert profile["possible"].tolist() == opportunities
    value = float(score(profile["equal"], opportunities, signature))
    by_law = {law: placement(value, values) for law, values in controls.items()}
    return dict(score=value, profile=profile["equal"].tolist(), comparisons=by_law)


def stage2():
    stage1_result = read(OUT / "STAGE1.json")
    assert stage1_result["status"] == "COMPLETE"
    checkpoint("STAGE2_START", "RUNNING", num_per_language=PILOT_COUNT, alpha=ALPHA)
    opportunities, b4 = archived_controls()
    members = {}
    for shape, entry in stage1_result["admission"].items():
        if entry["excluded"]:
            continue
        layout = entry["selected_layout"]
        training = []
        for lang in LANGUAGES:
            actual_layout = entry["training_layouts"][lang]
            if actual_layout:
                row = next(row for row in stage1_result["cells"] if
                           (row["member"], row["language"], row["layout"]) == (shape, lang, actual_layout))
                training.append(row["training_profiles"])
        signature = direction(training, opportunities)
        members[shape] = dict(layout=layout, signature=signature, training_per_language=list(map(len, training)))
    frozen = checkpoint(
        "STATISTIC", "FROZEN_BEFORE_PILOT", members=members,
        score="Mean Stage 1 zero-double z residuals at residues 2..12, equally pooled by available language, unit L2 norm. Score = projected z + (B4 Pearson dispersion - 82)/(4*sqrt(164)). Both terms use all-return opportunity-weighted expectation.",
        scoring_code=pin(ROOT / "scripts/sa1800_stat.py"), counter=pin(ROOT / "scripts/gl1799_profile.py"),
        generation_code=[pin(ROOT / f"scripts/sa1800_{name}.py") for name in ("model", "run", "sources")],
        controls=pin(ARCHIVED_B4), sources=pin(OUT / "SOURCES.json"), training=pin(OUT / "STAGE1.json"),
        threshold="Per language 8/10 reject both B4 cells. At most 1/10 count-preserving nulls reject either B4 cell. Inclusive doubled min empirical tail, plus one, alpha=.05. Missing draws do not count and require all ten matched shuffles.",
        null="Per-message shuffle of emitted glyphs after its longest shared opening plus first branch glyph; reject adjacent equality. Preserve each body's counts, zero doubles and the opening tree.",
        generation=f"New disjoint book thirds between stages. Up to {ATTEMPTS} layout/key draws per preselected source, accepting first zero-double. All seeds are stated by sa1800_run.py.",
        eye_rule="Only powered members. 200 new zero-double decks per language and all four B4 groups. Use inclusive empirical range and plus-one lower, upper and doubled-min tails. Stage 4 requires within both member ranges and beyond both B4 ranges in each language.",
        raw_eye_reads=0,
    )
    cases, decision = [], {}
    for shape, spec in frozen["members"].items():
        cell_decisions = {}
        for lang in LANGUAGES:
            controls = frozen_controls(spec["signature"], lang, opportunities, b4)
            wins = Counter()
            for index in range(PILOT_COUNT):
                cipher, tries, source_id = accepted_member(2, shape, lang, index, spec["layout"])
                case = dict(member=shape, language=lang, index=index, key_attempts=tries, source=source_id)
                if cipher is not None:
                    mixed, shuffle_tries = shuffled(cipher, seed(2, shape, lang, index, "shuffle"))
                    plant = evaluate(cipher, opportunities, spec["signature"], controls)
                    null = evaluate(mixed, opportunities, spec["signature"], controls)
                    hits = {law for law in BASELINES if plant["comparisons"][law]["two_sided_p"] <= ALPHA}
                    nulls = {law for law in BASELINES if null["comparisons"][law]["two_sided_p"] <= ALPHA}
                    wins.update(["pairs"])
                    wins.update(f"plant_{law}" for law in hits)
                    wins.update(f"null_{law}" for law in nulls)
                    wins["plants_reject_both"] += len(hits) == len(BASELINES)
                    wins["nulls_reject_either"] += bool(nulls)
                    case.update(plant=plant, null=null, shuffle_attempts=shuffle_tries)
                cases.append(case)
            cell_decisions[lang] = dict(pairs=wins["pairs"], plants_reject_both=wins["plants_reject_both"],
                                        nulls_reject_either=wins["nulls_reject_either"],
                                        plants_by_group={law: wins[f"plant_{law}"] for law in BASELINES},
                                        nulls_by_group={law: wins[f"null_{law}"] for law in BASELINES},
                                        passed=(wins["pairs"] == PILOT_COUNT and wins["plants_reject_both"] >= 8
                                                and wins["nulls_reject_either"] <= 1))
        decision[shape] = dict(cells=cell_decisions, powered=all(cell["passed"] for cell in cell_decisions.values()))
    checkpoint("STAGE2", "COMPLETE", decision=decision, cases=cases)


def verify_frozen(frozen):
    for spec in [frozen[key] for key in ("scoring_code", "counter", "controls", "sources", "training")]:
        verify(spec)
    for spec in frozen["generation_code"]:
        verify(spec)


def stage3():
    pilot = read(OUT / "STAGE2.json")
    assert pilot["status"] == "COMPLETE"
    frozen = read(OUT / "STATISTIC.json")
    assert frozen["status"] == "FROZEN_BEFORE_PILOT"
    verify_frozen(frozen)
    powered = [shape for shape, entry in pilot["decision"].items() if entry["powered"]]
    checkpoint("STAGE3_START", "FROZEN", powered=powered, draws_per_language=EYE_COMPARISON_COUNT,
               statistic=pin(OUT / "STATISTIC.json"), power_result=pin(OUT / "STAGE2.json"),
               archive="Use the archived step 1799 profile once after sealing new practice scores.",
               raw_eye_reads=0)
    if not powered:
        checkpoint("STAGE3", "SKIPPED_NO_POWERED_MEMBER", comparisons=[], raw_eye_reads=0)
        return

    opportunities, b4 = archived_controls()
    sealed = []
    for shape, lang in product(powered, LANGUAGES):
        spec = frozen["members"][shape]
        rows, attempts, missing = [], [], []
        for index in range(EYE_COMPARISON_COUNT):
            cipher, tries, _ = accepted_member(3, shape, lang, index, spec["layout"])
            if cipher is None:
                missing.append(index)
            else:
                profile = count_profile(cipher, N)
                assert profile["possible"].tolist() == opportunities
                rows.append(profile["equal"].tolist())
            attempts.append(tries)
        sealed.append(dict(member=shape, language=lang, accepted=len(rows), attempts=attempts,
                           missing_indices=missing,
                           profiles_sha256=sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest(),
                           scores=score(rows, opportunities, spec["signature"]).tolist() if rows else []))
    checkpoint("STAGE3_SYNTHETIC", "SEALED", cells=sealed, raw_eye_reads=0)
    complete = [shape for shape in powered if all(
        row["accepted"] == EYE_COMPARISON_COUNT for row in sealed if row["member"] == shape)]
    if not complete:
        checkpoint("STAGE3", "INCOMPLETE_ZERO_DOUBLE_ADMISSION", comparisons=[], raw_eye_reads=0)
        return

    # This is the only new scoring of the archived Eye vector.
    profile_pin = next(item for item in read(OUT / "STAGE0.json")["inputs"]
                       if item["path"] == str(ARCHIVED_PROFILE.relative_to(ROOT)))
    verify(profile_pin)
    eye = read(ARCHIVED_PROFILE)
    assert eye["possible"] == opportunities
    _, dispersion = components(eye["equal"], opportunities)
    legacy = read(GL / "B4.json")
    assert all(abs(row["dispersion"]["eye"] - dispersion) < 1e-10 for row in legacy["cells"])
    computed_eye = {shape: float(score(eye["equal"], opportunities,
                                       frozen["members"][shape]["signature"])) for shape in complete}
    results = []
    for row in sealed:
        check()
        shape, lang = row["member"], row["language"]
        if shape not in complete:
            continue
        value = computed_eye[shape]
        controls = frozen_controls(frozen["members"][shape]["signature"], lang, opportunities, b4)
        null = {law: placement(value, scores) for law, scores in controls.items()}
        own = placement(value, row["scores"])
        inside_controls = [law for law, item in null.items() if item["inside"]]
        results.append(dict(member=shape, language=lang, eye_score=value, member_placement=own,
                            baseline_placement=null, inside_baselines=inside_controls))
    qualified = [shape for shape in complete if all(
        row["member_placement"]["inside"] and not row["inside_baselines"]
        for row in results if row["member"] == shape)]
    checkpoint("STAGE3", "COMPLETE" if complete == powered else "PARTIAL_ZERO_DOUBLE_ADMISSION",
               comparisons=results, powered_members=powered, compared_members=complete,
               stage4_qualified=qualified, eye_legacy_dispersion=float(dispersion),
               raw_eye_reads=0, eye_profile_score_evaluations=len(complete))


def stage4():
    stage3_result = read(OUT / "STAGE3.json")
    candidates = stage3_result.get("stage4_qualified", [])
    checkpoint("STAGE4_START", "CHECKING_SCOPE", admitted=candidates)
    if not candidates:
        checkpoint("STAGE4", "SKIPPED_NO_EXCLUSIVE_RANGE_MATCH", recovery_runs=0)
        return

    evidence = stage3_result["comparisons"]
    member = min(candidates, key=lambda shape: (max(
        place["two_sided_p"] for row in evidence if row["member"] == shape
        for place in row["baseline_placement"].values()), shape))
    spec = read(OUT / "STATISTIC.json")["members"][member]
    bank_states = bank_count(83, 27) if spec["layout"] == "no-adjacent" else factorial(83) // (
        factorial(27) * factorial(56))
    checkpoint(
        "STAGE4", "FROZEN_PROTOCOL_NOT_RUN", member=member, layout=spec["layout"], recovery_runs=0,
        model=pin(OUT / "MENU.json"), statistic=pin(OUT / "STATISTIC.json"),
        nominal_bits=dict(deck=log2(factorial(83)), unordered_bank=log2(bank_states),
                          letter_order=log2(factorial(27)), unnamed_total=log2(factorial(83) * bank_states),
                          named_total=log2(factorial(83) * bank_states * factorial(27))),
        cases="One fresh English and one fresh Finnish 1027-character practice deck plus one count-preserving zero-double suffix shuffle for each. Audit new books before generation, use intact source framing and common reset, two frozen practice seeds 1800401 and 1800402, separate answer files. Solver sees only the glyphs and the entire declared model.",
        solver="CP-SAT in practice-only mode. Use ordered reader coordinates, all-different and the chosen layout restriction. Give each glyph one unknown initial coordinate, all different. Track glyph coordinates through the shared-prefix trie, using modular arithmetic and the finite list of affected offsets for local moves, reified index inequalities for front, and one modular reflection for reflect. Fuse common reset-prefix states. The emitted glyph must occupy that reader before the update. Canonicalise increasing unnamed readers, and for translation-invariant shapes fix the first emitted glyph at site 0. Choose the first legal witness in deterministic order. Read unnamed source tokens by replay. Apply a frozen character fourgram name scorer trained on disjoint reference books with 16 fixed-seed, 30000-move swap restarts.",
        caps="One CP-SAT worker, fixed seed 1800400, 600 awake seconds per case and 60 additional seconds for naming. Verify an inverse witness and exact nine-message forward encryption in a separate evaluator. Seal both witness and text or cap before answer release.",
        pilot_success="Both plants must have at least 98% correct named characters, all differences must re-encrypt under a legal key, and both shuffles must yield no sustained readable output. This is a two-case practice prerequisite. The actual-input gate remains 3 of 4 fresh plants, matched nulls and proven equivalence under frozen settings.",
    )


def main():
    commands = (stage0, stage1, stage2, stage3, stage4)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=int, choices=range(len(commands)))
    args = parser.parse_args()
    if REPLAY:
        if args.stage > 2:
            parser.error("Replay mode stops after the synthetic power pilot")
        OUT.mkdir(parents=True, exist_ok=True)
        if not (OUT / "START.json").is_file():
            start = awake()
            write(OUT / "START.json", dict(start_utc=utc(), start_awake=start,
                                           deadline_awake=start + 10800, cap_seconds=10800))
            for name in ("MENU.json", "SOURCES.json"):
                (OUT / name).write_bytes((RECORDED / name).read_bytes())
    if (OUT / f"STAGE{args.stage}.json").is_file():
        parser.error(f"Stage {args.stage} already has a checkpoint in {OUT.relative_to(ROOT)}")
    check()
    commands[args.stage]()


if __name__ == "__main__":
    main()
