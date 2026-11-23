"""Commit the practice rule, seal decisions, then open the trial answers."""

from pathlib import Path
import sys

from fm1577_common import read, replay, utc, write
from ore1638_checks import legal_witness
from s770_1650_panel import grade
from sr1652_develop import select_panel
from sr1652_inputs import TRIAL, TRIAL_SOURCE_RECEIPTS, earlier_sources, pack_trial, trial_sources
from sr1652_panel import exact_in_pool, prefix, reading_hash, summary, test_panel
from sr1652_rule import MIN_DEVELOPMENT_GAP, REFERENCE_LIFT, REFERENCE_QUANTILE, SHUFFLES
from sr1652_runtime import CUTS, HIST, OLD, OUT, RESERVE, ROOT, RULE, SITES, WORK, checked, child, pin, stage

FREEZE = OUT / "FREEZE.json"
PRACTICE = WORK / "FREEZE.json"
INPUTS = OUT / "TRIAL_INPUTS.json"
DECISIONS = OUT / "SEALED_DECISIONS.json"
SEAL = OUT / "DECISION_SEAL.json"
MIN_CORRECT = 1007
PLANTS = [row[0] for row in TRIAL]
ORDER = PLANTS + [label + "-shuffle" for label in PLANTS]
CONTROL_SEEDS = {label: 1652250+i for i, label in enumerate(PLANTS)}
NULL_SEEDS = {label: [1652400+2*i, 1652401+2*i] for i, label in enumerate(ORDER)}
SCRIPTS = ("runtime", "rule", "pool", "prefix", "panel", "inputs", "develop", "trial")


def freeze():
    pilot = read(OUT / "DEVELOPMENT.json")
    assert pilot["passed"] and pilot["separation_bits"] >= MIN_DEVELOPMENT_GAP
    assert not FREEZE.exists() and not INPUTS.exists()
    history = read(HIST / "FREEZE.json")
    seeds = [dict(label=label, language=lang, work=work, seed=seed) for label, lang, work, seed in TRIAL]
    paths = [ROOT / "scripts" / f"sr1652_{name}.py" for name in SCRIPTS]
    paths += [ROOT / "scripts" / name for name in ("s770_1650_panel.py", "s770_1650_run.py")]
    paths += [OUT / name for name in ("START.json", "CHECKS.json", "DEV_SOURCES.json",
                                      "DEV_INPUTS.json", "DEVELOPMENT.json", "POOL_PARITY.json")]
    paths += [HIST / "FREEZE.json", OLD / "FRESH_FREEZE.json",
              ROOT / "results/boundaryread29_1619_20261122/FREEZE.json",
              ROOT / "results/freshgate960_1605_20261122/SOURCES.json"]
    paths += [ROOT / name for name in TRIAL_SOURCE_RECEIPTS]
    cfg = dict(
        utc=utc(), files=[pin(path) for path in paths], models=history["models"],
        native=read(OUT / "CHECKS.json")["native"], prefix=read(OUT / "CHECKS.json")["prefix"],
        law=dict(cards=29, alphabet=27, max_moved=4, readers=SITES, adjacent_distinct=True,
                 supplied_cuts=CUTS, supplied_letters=770, framing="nine independent body resets"),
        stock=dict(source_step=1648, rule=RULE),
        absolute=dict(
            allowed_stock_reasons=["insufficient variation", "insufficient matched null evidence"],
            candidate="sole reading, or unique stock winner with all applicable stock score guards",
            score="minimum mean conditional log2 probability of non-supplied letters over all reopened bodies",
            reference="per body, shuffle only the non-supplied letters with their counts preserved",
            shuffle_seed="first eight SHA-256 bytes of crib encoded as integer symbols or 255 when hidden",
            reference_shuffles=SHUFFLES, reference_quantile=REFERENCE_QUANTILE,
            min_reference_lift_bits=REFERENCE_LIFT, min_mean_log2_bits=pilot["threshold"],
            calibration="midpoint between worst exact development singleton and strongest legal control",
            control_max=pilot["max_control_score"], true_min=pilot["min_true_score"],
            development_gap=pilot["separation_bits"]),
        row_pool=dict(
            source_step=1642, wrapper_step=1650, max_changed_rows=1, stock_boundary_glyphs=False,
            reopen="first unreadable body or body with worst score on its unsupplied suffix",
            other_bodies="pin full replay if readable, otherwise reopen only after crop"),
        trial=dict(
            plants=seeds, order=ORDER, public_source_hashes=trial_sources(), full_shuffle_seeds=CONTROL_SEEDS, matched_null_seeds=NULL_SEEDS,
            packet_sources="public disjoint titles, one seeded window per ninth, no model conditioning",
            shuffle="repeat-free glyph permutation of each selected suffix, with counts preserved",
            matched_references="both nulls for the query, the other null for each null",
            budgets=dict(hard_awake=10800, prefix_inclusive=900, pool=300, workers=1, closeout_reserve=RESERVE),
            stop_on_consecutive_prefix_caps=2, required_plants=3, required_correct=MIN_CORRECT,
            full_body_reencryption_required=9, allowed_control_picks=0,
            all_controls_must_complete=True))
    write(FREEZE, cfg)
    PRACTICE.write_bytes(FREEZE.read_bytes())


