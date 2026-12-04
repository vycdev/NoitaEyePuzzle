"""Follow-up H: find the smallest panel subset excluding the linked projection."""

from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
import random
import time

from run import NOTE, OUT, ROOT, read, sha, utc
from codebook import PackedBook, LiteralBook, literal_book, prefix_search
from rotor import Capped, pair_menu, primary, independent, supports
from plants import ALPHABET, LENGTHS, PERIOD
from literal import physical_bodies


def grade(packet, period, alphabet, deadline):
    decisions = []
    for engine, search in ((PackedBook, primary), (LiteralBook, independent)):
        prepared = engine(packet, period, alphabet)
        pairs = pair_menu(prepared, deadline)
        decisions.append(search(prepared, pairs, deadline, limit=1))
    return decisions


def qualify(deadline):
    rng = random.Random("W234|subset-tiny")
    stats = Counter()
    for _ in range(12):
        packet = tuple(tuple(rng.randrange(7) for _ in range(rng.randrange(1, 8))) for _ in range(5))
        for n in (2, 3, 4):
            for indices in combinations(range(len(packet)), n):
                part = tuple(packet[i] for i in indices)
                expected = any(literal_book(supports(part, 7, (0, *suffix)), 4, brute=True)[0] == "passes"
                               for suffix in product(range(7), repeat=n - 1))
                for route in grade(part, 7, 4, deadline):
                    assert route["status"] in ("exhausted", "limit")
                    assert bool(route["survivors"]) == expected
                stats[f"size_{n}"] += 1
                stats["witnessed_subsets"] += expected
    return dict(stats)


def verified(packet, origins):
    return literal_book(supports(packet, PERIOD, origins), ALPHABET)[0] == "passes"


def decide_part(packet, indices, deadline, allowance):
    part = tuple(packet[i] for i in indices)
    routes = []
    for name in ("packed", "literal"):
        now = time.process_time()
        if now >= deadline:
            return {"status": "capped", "routes": routes}
        route = prefix_search(part, min(deadline, now + allowance), name == "literal")
        tree = route["tree"]
        routes.append({"route": name, "status": tree["status"], "checked": tree.get("counts_by_depth")})
        if tree["survivors"]:
            origins = tree["survivors"][0]
            assert verified(part, origins)
            assert all(item["status"] != "exhausted" for item in routes)
            return {"status": "witness", "origins": origins, "routes": routes}
    if all(item["status"] == "exhausted" for item in routes):
        return {"status": "absent", "routes": routes}
    return {"status": "capped", "routes": routes}


def earlier_witnesses(packet):
    result = {}
    for record in read("codebook")["prefix_rows"]:
        n = record["bodies"]
        statuses = tuple(record[name]["tree"]["status"] for name in ("primary", "literal"))
        if statuses == ("exhausted", "exhausted"):
            assert n == 5
            result[tuple(range(n))] = {"status": "absent", "source": "codebook.json"}
            continue
        placement = record["primary"]["tree"]["survivors"][0]
        assert verified(packet[:n], placement)
        result[tuple(range(n))] = {"status": "witness", "origins": placement, "source": "codebook.json"}
    return result


def pack_decision(row):
    return {**row, "routes": [
        {"route": route["route"], "status": route["status"],
         "union_checks": sum(sum(value for name, value in depth.items() if name not in
                                 ("nodes", "empty_domain", "pair")) for depth in route["checked"] or [])}
        for route in row.get("routes", [])
    ]}


def main():
    out = OUT / "subsets.json"
    assert not out.exists()
    began, wall, started = time.process_time(), time.monotonic(), utc()
    deadline = began + 140
    protocol = NOTE.read_text().split("### Follow-up H", 1)[1].split("\n\n### ", 1)[0].strip()
    result = {"protocol_sha256": sha(protocol.encode()), "code_sha256": sha(Path(__file__).read_bytes())}
    result["qualification"] = qualify(deadline)
    packet = physical_bodies()
    assert tuple(map(len, packet)) == LENGTHS
    result["singletons"] = [verified((body,), (0,)) for body in packet]
    packed_pairs = pair_menu(PackedBook(packet, PERIOD, ALPHABET), deadline)
    set_pairs = pair_menu(LiteralBook(packet, PERIOD, ALPHABET), deadline)
    assert packed_pairs == set_pairs
    result["pair_cells"] = len(set_pairs) * PERIOD
    result["pairs"] = [{"indices": row["bodies"],
                        "passing_origins": len(row["passed"]),
                        "first_witness": row["passed"][0] if row["passed"] else None}
                       for row in set_pairs]
    initial = earlier_witnesses(packet)
    rows = {}
    stop = not all(result["singletons"]) or any(row["first_witness"] is None for row in result["pairs"])
    for n in (3, 4):
        if stop:
            break
        subsets = sorted(combinations(range(len(packet)), n),
                         key=lambda group: (-sum(LENGTHS[i] for i in group), group))
        for group in subsets:
            if time.process_time() >= deadline:
                break
            decision = initial.get(group)
            if decision is None:
                decision = decide_part(packet, group, deadline, 0.30)
            rows[group] = pack_decision(decision)
            if decision["status"] == "absent":
                stop = True
                break
        print(n, dict(Counter(row["status"] for key, row in rows.items() if len(key) == n)), flush=True)
    established = min((len(group) for group, row in rows.items() if row["status"] == "absent"), default=5)
    for group, row in list(rows.items()):
        if time.process_time() >= deadline:
            break
        if row["status"] == "capped" and len(group) < established:
            receipt = decide_part(packet, group, deadline, 2)
            rows[group] = {**pack_decision(receipt), "first_attempt": row}
            if receipt["status"] == "absent":
                established = len(group)
    result["groups"] = [{"indices": group, **row} for group, row in rows.items()]
    result["natural_prefix_upper"] = initial[tuple(range(5))]
    result.update(start_utc=started, end_utc=utc(), cpu_seconds=time.process_time() - began,
                  elapsed_seconds=time.monotonic() - wall)
    blob = json.dumps(result, sort_keys=True, indent=2) + "\n"
    assert len(blob.encode()) < 2**20
    out.write_text(blob)
    print(out.relative_to(ROOT), round(result["cpu_seconds"], 3), flush=True)


if __name__ == "__main__":
    main()
