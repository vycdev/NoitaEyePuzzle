"""Frozen synthetic cases, grade checks and stop rules for SATMOVE83."""
from collections import Counter
from dataclasses import replace
from importlib.metadata import version
from itertools import permutations
from pathlib import Path
import sys

from nm1399_run import encrypt, legal_row
from sm1408_io import BR, MB, MR, MV, OUT, SOURCE, WORK, grade, native_input, native_keys, parse, pin, read, text_hash, verify, write
from sm1408_run import PYTHON, awake, begin, checkpoint, run

SAT = Path("scripts/sm1408_sat.py")
NATIVE = WORK / "root_export"
BASE_SOURCE = Path("scripts/mb1405_decode.cpp")
DERIVED = WORK / "root_export.cpp"
HIST29 = Path("results/engladder_1378_20261117/SEAL_ROUND_en0.json")
LOG29 = Path("generated/el1378/outputs/ROUND_en0.json.texts.jsonl")
ROOT_CAP = 18
CHECKS = (("toy", 55), ("toy_short", 55), ("card29", 90), ("fi9", 450), ("deranged", 12))
LANGS = ("en", "fi")
VARIANTS = ("A", "B")


def derive_root_source():
    # Export the complete forward masks from the existing root-only path.
    # The mode itself returns before the original decoder branches.
    original = BASE_SOURCE.read_text()
    old = "for(int p=0;p<a+1;++p)for(int r=0;r<n;++r)"
    assert original.count(old) == 1
    DERIVED.write_text(original.replace(old, "for(int p=0;p<a+states;++p)for(int r=0;r<n;++r)"))


def stage1():
    deadline = begin(1)
    derive_root_source()
    timing = run("build_root", ["clang++", "-O3", "-std=c++17",
                                "-Wno-deprecated-declarations", "-I", "scripts",
                                DERIVED, "-o", NATIVE], 90, deadline)
    checkpoint("STAGE1", status="FROZEN", variants=VARIANTS, tool_package=version("python-sat"),
               root_build=timing, binary=pin(NATIVE), generated_source=pin(DERIVED))
    freeze_files = [SAT, Path(__file__), Path("scripts/sm1408_run.py"), Path("scripts/sm1408_io.py"),
                    BASE_SOURCE, Path("scripts/mb1405_moves.h"), Path("scripts/mb1405_transport.h")]
    checkpoint("ENCODING_FREEZE", status="FROZEN", files=list(map(pin, freeze_files)),
               sat=dict(backend="CaDiCaL 3.0, PySAT", seed=1408, proof="binary DRAT",
                        threads=1, baseline_arc_phases=True, internal_restarts="backend defaults",
                        conflict_chunk=300, decision_chunk="max(12000, 3 * formula.variables)"),
               A="Full-text trie with exact slot-to-glyph permutations and conditional transport. "
                 "Collapse singleton-update edges. Use explicit arc implications for sparse rows "
                 "and linked position bits for dense rows; both directions are constrained.",
               B="Incremental SAT over shared names and move arcs. For each proposal walk the "
                 "glyphs in order of path length, adding up to 12 distinct subset-minimal conflicts "
                 "from paths that fail between a reset or previous emission and the next read.",
               key_law="Identity, 3-cycle, two swaps; letter zero identity; no read-after-move into the same letter's reader.",
               root="Unchanged MOVE83B root-only propagation, with all forward domain masks exported; no DFS branches.",
               exactness=dict(checks=CHECKS, variants=VARIANTS, tiny="block to exhaustion",
                              toy_short="first message through the first nonzero move's next read",
                              card29="sealed 1378 English en0 control, full text, names and all but the "
                                     "most frequent nonidentity move supplied",
                              full="83-card Finnish plus nine, match two historical plaintext hashes"),
               pilot=dict(order=VARIANTS, wall_cap=900, per_variant_cap=600, key_limit=21,
                          selection="earliest independently replayed English certificate, then A; stop on zero across both",
                          time_conflict="second child receives remaining stage seconds if under 600"),
               ladder=dict(order=LANGS, rungs=[9, 3, 0, None], caps=[600, 1800], key_limit=21,
                           stop="on first failed rung in each language, retry once then stop that language",
                           reuse="successful English pilot already enumerates up to 21 keys",
                           limits="stay within 3900 awake seconds; a retry needs its full budget"),
               pilot_progress="Export fixed root rows and SAT proof-unit row completions, compare post-run to plant. "
                              "Count SAT backend conflicts, DRAT additions and explicit theory clauses separately.",
               verification="Seal output before grading with MOVE83 independent physical replay. "
                            "For each rung all supplied plaintext characters must match exactly.")


