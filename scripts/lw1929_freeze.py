"""Freeze the ciphertext ties, replay wires, and finite W4 checks for step 1929."""

import json
from random import Random
from shutil import copyfile
import subprocess

from cd1917_intake import ROOT, audit, awake, pin, read, support
from cd1917_run import wire
from cz1759_model import signature_hits
from dw1923_run import brute, encode_toy, projected_key, row_catalogue
from lf1927_inputs import opening_pairs, policy_for, reduce_crib, same_bytes, shuffle
from lw1929_intake import (
    ENGLISH, OUT, PLANTS, PRIOR, WORK, begin, checkpoint, compile_source, local_env, materials,
)

SOURCE = WORK / "lw1929_search.cpp"
INCLUDE = WORK / "lw1929_global.inc"
ENGINE = WORK / "lw1929_search"
CAPS = (10, 60, 300)
RUNGS = (240, 160, 100, 60, 0)
ARMS = ("G", "GT")
DRAWS = ("R1", "R2")
TOY_SEED = 192901
MAX_CPU = 7200


def window_pairs(windows):
    return sorted({(b, t + k, c, u + k) for b, t, c, u, size in windows for k in range(size)})


def equal_prefix_pairs(cipher):
    return [(b, t, c, t) for b, c, width in opening_pairs(cipher) for t in range(width)]


def cipher_ties(cipher):
    windows = signature_hits(cipher)
    return windows, equal_prefix_pairs(cipher), window_pairs(windows)


def tie_grade(pairs, words):
    false_ties = [[b, t, c, u] for b, t, c, u in pairs if words[b][t] != words[c][u]]
    return dict(count=len(pairs), correct=len(pairs) - len(false_ties), wrong=false_ties,
                precision=(len(pairs) - len(false_ties)) / len(pairs) if pairs else None)


def tie_rank(cipher, pairs):
    cells = {(b, t): (b, t) for b, body in enumerate(cipher) for t in range(len(body))}

    def root(cell):
        while cells[cell] != cell:
            cell = cells[cell]
        return cell

    merges = 0
    for b, t, c, u in pairs:
        left, right = root((b, t)), root((c, u))
        if left != right:
            cells[max(left, right)] = min(left, right)
            merges += 1
    return merges


def new_wire(path, packet, reset, policy, ties):
    path.parent.mkdir(parents=True, exist_ok=True)
    wire(path, packet, reset, policy)
    with path.open("a") as stream:
        stream.write(f"{len(ties)}\n")
        stream.writelines(f"{b} {t} {c} {u}\n" for b, t, c, u in ties)


def run_finite(path, mode, directory, deadline):
    directory.mkdir(parents=True, exist_ok=True)
    stats, keys = [directory / name for name in ("search.json", "keys.jsonl")]
    subprocess.run([str(ENGINE), mode, str(path), str(keys), str(stats), "10", "0",
                    repr(deadline), str(directory / "unused.json")], cwd=ROOT, check=True,
                   timeout=min(15, deadline - awake()))
    results = [json.loads(line) for line in keys.read_text().splitlines()]
    return read(stats), results


def toy_case(rng, i):
    n = 3 + i % 3
    a = 2 + i % 2
    sites = rng.sample(range(n), a)
    reset = rng.sample(range(n), n)
    identity = list(range(n))
    catalogue = list(row_catalogue(n, -1, []))
    rows = [identity, *(list(rng.choice(catalogue)) for _ in range(a - 1))]
    prefix = rng.choices(range(a), k=1 + i % 3)
    words = [prefix + rng.choices(range(a), k=1 + rng.randrange(4)) for _ in range(3)]
    ciphertext = encode_toy(reset, rows, sites, words)
    crib = [[x if i % 3 and rng.random() < 0.55 else None for x in word] for word in words]
    if i % 5 == 1:
        # An equal ciphertext prefix cannot carry two different first letters.
        crib[0][0], crib[1][0] = words[0][0], (words[1][0] + 1) % a
    names = [g if i % 4 == 2 and p == i % n else -1 for p, g in enumerate(reset)]
    policy = [(1, identity), *((0, support(row)) for row in rows[1:])]
    packet = dict(n=n, a=a, sites=sites, moves=[[0, identity]], crib=crib, ciphertext=ciphertext)
    return packet, names, policy, words


def false_window_toy(rng, i):
    n = 4 + i % 2
    identity = list(range(n))
    first = [rng.randrange(n)]
    for _ in range(23):
        first.append(rng.choice([g for g in range(n) if g != first[-1]]))
    ciphertext = [first, [(g + 1) % n for g in first]]
    words = [[(g - t) % n for t, g in enumerate(line)] for line in ciphertext]
    rows = [identity] * n
    assert encode_toy(identity, rows, identity, words) == ciphertext
    return (dict(n=n, a=n, sites=identity, moves=[[0, identity]],
                 crib=[[None] * 24, [None] * 24], ciphertext=ciphertext),
            [-1] * n, [(1, row) for row in rows], words)


