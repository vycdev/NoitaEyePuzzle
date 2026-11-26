"""Measure the frozen return filter and verify its branch certificates."""
from contextlib import contextmanager
import gzip
from itertools import product
import math
from random import Random
from statistics import mean, median
import sys
from time import process_time

from pysat.solvers import Minisat22

from rr1849_inputs import OUT, ROOT, WORK, begin, checked, checkpoint, git, pin, read, verify, write
from rr1849_refuter import BRANCH_CPU, EXACT_GAP, NATIVE_OPTIONS, ReturnFormula, ReturnProbe

SHUFFLE_SEED = 184902
PAIR_CPU = 80
CONTROL_LABEL = "control840"
SHUFFLE_LABEL = "shuffle840"


def shuffle_glyphs(packet):
    rng = Random(SHUFFLE_SEED)
    glyphs = [body.copy() for body in packet["ciphertext"]]
    for old, new in zip(packet["ciphertext"], glyphs, strict=True):
        rng.shuffle(new)
        assert sorted(old) == sorted(new) and old != new
    return packet | {"ciphertext": glyphs}


def split_pair(packet, first):
    from collections import Counter

    counts = Counter(x for body in packet["crib"] for x in body if x is not None)
    ranked = sorted(range(packet["a"] - 1), key=lambda x: (-counts[x], x))
    assert first == ranked[0]
    return ranked[:2]


def pair_domain(sites, n):
    return [(p, q) for p, q in product(sites, repeat=2) if (p - q) % n not in (0, 1, n - 1)]


@contextmanager
def proof_output(path):
    with path.open("wb") as raw:
        with gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=0) as packed:
            import io

            with io.TextIOWrapper(packed, encoding="ascii") as text:
                yield text


def pair_scan(probe, rows, sites, letters):
    started = process_time()
    rejected = {row["partial"][0][1] for row in rows if row["status"] == "REFUTED"}
    n = probe.formula.n
    pairs = pair_domain(sites, n)
    first, second = letters
    inherited = sum(p in rejected for p, _ in pairs)
    extra = []
    untested = 0
    for p, q in pairs:
        if p in rejected:
            continue
        if process_time() - started >= PAIR_CPU:
            untested += 1
            continue
        result = probe.check({first: p, second: q}, propagation_only=True)
        if result["status"] == "REFUTED":
            extra.append(result)
    gone = inherited + len(extra)
    survivors = len(pairs) - gone
    return dict(letters=letters, total=len(pairs), inherited_refuted=inherited,
                additional_refuted=len(extra), extra_certificates=extra, unresolved=survivors,
                untested_counted_as_surviving=untested, refuted=gone, fraction=gone / len(pairs),
                bits_removed=math.log2(len(pairs) / survivors) if survivors else None,
                cpu_seconds=round(process_time() - started, 7))


def check_proofs(formula, path, rows):
    """Reconstruct proofs from the original formula and check every branch receipt."""
    claims = [r for r in rows if r["status"] == "REFUTED"]
    claims.sort(key=lambda row: row["certificate"]["rup_additions"])
    count = 0
    with Minisat22(bootstrap_with=formula.cnf) as checker, gzip.open(path, "rt") as proof:
        for row in claims:
            cert = row["certificate"]
            expected = formula.assumptions(dict(row["partial"]))
            if expected != cert["assumptions"]:
                raise ValueError("Certificate assumptions disagree with the branch")
            while count < cert["rup_additions"]:
                line = next(proof)
                clause = [int(x) for x in line.split()]
                if not clause or clause.pop() != 0:
                    raise ValueError("Malformed RUP addition")
                if checker.propagate(assumptions=[-x for x in clause])[0]:
                    raise ValueError(f"RUP addition {count + 1} failed independent replay")
                checker.add_clause(clause)
                count += 1
            if checker.propagate(assumptions=expected)[0]:
                raise ValueError("Verified clauses do not refute the recorded branch")
    return dict(refutations=len(claims), rup_additions=count)


