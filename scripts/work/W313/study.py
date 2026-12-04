"""Freeze, validate, and run the W313 matched synthetic experiment."""

import argparse
import itertools
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fixtures313 import (ALPHABET, BOOK, BULK, RESULT, ROOT, SEEDS,
                         archive, encode, menu, model, neighbours, prepare, stream)
from proofs import (Proof, bank_only, cells_of, census, cpu, dense, engine, expire_at,
                    oracle, replay, sparse, take, try_key, veto)
from run import file_pin, json_bytes, load, save

NOTE = ROOT / "notes/work/WORK_W313.md"
SOURCE = ROOT / "scripts/work/W294/continuation.c"
CPU_BUDGET = 75.0
SOLVE_SECONDS = CPU_BUDGET - 2
PRIMARY = BULK / "primary"


def build():
    code = SOURCE.read_text()
    assert code.count("TAIL = 112") == code.count("if (++q->work > q->cap)") == 1
    code = ("#include <time.h>\n"
            "static double cpu_deadline;\n"
            "void set_cpu_deadline(double deadline) { cpu_deadline = deadline; }\n"
            "static int out_of_time(void) {\n"
            "    struct timespec now;\n"
            "    clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &now);\n"
            "    return cpu_deadline > 0 && now.tv_sec + 1e-9 * now.tv_nsec >= cpu_deadline;\n"
            "}\n" + code.replace("TAIL = 112", "TAIL = 119").replace(
                "if (++q->work > q->cap)",
                "q->work++;\n    if (q->work > q->cap || ((q->work & 255) == 1 && out_of_time()))"))
    (BULK / "continuation.c").write_text(code)
    commands = [(ROOT / "scripts/work/W240/menu.c", BULK / "menu.so"),
                (BULK / "continuation.c", BULK / "batch.so")]
    for source, output in commands:
        subprocess.run(["cc", "-std=c99", "-O3", "-Wall", "-Wextra", "-Werror", "-fPIC", "-shared",
                        "-I", str(SOURCE.parent), str(source), "-o", str(output)], check=True)


def freeze():
    import hashlib

    fixed = NOTE.read_text().split("## Test as fixed before running\n", 1)[1].split("## What was run\n", 1)[0]
    paths = [BOOK, SOURCE, *sorted(Path(__file__).parent.glob("*.py")),
             *(ROOT / f"scripts/work/{name}" for name in (
                 "W122/force.py", "W122/model.py", "W122/oracle.py", "W122/run.py", "W122/slots.py",
                 "W240/engine.py", "W240/menu.c", "W240/source.py", "W272/fixtures.py", "W272/near.py",
                 "W272/shared.c", "W272/shared.py", "W294/late_openers.py", "W294/lift.py",
                 "W294/replay.py", "W294/separate.py", "W294/solver.py")),
             BULK / "batch.so", BULK / "menu.so", BULK / "continuation.c"]
    pins = {str(path.relative_to(ROOT)): file_pin(path) for path in paths}
    save(RESULT / "protocol.json", {"files": pins, "seeds": SEEDS, "cpu_seconds": CPU_BUDGET,
                                    "settings": len(menu()), "menu_sha256": hashlib.sha256(json_bytes(menu())).hexdigest(),
                                    "protocol_sha256": hashlib.sha256(fixed.encode()).hexdigest(), "python": sys.version})


