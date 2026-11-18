"""Run the verdict-selected synthetic panel with one timed solver at a time."""
from collections import Counter
import itertools
import random

from jp1425_grade import grade, native_path
from jp1425_packets import answer_path, case_path, render
from jp1425_runtime import HARD, OUT, WORK, checkpoint, load, pin, timed, write
SEEDS = {"1315001": 1315001, "1315004": 1315004, "1389_fi1": 1389004003}

PILOT_SECONDS = 600
PANEL_SECONDS = 1800
NULL_SEED = 1423099
SUFFIXES = ("", ".joint.json", ".observation.json", ".expansions.jsonl", ".letters.json", ".planted.json",
            ".first.json", ".certificates.jsonl", ".texts.jsonl", ".alltexts.jsonl")


def launch(tag, packet, seconds, engine, *, flags=(), deadline=HARD-120):
    target = native_path(tag)
    assert not target.exists(), f"Preserve existing output for {tag}"
    child = timed(tag, [WORK / engine, packet, target, *flags], seconds, deadline)
    outputs = [pin(p) for suffix in SUFFIXES if (p := native_path(tag, suffix)).exists()]
    seal = checkpoint("SEAL_" + tag, input=pin(packet), child=child, outputs=outputs)
    return child, seal


def synthetic_null(p):
    sizes = [sum(x is not None for x in row) for row in p["crib"]]
    tail = list(itertools.chain.from_iterable(row[k:] for row, k in
                                            zip(p["ciphertext"], sizes, strict=True)))
    rng = random.Random(NULL_SEED)
    for draw in range(1, 100001):
        shuffled = tail[:]
        rng.shuffle(shuffled)
        if tail == shuffled:
            continue
        offset = 0
        ciphertext = []
        for row, size in zip(p["ciphertext"], sizes, strict=True):
            length = len(row) - size
            ciphertext.append(row[:size] + shuffled[offset:offset + length])
            offset += length
        if all(x != y for row in ciphertext for x, y in zip(row, row[1:])):
            assert offset == len(tail) and Counter(tail) == Counter(shuffled)
            path = case_path(f"null_{NULL_SEED}")
            write(path, dict(p, ciphertext=ciphertext))
            checkpoint("NULL_PACKET", input=pin(path), prefix_lengths=sizes, tail_size=len(tail),
                       accepted_draw=draw, seed=NULL_SEED, adjacent_repeats=0)
            return load(path)
    raise RuntimeError("The frozen null shuffle did not find a changed no-repeat draw")


def run_case(tag, case, seconds, engine, *, null_packet=None, flags=()):
    receipt = OUT / f"RUN_{tag}.json"
    if receipt.exists():
        return load(receipt)
    null = null_packet is not None
    if null:
        p, truth, tracker, seed = null_packet, None, "-", NULL_SEED
    else:
        p, truth = load(case_path(case)), load(answer_path(case))
        tracker = WORK / "answers" / f"{case}.truth"
        seed = SEEDS[case]
    known = sum(x is not None for row in p["crib"] for x in row)
    packet = render(tag, p, seconds=seconds, seed=seed, tracker=tracker)
    if (OUT / f"SEAL_{tag}.json").exists():
        child = load(OUT / f"SEAL_{tag}.json")["child"]
    else:
        child, _ = launch(tag, packet, seconds, engine, flags=flags)
    native = load(native_path(tag)) if native_path(tag).exists() else None
    if native is None:
        return checkpoint("RUN_" + tag, case=case, deck=p["n"], budget=seconds, known=known,
                          child=child, status="WATCHDOG_NO_OUTPUT", graded=False)
    if child["watchdog"] is None:
        assert native["status"] in {"CAPPED", "ALL", "BEAM_EXHAUSTED", "UNSAT"}
    planted_path = native_path(tag, ".planted.json")
    planted = load(planted_path) if planted_path.exists() and not null else None
    count = native["distinct_texts"]
    # A reaped hard stop can interrupt a checkpoint write. Grade only a
    # complete native checkpoint and never treat absent output as abstention.
    grades = grade(tag, p, truth) if child["watchdog"] is None else {}
    return checkpoint("RUN_" + tag, case=case, deck=p["n"], known=known, budget=seconds,
                      status=native["status"] if child["watchdog"] is None else "WATCHDOG",
                      graded=bool(grades), child=child, engine=engine, engine_flags=list(flags),
                      elapsed_seconds=native["elapsed_seconds"], nodes=native["nodes"],
                      nodes_per_second=native["nodes"] / native["elapsed_seconds"],
                      maximum_depth=native["maximum_depth"], planted=planted,
                      root_seconds=native["root_seconds"], beam_pruned=native["beam_pruned"],
                      frontier_peak=native["frontier_peak"], peak_rss_bytes=child["peak_rss_bytes"],
                      certificates=native["certified_completions"], distinct_certificates=count,
                      first_certificate_seconds=native["first_certificate_seconds"], **grades)
