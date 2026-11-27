"""Freeze and run the synthetic shared-row pilot and supply ladder."""

import argparse
from importlib.metadata import version
from math import ceil, floor
import resource
import subprocess
import sys
from time import process_time

from es1884_load import digest, pin, read
from ss1901_checks import replay
from ss1901_clock import OUT, ROOT, START, WORK, check, clock, cpu, event, receipt, write
from ss1901_practice import inherited_pins, packet, practice
from ss1901_solver import Reader, limited

CASE_SECONDS = 1200
PREFIX_SECONDS = 300
HINT_SECONDS = 40
RESERVE = 70
QUOTAS = (300, 150, 75)
SHAPES = ("spread", "shortest")
FREEZE = OUT / "ss1901_FREEZE.json"
SOURCE_FILES = (
    "nr1897_run.py", "nr1897_score.py", "rs1899_run.py", "rs1899_score.py", "ce1888_practice.py",
    "ce1888_score.py", "es1884_practice.py", "es1884_rebuild.py", "es1884_load.py",
    "cc1886_run.py", "cc1886_chart.py", "fs1883_sources.py", "fs1883_geometry.py",
    "el1774_model.py", "nj1775_model.py", "fm1577_common.py", "cp1876_allocate.py",
    "eg1279_detect.cpp", "oc1251_fast.cpp",
)


def freeze():
    check()
    paths = sorted((ROOT / "scripts").glob("ss1901_*.py"))
    receipt("FREEZE", dict(
        procedure="sharedsolve-1901/v1", eye_glyph_access=False,
        pins=[pin(path) for path in paths] + [pin(f"scripts/{name}") for name in SOURCE_FILES]
        + inherited_pins(),
        python=sys.version.split()[0], pysat=version("python-sat"), scipy=version("scipy"),
        readers="Named nonadjacent sites supplied except in the optional final diagnostic.",
        key_law="Exactly R distinct permutations of at most four disturbed sites after advance, an onto assignment, a common reset bijection and the 1899 universal no-double guard. The sampled identity row is a solver phase preference only.",
        source="Step 1899 selection with ss1901/v1 namespaces, English PG3361 and Finnish PG49600, folded åäö, FORM/QUOTE by index, source intervals disjoint from earlier phases of this step and from the reserved 1899 ranges. Template uses opening lengths and copy coordinates only.",
        solver="CaDiCaL 1.9.5, exact sparse port circuit on the shared glyph-prefix trie. Search the supplied-prefix projection first, try its physical witness and fixed-row continuation, then solve the expanded full circuit without those assumptions. No score-based promotion and no candidate selection with answers.",
        seed_rule="Pure advance vote phases for reset, and one identity and wider shape phases for the shared rows.",
        budgets=dict(prefix_cpu=PREFIX_SECONDS, seeded_full_cpu=HINT_SECONDS, per_case_cpu=CASE_SECONDS,
                     total_cpu=START["cpu_cap_seconds"], awake_seconds=START["awake_cap_seconds"],
                     workers=1, closeout_cpu_reserve=RESERVE),
        pilot=dict(English=1, Finnish=1, supplied=600, shape="spread",
                   spread="1887's 1876 trimmed-window prefix allocator. Supply raw prefix letters only. No assumed copy ties.",
                   pass_rule="Two reads required to open Stage 3."),
        ladder=dict(English=2, Finnish=2, quotas=QUOTAS, shapes=SHAPES,
                    shortest="Fill whole messages in ascending length then index, with at most one partial message.",
                    later="Both shapes at each reached rung. Either shape read allows descent. After a 75-letter read try opening tree with minimum target of 50 direct letters, then zero direct letters.",
                    lowest="Lowest actual supplied count across ladder reads. Ties by shape order spread, shortest, opening, none; then deck order for source shuffles.",
                    controls="Two distinct-row W4 decks, one per language; two no-double within-message glyph shuffles of the first two eligible sources at the lowest common evaluated supply shape. Preserve crib glyphs, opening tree and glyph counts. Every legal full replay is a false read.",
                    diagnosis="Only after controls, as budget permits: two R6 decks and one R4 named-site-withheld deck. No owner-gate credit."),
        verdict="First independently verified physical full witness is sealed locally before grading. A plant reads at 98% or more literal agreement, with both legal keys re-encrypting the entire same nine-message ciphertext. A completed control with any witness is a false read. Capped controls are unresolved and count as keyless only in the bounded observation sense. A truncated or undispatched control cannot qualify the ladder.",
        qualification="At least three of four R4 decks read at 150 direct letters or less, and all four controls complete their full allocation or settle without a witness. Stage 3 qualifies only a separate sealed gate. No Eye run in step 1901."))
    event("freeze_local", complete=True, freeze=pin(FREEZE))


