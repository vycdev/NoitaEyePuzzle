"""Time, replay and grade the synthetic Separator16 move landscape."""
import argparse
import csv
from datetime import datetime
import json
from random import Random
from statistics import mean, median
import subprocess
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/moveanneal_1979_20261128"
WORK = OUT / "generated"
CC = ROOT / "results/cribcontent_1976_20261128"
SF = ROOT / "results/spacefree_1965_20261127"
SH = ROOT / "results/sitehit_1950_20261127"
SOLVER = WORK / "ma1979-v1"
CAP = 0.12
DECKS = ("EN1", "FI1")
MODES = ("space", "pattern")
DISTANCES = (0, 1, 2, 4, 8, 12, 16)
METRICS = ("exact_depth", "prefix", "returns")
PILOT_SEED = 19791128


def clock():
    return dict(utc=utc(), awake_clock=awake(), free_bytes=free_disk())


def start_run(utc_start):
    path = OUT / "START.json"
    if not path.exists():
        now = clock()
        start_timestamp = datetime.fromisoformat(utc_start).timestamp()
        start_awake = now["awake_clock"] - (time.time() - start_timestamp)
        write(path, dict(utc=utc_start, start_awake=start_awake, recorded=now,
                         hard_awake_seconds=12600, worker_limit=2,
                         initial_free_gib_from_df=104))


def begin(stage, budget):
    path = OUT / f"STAGE{stage}_START.json"
    if path.exists():
        cutoff = read(path)["deadline_awake"]
        if awake() >= cutoff:
            raise TimeoutError(f"Stage {stage} reached its awake deadline")
        free_disk()
        return cutoff
    now = clock()
    start = read(OUT / "START.json")["start_awake"]
    base = start if stage == 0 else now["awake_clock"]
    cutoff = min(base + budget, start + 12600)
    if now["awake_clock"] >= cutoff:
        raise TimeoutError(f"Stage {stage} reached its awake deadline")
    write(path, now | dict(
        elapsed_awake=now["awake_clock"] - start, deadline_awake=cutoff))
    return cutoff


def checkpoint(stage, **row):
    now = clock()
    elapsed = now["awake_clock"] - read(OUT / "START.json")["start_awake"]
    write(OUT / f"STAGE{stage}.json", row | dict(checkpoint=now, elapsed_awake=elapsed))
    print(f"Stage {stage}: {row['status']} at {elapsed:.1f} awake seconds", flush=True)


def native(args, end, **kwargs):
    free_disk()
    if awake() >= end:
        raise TimeoutError("Native child launch after awake deadline")
    return subprocess.run(args, cwd=ROOT, check=True, timeout=end - awake(), **kwargs)


def baseline():
    from cc1976_run import check_witness, explicit_clues
    from sf1965_run import agreement

    end = begin(0, 900)
    rows = {}
    for folder, k, exe in ((CC, 24, "cc1976-v1"), (SF, 12, "sf1965-v1")):
        expected = read(folder / f"K{k}.json")["cases"]["EN1"]
        case_path, wire = [ROOT / verify(expected["pins"][name])["path"]
                           for name in ("input", "wire")]
        binary_pin = read(folder / "FREEZE.json")["executable"]
        src = ROOT / "scripts" / (exe.replace("-", "_") + ".cpp")
        binary = ROOT / binary_pin["path"]
        if binary.exists():
            verify(binary_pin)
        else:
            binary = WORK / exe
            native(["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror",
                    str(src), "-o", str(binary)], end)
        keys, receipt, progress = [WORK / f"{exe}-{part}" for part in ("keys", "status", "progress")]
        native([str(p) for p in (binary, wire, keys, receipt, progress, 1200, end, 0)], end)
        actual = read(receipt)
        assert actual["exhausted"] and actual["mechanical_keys"] == 1
        assert actual["nodes"] == expected["solver"]["nodes"]
        verify(expected["pins"]["keys"], keys)
        case, key = read(case_path), json.loads(keys.read_text())
        check_witness(case, key, set())
        answer_spec = read(SH / "STAGE0.json")["plants"]["EN1"]["answer"]
        answer = read(ROOT / verify(answer_spec)["path"])
        correct, _, residuals, _ = agreement(explicit_clues(case), key, answer)
        assert correct == 1027 and not residuals
        rows[exe] = dict(k=k, nodes=actual["nodes"], cpu_seconds=actual["cpu_seconds"],
                         correct=correct, reencrypted_messages=9,
                         binary=pin(binary), wire=pin(wire), witness=pin(keys))
    checkpoint(0, status="PASS", cases=rows)