def finite_checks(deadline):
    rng = Random(TOY_SEED)
    cases = []
    for index in range(36):
        packet, reset, policy, planted = (toy_case if index < 30 else false_window_toy)(rng, index)
        cipher = packet["ciphertext"]
        window_hits, prefix, hypotheses = cipher_ties(cipher)
        expected, trials = brute(packet, reset, policy)
        false_ties = tie_grade(hypotheses, planted)["wrong"]
        assert not tie_grade(prefix, planted)["wrong"]
        assert all(not tie_grade(prefix, key[2])["wrong"] for key in expected)
        if index >= 30:
            assert expected and window_hits and false_ties
        row = dict(case=index, complete_tuples=trials, opening_ties=len(prefix),
                   hypothesized_ties=len(hypotheses), false_planted_ties=len(false_ties),
                   supplied_letters=sum(x is not None for line in packet["crib"] for x in line))
        for arm, ties in zip(ARMS, ([], prefix + hypotheses), strict=True):
            accepted = {key for key in expected if not tie_grade(ties, key[2])["wrong"]}
            base = WORK / "toys" / f"{index:02d}_{arm}"
            toy_wire = base / "puzzle.txt"
            new_wire(toy_wire, packet, reset, policy, ties)
            stats, keys = run_finite(toy_wire, "all", base / "all", deadline)
            assert stats["status"] == ("ENUMERATED" if accepted else "KEYLESS"), (index, arm, stats)
            found = set()
            for key in keys:
                replay = audit(packet, key)
                partial = key["q_partial"]
                used = set(replay["replay_starting_slots"]) | {p for p, g in enumerate(reset) if g >= 0}
                assert {p for p, g in enumerate(partial) if g >= 0} == used
                assert all(g < 0 or g == key["q"][p] for p, g in enumerate(partial))
                found.add(projected_key(partial, key["T"], key["plaintext"]))
            assert found == accepted and len(keys) == len(found), (index, arm, len(found), len(accepted))
            two_stats, two = run_finite(toy_wire, "two", base / "two", deadline)
            assert two == keys[:2] and two_stats["status"] == ("TWO_KEYS" if len(keys) >= 2 else stats["status"])
            row[arm] = dict(keys=len(keys), two_keys=len(two), wire=pin(toy_wire),
                            cpu_seconds=stats["solver_cpu_seconds"] + two_stats["solver_cpu_seconds"])
        cases.append(row)
    assert sum(row["supplied_letters"] == 0 for row in cases) >= 8
    assert any(row["G"]["keys"] == 0 for row in cases)
    assert sum(row["false_planted_ties"] > 0 and row["GT"]["keys"] == 0 for row in cases) == 6
    checkpoint("TOYS", status="PASS", cases=cases,
               complete_tuples=sum(row["complete_tuples"] for row in cases),
               zero_letter_cases=sum(row["supplied_letters"] == 0 for row in cases),
               keyless_G=sum(row["G"]["keys"] == 0 for row in cases),
               keyless_GT=sum(row["GT"]["keys"] == 0 for row in cases),
               cpu_seconds=sum(row[arm]["cpu_seconds"] for row in cases for arm in ARMS))


def freeze_wires():
    archived = read(PRIOR / "FREEZE.json")
    diagnostics = {}
    wires = {}
    for index, case in enumerate((*PLANTS, ENGLISH)):
        packet, mask, truth = materials(case)
        cipher = packet["ciphertext"]
        windows, opening, inferred = cipher_ties(cipher)
        words = truth["plaintext"]
        opening_rank = tie_rank(cipher, opening)
        diagnostics[case] = dict(windows=windows, min_length=24,
                                 opening=tie_grade(opening, words) | dict(rank=opening_rank),
                                 relabelled=tie_grade(inferred, words) |
                                 dict(extra_rank=tie_rank(cipher, opening + inferred) - opening_rank))
        assert not diagnostics[case]["opening"]["wrong"]
        policy = policy_for(packet, truth, "all")
        draws = DRAWS if case in PLANTS else DRAWS[:1]
        rungs = (360, *RUNGS) if case in PLANTS else (100, 60, 0)
        names = [-1] * packet["n"]
        for draw in draws:
            ranking = list(map(tuple, archived["placement"][case]["cell_order"][draw]))
            assert len(set(ranking)) == len(ranking)
            assert all(mask["mask"][b][t] == 1 for b, t in ranking)
            for rung in rungs:
                tag = f"{case}_{draw}_all_{rung}"
                plant = reduce_crib(packet, ranking[:rung])
                seed = archived["seeds"]["shuffle"] + 1000 * index + rung
                null, changed = shuffle(plant, seed)
                evidence = dict(seed=seed, changed=changed, files={})
                for kind, data in (("plant", plant), ("shuffle", null)):
                    old = archived["wires"][tag]["files"][kind]
                    raw = WORK / "wires" / tag / f"{kind}.raw.txt"
                    raw.parent.mkdir(parents=True, exist_ok=True)
                    wire(raw, data, names, policy)
                    same_bytes(pin(raw), old)
                    here = cipher_ties(data["ciphertext"]) if kind == "shuffle" else (windows, opening, inferred)
                    evidence["files"][kind] = {}
                    for arm, ties in zip(ARMS, ([], here[1] + here[2]), strict=True):
                        path = raw.with_name(f"{kind}.{arm}.txt")
                        new_wire(path, data, names, policy, ties)
                        assert path.read_bytes().startswith(raw.read_bytes())
                        evidence["files"][kind][arm] = pin(path)
                wires[tag] = evidence
    return diagnostics, wires


