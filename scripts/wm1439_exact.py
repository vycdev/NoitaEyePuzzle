"""Exactness checks before releasing the WIDEMASK43 practice panel."""
import hashlib
from itertools import chain, combinations, permutations
from pathlib import Path
import random
from statistics import median

import lb1394_common as fg_framing
from wm1439_packets import (ASSETS, DOMAINS, PLANTS, decrypt, encrypt, legal_row, legal_tiny,
                            mask, render, replay, source, write_tracker)
from wm1439_runtime import OUT, STAGE0, WORK, checkpoint, child, elapsed, load, pin, verify

FG = Path("results/freshgate716c_1412_20261118")
BINARY = WORK / "wm1439"
FAIR = Path("results/longbudget_1394_20261117")
FLAGS = ("-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I", "scripts")


def native_path(tag, suffix=""):
    return WORK / "outputs" / f"{tag}.json{suffix}"


def lines(path):
    import json
    if path.is_file():
        return [json.loads(row) for row in path.read_text().splitlines()]
    return []


def invoke(tag, packet, seconds, *flags, binary=BINARY):
    timing = child(tag, [binary, packet, native_path(tag), *flags], seconds, deadline=STAGE0)
    assert not timing["watchdog"] and timing["returncode"] == 0, (
        timing, Path(timing["log"]["path"]).read_text()[-1800:])
    return load(native_path(tag)), timing


def build():
    frozen = load(FG / "RUN_FREEZE.json")
    assert frozen["score"] == dict(rule="R2", top=20, agreement=.98, readability_floor=-2.46)
    assert (frozen["beam_width"], frozen["beam_bytes"], frozen["runtime_flags"]) == (20000, 256 << 20, [])
    assert fg_framing.FLOOR == frozen["score"]["readability_floor"]
    historical = load(FG / "STAGE0.json")
    checked = [verify(spec) for spec in [*frozen["assets"], *frozen["code"], frozen["stage0"],
                                       historical["fast_build"], *historical["fast_dependencies"],
                                       *historical["verified"], historical["lineage"]]]
    fast = load(historical["fast_build"]["path"])
    assert fast["binary"]["sha256"] == frozen["assets"][0]["sha256"]
    base, target = WORK / "fg1412.cpp", WORK / "wm1439.cpp"
    builds = (("patch_frozen", ["patch", "-s", "-o", base, "scripts/fg1386_refill.cpp",
                               "-i", "scripts/nc1393_fast.patch"], base, 8),
              ("patch_wide", ["patch", "-s", "-o", target, base,
                              "-i", "scripts/wm1439_capacity.patch"], target, 8),
              ("build", ["clang++", *FLAGS, target, "-o", BINARY], BINARY, 100))
    for tag, command, result, cap in builds:
        if result.exists() and not (WORK / "outputs" / f"{tag}.timing.json").exists():
            # A locally prepared development build may precede the scripted checks.
            result.unlink()
        timing = child(tag, command, cap, deadline=STAGE0)
        assert timing["returncode"] == 0 and not timing["watchdog"], timing
    return dict(frozen_manifest=pin(FG / "RUN_FREEZE.json"), frozen_pins=checked,
                frozen_source=verify(fast["source"], base), wide_source=pin(target),
                binary=pin(BINARY), build=timing, flags=list(FLAGS))


