"""Run the frozen W237 menus within the per-packet and per-cell budgets."""

from argparse import ArgumentParser
from collections import Counter
import json
import time

from model import CAP, CEILINGS, K, N, OUT, Packet, clique_witnesses, phase, prefixed_cuts, read_eyes, screen, solve
from controls import plants, tiny
from replay import signature, verify_cut, verify_witness


def write(name, row):
    encoded = json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n"
    assert len(encoded.encode("utf-8")) < 1024 * 1024
    with (OUT / f"{name}.json").open("x", encoding="utf-8") as handle:
        handle.write(encoded)


def evaluate(bodies, seed, attempts, utc):
    start = time.process_time()
    cell_limit = 155 if seed is None else 20
    first_deadline = start + cell_limit
    packet = Packet(bodies, N, first_deadline)
    assert packet.matrices == phase.independent_directional(bodies, N)
    columns = packet.strict_catalog(CAP, first_deadline)
    cliques = clique_witnesses(packet, first_deadline)
    catalog_cpu = time.process_time() - start
    decisions = {}
    for ceiling in CEILINGS:
        deadline = first_deadline if ceiling == 3 else time.process_time() + cell_limit
        row = decisions[ceiling] = solve(packet, columns, K, ceiling, CAP, deadline, cliques)
        if row["grade"] == "SAT":
            row["local_replay"] = verify_witness(bodies, row["witness"], N, K, ceiling, CAP)
        print(seed, ceiling, row["grade"], len(row["rounds"]), row["cpu_seconds"], flush=True)
    nonpair_cuts = {lead: prefixed_cuts(packet, lead) for lead in (1, 2)}
    for lead, records in nonpair_cuts.items():
        for certificate in records:
            verify_cut(bodies, lead, certificate)
    return {
        "utc": utc, "seed": seed, "attempts": attempts, "signature": signature(bodies),
        "body_lengths": list(map(len, bodies)), "forbidden_pairs": packet.pair_counts,
        "strict_columns_by_size": Counter(map(len, columns)),
        "cache_hits": packet.cache_hits, "assessed": packet.checked, "clique_witnesses": cliques,
        "nonpair_cuts": nonpair_cuts, "decisions": decisions,
        "catalog_cpu_seconds": round(catalog_cpu, 6), "cpu_seconds": round(time.process_time() - start, 6),
    }


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("qualify", "eye", "nulls"))
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    start = time.process_time()
    if args.stage == "qualify":
        deadline = start + 300
        micro = tiny(deadline)
        print("tiny", micro, flush=True)
        checks = plants(deadline)
        write("qualification", {"utc": args.utc, "tiny": micro, "plants": checks,
                                "cpu_seconds": round(time.process_time() - start, 6)})
    else:
        validated = json.loads((OUT / "qualification.json").read_text())
        assert len(validated["plants"]) == 12 and validated["tiny"]["packets"] == 34
        eyes = read_eyes()
        seeds = [None] if args.stage == "eye" else list(range(2373000, 2373012))
        for seed in seeds:
            bodies, attempts = (eyes, []) if seed is None else screen.read_shuffle(eyes, seed, cutoff=24, bins=3)
            row = evaluate(bodies, seed, attempts, args.utc)
            write("eye" if seed is None else f"null_{seed}", row)
    print(args.stage, round(time.process_time() - start, 6), flush=True)


if __name__ == "__main__":
    main()