def confirm_freeze():
    spec = read(FREEZE)
    assert all(pin(p["path"]) == p for p in spec["pins"])
    relative = str(FREEZE.relative_to(ROOT))
    frozen_commit = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", relative],
                                            text=True).strip()
    upstream = subprocess.check_output(["git", "rev-parse", "origin/main"], text=True).strip()
    subprocess.run(["git", "merge-base", "--is-ancestor", frozen_commit, upstream], check=True)
    return frozen_commit


def worker(tag, budget):
    begin = process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (budget, budget))
    data = read(WORK / f"ss1901_{tag}.packet.json")
    path = WORK / f"ss1901_{tag}.progress.json"
    started = process_time()
    end = begin + budget - 1
    sat = Reader(data)
    sat.seed_phases()
    last = 0.0
    phases = []

    def post(name, **details):
        write(path, dict(phase=name, cpu_seconds=round(process_time() - begin, 6),
                         **details, **sat.telemetry()))

    def search(name, deadline, fixed=()):
        nonlocal last
        phase_start = process_time()

        def tick(_):
            nonlocal last
            now = process_time()
            if now - last >= 55:
                last = now
                post(name)
        post(name)
        answer = limited(sat, deadline, fixed, tick)
        phases.append(dict(phase=name, result=str(answer), cpu_seconds=round(process_time()-phase_start, 6),
                           **sat.telemetry()))
        return answer

    def done(status, key=None):
        if key is not None:
            candidate = replay(data, key)
            assert candidate is not None
        else:
            candidate = None
        write(WORK / f"ss1901_{tag}.sealed.json", dict(
            status=status, key=key, text_sha256=digest(candidate) if candidate is not None else None,
            stopwatch_cpu=round(process_time() - begin, 6),
            setup_seconds=round(started - begin, 6), phases=phases, **sat.telemetry()))
        sat.f.sat.delete()

    hint = None
    if any(k is not None for row in data["crib"] for k in row):
        post("prefix_build")
        nodes, updates = sat.expand(prefix=True)
        post("prefix_encoded", emissions=nodes, updates=updates)
        limit = min(begin + PREFIX_SECONDS, end - 2)
        answer = search("prefix_search", limit)
        if answer is False:
            return done("UNSAT")
        if answer is True:
            candidate = sat.key()
            if replay(data, candidate) is not None:
                return done("KEY", candidate)
            hint = sat.key_facts(moves=candidate["moves"], readers=candidate["readers"])
    if process_time() >= end:
        return done("CAPPED")
    post("full_build")
    nodes, updates = sat.expand()
    post("full_encoded", emissions=nodes, updates=updates)
    if hint and process_time() + 4 < end:
        answer = search("full_prefix_rows", min(process_time() + HINT_SECONDS, end), hint)
        if answer is True:
            return done("KEY", sat.key())
    answer = search("full_search", end)
    return done("KEY", sat.key()) if answer is True else done("UNSAT" if answer is False else "CAPPED")


