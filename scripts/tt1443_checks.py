"""Measure the planted path and compare each tie mode with tiny brute force."""
from itertools import chain, combinations, permutations
import json
import math
from pathlib import Path
import random

from tt1443_packets import decrypt, encrypt, legal_row, legal_tiny, mask, render, replay, source
from tt1443_pins import BASE, BASE_SOURCE, FREEZE, PREFIX, compare_prefix, status, trace
from tt1443_runtime import OUT, WORK, checkpoint, child, elapsed, load, pin, verify

BINARY = WORK / "tt1443"
FLAGS = ("-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I", "scripts")
MODES = ("OFF", "RR", "RAND")


def native(tag, suffix=""):
    return WORK / "outputs" / f"{tag}.json{suffix}"


def lines(path):
    if path.is_file():
        with path.open() as stream:
            return [json.loads(row) for row in stream]
    return []


def invoke(tag, packet, seconds, *flags, deadline=14280):
    timing = child(tag, [BINARY, packet, native(tag), *flags], seconds, deadline=deadline)
    assert not timing["watchdog"] and timing["returncode"] == 0, (
        timing, Path(timing["log"]["path"]).read_text()[-1800:])
    return load(native(tag)), timing


def build():
    frozen = load(BASE / "CHECK_PINS_BUILD.json")["result"]
    original = WORK / "wm1439.cpp"
    verify(frozen["wide_source"], original)
    patched = WORK / "tt1443.cpp"
    patch = Path("scripts/tt1443_ties.patch").resolve()
    if patched.exists() and not (WORK / "outputs/patch.timing.json").exists():
        patched.unlink()
    timing = child("patch", ["patch", "-s", "-o", patched, original, "-i", patch], 8)
    assert timing["returncode"] == 0 and not timing["watchdog"], timing
    timing = child("build", ["clang++", *FLAGS, patched, "-o", BINARY], 100)
    assert timing["returncode"] == 0 and not timing["watchdog"], timing
    return dict(base=pin(BASE_SOURCE), source=pin(patched), patch=pin(patch.relative_to(Path.cwd())),
                binary=pin(BINARY), timing=timing, flags=list(FLAGS))


def audit():
    checkpoint("STAGE1_START", status="STARTED", runner=status())
    build_receipt = build()
    settings = load(FREEZE)
    item = settings["inputs"]["1315001_90"]
    inp = verify(item["input"])["path"]
    tag = "planted_english_90"
    row, timing = invoke(tag, inp, 600, "--audit-planted", "TIE=OFF")
    assert row["status"] == "AUDIT" and row["certified_completions"] == 1
    path = native(tag, ".planted.jsonl")
    depths = lines(path)
    assert [row["depth"] for row in depths] == list(range(len(depths)))
    assert all(next_row["decided"] == row["child_decided"]
               and next_row["priority"] == row["child_priority"]
               for row, next_row in zip(depths, depths[1:]))
    assert depths[-1]["certificate"] and not any(row["certificate"] for row in depths[:-1])
    source_packet, truth, _ = source("1315001")
    packet, _ = mask(source_packet, truth, "90")
    witness, = lines(native(tag, ".texts.jsonl"))
    assert replay(packet, witness["witness"]) == replay(packet, truth)
    informative = next(row["depth"] for row in depths if row["decided"])
    factors = [1 + row["other_tied_siblings"] for row in depths[:informative]]
    product = math.prod(factors)
    old = load(BASE / "CASE_1315001_90.json")
    return checkpoint("STAGE1", status="PASS", runner=status(), build=build_receipt,
                      first_informative_depth=informative,
                      first_informative_characters=depths[informative]["decided"],
                      certificate_depth=depths[-1]["depth"], correct=1027,
                      exact_replays_per_key=9, tied_choice_factors=factors,
                      tied_choice_product=product, skip_panel=product > 10**6,
                      frozen_nodes_in_1800_seconds=old["nodes"],
                      frozen_nodes_per_second=old["nodes"] / old["budget"],
                      diagnostic=pin(path), timing=timing, depth_rows=depths)