def fixture29():
    ref = next(row for row in read(HIST29)["files"] if Path(row["path"]) == LOG29)
    verify(ref)
    historical = native_keys(LOG29.with_name("ROUND_en0.json"))
    assert len(historical) == 1
    key = historical[0]
    basis = parse(SOURCE["prefix29"])
    assert len(basis.ciphertext) == len(key["plaintext"]) == 9
    assert all(x is None or x == y for cr, ref in zip(basis.crib, key["plaintext"], strict=True)
               for x, y in zip(cr, ref, strict=True))
    case = replace(basis, crib=key["plaintext"], names=dict(enumerate(key["q"])),
                   moves=dict(enumerate(key["T"])))
    grade(case, key, key["plaintext"])
    order = frequency(case)
    hidden = next(x for x in order if x and key["T"][x] != list(range(case.n)))
    del case.moves[hidden]
    return case, dict(hidden_move=hidden, historical=ref, historical_seal=pin(HIST29),
                      historical_text_sha256=text_hash(case.crib))


def frequency(case):
    counts = Counter(x for body in case.crib for x in body)
    return sorted(range(case.a), key=lambda x: (-counts[x], x))


def rung(lang, moves):
    source = parse(SOURCE[lang])
    supplied = {} if moves in (0, None) else {x: source.moves[x] for x in frequency(source)[:moves]}
    return replace(source, moves=supplied, names=source.names if moves is not None else {})


def run_case(tag, variant, case, expected, cap, deadline, limit, plant_moves=None):
    invoked = awake()
    folder = WORK / "runs"
    input_path = folder / f"{tag}.txt"
    native_input(case, input_path, min(ROOT_CAP, cap - 2))
    root_path = folder / f"{tag}.root-export.json"
    root_timing = run(tag + "_root", [NATIVE, input_path, root_path, "root"], min(ROOT_CAP, cap - 2),
                      deadline, grace=1)
    if root_timing["watchdog"] or read(root_path)["status"] == "CAPPED":
        return checkpoint("RUN_" + tag, status="ROOT_CAPPED", variant=variant, certificates=0,
                          cap_seconds=cap, root_timing=root_timing, supplied_names=len(case.names),
                          supplied_moves=sorted(case.moves), known=sum(map(len, case.crib)))
    output_path = folder / f"{tag}.sat.json"
    remaining = cap - (awake() - invoked) - .5
    timing = run(tag + "_sat", [PYTHON, "-B", SAT, variant, input_path, root_path,
                               output_path, f"{remaining:.6f}", str(limit)], remaining, deadline,
                 grace=.5)
    elapsed = awake() - invoked
    files = [pin(path) for path in (input_path, root_path, output_path) if path.is_file()]
    seal_path = folder / f"{tag}.seal"
    write(seal_path, files)
    for item in files:
        verify(item)
    record = read(output_path) if output_path.is_file() else {}
    keys = record.pop("keys", [])
    fixed = {where: record.pop("fixed_rows_" + where, {}) for where in ("root", "final")}
    graded = [grade(case, key, expected) for key in keys]
    assert all(x["correct"] == x["total"] and x["reencrypted"] == len(case.ciphertext) for x in graded)
    if plant_moves is not None:
        open_letters = set(range(case.a)) - set(case.moves)
        for key, rows in fixed.items():
            fixed[key] = dict(open_fixed=sorted(int(x) for x in rows if int(x) in open_letters),
                              open_fixed_matching_plant=sorted(int(x) for x, row in rows.items()
                                                             if int(x) in open_letters and row == plant_moves[int(x)]))
    else:
        fixed = {where: len(rows) for where, rows in fixed.items()}
    return checkpoint("RUN_" + tag, status=("WATCHDOG_" + timing["watchdog"].upper()
                                           if timing["watchdog"] else record["status"]),
                      variant=variant, elapsed=elapsed, known=sum(map(len, case.crib)),
                      supplied_names=len(case.names), supplied_moves=sorted(case.moves),
                      certificates=len(keys), distinct_texts=len({row["text_sha256"] for row in graded}),
                      texts=sorted({row["text_sha256"] for row in graded}),
                      first_grade=graded[0] if graded else None,
                      cap_seconds=cap, root_timing=root_timing, sat_timing=timing,
                      sealed=pin(seal_path), fixed=fixed, metrics=record)


def plant(lang):
    return parse(MB / f"inputs/round_{lang}.txt").moves


def verify_freeze():
    for item in read(OUT / "ENCODING_FREEZE.json")["files"]:
        verify(item)
    verify(read(OUT / "STAGE1.json")["binary"])


