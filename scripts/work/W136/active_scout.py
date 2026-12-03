"""Matched start searches under the stronger, fully active linked-bans rule."""

from itertools import combinations
import json
from pathlib import Path
import random
import time

from activation import certificate, mandatory
from controls import ALPHABET, PERIOD, matched_null, plant
from followup import beam_search
from literal import Implications, physical_bodies, supports
from roles import Packed, bits
from run import CPU_LIMIT, NOTE, OUT, digest, earlier_cpu, read, utc
from search import Capped, pair_menu


def sparse(occupied):
    period = len(occupied)
    overlaps = [left & right for left, right in zip(occupied, (*occupied[1:], occupied[0]))]
    if any(bin(overlap).count("1") > 2 for overlap in overlaps):
        return False
    glyphs = [(q, bit) for q, shared in enumerate(overlaps) for bit in bits(shared)]
    slots = [[] for _ in occupied]
    graph = Implications(2 * len(glyphs))
    for index, (phase, glyph) in enumerate(glyphs):
        for side in range(2):
            slot = (phase + side) % period
            node = 2 * index + side
            if glyph & (occupied[(slot - 2) % period] | occupied[(slot + 2) % period]):
                graph.forbid(node, node)
            slots[slot].append((node, glyph))
    for phase, entries in enumerate(slots):
        for (one, a), (two, b) in combinations(entries, 2):
            if a != b:
                graph.forbid(one, two)
        for delta in (1, 2, 3):
            for left, a in entries:
                for right, b in slots[(phase + delta) % period]:
                    if a == b and left // 2 != right // 2:
                        graph.forbid(left, right)
    return graph.solve() is not None


class ActivePacked(Packed):
    def check(self, occupied):
        original = super().check(occupied)
        if original != "passes":
            return original
        return "passes" if sparse(self.unpack(occupied)) else "activation"


def check_encoding():
    rng = random.Random("W136|active-scout-tiny")
    passed = 0
    for index in range(96):
        period = rng.randrange(4, 11)
        if index % 2:
            order = rng.sample(range(period), period)
            observed = tuple(
                {order[(q + step) % period] for step in (-1, 0, 1) if rng.getrandbits(1)}
                for q in range(period)
            )
        else:
            observed = tuple(set(rng.sample(range(period), rng.randrange(4))) for _ in range(period))
        grade = sparse(tuple(sum(1 << x for x in channel) for channel in observed))
        assert grade == (mandatory(observed)[0] == "passes")
        passed += grade
    for number in range(1, 9):
        packet, origins, _ = plant("linked", number)
        observed = supports(packet, PERIOD, origins)
        assert sparse(tuple(sum(1 << x for x in channel) for channel in observed))
        assert mandatory(observed)[0] == "passes"
    return {"tiny_tables": 96, "tiny_passes": passed, "true_linked_plants": 8}


def search_active(packet, deadline):
    engine = ActivePacked(packet, PERIOD, ALPHABET)
    routes = []
    witness = None
    for route in (1, 2):
        start = time.process_time()
        per_route = min(start + 8, deadline)
        if start >= per_route:
            routes.append({"route": route, "status": "aggregate cap"})
            break
        try:
            pairs = pair_menu(engine, per_route)
            status, details, origins = beam_search(packet, pairs, engine, route, per_route)
        except Capped:
            status, details, origins = "capped", [], None
        row = {"route": route, "status": status, "counts": details, "cpu_seconds": time.process_time() - start}
        routes.append(row)
        if origins:
            candidate = certificate(packet, origins, deadline)
            assert candidate["mandatory"] == "passes"
            if candidate["outcome"] == "compatible":
                witness = candidate
                break
            row["unresolved_candidate"] = candidate
    return {"routes": routes, "witness": witness}


def main():
    begin = time.process_time()
    start_utc = utc()
    wall = time.perf_counter()
    previous_cpu = earlier_cpu() + read("groups_attempt")["cpu_seconds_charged"]
    for stage in (
        "beam", "activation", "residue_null", "groups", "sharing_null", "source_counts",
        "group_pruning", "contrast",
    ):
        previous_cpu += read(stage)["cpu_seconds"]
    deadline = begin + min(160, CPU_LIMIT - previous_cpu - 2) - 1
    data = {"qualification": check_encoding(), "nulls": []}
    packet = physical_bodies()
    group = read("group_pruning")["largest_shared_group"]["witness"]
    data["five_shared"] = certificate(packet, group["origins"], deadline)
    data["eyes"] = search_active(packet, deadline)
    for entry in read("nulls")["rows"]:
        number = entry["number"]
        null, attempts = matched_null(packet, number)
        assert attempts == entry["attempts"]
        if null is None:
            result = {"status": "generation cap"}
        else:
            assert digest(b"".join(map(bytes, null))) == entry["packet_sha256"]
            result = search_active(null, deadline)
        data["nulls"].append(dict(result, number=number))
        print("active null", number, [row["status"] for row in result.get("routes", [])], flush=True)
    protocol = NOTE.read_text().split("### Follow-up I")[1].split("\n##", 1)[0].strip()
    cpu = time.process_time() - begin
    assert cpu < 160 and previous_cpu + cpu < CPU_LIMIT
    data.update(
        protocol_sha256=digest(protocol.encode()), script_sha256=digest(Path(__file__).read_bytes()),
        cpu_seconds=cpu, previous_cpu_seconds=previous_cpu,
        start_utc=start_utc, end_utc=utc(), wall_seconds=time.perf_counter() - wall,
    )
    output = OUT / "active_scout.json"
    assert not output.exists()
    output.write_text(json.dumps(data, separators=(",", ":"), sort_keys=True) + "\n")
    print("activity scout", data["start_utc"], data["end_utc"], round(cpu, 3), flush=True)


if __name__ == "__main__":
    main()
