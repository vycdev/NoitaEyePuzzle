"""Independently rebuild the full source populations and replay every pair draw."""

from bisect import bisect_left
from collections import Counter, defaultdict
import itertools
from pathlib import Path
import random
import subprocess
import time

from fresh import FRESH, read_jsonl
from experiment import ALPHABETS, BULK, LENGTHS, RESULTS, dump, load, pin, seed, stamp
from prose import PROSE

OUT = BULK / "replay_draws"


def datasets():
    for row in load(BULK / "evaluator.json"):
        lang = row["language"]
        yield "primary", row, seed(lang, 3), row["proposals"], row["stats"]["tested"], row["stats"]["pair_populations"]
    for row in read_jsonl(FRESH / "labels.jsonl"):
        lang, block = row["language"], row["block"]
        yield "runes", row, seed(lang, 102 + 5 * block), row["outcomes"], row["evaluated"], row["populations"]
    for row in read_jsonl(BULK / "prose/labels.jsonl"):
        number = PROSE[row["language"]][0]
        yield "prose", row, 18800000 + 10000 * 162 + number, row["outcomes"], row["tested"], row["sizes"]


def input_file(row):
    path = OUT / "ring.in"
    alpha = ALPHABETS[row["language"]]
    ring = row["ring"]
    arrays = [(83, len(alpha), len(LENGTHS)), LENGTHS, *(ring[p] for p in ("phi", "bank", "x", "y", "lambda_")), *row["ciphertext"]]
    path.write_text("\n".join(" ".join(map(str, column)) for column in arrays) + "\n", encoding="ascii")
    return path


def reference(row):
    path = input_file(row)
    exe = BULK / "reference"
    sent = subprocess.run([exe, path], text=True, capture_output=True, timeout=60, cwd=OUT)
    if "reference CPU cap" in sent.stderr:
        raise TimeoutError("reference CPU cap")
    sent.check_returncode()
    domains = defaultdict(list)
    stats = None
    for line in sent.stdout.splitlines():
        fields = line.split()
        if fields[0] == "A":
            site, a, b, covered_kind = map(int, fields[1:])
            domains[covered_kind, site].append([site, a, b])
        elif fields[0] == "DONE":
            tested, silent, visible, unique, cpu = fields[1:]
            stats = dict(tested=int(tested), silent=int(silent), visible=int(visible), unique=int(unique), cpu=float(cpu))
    assert stats is not None
    for group in domains.values():
        group.sort()
    assert stats["silent"] == sum(len(x) for (category, _), x in domains.items() if category == 0)
    assert stats["visible"] == sum(len(x) for (category, _), x in domains.items() if category == 1)
    return domains, stats


def pool(groups, first, second):
    domains = []
    for a in range(83):
        for b in range(83):
            if a == b or first == second and b < a:
                continue
            left, right = groups.get((first, a)), groups.get((second, b))
            if left and right:
                domains.append((left, right))
    boundaries = [0, *itertools.accumulate(len(a) * len(b) for a, b in domains)]
    return domains, boundaries


def select(groups, rng, fresh):
    roles = [(1, 1), (1, 0), (0, 0)] if fresh else [(1, 1), (1, 0)]
    pools = [pool(groups, x, y) for x, y in roles]
    sizes = [boundaries[-1] for _, boundaries in pools]
    quotas = (48, 48, 32) if fresh else (64, 64)
    counts = [min(q, n) for q, n in zip(quotas, sizes)]
    for pos, size in enumerate(sizes):
        counts[pos] += min(size - counts[pos], 128 - sum(counts))
    choices = []
    for role, ((domains, boundaries), count) in enumerate(zip(pools, counts)):
        for index in rng.sample(range(boundaries[-1]), count):
            block = bisect_left(boundaries, index + 1) - 1
            a, b = domains[block]
            offset = index - boundaries[block]
            choices.append([role, [a[offset // len(b)], b[offset % len(b)]]])
    return sizes, choices


def run():
    started = time.monotonic()
    OUT.mkdir(exist_ok=False)
    with (OUT / "protocol.md").open("xb") as handle:
        handle.write((BULK.parent.parent / "notes/work/WORK_W188.md").read_bytes())
    dump(OUT / "freeze.json", dict(utc=stamp(), pins=[pin(p) for p in
         (Path(__file__), OUT / "protocol.md", BULK / "reference", BULK / "reference.cpp", BULK / "seal.json",
          FRESH / "seal.json", BULK / "prose/seal.json")]))
    counts = defaultdict(Counter)
    rngs = {}
    complete, caps = [], []
    for group, row, proposal_seed, recorded, tested, populations in datasets():
        if time.monotonic() - started > 1200:
            caps.append(dict(case=row["case"], group=group, error="overall watchdog"))
            break
        kind = f"{group}.{row['language']}"
        if proposal_seed not in rngs:
            rngs[proposal_seed] = random.Random(proposal_seed)
        try:
            domains, stats = reference(row)
        except (subprocess.TimeoutExpired, TimeoutError) as err:
            caps.append(dict(case=row["case"], group=group, error=str(err)))
            # Later comparisons in this cohort depend on the exact RNG state.
            break
        assert stats["tested"] == tested
        actual_sizes, sampled = select(domains, rngs[proposal_seed], group == "runes")
        assert actual_sizes == populations
        assert sampled == [item[:2] for item in recorded]
        counts[kind].update(cases=1, proposals=len(sampled), **stats)
        complete.append(dict(group=group, case=row["case"], tested=tested, proposals=len(sampled), cpu=stats["cpu"]))
        if len(complete) % 24 == 0:
            print("Rebuilt domains and replayed seeds for", len(complete), "packets", flush=True)
    dump(RESULTS / "proposal_replay.json", dict(utc=stamp(), seconds=time.monotonic() - started, counts=dict(counts),
         complete=len(complete), expected=336, caps=caps, rows=complete))
    print(dict(counts), "completed", len(complete), "caps", caps, flush=True)


if __name__ == "__main__":
    run()