def stage2():
    deadline = begin(2)
    verify_freeze()
    toy = parse(SOURCE["toy"])
    end = toy.crib[0].index(1) + 2
    short = replace(toy, crib=[toy.crib[0][:end]], ciphertext=[toy.ciphertext[0][:end]])
    q = [toy.names[i] for i in range(toy.n)]
    identity = list(range(toy.n))
    legal = [row for row in permutations(range(toy.n)) if legal_row(row, toy.n, toy.readers, 1)]
    exact = {name: {row for row in legal if encrypt(case.packet(), q, [identity, row], case.crib)
                    == case.ciphertext} for name, case in (("toy", toy), ("toy_short", short))}
    assert exact["toy"] and len(exact["toy_short"]) > 1
    card29, ref29 = fixture29()
    fi = rung("fi", 9)
    fi_expected = read(MR / "GRADE_fi100_9moves_600.json")["best"]["text_sha256"]
    assert fi_expected == read(BR / "GRADE_check_fi9.json")["witnesses"][0]["text_sha256"]
    deranged = parse(SOURCE["deranged"])
    results = {}
    for variant in VARIANTS:
        outputs = {}
        for name, cap in CHECKS:
            case = dict(toy=toy, toy_short=short, card29=card29, fi9=fi, deranged=deranged)[name]
            tag = f"check_{name}_{variant}_retry"
            result = run_case(tag, variant, case, case.crib, cap, deadline, 0 if name in exact else 1)
            outputs[name] = result
            if name in exact:
                keys = read(WORK / "runs" / f"{tag}.sat.json")["keys"]
                assert result["status"] == "EXHAUSTED" and result["certificates"] == len(exact[name])
                assert {tuple(key["T"][1]) for key in keys} == exact[name]
                assert all(key["q"] == q and key["T"][0] == identity for key in keys)
            elif name == "card29":
                assert result["certificates"] == 1 and result["texts"] == [ref29["historical_text_sha256"]]
            elif name == "fi9":
                assert result["certificates"] == 1 and result["texts"] == [fi_expected]
            else:
                assert result["certificates"] == 0 and result["status"] == "UNSAT"
        results[variant] = {name: {"status": row["status"], "certificates": row["certificates"],
                                   "receipt": f"RUN_check_{name}_{variant}_retry.json"}
                            for name, row in outputs.items()}
    checkpoint("STAGE2", status="PASS", results=results, toy_permutations=5040,
               toy_legal_rows=len(legal), toy_exact_keys={name: len(rows) for name, rows in exact.items()},
               card29=ref29,
               fi83_text_sha256=fi_expected)


def stage3():
    deadline = begin(3)
    verify_freeze()
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    case = rung("en", 9)
    rows = []
    for variant in VARIANTS:
        budget = min(600, int(deadline - awake() - 8))
        if budget < ROOT_CAP + 2:
            break
        rows.append(run_case(f"pilot_en9_{variant}", variant, case, case.crib, budget, deadline, 21,
                             plant_moves=plant("en")))
    candidates = [row for row in rows if row["certificates"]]
    selected = min(candidates, key=lambda row: row["root_timing"]["elapsed"] +
                   row["metrics"]["first_model_seconds"], default=None)
    checkpoint("STAGE3", status="CERTIFIED" if selected else "STOP_NO_ENGLISH_CERTIFICATE",
               selected=None if selected is None else selected["variant"], runs=[
                   dict(variant=row["variant"], certificate_count=row["certificates"], cap_seconds=row["cap_seconds"],
                        receipt=f"RUN_pilot_en9_{row['variant']}.json") for row in rows])


def stage4():
    deadline = begin(4)
    verify_freeze()
    selected = read(OUT / "STAGE3.json")["selected"]
    if selected is None:
        checkpoint("STAGE4", status="SKIPPED_BY_PILOT_RULE")
        return
    results = {}
    for lang in LANGS:
        entries = []
        results[lang] = entries
        for moves in (9, 3, 0, None):
            label = f"ladder_{lang}_{moves}"
            case = rung(lang, moves)
            if (lang, moves) == ("en", 9):
                rec = f"RUN_pilot_en9_{selected}.json"
                result = read(OUT / rec)
            elif deadline - awake() < 608:
                entries.append(dict(rung=moves, status="STAGE_TIME_LIMIT", unlaunched_cap=600))
                break
            else:
                rec = f"RUN_{label}_600.json"
                result = run_case(label + "_600", selected, case, case.crib, 600, deadline, 21,
                                  plant_moves=plant(lang))
            entries.append(dict(rung=moves, status=result["status"], certificates=result["certificates"],
                                distinct_texts=result["distinct_texts"] if "distinct_texts" in result else 0,
                                receipt=rec))
            if result["certificates"]:
                continue
            if deadline - awake() >= 1808:
                result = run_case(label + "_1800", selected, case, case.crib, 1800, deadline, 21,
                                  plant_moves=plant(lang))
                entries.append(dict(rung=moves, retry=True, status=result["status"],
                                    certificates=result["certificates"], distinct_texts=result.get("distinct_texts", 0),
                                    receipt=f"RUN_{label}_1800.json"))
            else:
                entries.append(dict(rung=moves, retry=True, status="STAGE_TIME_LIMIT", unlaunched_cap=1800))
            break
    checkpoint("STAGE4", status="COMPLETE", selected=selected, ladder=results,
               nothing_supplied_certificate=any(entry["rung"] is None and entry.get("certificates")
                                                 for entries in results.values() for entry in entries))


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        globals()[f"stage{int(arg)}"]()
