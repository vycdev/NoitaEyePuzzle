"""Fixed W084 synthetic slot comparison. All inputs are declared constants."""
from __future__ import annotations

import gzip
import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W084"
GENERATED = ROOT / "generated/work_W084"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
GLYPHS = 83
WIDTHS = (3, 5, 11, 7)
TAIL_START = 28
MIN_WINDOW = 25
MAX_WINDOW = 34
SIZE = 256
CAP = 1024
SEED = 840000


def no_double(rng, length, previous=None):
    """Uniform among words compatible with an optional preceding glyph."""
    block = bytearray()
    for _ in range(length):
        draw = rng.randrange(GLYPHS if previous is None else GLYPHS - 1)
        previous = draw + (previous is not None and draw >= previous)
        block.append(previous)
    return bytes(block)


def banks(rng, tail_size=16):
    opening = [[no_double(rng, width) for _ in range(4)] for width in WIDTHS]
    tail = [no_double(rng, rng.randint(8, 16)) for _ in range(tail_size)]
    return opening, tail


def draw_tail(rng, prefix, length, bank):
    body = bytearray(prefix)
    placements = []
    while len(body) < length:
        legal = [i for i, block in enumerate(bank) if block[0] != body[-1]]
        if not legal:
            return None
        index = rng.choice(legal)
        placements.append((len(body), index))
        body.extend(bank[index])
    return bytes(body[:length]), placements


def slot_packet(rng, opening_bank, tail_bank, opening_choices=None):
    bodies = []
    traces = []
    for i, length in enumerate(LENGTHS):
        choices = (
            [rng.randrange(4) for _ in WIDTHS]
            if opening_choices is None
            else opening_choices[i]
        )
        prefix = b"".join(bank[j] for bank, j in zip(opening_bank, choices))
        drawn = draw_tail(rng, prefix, length, tail_bank)
        if drawn is None:
            return None
        body, tail_trace = drawn
        bodies.append(body)
        traces.append((choices, tail_trace))
    return bodies, traces


def opening_groups(bodies):
    groups = {}
    for i, body in enumerate(bodies):
        groups.setdefault(body[:19], []).append(i)
    return sorted(tuple(members) for members in groups.values() if len(members) >= 3)


def matching_windows(bodies):
    """Yield matching windows indexed by clipped distances to prior equal glyphs."""
    seen = {}
    for body_index, body in enumerate(bodies):
        last = {}
        distances = []
        for pos, glyph in enumerate(body):
            distances.append(pos - last.get(glyph, -len(body)))
            last[glyph] = pos
        for start in range(TAIL_START, len(body) - MIN_WINDOW + 1):
            code = bytearray()
            repeating = set()
            end = min(start + MAX_WINDOW, len(body))
            for pos in range(start, end):
                gap = distances[pos]
                if gap <= pos - start:
                    code.append(gap)
                    repeating.add(body[pos])
                else:
                    code.append(0)
                length = pos - start + 1
                if length < MIN_WINDOW or len(repeating) < 2:
                    continue
                key = bytes(code)
                prior = seen.setdefault(key, [])
                for other, off_clock in prior:
                    if other != body_index and off_clock != start:
                        yield other, body_index, off_clock, start, length
                prior.append((body_index, start))


def scan(bodies):
    pairs = {}
    for i, j, s, t, length in matching_windows(bodies):
        witness = (s, t, length)
        pair = pairs.setdefault((i, j), {})
        pair.setdefault("any", witness)
        if "nonliteral" not in pair:
            if bodies[i][s:s + length] != bodies[j][t:t + length]:
                pair["nonliteral"] = witness
    return pairs


def eligible_menu():
    """Count the complete geometry menu, before any glyph-based filter."""
    return sum(
        (a - TAIL_START - length + 1) * (b - TAIL_START - length + 1)
        - (min(a, b) - TAIL_START - length + 1)
        for a, b in itertools.combinations(LENGTHS, 2)
        for length in range(MIN_WINDOW, MAX_WINDOW + 1)
    )


def inventory(head, bodies):
    return len({head}.union(*bodies))


