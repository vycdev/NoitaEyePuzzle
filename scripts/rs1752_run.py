"""One-worker stages and auditable grading for the ROWSHARE practice ladder."""
from datetime import datetime, timezone
from hashlib import sha256
from math import factorial, log2, log10
import os
from pathlib import Path
from secrets import randbits
from statistics import geometric_mean, linear_regression
import subprocess
import sys
from time import sleep

import ft1578_runtime as r
import zr1750_data as d
from zr1750_budget import bank_sizes
from zr1750_run import graded, language_model


WORK = r.ROOT / "generated/rowshare_1752"
OUT = r.ROOT / "results/rowshare_1752_20261125"
OLD = r.ROOT / "generated/zeroread_1750"
HISTORY = r.ROOT / "results/zeroread_1750_20261125"
CLIMB = {11: 300, 13: 360, 17: 480}
PILOT_CAP = 598.5
VARIANTS = ("bit/rows", "dual/rows")
FIT_TARGETS = (27, 43, 57, 83)
CALIBRATION_CAP = 180


def record(name, status, **fields):
    elapsed = r.awake() - r.read(OUT / "START.json")["start_awake"]
    result = dict(status=status, awake_seconds=round(elapsed, 3),
                  remaining_awake_seconds=round(12600-elapsed, 3), utc=r.utc(), **fields)
    r.write(OUT / f"{name}.json", result)
    print(name, status, result["awake_seconds"], flush=True)
    return result


def stage(name):
    start = r.read(OUT / "START.json")
    deadline = start["start_awake"] + start["hard_awake_seconds"] - 300
    if r.awake() >= deadline:
        raise TimeoutError("Hard awake limit, including closeout reserve")
    record(f"{name}_START", "RUNNING", deadline_awake=deadline, free_bytes=r.free_disk())
    return deadline


def prior(n, language, kind):
    slug = f"stage2-{n}-{language}"
    packet = OLD / "pilot" / (f"{slug}.packet.json" if kind == "plant" else f"{slug}.shuffle.json")
    result = dict(label=f"{n}-{language}-{kind}", cards=n, language=language, kind=kind,
                  input=r.pin(packet), inherited_development=True)
    if kind == "plant":
        answer = OLD / "pilot" / f"{slug}.key.json"
        result["answer"] = r.pin(answer)
        key = r.read(answer)
        d.certify(r.read(packet), key["q"], key["T"], key["plaintext"])
    else:
        result["answer"] = None
    return result


