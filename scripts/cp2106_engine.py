"""Run pc2106-v1 and check every UNSAT certificate with a separate executable."""

from collections import Counter
from itertools import combinations, permutations
import os
from random import Random
import resource
import shutil
import subprocess
from time import process_time, monotonic

import pysolvers
from pysat.solvers import Solver

from cp2106_intake import WORK, remaining, checkpoint
from cp2106_model import Formula, Transport
from ft1578_runtime import pin, read, write

CHECKER = WORK / "build/drat-trim"
CHECKER_SOURCE = WORK / "build/drat-trim.c"
CHECKER_COMMIT = "2e3b2dc0ecf938addbd779d42877b6ed69d9a985"
CHECKER_HASH = "d834b649f437e091597f5347f259b9f681087f89ca0844d0cee250a1a1a0c2ee"
PROOF_LIMIT = 384 << 20


class Limit(Exception):
    pass


def cpu():
    child = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + child.ru_utime + child.ru_stime


def guard(deadline):
    if cpu() >= deadline:
        raise Limit("CPU_CAP")
    if remaining() <= 120:
        raise Limit("AWAKE_CAP")


def build_checker():
    url = f"https://raw.githubusercontent.com/marijnheule/drat-trim/{CHECKER_COMMIT}/drat-trim.c"
    if not CHECKER_SOURCE.exists():
        CHECKER.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["curl", "-fsSL", "--max-time", "35", url, "-o", str(CHECKER_SOURCE)],
                       check=True, timeout=45)
    assert pin(CHECKER_SOURCE)["sha256"] == CHECKER_HASH
    if not CHECKER.exists():
        subprocess.run(["clang", "-O2", str(CHECKER_SOURCE), "-o", str(CHECKER)],
                       check=True, timeout=45)
    return dict(source=pin(CHECKER_SOURCE), executable=pin(CHECKER), url=url)


def archive_proof(solver, path):
    oracle = solver.solver
    pysolvers.flushpr(oracle.prfp)
    oracle.prfile.seek(0)
    with path.open("wb") as stream:
        shutil.copyfileobj(oracle.prfile, stream, 1 << 20)


def check_certificate(cnf, proof, deadline, log):
    guard(deadline)
    limit = max(1, int(deadline - cpu()))
    with log.open("wb") as audit:
        try:
            process = subprocess.run([str(CHECKER), str(cnf), str(proof), "-t", str(limit)],
                                     stdout=audit, stderr=subprocess.STDOUT,
                                     timeout=min(remaining() - 110, limit + 20))
        except subprocess.TimeoutExpired:
            raise Limit("CHECKER_CAP") from None
    report = log.read_text(errors="replace")
    if process.returncode != 0 or "s VERIFIED" not in report:
        if "TIMEOUT" in report.upper() or cpu() >= deadline:
            raise Limit("CHECKER_CAP")
        raise AssertionError(f"Proof did not check: {log}")
    guard(deadline)
    return {"cnf": pin(cnf), "drat": pin(proof), "checker_log": pin(log)}


def verify_key(case, witness):
    """Re-encrypt as a pull permutation, with an independent physical loop."""
    n = case["n"]
    positions = witness["sites"]
    pull = witness["separator_row"]
    reset = witness["q"]
    assert sorted(reset) == sorted(pull) == list(range(n))
    assert len(positions) == len(set(positions)) == case["reader_count"]
    assert positions[-1] == 0 and all(0 <= p < n for p in positions)
    assert sum(p != q for p, q in enumerate(pull)) == case["width"]
    bank = set(positions)
    assert all((p + 1) % n not in bank and pull[p] != n - 1 for p in bank)
    for text, crib, expected in zip(witness["plaintext"], case["pattern"], case["ciphertext"], strict=True):
        assert text[:len(crib)] == crib
        assert len(text) == len(expected)
        deck = list(reset)
        for a, g in zip(text, expected, strict=True):
            assert deck[positions[a]] == g
            shifted = deck[1:] + deck[:1]
            deck = [shifted[p] for p in pull] if a == len(positions) - 1 else shifted
    return True


def solve(case, directory, cap, *, fixed_anchors=None, verify=True):
    start = cpu()
    stop = start + cap
    directory.mkdir(parents=True, exist_ok=True)
    cnf = directory / "formula.cnf"
    proof = directory / "refutation.drat"
    check_log = directory / "check.log"
    result = {"status": "UNKNOWN", "width": case["width"], "cap": cap, "version": "pc2106-v1"}
    rounds = 0
    model = None
    measuring = monotonic()
    try:
        with Solver(name="cadical195", with_proof=True) as sat, cnf.open("w", buffering=1 << 20) as stream:
            # Clause additions from physical replay are all valid axioms in the
            # final CNF. Disable variable elimination so their variables stay live.
            sat.configure({"elim": 0})
            model = Transport(case, Formula(sat, stream), lambda: guard(stop))
            if fixed_anchors is not None:
                for i in fixed_anchors:
                    model.refine(i)
            result["build_cpu_s"] = cpu() - start
            result["initial"] = model.shape()
            while True:
                guard(stop)
                sat.conf_budget(1024)
                legal = sat.solve_limited()
                guard(stop)
                if legal is None:
                    if os.fstat(sat.solver.prfile.fileno()).st_size >= PROOF_LIMIT:
                        raise Limit("PROOF_SIZE_CAP")
                    if monotonic() - measuring >= 30:
                        write(directory / "progress.json", dict(shape=model.shape(),
                              cpu_s=cpu() - start, stats=sat.accum_stats(), rounds=rounds))
                        measuring = monotonic()
                    continue
                if not legal:
                    result["stats"] = sat.accum_stats()
                    result["shape"] = model.shape()
                    result["refinement_anchors"] = model.extra
                    model.f.finish()
                    archive_proof(sat, proof)
                    break
                witness, extra = model.inspect(sat.get_model())
                if witness is not None:
                    verify_key(case, witness)
                    result.update(status="KEY", stats=sat.accum_stats(), shape=model.shape())
                    witness_path = directory / "witness.json"
                    write(witness_path, witness)
                    result["witness"] = pin(witness_path)
                    break
                rounds += 1
                for i in extra:
                    model.refine(i)
        if proof.exists() and result["status"] != "KEY":
            before_check = cpu()
            result["solver_cpu_s"] = before_check - start
            result["certificate"] = check_certificate(cnf, proof, stop, check_log) if verify else {}
            result["checker_cpu_s"] = cpu() - before_check
            result["status"] = "KEYLESS" if verify else "UNCHECKED"
    except Limit as error:
        result["reason"] = str(error)
    result.update(cpu_s=round(cpu() - start, 6), refinements=rounds)
    if model and "shape" not in result:
        result["shape"] = model.shape()
    write(directory / "receipt.json", result)
    if result["status"] not in {"KEYLESS", "UNCHECKED"}:
        cnf.unlink(missing_ok=True)
        proof.unlink(missing_ok=True)
    return result