def toy_audit():
    began = cpu()
    size, readers, width, positions = 5, 3, 4, (3, 4)
    settings = oracle.menu(size, readers)
    decks = list(itertools.permutations(range(size)))
    counts = Counter()
    expire_at(0)
    for seed in range(313800, 313824):
        rng = stream(seed, "toy")
        key, setting = rng.choice(decks), rng.choice(settings)
        bodies = [[rng.randrange(readers) for _ in range(rng.randrange(7, 11))] for _ in range(3)]
        wire = [oracle.trace(body, key, setting)[0] for body in bodies]
        head = tuple(tuple(body[:width]) for body in bodies)
        alternate = rng.choice(list(neighbours(head, positions, readers)))[1]
        full = {}
        for index, option in enumerate(settings):
            for deck in decks:
                decoded = try_key(((), (), ()), wire, deck, option, readers)
                counts["full_decks_enumerated"] += 1
                if decoded is None:
                    continue
                crib = tuple(tuple(row[:width]) for row in decoded)
                full.setdefault((index, crib), []).append(decoded)
        deadline = cpu() + 120
        for opener in (head, alternate):
            expected_fits = []
            cribs = [opener, *(n for _, n in neighbours(opener, positions, readers))]
            prefix = take(wire, width)
            for crib in cribs:
                compatible = []
                for i, setting in enumerate(settings):
                    for deck in decks:
                        counts["prefix_decks_enumerated"] += 1
                        if [oracle.trace(row, deck, setting)[0] for row in crib] == prefix:
                            compatible.append(i)
                            break
                expected_fits.append(compatible)
            fits = census(cribs, prefix, settings, size, readers)
            assert fits == expected_fits
            counts["prefix_settings_checked"] += len(settings) * len(cribs)
            legal = [decoded for index in fits[0] for decoded in full.get((index, opener), [])]
            targets = cells_of(legal[0], width) if legal else {}
            targets = {cell: p for cell, p in targets.items()
                       if all(text[cell[0]][cell[1]] == p for text in legal)}
            alternatives = [decoded for head in cribs[1:] for index in range(len(settings))
                            for decoded in full.get((index, head), [])]
            expected_veto = {cell: p for cell, p in targets.items()
                             if all(row[cell[0]][cell[1]] == p for row in alternatives)}
            result = veto(opener, wire, targets, deadline, positions=positions, settings=settings,
                          size=size, readers=readers, check=lambda _: True)
            assert dense(result["forecast"]) == expected_veto and not result["unclosed"]
            counts["veto_cells_checked"] += len(targets)
            counts["certified_witness_conflicts"] += len(result["witness"])
            counts["cells_retained"] += len(result["forecast"])
            assert [r["proof"]["membership"] for r in result["records"]] == [
                "feasible" if (index, crib) in full else "infeasible"
                for crib, indices in zip(cribs[1:], fits[1:]) for index in indices]
            counts["full_neighbor_memberships_checked"] += len(result["records"])
            for index in fits[0]:
                query = Proof(opener, wire, settings[index], deadline, size, readers)
                expected = full.get((index, opener), [])
                assert query.membership() == ("feasible" if expected else "infeasible")
                capped, _ = query.query(None, cap=0)
                assert capped == "unknown"
                counts["deliberate_node_caps"] += 1
                agreed, different, unresolved = query.classify(targets)
                expected_agree = {cell for cell, p in targets.items()
                                  if all(text[cell[0]][cell[1]] == p for text in expected)}
                assert agreed == expected_agree and different == set(targets) - expected_agree and not unresolved
            capped = veto(opener, wire, targets, cpu() - 1, positions=positions, settings=settings,
                          size=size, readers=readers, check=lambda _: True)
            assert not capped["forecast"] and dense(capped["unclosed"]) == targets
            counts["deliberate_census_caps"] += 1
    save(RESULT / "toys.json", {"counts": counts, "cpu_seconds": cpu() - began,
                                "cases": 24, "settings": len(settings), "size": size, "readers": readers})