def committed_freeze():
    checked(pin(FREEZE), PRACTICE)
    child("verify-freeze-head-" + sys.argv[1], ["git", "show", f"HEAD:{FREEZE.relative_to(ROOT)}"], 30)
    assert (WORK / "tmp" / f"verify-freeze-head-{sys.argv[1]}.log").read_bytes() == FREEZE.read_bytes()
    frozen = read(FREEZE)
    for spec in [*frozen["files"], *frozen["models"], *frozen["native"]]:
        checked(spec)
    return frozen


def inputs():
    frozen = committed_freeze()
    assert not INPUTS.exists() and not DECISIONS.exists()
    dev_sources = read(OUT / "DEV_SOURCES.json")["sources"]
    pack_trial(TRIAL, [*earlier_sources(), *dev_sources.values()], frozen["trial"]["full_shuffle_seeds"],
               ("TRIAL_SOURCES.json", INPUTS.name), frozen["trial"]["public_source_hashes"])
    write(OUT / "INPUT_SEAL.json", dict(utc=utc(), inputs=pin(INPUTS),
                                        sources=pin(OUT / "TRIAL_SOURCES.json"), freeze=pin(FREEZE),
                                        all_round_trips_verified=True))


def guard_answers():
    def audit(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, Path)):
            path = Path(args[0].decode() if isinstance(args[0], bytes) else args[0]).resolve()
            if path.is_relative_to(WORK) and (path.name.endswith(".answer.json")
                                             or path.is_relative_to(WORK / "sources")):
                raise PermissionError(f"Trial solver accessed a sealed input: {path.name}")

    sys.addaudithook(audit)


def solve():
    frozen = committed_freeze()
    assert not DECISIONS.exists() and not SEAL.exists()
    guard_answers()
    input_seal = read(OUT / "INPUT_SEAL.json")
    assert input_seal["freeze"] == pin(FREEZE)
    manifest = read(checked(input_seal["inputs"]))
    cutoff = frozen["absolute"]["min_mean_log2_bits"]
    outcomes = {}
    status, consecutive = "COMPLETE", 0
    try:
        for label in frozen["trial"]["order"]:
            with stage("Stage 3 " + label):
                spec = manifest[label]
                packet = read(checked(spec["packet"]))
                result, key = prefix(label, packet)
                outcomes[label] = dict(prefix=result, pools=None)
                consecutive = consecutive+1 if result["solver_status"] == "TIME_CAP" else 0
                if consecutive == frozen["trial"]["stop_on_consecutive_prefix_caps"]:
                    status = "STOP_TWO_PREFIX_CAPS"
                    break
                if key is None:
                    continue
                names = ["null0", "null1"]
                panel = test_panel(label, packet, key, spec["language"],
                                   frozen["trial"]["matched_null_seeds"][label], roles=names)
                results = panel["results"]
                choices = select_panel(results, names, cutoff)
                records = {}
                for role, (candidate, reason, branch, references) in choices.items():
                    selection = None
                    request = read(checked(results[role]["request"]))
                    if candidate is not None:
                        target = request["packet"]
                        assert legal_witness(target, candidate) == replay(target, candidate, "W4") == 9
                        path = WORK / "keys" / f"{label}-{role}-selection.json"
                        write(path, candidate)
                        selection = pin(path)
                    records[role] = dict(**summary(results[role]), decision=dict(
                        selected=selection, reading_sha256=reading_hash(candidate) if candidate else None,
                        reason=reason, branch=branch, references=references))
                outcomes[label].update(pools=records, weak_body=panel["weak_body"], shuffles=panel["shuffles"],
                                       direct_suffix_scores=panel["scores"])
    except TimeoutError:
        status = "STOP_GLOBAL_AWAKE_LIMIT"
    finally:
        if sys.exc_info()[0] is not None:
            status = "STOP_WORKER_ERROR"
        write(DECISIONS, dict(utc=utc(), status=status, freeze=pin(FREEZE), input_seal=pin(OUT / "INPUT_SEAL.json"),
                               outcomes=outcomes, unrun=[label for label in ORDER if label not in outcomes]))
        write(SEAL, dict(utc=utc(), decisions=pin(DECISIONS), answer_reads_by_solver=0))