def scan(case, label, sites, split, pair_letters, bridge, stop):
    built = process_time()
    formula = ReturnFormula(case, {26: 0})
    fingerprint = formula.fingerprint()
    folder = WORK / label
    folder.mkdir(exist_ok=True)
    proof_file = folder / "branches.rup.gz"
    with proof_output(proof_file) as stream, ReturnProbe(formula, bridge, stop, stream) as probe:
        build_cpu = process_time() - built
        rows = []
        for p in sites:
            rows.append(probe.check({split: p}))
            if len(rows) % 20 == 0:
                closed = sum(row["status"] == "REFUTED" for row in rows)
                print(label, f"{len(rows)}/{len(sites)} branches checked, {closed} refuted",
                      flush=True)
        paired = pair_scan(probe, rows, sites, pair_letters) if pair_letters else None
    check_started = process_time()
    replay = check_proofs(formula, proof_file, rows + (paired["extra_certificates"] if paired else []))
    closed = sum(row["status"] == "REFUTED" for row in rows)
    times = [row["cpu_seconds"] for row in rows]
    row = dict(label=label, formula=fingerprint, branches=rows, refuted=closed,
               survivors=len(rows) - closed, total=len(rows), fraction=closed / len(rows),
               proved_unsat=sum(r["detail"] == "proved-unsat" for r in rows),
               propagation=sum(r["detail"] == "propagation" for r in rows),
               caps=sum(r["detail"] == "cap" for r in rows),
               relaxation_sat=sum(r["detail"] == "relaxation-sat" for r in rows),
               branch_cpu=dict(total=sum(times), mean=mean(times), median=median(times), max=max(times)),
               setup_cpu_seconds=build_cpu, pair=paired,
               proof_replay=replay | {"cpu_seconds": process_time() - check_started},
               proof_bulk=pin(proof_file))
    print(label, f"{closed}/{len(rows)} refuted", f"{mean(times):.4f} CPU s per branch",
          f"{row['caps']} caps", paired and f"{paired['refuted']}/{paired['total']} pairs",
          flush=True)
    return row


def frozen_settings():
    start = read(OUT / "STAGE0.json")
    packet = checked(start["case"])["packet"]
    return dict(
        version="rr1849-v1", native_branch_awake_cap=BRANCH_CPU,
        target_branch_cpu_seconds=5,
        solver="incremental CaDiCaL 3 proof mode, independent MiniSat 2.2 RUP replay",
        exact_return_gap=EXACT_GAP, native_options=NATIVE_OPTIONS,
        path_rule="All pairs in contiguous supplied runs, deduplicated by their endpoint letters "
                  "and intervening word. Two directional first/last-touch covers, with exact "
                  "same-glyph transport for gaps at most twelve.",
        split_letter=start["split_letter"], split_order=start["site_order"],
        pair_letters=split_pair(packet, start["split_letter"]),
        pair_rule="Enumerate structurally legal pairs, inherit certified first-site refutations, "
                  "then test unit propagation in order within 80 CPU seconds per panel. "
                  "Every cap and every unchecked pair survives.",
        pair_cpu_limit=PAIR_CPU,
        shuffled_glyph_seed=SHUFFLE_SEED, shuffled_glyph_rule="Uniform shuffle of all glyphs "
                           "within each of nine messages. Keep the same crib, masks and frame.",
        pass_rule="Preserve true branch and pair, and refute at least 75 percent of wrong "
                  "E branches or remove at least five bits of the structural pair partition.",
        reader_plan=dict(
            revision=start["reader"], stages=["fresh-en0", "fresh-en1", "fresh-fi0"],
            max_cpu_seconds_per_deck=1200, workers=1,
            frame="Pin space at zero in all three decks. Translate the Finnish proposal and "
                  "guessed site holds into that gauge and leave its former A anchor free.",
            branch_routing="Run one frozen reader per deck on the union of surviving branches. "
                           "Use single-site domain filtering after a single-site pass. On a "
                           "pair-only pass also install certified binary exclusions in both "
                           "the prefix and full reader. Every refuter cap survives.",
            holds="English uses the archived 1830 joint-release scope. Finnish uses the stock "
                  "frozen selector. Drop held site guesses excluded by the filtered domains.",
            grade="Check a legal key, forward and reverse across all nine play messages; "
                  "compare with the public-source window reconstruction after closing search. "
                  "Use the prior exact grade and residual positions for the Finnish reference. "
                  "Report the exact fraction where all source cells are identifiable, "
                  "otherwise report the certified bounds. Count a read at 1007 correct letters.",
            recovery_gate_credit=False))


