"""Calibrate W180 without destroying equality structure or transition counts."""

import random
import resource
import sys
import time
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from replay import verify_grid
from screen import (
    ARMS, NOTE, PERIODS, ROOT, digest, no_double, read_inputs, scan, summarize, utc, write_receipt,
)

SEED = 20263573180
PREFIX = 24
SAMPLER_STEPS = 1 << 20


def directed_counts(body):
    return Counter(zip(body, body[1:]))


def opening_lengths(packet):
    lengths = []
    for left, right in combinations(packet, 2):
        prefix = 0
        for a, b in zip(left, right):
            if a != b:
                break
            prefix += 1
        lengths.append(prefix)
    return lengths


def relabel_packet(bodies, rng):
    labels = [rank for rank in range(83) if rank != 66]
    image = labels.copy()
    rng.shuffle(image)
    permutation = dict(zip(labels, image))
    permutation[66] = 66
    inverse = {new: old for old, new in permutation.items()}
    packet = [[permutation[rank] for rank in body] for body in bodies]
    assert len(inverse) == 83 and inverse[66] == 66
    assert all([inverse[rank] for rank in new] == body for new, body in zip(packet, bodies))
    assert opening_lengths(packet) == opening_lengths(bodies)
    assert all(no_double(body) for body in packet)
    return packet


def euler_trail(body, rng):
    """Bounded variant of the W060 last-exit tree and labeled exit order."""
    edges = list(zip(body, body[1:]))
    exits = defaultdict(list)
    for index, (left, _) in enumerate(edges):
        exits[left].append(index)

    sink = body[-1]
    rooted = {sink}
    tree = {}
    steps = 0
    for start in exits:
        last_visit = {}
        node = start
        while node not in rooted:
            if steps >= SAMPLER_STEPS:
                raise RuntimeError("Directed Euler tree walk capped")
            steps += 1
            index = rng.choice(exits[node])
            last_visit[node] = index
            node = edges[index][1]
        node = start
        while node not in rooted:
            rooted.add(node)
            index = last_visit[node]
            tree[node] = index
            node = edges[index][1]

    orders = {}
    for node, outgoing in exits.items():
        final = tree.get(node)
        order = [index for index in outgoing if index != final]
        rng.shuffle(order)
        if final is not None:
            order.append(final)
        orders[node] = iter(order)
    output = [body[0]]
    for _ in edges:
        output.append(edges[next(orders[output[-1]])][1])
    return output, steps


def euler_packet(bodies, rng):
    packet, steps = [], []
    for body in bodies:
        tail, count = euler_trail(body[PREFIX - 1:], rng)
        output = body[:PREFIX - 1] + tail
        assert output[:PREFIX] == body[:PREFIX] and output[-1] == body[-1]
        assert Counter(output) == Counter(body)
        assert directed_counts(output) == directed_counts(body)
        assert no_double(output)
        packet.append(output)
        steps.append(count)
    return packet, steps


def tiny_routes(body):
    edges = tuple(zip(body, body[1:]))
    exact = Counter()

    def trail(word, used):
        if len(used) == len(edges):
            if word[-1] == body[-1]:
                exact[tuple(word)] += 1
            return
        for index, (start, end) in enumerate(edges):
            if start == word[-1] and index not in used:
                trail(word + [end], used | {index})

    trail([body[0]], set())
    return exact


def calibrate():
    examples = ([0, 1, 0, 2, 0, 3], [0, 1, 0, 1, 0, 2, 0],
                [0, 1, 2, 0, 2, 1, 0, 3], [0, 1, 2, 3, 0])
    rows = []
    for case, body in enumerate(examples):
        exact = tiny_routes(body)
        seed = SEED + 1000 + case
        rng = random.Random(seed)
        observed = Counter(tuple(euler_trail(body, rng)[0]) for _ in range(1024))
        assert set(observed) == set(exact)
        rows.append({"case": case, "seed": seed, "distinct_words": len(exact),
                     "labeled_trails": sum(exact.values()), "draws": 1024})
    return rows


def menu(packet, verify):
    frames = {}
    for frame, trim in ARMS.items():
        bodies = [body[trim:] for body in packet]
        local, pooled = scan(bodies)
        if verify:
            verify_grid(bodies, PERIODS, local, pooled)
        table = summarize(local, pooled)
        frames[frame] = [row["minima"] for row in table]
    return frames


def main():
    _, hard = resource.getrlimit(resource.RLIMIT_CPU)
    resource.setrlimit(resource.RLIMIT_CPU, (1200, hard))
    start, clock = utc(), time.perf_counter()
    note = NOTE.read_text()
    protocol = note.split("### Follow-up — exact equality", 1)[1]
    protocol = protocol.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    tiny = calibrate()
    bodies, physical, _, provenance = read_inputs()
    rng = random.Random(SEED)
    controls = {}
    for label, amount in (("global_bijection", 79), ("directed_euler", 39)):
        rows, packet_ids = [], set()
        for case in range(amount):
            seed = rng.getrandbits(64)
            verify = case in (0, amount - 1)
            packet_rng = random.Random(seed)
            if label == "global_bijection":
                packet = relabel_packet(bodies, packet_rng)
                assert not verify or relabel_packet(physical, random.Random(seed)) == packet
                steps = []
            else:
                packet, steps = euler_packet(bodies, packet_rng)
                assert not verify or euler_packet(physical, random.Random(seed))[0] == packet
            changed = [sum(a != b for a, b in zip(before, after)) for before, after in zip(bodies, packet)]
            packet_id = digest(b"".join(bytes(body) for body in packet))
            packet_ids.add(packet_id)
            rows.append({"case": case, "seed": seed, "changed_cells_by_body": changed,
                         "steps_by_body": steps, "frames": menu(packet, verify)})
            if (case + 1) % 20 == 0 or case + 1 == amount:
                print(f"Finished {case + 1}/{amount} {label} controls", flush=True)
        controls[label] = {"cases": rows, "distinct_packets": len(packet_ids)}

    sources = (Path(__file__), Path(__file__).with_name("screen.py"),
               Path(__file__).with_name("replay.py"), ROOT / "scripts/work/W060/gate.py")
    receipt = {"start_utc": start, "end_utc": utc(), "seed": SEED, "inputs": provenance,
               "python": sys.version.split()[0], "protocol_sha256": digest(protocol.strip().encode()),
               "sources_sha256": {str(path.relative_to(ROOT)): digest(path.read_bytes()) for path in sources},
               "wall_seconds": round(time.perf_counter() - clock, 3),
               "cpu_seconds": round(time.process_time(), 3),
               "tiny": tiny, "controls": controls}
    print(f"Receipt bytes: {write_receipt('structure_controls.json', receipt)}")


if __name__ == "__main__":
    main()
