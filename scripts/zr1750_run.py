"""One-worker controller for the synthetic zero-letter practice ladder."""
from collections import Counter
from itertools import permutations
from math import factorial, log, prod
from pathlib import Path
from random import Random
from statistics import geometric_mean
from time import process_time
import subprocess
import sys

from fm1577_common import encrypt, legal
from ls1748_data import alphabet, book, encode, render
from zr1750_budget import bank_sizes
import zr1750_data as d

PILOT_SIZES = (7, 9)
CLIMB_SIZES = (11, 13, 17, 21, 27)
PILOT_CPU = 599.85
FIT_TARGETS = (43, 57, 83)
ENGINES = ("joint", "serial", "sat")


def build():
    for component in ("search", "brute"):
        subprocess.run(["clang++", "-Wall", "-Wextra", "-std=c++20", "-O3",
                        f"scripts/zr1750_{component}.cpp", "-o", d.WORK / component],
                       cwd=d.ROOT, check=True, timeout=45)


def native(data, folder, label, cpu, end, mode, diagnostic=None):
    prefix = folder / label
    inp, binary, stat = (Path(f"{prefix}.{suffix}") for suffix in ("input", "bin", "stats"))
    d.native_input(data, inp)
    budget = min(end - d.awake() - 5, cpu * 2 + 60)
    if budget <= 0:
        raise TimeoutError(f"insufficient awake time for {label}")
    command = [d.WORK / "search", inp, binary, stat, str(cpu), str(budget), mode]
    if diagnostic:
        command.extend(diagnostic)
    started = d.awake()
    subprocess.run(command, check=True, timeout=budget+4)
    line, depth, *rows = stat.read_text().splitlines()
    fields = ("status", "cap", "cpu_seconds", "reset_roots", "nodes", "rejects", "row_trials",
              "keys", "trie_edges", "reset_roots_completed")
    stats = dict(zip(fields, line.split(), strict=True))
    stats["cpu_seconds"] = float(stats["cpu_seconds"])
    for field in fields[3:]:
        stats[field] = int(stats[field])
    stats.update(awake_seconds=d.awake()-started, cpu_budget=cpu, stop_budget_awake=budget,
                 by_row_depth=list(map(int, depth.split())), catalogue_sizes=(
                    list(map(int, rows[0].split())) if rows else []))
    assert stats["keys"] * d.key_format(data).size == binary.stat().st_size
    if stats["catalogue_sizes"]:
        assert stats["catalogue_sizes"] == bank_sizes(data["n"], data["sites"])
    if stats["cap"] == "time":
        stats["cap"] = "cpu" if stats["cpu_seconds"] >= cpu else "awake"
    roots = len({line[0] for line in data["ciphertext"]})
    n, a = data["n"], len(data["sites"])
    stats["admissible_reset_roots"] = (prod(range(a-roots+1, a+1))*factorial(n-roots)
                                       if roots <= a else 0)
    if stats["status"] == "COMPLETE" and not diagnostic and not any(
            x == y for row in data["ciphertext"] for x, y in zip(row, row[1:])):
        assert stats["reset_roots_completed"] == stats["admissible_reset_roots"]
    return stats, binary


def shuffled(cipher, rng):
    result = []
    for body in cipher:
        row = body[:]
        for _ in range(10 * len(row)):
            a, b = rng.sample(range(len(row)), 2)
            row[a], row[b] = row[b], row[a]
            if any(x == y for x, y in zip(row, row[1:])):
                row[a], row[b] = row[b], row[a]
        result.append(row)
    return result