def legal(move, width):
    return sorted(move) == list(range(len(move))) and sum(i != x for i, x in enumerate(move)) == width


def distance(first, second):
    return sum(x != y for x, y in zip(first, second, strict=True))


def random_move(n, width, rng):
    support = sorted(rng.sample(range(n), width))
    targets = support.copy()
    while True:
        rng.shuffle(targets)
        if all(p != q for p, q in zip(support, targets, strict=True)):
            move = list(range(n))
            for p, q in zip(support, targets, strict=True):
                move[p] = q
            return tuple(move)


def nearby(anchor, d, count, rng):
    """Sample exact Hamming rings with and without support replacements."""
    active = [p for p, q in enumerate(anchor) if p != q]
    inactive = sorted(set(range(len(anchor))) - set(active))
    width = len(active)
    result, seen = [], set()
    # Select a replacement count, then keep every untargeted old arrow fixed.
    # Rejection enforces the exact distance and fixed support size.
    for _ in range(100_000):
        r = rng.randint(0, min(d // 2, len(inactive), width))
        removed = set(rng.sample(active, r))
        added = set(rng.sample(inactive, r))
        retained = set(active) - removed
        required = {p for p in retained if anchor[p] in removed}
        remaining = d - 2 * r - len(required)
        optional = sorted(retained - required)
        if not 0 <= remaining <= len(optional):
            continue
        edited = required | set(rng.sample(optional, remaining))
        unchanged_targets = {anchor[p] for p in retained - edited}
        sources = sorted(edited | added)
        targets = sorted((retained | added) - unchanged_targets)
        rng.shuffle(targets)
        if any(q in (p, anchor[p]) for p, q in zip(sources, targets, strict=True)):
            continue
        move = list(anchor)
        for p in removed:
            move[p] = p
        for p, q in zip(sources, targets, strict=True):
            move[p] = q
        move = tuple(move)
        assert legal(move, width) and distance(move, anchor) == d
        if move not in seen:
            seen.add(move)
            result.append(move)
            if len(result) == count:
                return result
    raise RuntimeError(f"Could not sample {count} unique legal moves at distance {d}")


def prepare(folder, case, plaintext, mode, k):
    from bc1958_run import wire, zero_ranks
    from cc1976_run import make_crib

    packet = case | dict(crib=make_crib(plaintext, k, case["a"],
                                       "space" if mode == "space" else "full", mode),
                         separator_row=[-1] * case["n"], q=[-1] * case["n"],
                         sites=[-1] * case["a"])
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "packet.txt"
    wire(path, packet, zero_ranks(packet))
    return packet, path


def evaluate(folder, packet, wire, moves, end):
    from cc1976_run import check_witness

    rows = []
    with (folder / "scorer.jsonl").open("w+") as output:
        native([str(SOLVER), str(wire), str(CAP), repr(end)], end,
               input="".join(" ".join(map(str, move)) + "\n" for move in moves),
               text=True, stdout=output)
        output.seek(0)
        for i, line in enumerate(output):
            result = json.loads(line)
            exact = result["exact"]
            key = result["witness"]
            if key is not None:
                assert exact["mechanical_keys"] == exact["saved_witnesses"] == 1
                check_witness(packet | {"separator_row": moves[i]}, key, set())
                witness = folder / f"witness-{i:03d}.json"
                write(witness, key)
                result["witness"] = pin(witness)
            else:
                assert exact["mechanical_keys"] == exact["saved_witnesses"] == 0
            result["exact_depth_max"] = exact["tree_cells"]
            result["exact_depth"] = (exact["tree_cells"] if key is not None else
                                     (exact["deepest_prefix"] or {}).get("connected_prefix_cells", 0))
            del result["exact"]
            rows.append(result | dict(nodes=exact["nodes"], status=exact["status"],
                                      exact_cpu=exact["cpu_seconds"]))
    assert len(rows) == len(moves)
    return rows


def toy_packet(trial):
    from sf1965_toys import toy

    seed, case, words, reset, sites = toy(trial, "ma1979")
    rng = Random(seed)
    n, a, move = case["n"], case["a"], case["separator_row"]
    plaintext = [word[:3] + rng.choices(range(a), k=24 + m) for m, word in enumerate(words)]
    ciphertext = []
    for word in plaintext:
        deck = list(reset)
        line = []
        for letter in word:
            line.append(deck[sites[letter]])
            deck = deck[1:] + deck[:1]
            if letter == a - 1:
                deck = [deck[p] for p in move]
        ciphertext.append(line)
    case = case | dict(q=[-1] * n, sites=[-1] * a, ciphertext=ciphertext)
    return case, plaintext, seed


def validate():
    from cc1976_run import explicit_clues
    from sf1965_run import agreement

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin(1, 2700)
    source = ROOT / "scripts/ma1979_v1.cpp"
    native(["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror",
            str(source), "-o", str(SOLVER)], end)
    checks = []
    for trial in range(16):
        case, plaintext, seed = toy_packet(trial)
        truth = tuple(case["separator_row"])
        rng = Random(seed + 1)
        wrong = nearby(truth, 2, 1, rng)[0] if case["width"] >= 4 else random_move(
            case["n"], case["width"], rng)
        random = random_move(case["n"], case["width"], rng)
        for mode in MODES:
            folder = WORK / "toys" / str(trial) / mode
            packet, wire = prepare(folder, case, plaintext, mode, 18)
            rows = evaluate(folder, packet, wire, [truth, wrong, random], end)
            planted = rows[0]
            assert planted["witness"] is not None, (trial, mode, planted)
            assert all(planted[score] == planted[f"{score}_max"] for score in METRICS)
            assert all(row[score] <= planted[score] for row in rows for score in METRICS)
            key = read(ROOT / planted["witness"]["path"])
            known = explicit_clues(packet | {"separator_row": truth})
            correct, _, residuals, _ = agreement(known, key, {"plaintext": plaintext})
            assert not residuals and correct == sum(map(len, plaintext)), (trial, mode, correct)
            checks.append(dict(trial=trial, seed=seed, mode=mode, correct=correct,
                               reencrypted_messages=3, wire=pin(wire), candidates=rows))
    # A malformed row must fail before the exact solver can accept any key.
    invalid = [0] * case["n"]
    try:
        native([str(SOLVER), str(wire), str(CAP), repr(end)], end, text=True,
               input=" ".join(map(str, invalid)) + "\n", capture_output=True)
    except subprocess.CalledProcessError as error:
        assert "candidate must be a full permutation" in error.stderr
    else:
        raise AssertionError("Malformed move was accepted")
    checkpoint(1, status="PASS", toys=16, checks=checks, exact_cpu_cap=CAP,
               source=pin(source), exact_source=pin(ROOT / "scripts/cc1976_v1.cpp"),
               executable=pin(SOLVER), malformed_move_rejected=True)


def auc(scores, random_scores):
    """Fraction of ordered wins with half credit for ties."""
    return sum((x > y) + 0.5 * (x == y) for x in scores for y in random_scores) / (
        len(scores) * len(random_scores))


def summary(rows, metric):
    groups = {str(d): [r[metric] for r in rows if r["group"] == str(d)]
              for d in DISTANCES if d != 1}
    random = [r[metric] for r in rows if r["group"] == "random"]
    means = [mean(scores) for scores in groups.values()]
    result = dict(
        auc_by_d={d: auc(scores, random) for d, scores in groups.items()},
        mean_by_d=dict(zip(groups, means, strict=True)), random_mean=mean(random),
        unique_scores_by_d={d: len(set(scores)) for d, scores in groups.items()},
        near_auc=auc(groups["0"] + groups["2"] + groups["4"], random),
        through_2_auc=auc(groups["0"] + groups["2"], random),
        monotone=all(a >= b for a, b in zip(means, means[1:])),
        cpu_mean=mean(r["eval_cpu"] for r in rows), cpu_median=median(r["eval_cpu"] for r in rows),
        cpu_max=max(r["eval_cpu"] for r in rows),
    )
    result["curve_pass"] = (result["near_auc"] >= .9 and result["auc_by_d"]["8"] >= .7
                            and result["monotone"] and result["cpu_max"] < .5)
    return result


def menu(anchor, rng):
    population = [("0", anchor)]
    for d in DISTANCES[2:]:
        population.extend((str(d), move) for move in nearby(anchor, d, 20, rng))
    seen = {move for _, move in population}
    while len(population) < 141:
        candidate = random_move(len(anchor), 16, rng)
        if candidate not in seen:
            population.append(("random", candidate))
            seen.add(candidate)
    rng.shuffle(population)
    return population


def pilot():
    from bi1954_run import load_case
    from cc1976_run import explicit_clues
    from sf1965_run import agreement

    validation = read(OUT / "STAGE1.json")
    assert validation["status"] == "PASS"
    for field in ("source", "exact_source", "executable"):
        verify(validation[field])
    end = begin(2, 2700)
    source_receipt = SH / "STAGE0.json"
    prior = read(source_receipt)
    write(OUT / "PILOT_PLAN.json", dict(
        seed=PILOT_SEED, cap_cpu_seconds=CAP, key_limit=1, k=24, modes=MODES,
        metrics=dict(exact_depth="Most motion-connected forced cells at an exact DFS fixed point",
                     prefix="Longest complete opening-tree clock with joint glyph-to-origin matching",
                     returns="Most compatible same-glyph pairs and distinct-space-glyph pairs "
                             "at one common space site"),
        moves="All 83 pull arrows in the original coordinate frame. One d=0 exists. "
              "Distance 1 is impossible for permutations. For d=2/4/8/12/16 use 20 "
              "distinct legal rows per distance. Baseline uses 40 independent uniform "
              "support/derangement draws excluding duplicates or overlap. Same moves for both cribs.",
        sampling="For each edit attempt choose a uniform support replacement count in "
                 "0..min(floor(d/2),width,n-width), apply forced edits, choose remaining edited "
                 "rows uniformly, then permute their remaining targets. Reject illegal "
                 "draws and duplicates. This is an edit-stratified generator and is not a "
                 "uniform sampler of the full conditional Hamming ring.",
        gate="Both plants: pooled d=0/2/4 AUC >= .90, d=8 AUC >= .70, nonincreasing "
             "mean across finite distance groups, every measured evaluation < .5 CPU "
             "seconds. Both W4 controls must fail the same curve predicate for the selected score.",
        ranking="Prefer gate pass, then highest minimum standardized AUC over the "
                "four plant threshold checks, then average of those four standardized AUCs. "
                "Resolve exact ties in listed crib and metric order.",
        null="Each historical W4 packet gets the same plaintext crib and a d=0 "
             "reference taken from the other language's independent Separator16 key.",
        runner=pin(ROOT / "scripts/ma1979_run.py"), source=validation["source"],
        input_receipt=pin(source_receipt),
        inputs=[prior["plants"][label]["answer"] for label in DECKS] +
               [prior["plants"][label]["packets"][kind] for label in DECKS for kind in ("plant", "W4")]))
    packets = {label: {kind: load_case(prior, label, kind) for kind in ("plant", "W4")}
               for label in DECKS}
    rows = []
    inputs = {}
    for index, label in enumerate(DECKS):
        other = DECKS[1 - index]
        for offset, kind in enumerate(("plant", "W4")):
            case, answer = packets[label][kind]
            anchor = tuple(packets[label if kind == "plant" else other]["plant"][1]["separator_row"])
            assert legal(anchor, 16)
            rng = Random(PILOT_SEED + 10 * index + offset)
            population = menu(anchor, rng)
            moves = [move for _, move in population]
            for mode in MODES:
                folder = WORK / "pilot" / label / kind / mode
                packet, wire = prepare(folder, case, answer["plaintext"], mode, 24)
                inputs[f"{label}/{kind}/{mode}"] = pin(wire)
                batch = evaluate(folder, packet, wire, moves, end)
                for (group, move), row in zip(population, batch, strict=True):
                    if row["witness"] is not None:
                        key = read(ROOT / row["witness"]["path"])
                        known = explicit_clues(packet | {"separator_row": move})
                        row["correct"] = agreement(known, key, answer)[0]
                        row["witness"] = row["witness"]["path"]
                    else:
                        row["correct"] = None
                    changed = " ".join(f"{p}={q}" for p, q in enumerate(move) if p != q)
                    rows.append(dict(deck=label, kind=kind, mode=mode, group=group,
                                     actual_d=distance(move, anchor), pull_nonidentity=changed) | row)
                print(f"{label} {kind} {mode}: {len(batch)} candidates scored", flush=True)

    results = {}
    for mode in MODES:
        for metric in METRICS:
            setting = {}
            for label in DECKS:
                for kind in ("plant", "W4"):
                    subset = [r for r in rows if (r["deck"], r["kind"], r["mode"]) == (label, kind, mode)]
                    setting[f"{label}-{kind}"] = summary(subset, metric)
            plants = [setting[f"{label}-plant"] for label in DECKS]
            controls = [setting[f"{label}-W4"] for label in DECKS]
            scaled = [x for s in plants for x in (s["near_auc"] / .9, s["auc_by_d"]["8"] / .7)]
            gate = all(s["curve_pass"] for s in plants) and not any(s["curve_pass"] for s in controls)
            results[f"{mode}/{metric}"] = dict(panels=setting, gate=gate,
                                              rank=(gate, min(scaled), mean(scaled)))

    csv_path = OUT / "PILOT.csv"
    with csv_path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    chosen = max(results, key=lambda name: results[name]["rank"])
    best = results[chosen]
    pinholes = [name for name, value in results.items()
                if all(value["panels"][f"{label}-plant"]["through_2_auc"] >= .9
                       for label in DECKS)
                and not all(value["panels"][f"{label}-plant"]["auc_by_d"]["8"] >= .7
                            for label in DECKS)]
    status = "PASS" if best["gate"] else "PILOT_STOP"
    grade = [dict(deck=r["deck"], kind=r["kind"], mode=r["mode"], group=r["group"],
                  actual_d=r["actual_d"], correct=r["correct"], score_cpu=r["eval_cpu"],
                  exact_cpu=r["exact_cpu"], witness=pin(ROOT / r["witness"]))
             for r in rows if r["witness"] is not None]
    checkpoint(2, status=status, chosen=chosen, settings=results, pinhole_settings=pinholes,
               calls=len(rows), panels=inputs, witnesses=grade, cases_with_witness=len(grade),
               pilot_rows=pin(csv_path), total_eval_cpu=sum(r["eval_cpu"] for r in rows))
    write(OUT / "FREEZE.json", dict(
        status=status, selected=chosen, selected_details=best, exact_cpu_cap_seconds=CAP,
        exact_key_limit=1, k=24, plan=pin(OUT / "PILOT_PLAN.json"),
        pilot=pin(OUT / "STAGE2.json"), binary=pin(SOLVER), rtc=clock(),
        stage3_authorized=best["gate"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["intake", "validate", "pilot"])
    parser.add_argument("--start", default="2026-11-28T02:08:49+00:00")
    args = parser.parse_args()
    environment(WORK / "tmp")
    start_run(args.start)
    {"intake": baseline, "validate": validate, "pilot": pilot}[args.stage]()


if __name__ == "__main__":
    main()