def inverse_encrypt(rows, q, pull, sites):
    """Toy generator and enumeration use pull updates on concrete lists."""
    out = []
    for line in rows:
        deck = q
        result = []
        for letter in line:
            result.append(deck[sites[letter]])
            base = deck[1:] + deck[:1]
            deck = [base[p] for p in pull] if letter == len(sites) - 1 else base
        out.append(result)
    return out


def toy_keys(n, readers, width):
    for bank in combinations(range(1, n), readers - 1):
        used = set(bank) | {0}
        if any((p + 1) % n in used for p in used):
            continue
        for order in permutations(bank):
            for pull in permutations(range(n)):
                if sum(p != q for p, q in enumerate(pull)) != width or any(pull[p] == n - 1 for p in used):
                    continue
                for reset in permutations(range(n)):
                    yield list(reset), list(pull), list(order) + [0]


def exhaustive(case, keys):
    n = case["n"]
    space = case["reader_count"] - 1
    hits = 0
    for reset, pull, sites in keys:
        names = {p: a for a, p in enumerate(sites)}
        good = True
        for row, crib in zip(case["ciphertext"], case["pattern"], strict=True):
            q = reset
            for t, g in enumerate(row):
                a = names.get(q.index(g))
                if a is None or t < len(crib) and a != crib[t]:
                    good = False
                    break
                q = q[1:] + q[:1]
                if a == space:
                    q = [q[p] for p in pull]
            if not good:
                break
        hits += good
    return hits


def test_named_space_separation():
    """The formula directly forbids aliasing the labelled space and a letter."""
    case = dict(n=6, width=2, reader_count=2, ciphertext=[[1]], pattern=[[0]])
    directory = WORK / "toys"
    directory.mkdir(parents=True, exist_ok=True)
    with Solver(name="cadical195") as sat, (directory / "site_test.tmp").open("w") as stream:
        model = Transport(case, Formula(sat, stream), lambda: None)
        assert sat.solve() and sat.propagate(assumptions=[model.sites[0][0]])[0] is False
    (directory / "site_test.tmp").unlink()


def test_toys():
    rng = Random(2106)
    checks = []
    for width in (2, 3, 4):
        # The varied lengths check shared prefixes, forks, and latent suffixes.
        n, readers = 6, 2
        keys = list(toy_keys(n, readers, width))
        assert keys
        for i in range(8):
            root, pull, sites = rng.choice(keys)
            common = [rng.randrange(readers) for _ in range(i % 3)]
            rows = [common + [rng.randrange(readers) for _ in range(k)] for k in (4, 6, 7)]
            glyphs = inverse_encrypt(rows, root, pull, sites)
            crib = [row[:len(common) + 2] for row in rows]
            if i % 4 == 1:
                # Break a late read and leave the crib encrypted exactly.
                glyphs[-1][-1] = glyphs[-1][-2]
            if i % 4 == 3:
                # Preserve lengths and test a less immediate wrong suffix.
                glyphs[-1][-1] = (glyphs[-1][-1] + 2) % n
            case = dict(n=n, width=width, reader_count=readers, ciphertext=glyphs, pattern=crib)
            path = WORK / "toys" / f"{width}_{i}"
            path.mkdir(parents=True, exist_ok=True)
            write(path / "input.json", case)
            expected = exhaustive(case, keys)
            row = solve(case, path, 30)
            assert row["status"] == ("KEY" if expected else "KEYLESS"), row
            checks.append(dict(expected_keys=expected, enumerated=len(keys), sheet=pin(path / "input.json"),
                               **row))
    counts = Counter(row["status"] for row in checks)
    assert counts["KEY"] >= 12 and counts["KEYLESS"] >= 6
    assert sum(row["refinements"] > 0 for row in checks) > 0
    test_named_space_separation()
    checkpoint("TOYS", status="PASS", named_space_separation="PASS", counts=counts, toy_sheets=len(checks),
               total_cases_enumerated=sum(row["enumerated"] for row in checks), rows=checks)


if __name__ == "__main__":
    from ft1578_runtime import environment

    environment(WORK / "tmp")
    checkpoint("CHECKER", status="PASS", **build_checker())
    test_toys()
    checkpoint("STAGE0A", status="PASS")