def measured_case(tag, deck, family, shape, quota, *, shuffle=False, withheld=False, cap=CASE_SECONDS):
    stamp = check()
    remaining_awake = START["awake_cap_seconds"] - stamp["awake_seconds"] - 95
    budget = min(cap, floor(START["cpu_cap_seconds"] - stamp["cumulative_cpu_seconds"] - RESERVE))
    if budget < 8 or remaining_awake < 20:
        return dict(deck=tag, shape=shape, requested_supply=quota, status="BUDGET_BLOCKED", cpu_seconds=0)
    data, cuts = packet(deck, family, shape, quota, shuffle=shuffle, withheld=withheld)
    filename = WORK / f"ss1901_{tag}.packet.json"
    write(filename, data)
    event("case_start", deck=tag, shape=shape, supplied=sum(cuts), cpu_budget=budget)
    start = cpu()
    exit_code = None
    watchdog = False
    try:
        completed = subprocess.run([sys.executable, "-B", __file__, "worker", tag, str(budget)],
                                   timeout=remaining_awake, check=False)
        exit_code = completed.returncode
    except subprocess.TimeoutExpired:
        watchdog = True
    spent = cpu() - start
    sealed = WORK / f"ss1901_{tag}.sealed.json"
    progress = WORK / f"ss1901_{tag}.progress.json"
    result = dict(deck=tag, shape=shape, supplied=sum(cuts), cuts=cuts, budget=budget,
                  cpu_seconds=round(spent, 5), packet=pin(filename),
                  family=family, shuffled=shuffle, source_seed=deck["meta"]["seed"],
                  readers_withheld=withheld, exit_code=exit_code,
                  shipped_glyphs=sum(map(len, data["rows"])),
                  last_progress=read(progress) if progress.exists() else None)
    if sealed.exists():
        answer = read(sealed)
        result.update(seal=pin(sealed), search={k: v for k, v in answer.items() if k != "key"},
                      status=answer["status"])
        if answer["key"] is not None:
            text = replay(data, answer["key"])
            assert text is not None and digest(text) == answer["text_sha256"]
            result.update(witness=answer["key"], exact_reencryptions=len(data["rows"]))
            if shuffle or family == "W4":
                result.update(status="FALSE_READ", differences=None)
            else:
                source = deck["arms"][family]
                planted = {k: v for k, v in source.items() if k != "rows"}
                assert replay(data, planted) == deck["plain"]
                differences = [[i, j] for i, (a, b) in enumerate(zip(text, deck["plain"], strict=True))
                               for j, (x, y) in enumerate(zip(a, b, strict=True)) if x != y]
                total = sum(map(len, text))
                result.update(correct=total - len(differences), total=total, differences=differences,
                              equivalence_certificate="Independent pull encryption and push decryption for both legal keys.",
                              status="READ" if total - len(differences) >= ceil(.98 * total) else "LEGAL_KEY_LOW_ACCURACY")
    else:
        result["status"] = "CAPPED" if watchdog or spent >= budget - 2 else "WORKER_ERROR"
        result["watchdog_awake"] = watchdog
    receipt("CASE_" + tag, result)
    event("case_complete", deck=tag, status=result["status"], case_cpu_seconds=result["cpu_seconds"])
    return result


def pilot():
    check()
    frozen = confirm_freeze()
    event("stage2_start", freeze_commit=frozen)
    prior = read(OUT / "ss1901_STAGE0.json")["fresh"]
    decks = practice("pilot", 1, ("R4",), prior=prior)
    results = []
    for deck in decks:
        language = deck["meta"]["language"]
        results.append(measured_case(f"pilot-{language}", deck, "R4", "spread", 600))
    passed = all(r["status"] == "READ" for r in results)
    receipt("STAGE2", dict(freeze_commit=frozen, decks=[d["meta"] for d in decks], results=results,
                           passed=passed, stage3="eligible" if passed else "gated by pilot miss",
                           eye_glyph_reads=0))
    check()
    event("stage2_complete", complete=True, reads=sum(r["status"] == "READ" for r in results),
          ladder_eligible=passed)