def archive_control():
    _, crib, targets, known_keys = archive(BULK / "archive")
    engine.BULK = BULK
    path = BULK / "archive"
    wire = load(path / "answers.private.json.gz")["wire"]
    witness_texts = []
    for index, key in known_keys:
        rows = replay(crib, wire, key, menu()[index])
        assert all(rows[i][j] == p for (i, j), p in targets.items())
        witness_texts.append(["".join(ALPHABET[p] for p in row) for row in rows])
    save(path / "wrong-witness-text.json", witness_texts)
    began = cpu()
    expire_at(began + SOLVE_SECONDS)
    result = veto(crib, wire, targets, began + SOLVE_SECONDS, hint=known_keys[0][1], positions=(24,))
    save(path / "veto.sealed.json.gz", result)
    truth = load(path / "answers.private.json.gz")
    truth_ranks = encode(truth["full"])
    expected = encode([row[:24] for row in truth["full"]])
    assert all(truth_ranks[i][j] != p for (i, j), p in targets.items())
    exact = [edit for edit, opener in neighbours(crib, (24,)) if opener == expected]
    assert len(exact) == 1
    good = [item for item in result["records"] if tuple(item["edit"]) == exact[0]]
    save(RESULT / "archive.json", {
        "case": 272314, "historic_full_keys_replayed": len(witness_texts), "target": sparse(targets),
        "full_witness_vetoes": result["witness"], "unclosed": result["unclosed"], "surviving": result["forecast"],
        "prefix_neighbors_checked": result["prefix_checked"], "legal_prefix_settings": len(result["records"]),
        "settings_by_full_status": Counter(r["proof"]["membership"] for r in result["records"]),
        "true_neighbor_edit": exact[0], "true_neighbor_settings": [r["schedule"] for r in good],
        "true_neighbor_full_status": [r["proof"]["membership"] for r in good],
        "cpu_seconds": cpu() - began, "seal": file_pin(path / "veto.sealed.json.gz")})


def work(directory, stem):
    began = cpu()
    packet = load(directory / f"{stem}.input.json.gz")
    bank = [tuple(tuple(row) for row in opener) for opener in packet["bank"]]
    wire = packet["wire"]
    deadline = began + SOLVE_SECONDS
    expire_at(deadline)
    baseline = bank_only(bank, wire, deadline)
    bank_path = directory / f"{stem}.bank.sealed.json.gz"
    save(bank_path, {"input": file_pin(directory / f"{stem}.input.json.gz"), "outcome": baseline,
                     "cpu_before_seal": cpu() - began})
    bank_cost = cpu() - began
    index = baseline["selected"]
    result = None if index is None else veto(bank[index], wire, dense(baseline["forecast"]), deadline, baseline["key"])
    save(directory / f"{stem}.veto.sealed.json.gz", {"bank": file_pin(bank_path), "outcome": result,
         "bank_cpu_seconds": bank_cost, "total_cpu_before_seal": cpu() - began, "cpu_cutoff": cpu() >= deadline})
    assert cpu() - began < CPU_BUDGET


def work_all(directory):
    stems = [f"{seed}-{arm}" for seed in SEEDS for arm in "ab"
             if (directory / f"{seed}-{arm}.input.json.gz").exists()]

    def call(stem):
        if (directory / f"{stem}.veto.sealed.json.gz").exists():
            return
        subprocess.run([sys.executable, "-B", __file__, "worker", "--directory", str(directory), "--stem", stem], check=True)
        sealed = load(directory / f"{stem}.veto.sealed.json.gz")
        print(f"{stem} sealed at {sealed['total_cpu_before_seal']:.3f} CPU s", flush=True)

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(call, stems))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("build", "freeze", "toys", "archive", "prepare", "solve", "worker"))
    parser.add_argument("--directory", type=Path, default=PRIMARY)
    parser.add_argument("--stem")
    args = parser.parse_args()
    if args.stage in {"build", "freeze", "toys", "archive"}:
        {"build": build, "freeze": freeze, "toys": toy_audit, "archive": archive_control}[args.stage]()
    elif args.stage == "prepare":
        prepare(args.directory)
    elif args.stage == "solve":
        work_all(args.directory)
    else:
        work(args.directory, args.stem)


if __name__ == "__main__":
    main()