def describe(record):
    bodies = [bytes(body) for body in record["bodies"]]
    groups = opening_groups(bodies)
    pairs = scan(bodies)
    doubles = sum(
        sum(x == y for x, y in zip(bytes([record["head"]]) + body, body))
        for body in bodies
    )
    return {
        "proposal": record["proposal"],
        "groups": groups,
        "pair_witnesses": [[i, j, hit] for (i, j), hit in sorted(pairs.items())],
        "opening": len(groups) >= 2,
        "late": len(pairs) >= 3,
        "joint": len(groups) >= 2 and len(pairs) >= 3,
        "nonliteral_late": sum("nonliteral" in hits for hits in pairs.values()) >= 3,
        "adjacent_doubles": doubles,
    }


def histogram(values):
    return sorted(Counter(values).items())


def summarize(label, proposals, scores, target_size=SIZE):
    hits = sum(row["joint"] for row in scores)
    return {
        "arm": label,
        "proposals": len(proposals),
        "stalls": sum(p["inventory"] is None for p in proposals),
        "accepted": len(scores),
        "inventory_histogram": histogram(
            p["inventory"] for p in proposals if p["inventory"] is not None
        ),
        "opening_proposals": sum(p["opening"] for p in proposals),
        "opening": sum(row["opening"] for row in scores),
        "late": sum(row["late"] for row in scores),
        "nonliteral_late": sum(row["nonliteral_late"] for row in scores),
        "joint": hits,
        "joint_fill_interval": [hits, hits + target_size - len(scores)],
        "zero_doubles": sum(row["adjacent_doubles"] == 0 for row in scores),
        "late_pairs_histogram": histogram(len(row["pair_witnesses"]) for row in scores),
        "opening_groups_histogram": histogram(len(row["groups"]) for row in scores),
    }


def save_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def seal_packets(name, packets):
    GENERATED.mkdir(parents=True, exist_ok=True)
    path = GENERATED / f"{name}.json.gz"
    data = gzip.compress(json.dumps(packets, separators=(",", ":")).encode(), mtime=0)
    path.write_bytes(data)
    return {"path": str(path.relative_to(ROOT)), "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "payload_sha256": hashlib.sha256(gzip.decompress(data)).hexdigest()}


def load_packets(name):
    return json.loads(gzip.decompress((GENERATED / f"{name}.json.gz").read_bytes()))


def packet_record(proposal, head, bodies, tail_bank=None, trace=None):
    return {
        "proposal": proposal,
        "head": head,
        "bodies": [list(body) for body in bodies],
        "tail_bank": [list(block) for block in tail_bank] if tail_bank is not None else None,
        "trace": trace,
    }


def gather_main(heads, arm, rng):
    proposals = []
    packets = []
    for proposal, head in enumerate(heads, start=1):
        if arm == "slots":
            opening_bank, tail_bank = banks(rng)
            draw = slot_packet(rng, opening_bank, tail_bank)
            if draw is None:
                proposals.append({"inventory": None, "opening": False})
                continue
            bodies, trace = draw
        else:
            bodies = [no_double(rng, length, head) for length in LENGTHS]
            tail_bank = trace = None
        support = inventory(head, bodies)
        proposals.append({"inventory": support, "opening": len(opening_groups(bodies)) >= 2})
        if support == GLYPHS:
            packets.append(packet_record(proposal, head, bodies, tail_bank, trace))
            if len(packets) == SIZE:
                break
    return proposals, packets


def main():
    head_rng = random.Random(SEED)
    heads = [head_rng.randrange(GLYPHS) for _ in range(CAP)]
    data = {}
    proposal_rows = {}
    for arm, seed in (("slots", SEED + 1), ("baseline", SEED + 2)):
        proposal_rows[arm], data[arm] = gather_main(heads, arm, random.Random(seed))
    artifact = seal_packets("primary", data)
    summary = {}
    rows = {}
    for arm, packets in data.items():
        rows[arm] = [describe(record) for record in packets]
        summary[arm] = summarize(arm, proposal_rows[arm], rows[arm])
    receipt = {"seed_heads": SEED, "seed_slots": SEED + 1, "seed_baseline": SEED + 2,
               "late_menu_per_packet": eligible_menu(), "summary": summary,
               "proposal_rows": proposal_rows, "scores": rows, "packets": artifact}
    save_json(RESULTS / "primary.json", receipt)
    print(json.dumps({"menu": eligible_menu(), "summary": summary, "packets": artifact}, indent=2))


if __name__ == "__main__":
    main()