def fresh(n, language, phase, shuffle, sealed=False):
    # Independent no-copy source draws. Use the same public books, full passage
    # lengths, reduced alphabet, move law and floor geometry as 1750.
    from ls1748_data import alphabet, book, encode, readers
    from lf1458_family import make_context
    from random import Random

    label = f"{phase}-{n}-{language}"
    seed = randbits(64) if sealed else int.from_bytes(sha256(f"ROWSHARE1752/{label}".encode()).digest()[:8], "big")
    rng = Random(seed)
    source = book(language)
    corpus = encode(source[len(source)//4:], alphabet(n))
    offsets = [rng.randrange(len(corpus)-size+1) for size in d.LENGTHS]
    tokens = [list(corpus[offset:offset+size]) for offset, size in zip(offsets, d.LENGTHS, strict=True)]
    sites = readers(n)
    key_seed = rng.getrandbits(63)
    key, retries = make_context(sites)["keygen"](key_seed, n, len(sites))
    ciphertext = d.encrypt(tokens, key["q"], key["T"], sites)
    packet = d.packet(n, ciphertext)
    key = d.certify(packet, key["q"], key["T"], tokens)
    folder = WORK / ("sealed" if sealed else "packets")
    folder.mkdir(exist_ok=True)
    packet_path, answer = (folder / f"{label}.{suffix}.json" for suffix in ("packet", "key"))
    r.write(packet_path, packet)
    r.write(answer, key)
    draw = dict(seed=seed, offsets=offsets, key_seed=key_seed, row_draws=sum(retries))
    plant = dict(label=f"{label}-plant", cards=n, language=language, kind="plant",
                 input=r.pin(packet_path), answer=r.pin(answer))
    if sealed:
        draw_path = folder / f"{label}.draw.json"
        r.write(draw_path, draw)
        plant["closed_draw"] = r.pin(draw_path)
    else:
        plant["source"] = draw
    if not shuffle:
        return [plant]
    null, changes = [], []
    for body in ciphertext:
        row = body[:]
        for _ in range(40 * len(row)):
            i, j = rng.sample(range(len(row)), 2)
            if row[i] == row[j]:
                continue
            row[i], row[j] = row[j], row[i]
            if any(row[k] == row[k+1] for k in (i-1, i, j-1, j) if 0 <= k < len(row)-1):
                row[i], row[j] = row[j], row[i]
        assert sorted(row) == sorted(body) and row != body
        changes.append(sum(x != y for x, y in zip(body, row, strict=True)))
        null.append(row)
    null_path = folder / f"{label}.shuffle.json"
    r.write(null_path, d.packet(n, null))
    return [plant, dict(label=f"{label}-shuffle", cards=n, language=language, kind="shuffle",
                        input=r.pin(null_path), answer=None, changed=changes)]


def run_case(row, cpu, end, variant, group, crib=None):
    folder = WORK / group
    folder.mkdir(exist_ok=True)
    tag = row["label"]
    output, stats, logfile = (folder / f"{tag}.{suffix}" for suffix in ("bin", "json", "log"))
    awake_cap = min(end-r.awake()-6, cpu*2.5+30)
    if awake_cap < 2:
        raise TimeoutError(f"Awake limit prevents launching {tag}")
    r.verify(row["input"])
    free = r.free_disk()
    if variant == "native":
        native_input = folder / f"{tag}.input"
        packet = r.read(d.path(row["input"]))
        tokens = r.read(crib) if crib else [[None]*len(line) for line in packet["ciphertext"]]
        with native_input.open("w") as stream:
            print(packet["n"], len(packet["sites"]), len(tokens), file=stream)
            print(*packet["sites"], file=stream)
            for body, known in zip(packet["ciphertext"], tokens, strict=True):
                print(len(body), *(v for glyph, x in zip(body, known, strict=True)
                                   for v in (glyph, -1 if x is None else x)), file=stream)
        command = [str(WORK / "search"), str(native_input), str(output), str(stats),
                   str(cpu), str(awake_cap), "learn"]
    else:
        command = [sys.executable, "-B", str(r.ROOT / "scripts/rs1752_solver.py"),
                   str(d.path(row["input"])), str(crib) if crib else "-", str(output), str(stats),
                   str(cpu), str(awake_cap), variant]
    started = r.awake()
    watchdog = None
    peak_threads = peak = 0
    with logfile.open("w") as log:
        child = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT)
        try:
            while True:
                pid, status, usage = os.wait4(child.pid, os.WNOHANG)
                if pid:
                    break
                rss, elapsed_cpu, threads = r.task_info(child.pid)
                peak, peak_threads = max(rss, peak), max(threads, peak_threads)
                if rss >= r.RSS_LIMIT:
                    watchdog = "memory"
                elif elapsed_cpu is not None and elapsed_cpu >= cpu+0.9:
                    watchdog = "cpu"
                elif r.awake()-started >= awake_cap+3:
                    watchdog = "awake"
                if watchdog:
                    child.kill()
                    _, status, usage = os.wait4(child.pid, 0)
                    break
                sleep(.15)
            child.returncode = os.waitstatus_to_exitcode(status)
        finally:
            if child.returncode is None:
                child.kill()
                child.wait()
    peak = max(peak, usage.ru_maxrss)
    if peak >= r.RSS_LIMIT:
        watchdog = "memory"
    if watchdog:
        if not output.exists():
            output.touch()
        key_bytes = d.key_format(r.read(d.path(row["input"]))).size
        assert output.stat().st_size % key_bytes == 0
        summary = dict(status="CAPPED", cap=watchdog, keys=output.stat().st_size // key_bytes)
    elif child.returncode:
        raise RuntimeError(logfile.read_text())
    elif variant == "native":
        head, splits, trials, eliminated, surviving = stats.read_text().splitlines()
        cols = ("status", "cap", "cpu_seconds", "keys", "open_nodes", "known_nodes",
                "rejects", "reset_fact_splits", "resolved_reset_subtrees",
                "nogoods_learned", "nogood_hits", "backjumps", "prefix_sweeps")
        summary = dict(zip(cols, head.split(), strict=True))
        for name in cols[3:]:
            summary[name] = int(summary[name])
        summary["cpu_seconds"] = float(summary["cpu_seconds"])
        summary["row_splits"] = list(map(int, splits.split()))
        summary["row_trials"] = list(map(int, trials.split()))
        summary["open_or_crib_eliminations"] = list(map(int, eliminated.split()))
        summary["root_move_bank_sizes"] = list(map(int, surviving.split()))
    else:
        summary = r.read(stats)
    summary["variant"] = variant
    result = dict(row, **summary, output=r.pin(output), cap_cpu_seconds=cpu,
                  total_worker_cpu_seconds=usage.ru_utime+usage.ru_stime,
                  total_worker_awake_seconds=r.awake()-started, peak_rss_bytes=peak,
                  peak_sampled_threads=peak_threads, free_bytes_at_launch=free)
    print(tag, result["status"], result.get("cap"), result["keys"],
          round(result["total_worker_cpu_seconds"], 3), flush=True)
    return result


def exact_equal(case, oracle):
    data = r.read(d.path(case["input"]))
    expected = set(d.keys(data, oracle))
    found = set(d.keys(data, d.path(case["output"])))
    assert case["status"] == "COMPLETE", case
    assert found == expected and len(found) == case["keys"], case["label"]
    if len(found) < 4096:
        for names, indices in found:
            d.witness(data, names, indices)
    return case


def check_regression():
    folder = WORK
    stat = (folder / "regression.stats").read_text().splitlines()[0].split()
    assert stat[0] == "COMPLETE" and int(stat[7]) == 6
    expected = OLD / "pilot/stage2-7-fi-plant.bin"
    assert r.pin(folder / "regression.bin")["sha256"] == r.pin(expected)["sha256"]
    record("STAGE0", "PASS", free_bytes=r.free_disk(), ledger=r.pin(OUT / "LEDGER.md"),
           regression=dict(cpu_seconds=float(stat[2]), keys=int(stat[7]), nodes=int(stat[4]),
                           byte_identical=True, output=r.pin(folder / "regression.bin")),
           frozen_solver=r.verify(r.read(HISTORY / "FREEZE.json")["binaries"][0]))


def compare(end):
    report = []
    for variant in VARIANTS:
        group = "bakeoff-" + variant.split("/")[0]
        for n in (7, 9):
            case = run_case(prior(n, "en", "plant"), 35, end, variant, group)
            report.append(case)
            record("BAKEOFF_PROGRESS", "RUNNING", cases=report)
    # First prioritize complete development calls, then time on exhausted ones.
    # If both cap, rank by depth reached with the same prefix-refinement schedule.
    def rank(v):
        cases = [x for x in report if x["variant"] == v]
        complete = [x for x in cases if x["status"] == "COMPLETE"]
        return (-len(complete), sum(x["total_worker_cpu_seconds"] for x in complete),
                -sum(sum(x.get("encoded_prefixes", [])) for x in cases))
    winner = min(VARIANTS, key=rank)
    record("BAKEOFF", "COMPLETE", cases=report, selected=winner)
    return winner


def tiny_cases(variant, end):
    from zr1750_data import packet

    controls = OLD / "controls"
    folder = WORK / "tiny-input"
    folder.mkdir(exist_ok=True)
    ids = [f"{n}-{i:02}" for n in (5, 6) for i in range(12)] + [
        "seven-five-openings-plant", "seven-five-openings-shuffle"]
    results = []
    for label in ids:
        inp = controls / f"{label}.input"
        with inp.open() as stream:
            n, a, m = map(int, stream.readline().split())
            sites = list(map(int, stream.readline().split()))
            bodies = [list(map(int, stream.readline().split()))[1:] for _ in range(m)]
        pkt = packet(n, bodies)
        assert pkt["sites"] == sites and len(sites) == a
        path = folder / f"{label}.json"
        r.write(path, pkt)
        case = run_case(dict(label=label, input=r.pin(path), cards=n), 180, end, variant, "tiny")
        results.append(exact_equal(case, controls / f"{label}.brute.bin"))
    return results


def tiny_truth(cases):
    """Replay the archived public plant draws independently of either solver."""
    from random import Random
    from zr1750_run import shuffled

    by_label = {row["label"]: row for row in cases}
    plants = 0

    def check(label, names, rows, tokens, is_plant, glyphs):
        nonlocal plants
        result = by_label[label]
        packet = r.read(d.path(result["input"]))
        assert glyphs == packet["ciphertext"], label
        if is_plant:
            d.certify(packet, names, rows, tokens)
            banks = d.catalogues(packet["n"], tuple(packet["sites"]))
            key = tuple(names), tuple(bank.index(tuple(move)) for bank, move in zip(banks, rows, strict=True))
            assert any(observed == key for observed in d.keys(packet, d.path(result["output"])))
            plants += 1

    from ls1748_data import readers

    rng = Random(d.seed("finite-controls"))
    for n in (5, 6):
        sites = readers(n)
        banks = d.catalogues(n, tuple(sites))
        for i in range(12):
            names = rng.sample(range(n), n)
            moves = [list(rng.choice(bank)) for bank in banks]
            lengths = [rng.randrange(6, 13) for _ in range(9)]
            if i == 0:
                lengths = [2]*9
            tokens = [[rng.randrange(len(sites)) for _ in range(length)] for length in lengths]
            glyphs = d.encrypt(tokens, names, moves, sites)
            plant = i % 3 != 2
            check(f"{n}-{i:02}", names, moves, tokens, plant, glyphs if plant else shuffled(glyphs, rng))
    rng = Random(d.seed("finite-7-card-five-openings"))
    sites = readers(7)
    names = rng.sample(range(7), 7)
    moves = [list(rng.choice(bank)) for bank in d.catalogues(7, tuple(sites))]
    tokens = [[m % len(sites)] + [rng.randrange(len(sites)) for _ in range(11 + m)] for m in range(9)]
    glyphs = d.encrypt(tokens, names, moves, sites)
    check("seven-five-openings-plant", names, moves, tokens, True, glyphs)
    return plants


def seven_cases(variant, end):
    results = []
    for language in ("en", "fi"):
        for kind in ("plant", "shuffle"):
            p = prior(7, language, kind)
            case = run_case(p, PILOT_CAP, end, variant, "seven")
            results.append(case)
            record("SEVEN_PROGRESS", "RUNNING", cases=results)
            if case["status"] == "COMPLETE":
                exact_equal(case, OLD / "pilot" / f"stage2-7-{language}-{kind}.bin")
    return results


def freeze(variant):
    from ls1748_data import alphabet, CORPORA
    import pysat

    threshold = {str(n): {lang: language_model(lang, alphabet(n))[1] for lang in ("en", "fi")}
                 for n in (7, 9, *CLIMB)}
    return record(
        "FREEZE", "FROZEN", variant=variant, one_worker=True, rss_limit_bytes=r.RSS_LIMIT,
        code=[r.pin(p) for p in sorted((r.ROOT / "scripts").glob("rs1752_*"))],
        native_binary=r.pin(WORK / "search"), pysat_version=pysat.__version__,
        scorer=r.pin(r.ROOT / "scripts/zr1750_run.py"), score_thresholds_bits_per_token=threshold,
        source_books=r.read(CORPORA)["corpora"],
        fresh_source="Independent full-length public-book slices from the final three quarters; "
                     "no copy windows. Floor readers and the L1249 sparse row law match step 1750.",
        shuffle="Per-message no-repeat, histogram-preserving swaps on the fresh plants.",
        pilot_cpu_per_case=PILOT_CAP, climb_cpu_by_size=CLIMB,
        stage2_pass="All three plants exhausted with the planted key and >=1007 of 1027 tokens "
                    "under the frozen 1750 selection rule, every output key replays nine messages, "
                    "and every shuffle exhausted with no key.",
        ambiguity_rule="Require exact plaintext if the census contains a unique text.",
        fit="OLS in log10 CPU seconds against n, and separately against legal key bits. "
            "Fit plant exhaustion times, pooling each size by geometric mean; use both language "
            "fits and pooled fit for the range. If fewer than two sizes exhaust, report conditional "
            "lower limits from plant CPU caps (no finite upper). Partial positive-crib times and "
            "shuffle times do not enter the zero-supplied estimate.",
        fallback="Fresh English pilot n9 and independently drawn English n11. Run 0,10,25,50 "
                 "known tokens at the 1748 proportional prefix allocation. Stop after exhaustion. "
                 "Reuse the 9-card fresh pilot's zero result and declare 11-card zero independently.",
        launch_utc=datetime.now(timezone.utc).isoformat(),
    )


def grade_cases(cases, group, plan):
    record(f"{group.upper()}_OUTPUT_SEAL", "SEALED_OUTPUTS", outputs=cases)
    effects = []
    for case in cases:
        result = graded(case, WORK / group, plan)
        if case["kind"] == "plant":
            key = r.read(d.path(case["answer"]))
            packet = r.read(d.path(case["input"]))
            banks = d.catalogues(packet["n"], tuple(packet["sites"]))
            expected = tuple(key["q"]), tuple(bank.index(tuple(row)) for bank, row in
                                              zip(banks, key["T"], strict=True))
            distances = {}
            result["planted_key_present"] = False
            for names, indices in d.keys(packet, d.path(case["output"])):
                result["planted_key_present"] |= (names, indices) == expected
                differing_rows = sum(x != y for x, y in zip(indices, expected[1], strict=True))
                differing_names = sum(x != y for x, y in zip(names, expected[0], strict=True))
                code = f"{differing_rows} rows, {differing_names} reset positions"
                distances[code] = distances.get(code, 0) + 1
            result["key_distance_histogram"] = distances
            if case["status"] == "COMPLETE":
                assert result["planted_key_present"], case["label"]
            result["qualifies"] &= case["status"] == "COMPLETE" and result["planted_key_present"]
        else:
            result["qualifies"] = result["proved_keyless"]
        effects.append(result)
    return effects


def retry_crumb(plant, rung):
    from ls1748_data import cuts_for

    truth = r.read(d.path(plant["answer"]))
    crib = [line[:cut]+[None]*(len(line)-cut) for cut, line in
            zip(cuts_for(rung), truth["plaintext"], strict=True)]
    assert sum(x is not None for line in crib for x in line) == rung
    path = WORK / "packets" / f"{plant['label']}.crib{rung}.json"
    r.write(path, crib)
    return path


def fallback(pilot, plan, end):
    plant9 = next(x for x in pilot if x["label"] == "fresh-pilot-9-en-plant")
    plant11, = fresh(11, "en", "fallback", False)
    # Copy just packet metadata from the zero-supplied pilot into new runs.
    stable = ("label", "cards", "language", "kind", "input", "answer", "source")
    results = []
    for plant in (plant9, plant11):
        for rung in (0, 10, 25, 50):
            if rung == 0 and plant["cards"] == 9:
                result = dict(plant, supplied_tokens=0, reused_pilot_zero=True)
            else:
                row = {name: plant[name] for name in stable}
                row["label"] += f"-supplied{rung}"
                crumb = retry_crumb(plant, rung) if rung else None
                row.update(supplied_tokens=rung, crib=r.pin(crumb) if crumb else None)
                raw = run_case(row, PILOT_CAP, end, plan["variant"], "fallback", crumb)
                record("FALLBACK_PROGRESS_SEALED", "SEALED_OUTPUT", last=raw)
                result = graded(raw, WORK / "fallback", plan)
                if raw["status"] == "COMPLETE":
                    packet = r.read(d.path(row["input"]))
                    truth = r.read(d.path(row["answer"]))
                    banks = d.catalogues(packet["n"], tuple(packet["sites"]))
                    expected = tuple(truth["q"]), tuple(bank.index(tuple(move)) for bank, move in
                                                        zip(banks, truth["T"], strict=True))
                    assert expected in set(d.keys(packet, d.path(raw["output"])))
                    if crumb:
                        known = r.read(crumb)
                        for q, ix in d.keys(packet, d.path(raw["output"])):
                            clear = d.witness(packet, q, ix)["plaintext"]
                            assert all(x is None or x == decoded
                                       for lhs, rhs in zip(known, clear, strict=True)
                                       for x, decoded in zip(lhs, rhs, strict=True))
            results.append(result)
            record("FALLBACK_PROGRESS", "RUNNING", cases=results)
            if result["status"] == "COMPLETE":
                break
    minima = {n: min((x["supplied_tokens"] for x in results if x["cards"] == n and
                      x["status"] == "COMPLETE"), default=None) for n in (9, 11)}
    record("FALLBACK", "COMPLETE", cases=results, fewest_tested_letters_exhausted=minima,
           reference_step_1748=dict(n9=100, n11=200, cpu_seconds=45))
    return results


def key_bits(n):
    from ls1748_data import readers

    return log2(factorial(n)) + sum(map(log2, bank_sizes(n, readers(n))))


def fit(cases):
    plants = [x for x in cases if x["kind"] == "plant"]
    sizes = sorted({x["cards"] for x in plants if x["status"] == "COMPLETE"})
    fits = {}
    for name, axis in (("cards", float), ("key_bits", key_bits)):
        traces = []
        for lang in (None, "en", "fi"):
            completed = {}
            caps = []
            for row in plants:
                if lang and row["language"] != lang:
                    continue
                n, cpu = row["cards"], row["total_worker_cpu_seconds"]
                if row["status"] == "COMPLETE":
                    completed.setdefault(n, []).append(cpu)
                elif row.get("cap") == "cpu":
                    caps.append((n, cpu))
            if not completed:
                continue
            points = sorted((axis(n), log10(geometric_mean(values))) for n, values in completed.items())
            if len(points) > 1:
                reg = linear_regression(*zip(*points, strict=True))
                traces.append(dict(cohort=lang or "pooled", slope=reg.slope, intercept=reg.intercept,
                                   estimate={n: reg.intercept+reg.slope*axis(n) for n in FIT_TARGETS}))
            else:
                x, y = points[0]
                lower = max(((log10(t)-y)/(axis(n)-x) for n, t in caps if axis(n) > x), default=None)
                traces.append(dict(cohort=lang or "pooled", one_size_lower_slope=lower,
                                   lower={n: y+lower*(axis(n)-x) for n in FIT_TARGETS}
                                   if lower is not None else {}))
        targets = {}
        for n in FIT_TARGETS:
            estimates = [tr["estimate"][n] for tr in traces if "estimate" in tr]
            lowers = [tr["lower"][n] for tr in traces if n in tr.get("lower", {})]
            if estimates:
                interval = [min(estimates), max(estimates)]
                targets[n] = dict(range_log10_cpu_seconds=interval,
                                  fits_48h=interval[1] <= log10(48*3600))
            elif lowers:
                targets[n] = dict(lower_log10_cpu_seconds=min(lowers), upper_log10_cpu_seconds=None,
                                  fits_48h=False if min(lowers) > log10(48*3600) else None)
            else:
                targets[n] = dict(estimated=False)
        fits[name] = dict(cohorts=traces, forecasts=targets)
    return record("FIT", "FINITE" if len(sizes) > 1 else "CENSORED_OR_UNIDENTIFIED",
                  exhausted_plant_sizes=sizes, forms=fits)


def decide(size, fits, plan):
    sealed = size is not None and size >= 11
    draft = False
    if sealed:
        freeze_row = record("SEALED_FREEZE", "FROZEN", cards=size, solver=plan["variant"],
                            plan=r.pin(OUT / "FREEZE.json"), cpu_seconds=CLIMB[size],
                            leaves="Four plants, two each in English and Finnish, and four matched shuffles. "
                            "At least 3 of 4 plants must qualify under the 98% plus equivalence rule. "
                            "All shuffles must prove keyless. Seal solver outputs before evaluation.")
        panels = []
        for language in ("en", "fi"):
            for index in range(2):
                pair = fresh(size, language, f"sealed{index}", True, sealed=True)
                for row in pair:
                    original = d.path(row["input"])
                    export = OUT / original.name
                    export.write_bytes(original.read_bytes())
                    row["tracked_packet"] = r.pin(export)
                panels.extend(pair)
        record("SEALED_COMMITMENTS", "UNRUN", cases=panels, answers_closed=True,
               freeze=r.pin(OUT / "SEALED_FREEZE.json"))
        qualified = []
        for n in FIT_TARGETS:
            ranges = [model["forecasts"][n].get("range_log10_cpu_seconds") for model in fits["forms"].values()]
            if n > size and all(span and span[1] < log10(40*3600) for span in ranges):
                qualified.append(n)
        if qualified:
            record("LONG_JOB_DRAFT", "DRAFT_UNSUBMITTED", cards=max(qualified), workers=1,
                   cap_cpu_seconds=40*3600, purpose="Exact zero-supplied L1249 synthetic census with a matched shuffle.")
            draft = True
    record("DECISION", "COMMITMENTS_ONLY" if sealed else "BELOW_SEAL", largest_opened=size,
           sealed_commitments=sealed, long_job_draft=draft)


def main():
    r.environment(WORK / "cache")
    r.interruptible()
    end = r.read(OUT / "STAGE1_START.json")["deadline_awake"]
    variant = "native"  # All timed SAT dev probes capped. Native census must match 1750.
    tiny = r.read(OUT / "TINY.json")
    assert tiny["status"] == "PASS" and len(tiny["cases"]) == 26
    seven = seven_cases(variant, end)
    exact = all(x["status"] == "COMPLETE" for x in seven)
    record("STAGE1", "PASS" if exact else "CAP_BEFORE_EXACTNESS",
           full_key_sets_matched=int(exact)*4+sum(x["status"] == "COMPLETE" for x in seven)*(not exact),
           tiny_key_sets_matched=26, cases=seven, selected=variant)
    if not exact:
        return

    end = stage("STAGE2")
    plan = freeze(variant)
    earlier = grade_cases(seven, "seven", plan)
    previous = [prior(9, language, kind) for language in ("en", "fi") for kind in ("plant", "shuffle")]
    fresh9 = fresh(9, "en", "fresh-pilot", True)
    outputs = []
    for row in previous + fresh9:
        outputs.append(run_case(row, PILOT_CAP, end, variant, "pilot"))
        record("STAGE2_PROGRESS", "RUNNING", cases=outputs)
    pilot = grade_cases(outputs, "pilot", plan)
    passed = all(x["qualifies"] for x in pilot)
    record("STAGE2", "PASS" if passed else "FAIL", cases=pilot, seven_card_reads=earlier)

    all_results = earlier+pilot
    largest = max((n for n in (7, 9) if all(x["qualifies"] for x in all_results
                                          if x["cards"] == n)), default=None)
    if not passed:
        record("STAGE3", "SKIPPED_PILOT_FAILED")
        end = stage("FALLBACK")
        fallback(pilot, plan, end)
    else:
        end = stage("STAGE3")
        for size, cpu in CLIMB.items():
            cases = fresh(size, "en", "climb", True) + fresh(size, "fi", "climb", False)
            outputs = [run_case(row, cpu, end, variant, f"climb{size}") for row in cases]
            grades = grade_cases(outputs, f"climb{size}", plan)
            all_results += grades
            record("STAGE3_PROGRESS", "RUNNING", last_size=size, cases=all_results)
            if all(x["qualifies"] for x in grades):
                largest = size
            if any(not x["qualifies"] for x in grades if x["kind"] == "plant"):
                break
        record("STAGE3", "COMPLETE", cases=[x for x in all_results if x["cards"] >= 11])
    decide(largest, fit(all_results), plan)


if __name__ == "__main__":
    main()