def first_return():
    spec = next(row["input"] for row in load(FAIR / "PLAN.json")["cases"]
                if row["case"] == "fresh0_en")
    original = Path(verify(spec)["path"])
    p29 = fg_framing.parse_packet(original)
    revealed = Path("generated/lb1394/answers/fresh0_en.json")
    answer = load(revealed)
    truth = fg_framing.evaluate_witness(dict(answer["key"], plaintext=answer["plaintext"]), p29)
    packet = WORK / "inputs" / "fresh0_en_r2.txt"
    contents = original.read_text().splitlines()
    header = contents[0].split()
    header[3:5] = ["120", "20"]
    contents[0] = " ".join(header)
    contents[-6] = str(ASSETS / "lm_en.bin")
    contents[-3] = str(ASSETS / "S_en.bin")
    packet.write_text("\n".join(contents) + "\n")
    result = {}
    for name, binary in (("frozen29_r2", ASSETS / "refill"), ("wide29_r2", BINARY)):
        native, timing = invoke(name, packet, 120, binary=binary)
        assert native["status"] == "SAT" and native["distinct_texts"] == 20
        text_path = native_path(name, ".texts.jsonl")
        raw_rows = text_path.read_bytes().splitlines()
        witnesses = lines(text_path)
        metadata = {r["rank"]: r for r in lines(native_path(name, ".certificates.jsonl"))}
        texts = [(metadata[r["rank"]], fg_framing.evaluate_witness(r["witness"], p29))
                 for r in witnesses]
        selected = fg_framing.select_r2(texts)
        assert selected and selected["text_sha256"] == hashlib.sha256(truth).hexdigest()
        index = next(i for i, r in enumerate(witnesses) if r["rank"] == selected["rank"])
        witness_bytes = raw_rows[index].partition(b'"witness":')[2][:-1]
        result[name.removesuffix("_r2")] = dict(
            rank=selected["rank"], witness_bytes=len(witness_bytes),
            witness_sha256=hashlib.sha256(witness_bytes).hexdigest(),
            branches=pin(native_path(name, ".expansions.jsonl")),
            nodes=native["nodes"], timing=timing)
        if name == "frozen29_r2":
            reference = witness_bytes
        else:
            assert witness_bytes == reference
    assert result["wide29"]["branches"]["sha256"] == result["frozen29"]["branches"]["sha256"]
    return dict(input=pin(packet), source=spec, answer=pin(revealed),
                characters=1027, matches_byte_for_byte=True, executions=result,
                certificate_limit=20, first_certificate_correct=1026)


def tiny_check():
    n, a = 7, 2
    readers = [0, 3]
    catalogue = legal_tiny(n, readers)
    all_names = list(permutations(range(n)))
    summaries = []
    for index in range(24):
        seed = 14390000 + index
        rng = random.Random(seed)
        q = rng.sample(range(n), n)
        t = [rng.choice(rows) for rows in catalogue]
        text = [[first, *[rng.randrange(a) for _ in range(length-1)]]
                for first, length in [(0, 5+index % 3), (1, 6), (1, 5), (0, 3)]]
        ct = encrypt(text, q, t, readers)
        crib = [row[:(1+index % 3)] + [None]*(len(row)-(1+index % 3)) for row in text]
        if index % 6 == 5:
            # Include complete negative controls by giving equal first glyphs
            # to different readers across resets.
            ct[1][0] = ct[0][0]
        if index % 6 == 4:
            ct[-1][-1] = (ct[-1][-1] + 1) % n
        packet = dict(n=n, a=a, readers=readers, language="en", ciphertext=ct, crib=crib)
        tag = f"tiny_{index:02d}"
        inp = render(tag, packet, 30, seed, keep_keys=True)
        native, timing = invoke(tag, inp, 30, "--enumerate-keys")
        assert native["status"] in ("ALL", "UNSAT")
        # The first emitted glyph fixes one cell of q for all legal keys.
        # Filter permutations on just those first glyphs before direct brute replay.
        names = [q for q in all_names if all(q[readers[k[0]]] == c[0]
                                             for k, c in zip(crib, ct, strict=True))]
        expected = {}
        for q in names:
            for row in catalogue[1]:
                moves = [catalogue[0][0], row]
                answer = decrypt(ct, q, moves, readers, crib)
                if answer is not None:
                    expected[(tuple(q), row)] = bytes(chain.from_iterable(answer)).hex()
        actual = {}
        visited = set()
        for flat in native["solutions"]:
            assert flat[:n] == [(r+1)%n for r in range(n)]
            row = tuple((r-1)%n for r in flat[n:2*n])
            q = tuple(flat[2*n:])
            assert sorted(q) == list(range(n)) and row in catalogue[1]
            key = q, row
            assert key not in visited
            visited.add(key)
            answer = decrypt(ct, q, [catalogue[0][0], row], readers, crib)
            if answer is not None:
                actual[key] = bytes(chain.from_iterable(answer)).hex()
        assert len(actual) == native["certified_completions"] and actual == expected, (
            index, len(actual), len(expected))
        summaries.append(dict(seed=seed, input=pin(inp), native=pin(native_path(tag)),
                              keys=len(actual), distinct_texts=len(set(actual.values())),
                              prefix_keys=len(visited), seconds=timing["elapsed_seconds"],
                              free_bytes_before=timing["free_bytes_before"],
                              peak_rss_bytes=timing["peak_rss_bytes"]))
    return dict(cases=summaries, legal_rows=list(map(len, catalogue)),
                all_key_tuples=len(all_names)*len(catalogue[1]))