def ladder():
    check()
    frozen = confirm_freeze()
    if not read(OUT / "ss1901_STAGE2.json")["passed"]:
        receipt("STAGE3", dict(status="NOT_RUN_PILOT_MISS", ladder=[], controls=[], diagnostics=[],
                               gate_warranted=False, eye_glyph_reads=0))
        event("stage3_gated", complete=True)
        return
    event("stage3_start", freeze_commit=frozen)
    prior = read(OUT / "ss1901_STAGE0.json")["fresh"] + read(OUT / "ss1901_STAGE2.json")["decks"]
    decks = practice("ladder", 2, ("R4",), prior=prior)
    prior = [*prior, *(d["meta"] for d in decks)]
    runs, controls, diagnostics = [], [], []
    active = list(range(len(decks)))

    def dispatch(i, shape, quota):
        deck = decks[i]
        tag = f"ladder-{deck['meta']['language']}{deck['meta']['index']}-{shape}-{quota}"
        row = measured_case(tag, deck, "R4", shape, quota)
        runs.append(dict(row, index=i))
        return row["status"] == "READ"

    for quota in QUOTAS:
        survivors = []
        for i in active:
            verdicts = [dispatch(i, shape, quota) for shape in SHAPES]
            if any(verdicts):
                survivors.append(i)
        active = survivors
    for i in active:
        dispatch(i, "opening", 50)
        dispatch(i, "none", 0)

    reads = [r for r in runs if r["status"] == "READ"]
    lowest = min((r["supplied"] for r in reads), default=None)
    control_shape = None
    control_supply = None
    if lowest is not None:
        # When only one source reaches the absolute minimum, match the lowest
        # single shape/supply configuration reached by two distinct plants.
        order = (*SHAPES, "opening", "none")
        settings = sorted({(r["supplied"], order.index(r["shape"])) for r in reads})
        control_supply, shape_idx = next(((q, s) for q, s in settings
                                          if sum(r["supplied"] == q and r["shape"] == order[s]
                                                 for r in reads) >= 2), settings[0])
        control_shape = order[shape_idx]
        sources = [r for r in reads if r["supplied"] == control_supply and r["shape"] == control_shape]
        if len(sources) == 1:
            fallback = next((r for r in reads if r["index"] != sources[0]["index"]), sources[0])
            sources.append(fallback)
        for j, source in enumerate(sources[:2]):
            controls.append(measured_case(f"control-shuffle-{j}", decks[source["index"]], "R4",
                                          control_shape, control_supply, shuffle=True))
        if START["cpu_cap_seconds"] - clock()["cumulative_cpu_seconds"] > RESERVE + 20:
            negative = practice("distinct", 1, ("W4",), prior=prior)
            prior += [d["meta"] for d in negative]
            for d in negative:
                controls.append(measured_case(f"control-distinct-{d['meta']['language']}", d, "W4",
                                              control_shape, control_supply))
        if START["cpu_cap_seconds"] - clock()["cumulative_cpu_seconds"] > RESERVE + 80:
            for d in practice("diagnostics", 1, ("R6",), prior=prior):
                diagnostics.append(measured_case(f"diagnostic-R6-{d['meta']['language']}", d, "R6",
                                                 control_shape, control_supply))
            diagnostics.append(measured_case("diagnostic-R4-withheld", decks[sources[0]["index"]], "R4",
                                             control_shape, control_supply, withheld=True))
    short = {r["index"] for r in reads if r["supplied"] <= 150}
    keyless = len(controls) == 4 and all(
        r["status"] == "UNSAT" or (r["status"] == "CAPPED" and r.get("budget") == CASE_SECONDS)
        for r in controls)
    receipt("STAGE3", dict(status="FINISHED", freeze_commit=frozen, decks=[d["meta"] for d in decks],
                           ladder=runs, controls=controls, diagnostics=diagnostics,
                           lowest_passing_supply=lowest, control_supply=control_supply, control_shape=control_shape,
                           decks_at_or_below_150=len(short), gate_warranted=len(short) >= 3 and keyless,
                           eye_glyph_reads=0))
    check()
    event("stage3_complete", complete=True, reads=len(reads), lowest=lowest, controls=len(controls))


def closeout():
    check()
    event("closeout_start")
    files = sorted(WORK.glob("ss1901_*"))
    bytes_removed = sum(p.stat().st_size for p in files)
    manifests = [pin(p) for p in files]
    for p in files:
        p.unlink()
    libraries = [WORK / f"{name}.dylib" for name in ("eg1279_detect", "oc1251_fast")]
    for p in libraries:
        if p.exists():
            bytes_removed += p.stat().st_size
            manifests.append(pin(p))
            p.unlink()
    receipt("CLOSEOUT", dict(**clock(), scratch_removed_bytes=bytes_removed, scratch_manifest=manifests,
                             scratch_retained_bytes=0, eye_glyph_reads=0, recurrence_fact_added=False))
    event("closeout_complete", complete=True, removed_bytes=bytes_removed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("freeze", "worker", "pilot", "ladder", "closeout"))
    parser.add_argument("tag", nargs="?")
    parser.add_argument("budget", nargs="?", type=int)
    args = parser.parse_args()
    if args.stage == "worker":
        worker(args.tag, args.budget)
    else:
        globals()[args.stage]()