def grade_trial():
    frozen = committed_freeze()
    seal = read(SEAL)
    decisions = read(checked(seal["decisions"]))
    assert decisions["freeze"] == pin(FREEZE)
    assert decisions["input_seal"] == pin(OUT / "INPUT_SEAL.json")
    manifest = read(checked(read(OUT / "INPUT_SEAL.json")["inputs"]))
    row = {}
    shuffles_resolved = shuffles_picked = matched_complete = matched_picked = 0
    for label, outcome in decisions["outcomes"].items():
        pools = outcome["pools"]
        if pools:
            matched_complete += sum(pools[role]["status"] == "COMPLETE" for role in ("null0", "null1"))
            matched_picked += sum(bool(pools[role]["decision"]["selected"]) for role in ("null0", "null1"))
        if label not in PLANTS:
            shuffles_resolved += bool(pools and pools["query"]["status"] == "COMPLETE")
            shuffles_picked += bool(pools and pools["query"]["decision"]["selected"])
            continue
        record = dict(prefix_key_found=outcome["prefix"]["solver_status"] == "SAT",
                      exact_reading_in_pool=None, rule_picked_correctly=False, selection=None)
        if pools:
            spec = manifest[label]
            packet = read(checked(spec["packet"]))
            answer = read(checked(spec["answer"]))
            assert legal_witness(packet, answer) == 9
            query = pools["query"]
            exact = exact_in_pool(query, answer["plaintext"])
            selection = query["decision"]["selected"]
            selected = read(checked(selection)) if selection else None
            audit = grade(packet, answer, selected)
            record.update(exact_reading_in_pool=exact, selection=audit,
                          rule_picked_correctly=audit["qualified"])
            if selected:
                assert query["decision"]["reading_sha256"] == reading_hash(selected)
        row[label] = record
    picked = sum(item["rule_picked_correctly"] for item in row.values())
    passed = (decisions["status"] == "COMPLETE" and picked >= frozen["trial"]["required_plants"]
              and shuffles_resolved == 4 and matched_complete == 16 and shuffles_picked == matched_picked == 0)
    write(OUT / "TRIAL_GRADES.json", dict(utc=utc(), decisions=seal["decisions"], passed=passed,
          prefix_keys_found=sum(item["prefix_key_found"] for item in row.values()),
          exact_readings_in_pool=sum(item["exact_reading_in_pool"] is True for item in row.values()),
          qualifying_picks=picked, plants=4, results=row, completed_matched_null_pools=matched_complete,
          matched_null_picks=matched_picked, completed_full_shuffles=shuffles_resolved,
          full_shuffle_picks=shuffles_picked, status=decisions["status"]))


if __name__ == "__main__":
    task, = sys.argv[1:]
    code, description = {
        "freeze": (freeze, "Stage 2 rule freeze"),
        "inputs": (inputs, "Stage 3 source checks, known-key round trips and answer commitments"),
        "solve": (solve, "Stage 3 blind search and decision seal"),
        "grade": (grade_trial, "Stage 3 post-seal grading"),
    }[task]
    with stage(description):
        code()