def wrong_row(packet, truth):
    """Choose a different legal move that contradicts the crib for every q."""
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
                positions = [positions[(r+1)%43] for r in moves[x]]
            if contradiction:
                return letter, moves
    raise RuntimeError("No wrong legal row contradicts the known prefixes")


def wide_checks():
    controls = {}
    historical = load(DOMAINS / "STAGE0.json")["roots"]
    for case in PLANTS:
        p, truth, pins = source(case)
        p, _ = mask(p, truth, "75")
        retained = write_tracker(case, truth)
        keytag = f"key_{case}"
        full = render(keytag, p, 90, int(case), key=truth, tracker=retained)
        native, key_time = invoke(keytag, full, 90)
        row, = lines(native_path(keytag, ".texts.jsonl"))
        assert native["status"] == "ALL" and replay(p, row["witness"]) == replay(p, truth)
        root = render(f"root_{case}", p, 90, int(case), tracker=retained)
        root_result, root_time = invoke(f"root_{case}", root, 90, "--root-only")
        assert root_result["status"] == "ROOT" and root_result["root_consistent"]
        observation = load(native_path(f"root_{case}", ".letters.json"))
        counts = [row["root_legal_rows"] for row in observation]
        catalogue = [row["catalogue_rows"] for row in observation]
        assert counts == historical[case]["rows"] and catalogue == historical[case]["catalogue"], (
            case, counts, catalogue)
        controls[case] = dict(source=pins, key_characters=1027, reencrypted_messages=9,
                              supplied_key_timing=key_time, root_timing=root_time,
                              raw_catalogue=catalogue, root_rows=counts,
                              median_root_rows=median(counts[1:]))
    p, truth, _ = source(PLANTS[0])
    letter, moves = wrong_row(p, truth)
    inp = render("wrong_row", p, 90, int(PLANTS[0]), key=dict(T=moves, q=[-1]*43))
    reject, timing = invoke("wrong_row", inp, 90)
    assert reject["status"] == "UNSAT" and not reject["root_consistent"] and not reject["nodes"]
    return dict(cases=controls, wrong_row=dict(letter=letter, status="UNSAT",
                                               changed_row=moves[letter], timing=timing))


def run():
    checkpoint("STAGE0_START", status="CHECKING")
    steps = {}
    for name, check in (("pins_build", build), ("practice_29", first_return),
                        ("tiny_exhaustive", tiny_check), ("wide_controls", wide_checks)):
        try:
            steps[name] = check()
        except Exception as exc:
            checkpoint("STAGE0_FAILURE", status="FAIL", failing_check=name,
                       error=f"{type(exc).__name__}: {exc}")
            raise
        checkpoint("CHECK_" + name.upper(), status="PASS", result=steps[name])
    assert elapsed() < STAGE0
    checkpoint("STAGE0", status="PASS", checks=list(steps))


if __name__ == "__main__":
    run()