def controls(end, mode):
    rng = Random(d.seed("finite-controls"))
    folder = d.WORK / "controls"
    rows = []
    for n in (5, 6):
        sites = tuple(d.practice.readers(n))
        catalogue = d.catalogues(n, sites)
        literal = [
            {row for row in permutations(range(n)) if legal(row, x, sites, "L1249", n)}
            for x in range(len(sites))
        ]
        assert [set(bank) for bank in catalogue] == literal
        assert [len(bank) for bank in catalogue] == bank_sizes(n, sites)
        bank_file = folder / f"{n}.banks"
        with bank_file.open("w") as stream:
            for bank in catalogue:
                print(len(bank), file=stream)
                for row in bank:
                    print(*row, file=stream)
        for trial in range(12):
            label = f"{n}-{trial:02}"
            names = rng.sample(range(n), n)
            moves = [list(rng.choice(bank)) for bank in catalogue]
            lengths = [rng.randrange(6, 13) for _ in range(9)]
            if trial == 0:
                lengths = [2]*9
            tokens = [[rng.randrange(len(sites)) for _ in range(length)] for length in lengths]
            cipher = encrypt(tokens, names, moves, sites)
            assert d.certify(d.packet(n, cipher), names, moves, tokens)["plaintext"] == tokens
            plant = trial % 3 != 2
            if not plant:
                cipher = shuffled(cipher, rng)
            packet = d.packet(n, cipher)
            stats, actual = native(packet, folder, label, 20, end, mode)
            assert stats["status"] == "COMPLETE", (label, stats)
            oracle = folder / f"{label}.brute.bin"
            ran = subprocess.run([d.WORK / "brute", folder / f"{label}.input", bank_file, oracle],
                                 check=True, text=True, capture_output=True, timeout=min(45, end-d.awake()))
            tuples, expected_count = map(int, ran.stdout.split())
            assert tuples == factorial(n) * prod(map(len, catalogue))
            expected = set(d.keys(packet, oracle))
            found = set(d.keys(packet, actual))
            assert found == expected and stats["keys"] == len(found) == expected_count, label
            if plant:
                expected_key = (tuple(names), tuple(bank.index(tuple(row))
                                                    for bank, row in zip(catalogue, moves, strict=True)))
                assert expected_key in found
            texts = {d.flattened(d.witness(packet, q, indices)["plaintext"]) for q, indices in found}
            row = dict(cards=n, trial=trial, kind="plant" if plant else "shuffle",
                       full_tuples=tuples, keys=len(found), distinct_texts=len(texts),
                       search_cpu_seconds=stats["cpu_seconds"])
            rows.append(row)
    return rows


def bakeoff(end):
    folder = d.WORK / "bakeoff"
    rows = {}
    if not (folder / "development-7-en.packet.json").exists():
        d.generate(7, "en", "development-7-en", folder)
    for kind in ("packet", "shuffle"):
        source = folder / f"development-7-en.{kind}.json"
        packet = d.read(source)
        rows[kind] = dict(packet=d.pin(source), engines={})
        for mode in ENGINES:
            label = f"bake-{kind}-{mode}"
            if mode == "sat":
                binary, stat = (folder / f"{label}.{suffix}" for suffix in ("bin", "json"))
                subprocess.run([sys.executable, "-B", d.ROOT / "scripts/zr1750_sat.py",
                                source, binary, stat, "20"], check=True, timeout=min(75, end-d.awake()))
                stats = d.read(stat)
            else:
                stats, binary = native(packet, folder, label, 150, end, mode)
            unique = {d.flattened(d.witness(packet, q, ix)["plaintext"]) for q, ix in d.keys(packet, binary)}
            stats["distinct_texts"] = len(unique)
            rows[kind]["engines"][mode] = stats
            print(f"bakeoff {kind} {mode}: {stats['status']} {stats['cpu_seconds']:.3f}s", flush=True)
    eligible = [mode for mode in ENGINES if all(
        arm["engines"][mode]["status"] == "COMPLETE" for arm in rows.values())]
    if not eligible:
        eligible = [mode for mode in ENGINES if mode != "sat"]
        score = lambda mode: -sum(arm["engines"][mode]["reset_roots_completed"] /
                                  arm["engines"][mode]["cpu_seconds"] for arm in rows.values())
    else:
        score = lambda mode: sum(arm["engines"][mode]["cpu_seconds"] for arm in rows.values())
    mode = min(eligible, key=score)
    # The production CLI uses the native engine. If SAT wins, the same exact projection is
    # available in the comparator; this controller's frozen sizes require the native mode.
    if mode == "sat":
        raise RuntimeError("SAT won; route production through the SAT projection before freezing")
    for arm in rows.values():
        complete = [arm["engines"][m] for m in ENGINES if arm["engines"][m]["status"] == "COMPLETE"]
        assert len({(x["keys"], x["distinct_texts"]) for x in complete}) <= 1
    d.record("BAKEOFF", status="COMPLETE", engines=rows, selected=mode,
             selector="minimum total CPU over both exhaustions; if neither exhausts use completed reset roots per CPU second")
    return mode