def freeze():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    return checkpoint("PROTOCOL", status="FROZEN_BEFORE_STAGE2", **frozen_settings(),
                      source_files=[pin(ROOT / "scripts" / name) for name in
                                    ("rr1849_inputs.py", "rr1849_refuter.py", "rr1849_checks.py",
                                     "rr1849_run.py", "rr1849_decode.py")])


def published_protocol():
    path = OUT / "PROTOCOL.json"
    protocol = read(path)
    rel = path.relative_to(ROOT)
    assert path.read_bytes() == git("show", f"origin/main:{rel}")
    for spec in protocol["source_files"]:
        verify(spec)
        assert (ROOT / spec["path"]).read_bytes() == git("show", f'origin/main:{spec["path"]}')
    return protocol


def stage2():
    stop = begin(2)
    protocol = published_protocol()
    stage0 = read(OUT / "STAGE0.json")
    case = checked(stage0["case"])["packet"]
    bridge = verify(stage0["deadline_bridge"])["path"]
    def route(packet, label):
        return scan(packet, label, protocol["split_order"], protocol["split_letter"],
                    protocol["pair_letters"], bridge, stop)

    control = route(case, CONTROL_LABEL)
    checkpoint("STAGE2_CONTROL", status="COMPLETE", **control)
    ref = checked(stage0["witness"])["sites"]
    true_branch, = [r for r in control["branches"] if r["partial"][0][1] == stage0["true_site"]]
    true_pair = sorted((x, ref[x]) for x in protocol["pair_letters"])
    pair = control["pair"]
    assert tuple(ref[x] for x in protocol["pair_letters"]) in pair_domain(
        protocol["split_order"], case["n"])
    pair_survives = true_branch["status"] == "SURVIVES" and not any(
        sorted(map(tuple, row["partial"])) == true_pair for row in pair["extra_certificates"])
    if not pair_survives:
        return checkpoint("STAGE2", status="SOUNDNESS_STOP", true_branch=true_branch,
                          true_pair=true_pair, true_pair_survives=False,
                          control=pin(OUT / "STAGE2_CONTROL.json"))
    null = route(shuffle_glyphs(case), SHUFFLE_LABEL)
    checkpoint("STAGE2_SHUFFLE", status="COMPLETE", **null)
    wrong_closed = control["refuted"] - int(true_branch["status"] == "REFUTED")
    wrong_total = control["total"] - 1
    pass_single = 4 * wrong_closed >= 3 * wrong_total
    pass_pair = pair["unresolved"] > 0 and 32 * pair["unresolved"] <= pair["total"]
    passes = pair_survives and (pass_single or pass_pair)
    return checkpoint(
        "STAGE2", status="PASS" if passes else "POWER_STOP", true_branch=true_branch,
        true_pair=true_pair, true_pair_survives=pair_survives,
        wrong_refuted=wrong_closed, wrong_total=wrong_total, wrong_fraction=wrong_closed / wrong_total,
        single_pass=pass_single, pair_pass=pass_pair,
        stage3_split=("single" if pass_single else "pair") if passes else None,
        control=pin(OUT / "STAGE2_CONTROL.json"), shuffle=pin(OUT / "STAGE2_SHUFFLE.json"))


def verify_power():
    from rr1849_inputs import ready

    ready()
    stage0 = read(OUT / "STAGE0.json")
    case = checked(stage0["case"])["packet"]
    for name, packet in (("CONTROL", case), ("SHUFFLE", shuffle_glyphs(case))):
        row = read(OUT / f"STAGE2_{name}.json")
        proof_path = ROOT / verify(row["proof_bulk"])["path"]
        formula = ReturnFormula(packet, {26: 0})
        assert row["formula"] == formula.fingerprint()
        replay = check_proofs(formula, proof_path, row["branches"] + row["pair"]["extra_certificates"])
        assert all(value == row["proof_replay"][key] for key, value in replay.items())
        print(name, replay)


if __name__ == "__main__":
    command, = sys.argv[1:]
    if command == "stage2":
        row = stage2()
        print(row["status"], row["awake_seconds"], flush=True)
    elif command == "freeze":
        print(freeze()["status"], flush=True)
    elif command == "verify":
        verify_power()
    else:
        raise SystemExit(f"Unknown command: {command}")