def main():
    local_env()
    deadline = begin("STAGE1")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    delta = ROOT / "scripts/lw1929_search.patch"
    common = ROOT / "scripts/lw1929_global.inc"
    if SOURCE.exists():
        SOURCE.unlink()
    with delta.open("rb") as patch:
        subprocess.run(["patch", "-s", "-o", str(SOURCE), str(WORK / "dw1923_search.cpp")],
                       stdin=patch, cwd=ROOT, timeout=20, check=True)
    copyfile(common, INCLUDE)
    compile_source(SOURCE, ENGINE, deadline)
    finite_checks(deadline)
    diagnostics, wires = freeze_wires()
    checkpoint("TIES", status="AUDITED_BEFORE_REDUCED_RUNS", decks=diagnostics,
               method="Opening equality follows inductively from a common bijective deck, "
                      "distinct reader sites, and a deterministic common action for each letter. "
                      "The 24-glyph historical signature detector defines cross-body window "
                      "candidates entirely from ciphertext. Every aligned pair is required equal "
                      "in GT. A window match is only a hypothesis.")
    files = [delta, common, *(ROOT / "scripts" / name for name in (
        "lw1929_intake.py", "lw1929_freeze.py", "lw1929_run.py",
        "cz1759_model.py", "cd1917_intake.py", "cd1917_run.py", "dw1923_run.py",
        "lf1927_inputs.py", "lf1927_run.py", "cd1917_search.cpp", "dw1923_search.patch"))]
    checkpoint(
        "FREEZE", status="FROZEN", version="lw1929-v1", opened_synthetic_only=True,
        source=pin(SOURCE), include=pin(INCLUDE), binary=pin(ENGINE), code=list(map(pin, files)),
        chronological_input=pin(OUT / "STAGE0.json"), toys=pin(OUT / "TOYS.json"),
        ties=pin(OUT / "TIES.json"), placement=pin(PRIOR / "FREEZE.json"), wires=wires,
        rule=dict(
            scope="All true moved positions and reader sites, reset deck withheld, synthetic only.",
            search="Reuse the chronological reader's exact static known-letter route preprocessing "
                   "with a global check after each arc trial. Then select any unresolved read "
                   "by smallest feasible letter domain, an unbound glyph first, smallest origin set, "
                   "clock, and body. Follow its route back to the next letter or row-arc choice. "
                   "Each trial is followed by forward checking on the relaxed origin maps. "
                   "Use physical replay to certify a key.",
            progress="Count only events with a fixed reader letter and exact root path from the "
                     "current row domains, bound to the matching glyph. Stage 2 opens for a read "
                     "or 177 exact events reached by the step 1927 FA's 300-second arc total. "
                     "The historical monotone peak was at most 59 through that limit.",
            pilot="Run FA R1 360 then 240 in parallel G and GT, restarting at 10/60/300 CPU s "
                  "only after a cap. If it closes, run FB R1 GT-240 once at 300 CPU s.",
            panel="If pilot opens, reuse its results and run both FA and FB, R1 then R2, in each "
                  "arm at 240/160/100/60/0 with 300 CPU s per decision. Stop a descending path "
                  "after two consecutive caps. Compute the lowest rung with paired reads on both draws.",
            grading="First legal key only, with all nine messages re-encrypting exactly and at "
                    "least 98% of letters correct. Record positions of replay-equivalent differences "
                    "and report legal keys below 98% separately. A paired read also requires a "
                    "keyless or capped matched glyph shuffle at 300 CPU s.",
            ambiguity="At every rung at or below 160 that yields a key, search for two projected "
                      "keys with the same terminal CPU allowance. Also check for a second full "
                      "key by swapping two unobserved reset cards. Capped ambiguity is unresolved.",
            english="If a Finnish case reads at 100 or below, select the lowest Finnish "
                    "read and corresponding arm. Prefer a passing shuffle and then G on ties. "
                    "Run EN1-600 R1 with its "
                    "matched shuffle, using the same cap at that rung.",
            tie_selection="Use the historical 24-glyph pattern detector without trimming. G uses "
                          "the common reset trie intrinsic to the cipher. GT uses that trie plus "
                          "explicit opening pairs and every predicted window pair. Re-detect "
                          "windows independently on each shuffled ciphertext.",
            shuffles="Reuse step 1927 shuffled glyph wires byte for byte, including their "
                     "seed, unchanged supplied cells, opening tree, per-body glyph counts and no doubles.",
            awakes=10800, solver_cpu=MAX_CPU, native_workers=2, toys_seed=TOY_SEED,
        ),
    )
    checkpoint("STAGE1", status="READY_TO_PUSH", protocol=pin(OUT / "FREEZE.json"))


if __name__ == "__main__":
    main()