def control7(end, mode):
    folder = d.WORK / "bakeoff"
    data = d.read(folder / "development-7-en.packet.json")
    n, sites = data["n"], tuple(data["sites"])
    catalogue = d.catalogues(n, sites)
    literal = [{row for row in permutations(range(n)) if legal(row, x, sites, "L1249", n)}
               for x in range(len(sites))]
    assert [set(bank) for bank in catalogue] == literal
    assert [len(bank) for bank in catalogue] == bank_sizes(n, sites)
    bank_file = folder / "7.banks"
    with bank_file.open("w") as output:
        for bank in catalogue:
            print(len(bank), file=output)
            for row in bank:
                print(*row, file=output)
    executable = d.WORK / "brute"
    subprocess.run(["clang++", "-Wall", "-Wextra", "-O3", "-std=c++20",
                    "scripts/zr1750_brute.cpp", "-o", executable], check=True, timeout=45)
    result = []
    for kind in ("packet", "shuffle"):
        data = d.read(folder / f"development-7-en.{kind}.json")
        base = f"bake-{kind}-{mode}"
        input_path = folder / f"{base}.input"
        actual = folder / f"{base}.bin"
        receipt = d.read(d.OUT / "BAKEOFF.json")["engines"][kind]["engines"][mode]
        if receipt["status"] != "COMPLETE":
            receipt, actual = native(data, folder, f"{kind}-oracle7", 345, end, mode)
        if receipt["status"] != "COMPLETE":
            result.append(dict(kind=kind, status="SEARCH_CAP", search_cpu_seconds=receipt["cpu_seconds"]))
            continue
        oracle = folder / f"{kind}.brute7.bin"
        started = d.awake()
        try:
            ran = subprocess.run([executable, input_path, bank_file, oracle], check=True,
                                 text=True, capture_output=True, timeout=min(300, end-d.awake()))
        except subprocess.TimeoutExpired:
            result.append(dict(kind=kind, status="LITERAL_CAP", awake_seconds=d.awake()-started))
            break
        tuples, count = map(int, ran.stdout.split())
        assert tuples == factorial(n) * prod(map(len, catalogue))
        assert len(set(d.keys(data, oracle))) == count
        assert set(d.keys(data, actual)) == set(d.keys(data, oracle))
        result.append(dict(kind=kind, status="PASS", full_tuples=tuples, keys=count,
                           awake_seconds=d.awake()-started))
    return d.record("EXACTNESS7", status="PASS" if all(row["status"] == "PASS" for row in result) else "CAP",
                    exact_cases=result, catalogue_sizes=list(map(len, catalogue)))