def tiny_check():
    n, a = 7, 2
    readers = [0, 3]
    catalogue = legal_tiny(n, readers)
    all_names = list(permutations(range(n)))
    historical = load(BASE / "CHECK_TINY_EXHAUSTIVE.json")["result"]["cases"]
    summaries = []
    for index in range(24):
        seed = 14390000 + index
        rng = random.Random(seed)
        q = rng.sample(range(n), n)
        t = [rng.choice(rows) for rows in catalogue]
        text = [[first, *[rng.randrange(a) for _ in range(length - 1)]]
                for first, length in ((0, 5 + index % 3), (1, 6), (1, 5), (0, 3))]
        ct = encrypt(text, q, t, readers)
        crib = [row[:1 + index % 3] + [None] * (len(row) - 1 - index % 3) for row in text]
        if index % 6 == 5:
            ct[1][0] = ct[0][0]
        if index % 6 == 4:
            ct[-1][-1] = (ct[-1][-1] + 1) % n
        packet = dict(n=n, a=a, readers=readers, language="en", ciphertext=ct, crib=crib)
        tag = f"tiny_{index:02d}"
        inp = render(tag, packet, 30, seed, keep_keys=True)
        input_pin = verify(historical[index]["input"], inp)
        fields = inp.read_text().splitlines()
        assert fields[-2] == "20000"
        fields[-2] = "0"
        inp.write_text("\n".join(fields) + "\n")
        names = [q for q in all_names if all(q[readers[k[0]]] == c[0]
                                            for k, c in zip(crib, ct, strict=True))]
        expected = {}
        for q in names:
            for row in catalogue[1]:
                result = decrypt(ct, q, [catalogue[0][0], row], readers, crib)
                if result is not None:
                    expected[q, row] = bytes(chain.from_iterable(result))
        assert len(expected) == historical[index]["keys"]
        actuals = {}
        for mode in MODES:
            run = f"{tag}_{mode}"
            result, timing = invoke(run, inp, 30, f"TIE={mode}")
            assert result["status"] in ("ALL", "UNSAT") and result["beam_pruned"] == 0
            certificates = lines(native(run, ".texts.jsonl"))
            returned = {}
            for record in certificates:
                witness = record["witness"]
                key = tuple(witness["q"]), tuple(witness["T"][1])
                returned[key] = replay(packet, witness)
                assert returned[key] == expected[key]
            assert len(returned) == len(certificates) == result["certified_completions"]
            assert set(returned.values()) == set(expected.values()), (index, mode)
            actuals[mode] = dict(nodes=result["nodes"], certificates=len(certificates),
                                 seconds=timing["elapsed_seconds"], trace=pin(trace(run)))
        summaries.append(dict(seed=seed, historical_input=input_pin, uncapped_input=pin(inp),
                              brute_keys=len(expected), brute_texts=len(set(expected.values())),
                              runs=actuals))
    return summaries


def wide_controls():
    controls = {}
    for case in ("1315001", "1315004"):
        packet, truth, _ = source(case)
        masked, _ = mask(packet, truth, "90")
        tag = f"supplied_key_{case}"
        inp = render(tag, masked, 90, int(case), key=truth)
        result, timing = invoke(tag, inp, 90, "TIE=RR")
        row, = lines(native(tag, ".texts.jsonl"))
        assert result["status"] == "ALL" and replay(masked, row["witness"]) == replay(masked, truth)
        controls[case] = dict(exact_characters=1027, exact_replays=9, input=pin(inp), timing=timing)
    packet, truth, _ = source("1315001")
    letter = 1
    for u, v, w in combinations(range(43), 3):
        row = list(range(43))
        row[u], row[v], row[w] = v, w, u
        if row == truth["T"][letter] or not legal_row(row, letter, packet["readers"], 43):
            continue
        moves = truth["T"][:]
        moves[letter] = row
        seen, used = {}, {}
        contradiction = False
        for ct, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
            positions = list(range(43))
            for glyph, x in zip(ct, crib, strict=True):
                if x is None:
                    break
                pos = positions[packet["readers"][x]]
                if seen.get(pos, glyph) != glyph or used.get(glyph, pos) != pos:
                    contradiction = True
                    break
                seen[pos] = glyph
                used[glyph] = pos
                positions = [positions[(r + 1) % 43] for r in moves[x]]
            if contradiction:
                break
        if contradiction:
            break
    else:
        raise RuntimeError("No contradictory legal row")
    inp = render("wrong_legal_row", packet, 90, 1315001, key=dict(T=moves, q=[-1] * 43))
    result, timing = invoke("wrong_legal_row", inp, 90, "TIE=RR")
    assert result["status"] == "UNSAT" and not result["root_consistent"] and not result["nodes"]
    return dict(supplied=controls, wrong_row=dict(letter=letter, legal_row=row, input=pin(inp),
                                                 verdict="UNSAT", timing=timing))


def exactness():
    checkpoint("STAGE2_START", status="STARTED", runner=status())
    stage0 = load(OUT / "STAGE0.json")
    stage1 = load(OUT / "STAGE1.json")
    verify(stage1["build"]["binary"])
    tag = "off_prefix"
    row, timing = invoke(tag, PREFIX, 800, "TIE=OFF")
    assert row["status"] == "NODE_LIMIT"
    prefix = compare_prefix(trace("frozen_prefix"), trace(tag))
    assert prefix["sha256"] == stage0["identical_prefix"]["sha256"]
    for key in ("sequence_sha256", "expanded"):
        assert load(native(tag, ".observation.json"))[key] == load(
            native("frozen_prefix", ".observation.json"))[key]
    checkpoint("CHECK_OFF", status="PASS", records=2000, trace=prefix, timing=timing)
    checks = tiny_check()
    checkpoint("CHECK_TINY", status="PASS", cases=checks)
    wide = wide_controls()
    checkpoint("CHECK_WIDE", status="PASS", **wide)
    return checkpoint("STAGE2", status="PASS", runner=status(),
                      tiny_cases=len(checks), brute_legal_keys=sum(row["brute_keys"] for row in checks),
                      brute_distinct_texts=sum(row["brute_texts"] for row in checks),
                      wide_keys=2, wrong_row_rejected=True, off_trace_records=2000)