def language_model(language, a):
    from math import log2

    corpus = book(language)
    train = encode(corpus[:len(corpus)//6], a)
    held_out = encode(corpus[len(corpus)//6:len(corpus)//4], a)
    triples = Counter(zip(train, train[1:], train[2:]))
    pairs = Counter(zip(train[:-1], train[1:-1]))
    logs = tuple(log2((triples[i, j, k]+0.5) / (pairs[i, j]+a*0.5))
                 for i in range(a) for j in range(a) for k in range(a))
    scores = sorted(score(held_out[i:i+d.TOTAL], a, logs)
                    for i in range(0, len(held_out)-d.TOTAL+1, d.TOTAL))
    return logs, scores[int(0.05*(len(scores)-1))] - 0.25


def score(text, a, logs):
    return sum(logs[(x*a+y)*a+z] for x, y, z in zip(text, text[1:], text[2:])) / (len(text)-2)


def reset_rejoins(original, alternative):
    """First equal full deck after a name-only change, measured after each read."""
    assert original["T"] == alternative["T"]
    result = []
    for first, second in zip(original["plaintext"], alternative["plaintext"], strict=True):
        left, right = original["q"][:], alternative["q"][:]
        n = len(left)
        joined_at = None
        for step, (x, y) in enumerate(zip(first, second, strict=True), 1):
            left = [left[(i + 1) % n] for i in original["T"][x]]
            right = [right[(i + 1) % n] for i in alternative["T"][y]]
            if left == right:
                assert first[step:] == second[step:]
                joined_at = step
                break
        result.append(joined_at)
    return result


def freeze(mode):
    thresholds = {str(n): {lang: language_model(lang, alphabet(n))[1] for lang in ("en", "fi")}
                  for n in (*PILOT_SIZES, *CLIMB_SIZES)}
    return d.record("FREEZE", status="FROZEN", solver=mode, worker_limit=1,
                    max_catalogue_bytes=384*1024*1024, max_output_bytes=256*1024*1024,
                    pilot_sizes=PILOT_SIZES, pilot_cpu_per_case=PILOT_CPU,
                    climb_sizes=CLIMB_SIZES, climb_cpu_per_case="min(480, 150+10*n) minus 0.15s check headroom",
                    case_order="At each size EN and FI plants; pilot has an individual shuffle for each. Climb uses one EN shuffle.",
                    inputs="Only ordered floor sites and synthetic glyph streams. Nine resets, original lengths.",
                    public_corpora=d.read(d.practice.CORPORA)["corpora"],
                    prior_source_recipe=[d.pin(p) for p in (d.practice.GEOMETRY, d.practice.CONTRACT)],
                    seeds="First eight SHA256 bytes of ZEROREAD1750/<label>; sealed draws use independent random seeds.",
                    null="1748 no-double within-message histogram shuffle, with the fixed 185 background cells protected.",
                    selector=("A unique observed text is selected on legal replay. If multiple, select the unique top "
                              "language-specific add-0.5 trigram over the frozen threshold, then require legal replay and "
                              "at least 1007 correct tokens. A proved unique plaintext requires 1027. Shuffle requires zero "
                              "observed keys. Exhaustion and partial counts are always distinguished."),
                    score_thresholds_bits_per_token=thresholds,
                    fit=("Log CPU affine in n and separately affine in total key bits. Geometric mean of EN/FI "
                         "exhaustion times per size, ordinary least squares on complete sizes, range from individual "
                         "EN/FI regressions and their pooled fit. With one completed size and cap-only next size, "
                         "use a model-conditional minimum slope from the right-censor, with no finite upper estimate."),
                    code=[d.pin(p) for p in sorted((d.ROOT / "scripts").glob("zr1750_*"))],
                    dependencies=[d.pin(d.ROOT / "scripts" / f"{name}.py") for name in (
                        "ls1748_data", "fm1577_common", "ft1578_runtime", "cr1413_common",
                        "cr1558_rules", "eg1279_common", "eg1279_priors", "eg1279_generator",
                        "lf1458_family", "tq1283_common")],
                    binaries=[d.pin(d.WORK / name) for name in ("search", "brute")])


def graded(row, folder, plan):
    data = d.read(d.path(row["input"]))
    binary = d.path(row["output"])
    n, a = data["n"], len(data["sites"])
    logs, threshold = language_model(row["language"], a)
    assert threshold == plan["score_thresholds_bits_per_token"][str(n)][row["language"]]
    counts, best = {}, None
    truth = d.read(d.path(row["answer"])) if row["kind"] == "plant" else None
    truth_text = d.flattened(truth["plaintext"]) if truth else None
    name_alternatives, all_rejoin, latest_rejoin = 0, 0, 0
    best_score, tied = float("-inf"), False
    for names, indices in d.keys(data, binary):
        cert = d.witness(data, names, indices)
        text = d.flattened(cert["plaintext"])
        if truth and cert["T"] == truth["T"] and cert["q"] != truth["q"]:
            name_alternatives += 1
            joins = reset_rejoins(truth, cert)
            if all(at is not None for at in joins):
                all_rejoin += 1
                latest_rejoin = max(latest_rejoin, max(joins))
        if text in counts:
            counts[text] += 1
            continue
        counts[text] = 1
        value = score(text, a, logs)
        if value > best_score:
            best, best_score, tied = (text, cert), value, False
        elif value == best_score:
            tied = True
    assert sum(counts.values()) == row["keys"]
    readable = sum(score(text, a, logs) >= threshold for text in counts)
    result = dict(row, distinct_texts=len(counts), language_threshold=threshold,
                  texts_above_threshold=readable, counts_are_lower_bounds=(row["status"] != "COMPLETE"),
                  selected=None, qualifies=False)
    if truth:
        result["reset_rejoins"] = dict(alternative_resets_with_planted_rows=name_alternatives,
                                       rejoined_every_message=all_rejoin,
                                       latest_join_after_token=latest_rejoin or None)
    if best is not None and (len(counts) == 1 or (not tied and best_score >= threshold)):
        flat, cert = best
        destination = folder / f"{row['label']}.selected.json"
        d.write(destination, cert)
        result["selected"] = dict(witness=d.pin(destination), score_bits_per_token=best_score,
                                  exact_messages=len(data["ciphertext"]), equivalent_residuals=True)
        if truth:
            matched = sum(x == y for x, y in zip(flat, truth_text, strict=True))
            result["selected"].update(correct_tokens=matched, planted_text_present=truth_text in counts,
                                      exact=(matched == len(truth_text)))
            result["qualifies"] = matched == len(truth_text) or (len(counts) > 1 and matched >= 1007)
            if result["qualifies"]:
                result["selected"]["excerpt"] = render(cert["plaintext"][0], a)[:70]
    if truth:
        result["planted_text_present"] = truth_text in counts
        if row["status"] == "COMPLETE":
            assert truth_text in counts, row
    else:
        result["qualifies"] = row["keys"] == 0
        result["proved_keyless"] = row["status"] == "COMPLETE" and row["keys"] == 0
    return result


def panel(stage, sizes, plan, end):
    folder = d.WORK / ("pilot" if stage == 2 else "climb")
    all_results, sealed_pilot = [], []
    for n in sizes:
        sealed = []
        for lang in ("en", "fi"):
            label = f"stage{stage}-{n}-{lang}"
            create_shuffle = stage == 2 or lang == "en"
            draw = d.generate(n, lang, label, folder, shuffle=create_shuffle)
            for kind in ("plant", "shuffle") if create_shuffle else ("plant",):
                p = draw["packet" if kind == "plant" else "shuffle"]
                cpu = PILOT_CPU if stage == 2 else min(480, 150+10*n)-0.15
                assert d.awake() < end
                name = f"{label}-{kind}"
                path = folder / f"{name}.run.json"
                committed = d.read(path)
                if committed is None:
                    stats, binary = native(d.read(d.path(p)), folder, name, cpu, end, plan["solver"])
                    committed = dict(label=name, cards=n, language=lang, kind=kind, input=p,
                                     output=d.pin(binary), answer=draw["answer"] if kind == "plant" else None,
                                     source=draw["provenance"] if kind == "plant" else None,
                                     shuffle_changes=draw.get("shuffle_changes") if kind == "shuffle" else None,
                                     **stats)
                    d.write(path, committed)
                else:
                    assert committed["input"] == p and committed["cpu_budget"] == cpu
                    d.practice.verify(committed["output"])
                sealed.append(committed)
                print(name, committed["status"], committed["cap"], "keys", committed["keys"],
                      "CPU", round(committed["cpu_seconds"], 3), "resets",
                      committed["reset_roots_completed"], flush=True)
                d.record(f"STAGE{stage}_PROGRESS", status="RUNNING", current=sealed,
                         completed_sizes=[x[0]["cards"] for x in all_results + sealed_pilot])
        d.record(f"STAGE{stage}_SEAL_{n}", status="SEALED_OUTPUTS", outputs=sealed)
        if stage == 2:
            sealed_pilot.append(sealed)
        else:
            graded_rows = [graded(row, folder, plan) for row in sealed]
            all_results.append(graded_rows)
            if not all(row["qualifies"] for row in graded_rows if row["kind"] == "plant"):
                break
    if stage == 2:
        d.record("STAGE2_OUTPUT_SEAL", status="SEALED_OUTPUTS",
                 size_seals=[d.pin(d.OUT / f"STAGE2_SEAL_{n}.json") for n in sizes])
        all_results = [[graded(row, folder, plan) for row in group] for group in sealed_pilot]
    passed = all(row["qualifies"] for rows in all_results for row in rows)
    d.record(f"STAGE{stage}", status="PASS" if passed else "FAIL", cases=all_results,
             stage_end_reason="pilot pass/fail" if stage == 2 else "first plant miss or ladder exhausted")
    return passed, all_results


def diagnose(rows, plan, end):
    folder = d.path(rows[-1][0]["input"]).parent
    report = []
    for row in rows[-1]:
        if row["kind"] != "plant":
            continue
        truth = d.read(d.path(row["answer"]))
        data = d.read(d.path(row["input"]))
        banks = d.catalogues(data["n"], tuple(data["sites"]))
        indices = [bank.index(tuple(r)) for bank, r in zip(banks, truth["T"], strict=True)]
        for kind, values in (("names", truth["q"]), ("rows", indices)):
            path = folder / f"{row['label']}.{kind}.txt"
            path.write_text(" ".join(map(str, values)) + "\n")
            result, binary = native(data, folder, f"{row['label']}.pin-{kind}",
                                    59.85, end, plan["solver"], (kind, path))
            certs = [d.flattened(d.witness(data, q, ix)["plaintext"]) for q, ix in d.keys(data, binary)]
            expected = d.flattened(truth["plaintext"])
            if result["status"] == "COMPLETE":
                assert expected in certs
            report.append(dict(label=row["label"], supplied_component=kind, **result,
                               planted_text_found=expected in certs))
            print("oracle", row["label"], kind, result["status"], result["cpu_seconds"], flush=True)
    return report


def extrapolate(panels):
    key_bits = {row["cards"]: row["key_bits"] for row in d.read(d.OUT / "STAGE0.json")["budgets"]}
    exact, censored = {}, {}
    for group in panels:
        plants = [row for row in group if row["kind"] == "plant"]
        n = plants[0]["cards"]
        if all(row["status"] == "COMPLETE" for row in plants):
            exact[n] = {row["language"]: row["cpu_seconds"] for row in plants}
        elif all(row["status"] != "COMPLETE" and row["cap"] in ("cpu", "awake") for row in plants):
            censored[n] = min(row["cpu_seconds"] for row in plants)
    forms = {}
    for name, predictor in (("cards", lambda n: n), ("key_bits", key_bits.__getitem__)):
        values = {}
        if len(exact) >= 2:
            lines = []
            xs = [predictor(n) for n in exact]
            xbar = sum(xs)/len(xs)
            for field in ("en", "fi", "pooled"):
                ys = [log(pair[field] if field != "pooled" else geometric_mean(pair.values()))
                      for pair in exact.values()]
                ybar = sum(ys)/len(ys)
                slope = sum((x-xbar)*(y-ybar) for x, y in zip(xs, ys)) / sum((x-xbar)**2 for x in xs)
                lines.append((ybar-slope*xbar, slope))
            for target in FIT_TARGETS:
                predictions = [(a+b*predictor(target))/log(10) for a, b in lines]
                values[target] = dict(pooled_log10_cpu_seconds=predictions[-1],
                                      range_log10_cpu_seconds=[min(predictions), max(predictions)])
        elif len(exact) == 1 and any(n > next(iter(exact)) for n in censored):
            base, times = next(iter(exact.items()))
            reference = geometric_mean(times.values())
            lower_slope = max((log(seconds)-log(reference))/(predictor(n)-predictor(base))
                              for n, seconds in censored.items() if n > base)
            for target in FIT_TARGETS:
                lower = (log(reference) + lower_slope*(predictor(target)-predictor(base)))/log(10)
                values[target] = dict(lower_log10_cpu_seconds=lower, upper_log10_cpu_seconds=None,
                                      point_estimate=None, conditional_min_slope=lower_slope)
        forms[name] = values
    decision = {name: (forms[name][83].get("pooled_log10_cpu_seconds",
                       forms[name][83].get("lower_log10_cpu_seconds", 0)) <= log(48*3600, 10))
                for name in forms if 83 in forms[name]}
    return dict(complete_cpu_seconds=exact, censored_on_both_languages_cpu_seconds=censored,
                fits=forms,  fits_in_48h=decision,
                limit="Descriptive, different code alphabets and highly selected sizes. Censor envelopes "
                      "condition on a deterministic exponential law and are not runtime bounds.")


def main(mode):
    d.setup()
    if mode == "stage1":
        end = d.stage_start(1)
        build()
        selected = bakeoff(end)
        rows = controls(end, selected)
        d.record("STAGE1", status="PASS", selected=selected, trials=len(rows),
                 enumerated_keys=sum(row["full_tuples"] for row in rows),
                 plants=sum(row["kind"] == "plant" for row in rows),
                 shuffles=sum(row["kind"] == "shuffle" for row in rows),
                 ambiguous=sum(row["distinct_texts"] > 1 for row in rows),
                 keyless=sum(row["keys"] == 0 for row in rows), exact_cases=rows)
        freeze(selected)
    elif mode == "control7":
        prior = d.read(d.OUT / "STAGE1.json")
        assert prior["status"] == "PASS"
        result = control7(d.stage_start(1), prior["selected"])
        d.record("STAGE1", status="PASS", selected=prior["selected"], trials=prior["trials"],
                 enumerated_keys=prior["enumerated_keys"], plants=prior["plants"], shuffles=prior["shuffles"],
                 ambiguous=prior["ambiguous"], keyless=prior["keyless"], exact_cases=prior["exact_cases"],
                 extra_7_card_control=d.pin(d.OUT / "EXACTNESS7.json"), extra_status=result["status"])
        freeze(prior["selected"])
    elif mode == "pilot":
        assert d.read(d.OUT / "STAGE1.json")["status"] == "PASS"
        plan = d.read(d.OUT / "FREEZE.json")
        for spec in (*plan["code"], *plan["dependencies"], *plan["binaries"], *plan["prior_source_recipe"]):
            d.practice.verify(spec)
        end = d.stage_start(2)
        prior = d.read(d.OUT / "STAGE2.json")
        if prior is None:
            passed, rows = panel(2, PILOT_SIZES, plan, end)
        else:
            passed, rows = prior["status"] == "PASS", prior["cases"]
        end = d.stage_start(3)
        if not passed:
            probes = diagnose(rows, plan, end)
            d.record("STAGE3", status="WITHHELD_PILOT_FAIL", supplied_component_diagnostics=probes,
                     extrapolation=extrapolate(rows), sealed_commitments=False, long_job_draft=False)
        else:
            from zr1750_commitments import prepare

            _, climb = panel(3, CLIMB_SIZES, plan, end)
            fit = extrapolate(rows+climb)
            probes = diagnose(climb, plan, end) if any(
                row["cards"] < 13 and row["kind"] == "plant" and not row["qualifies"]
                for row in climb[-1]) else []
            d.record("FIT", status="COMPLETE", extrapolation=fit, supplied_component_diagnostics=probes)
            prepare(climb, fit, plan)
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    main(sys.argv[1])
