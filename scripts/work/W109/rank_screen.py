"""Score anonymized attributions without their letter-to-field assignment."""

from collections import Counter
from hashlib import sha256
from itertools import permutations
from time import perf_counter, process_time

from check import field_rows, transitions
from common import DISCLOSED, GENERATED, ORDER, RESULTS, digest, read_json, write_json
from prepare import rng_for
from rank_solver import difference_witness, seek_ranks


DOSES = (48, 96, 144)
NODES = 20_000
CANDIDATE_CPU = 2
TOTAL_CPU = 300


def brute_tiny(rows, p):
    labels = sorted({b for _, b, _ in rows})
    answers = set()
    for rest in permutations(range(1, p), len(labels) - 1):
        ranks = (0, *rest)
        mapping = dict(zip(labels, ranks))
        seen = [{}, {}, {}]
        legal = True
        for s, b, t in rows:
            d, y, z = (mapping[b] - s) % p, (t - s) % p, (t - mapping[b]) % p
            relations = ((d, y), (y, d), (z, d))
            if any(store.setdefault(a, c) != c for store, (a, c) in zip(seen, relations)):
                legal = False
                break
        if legal:
            answers.add(ranks)
    return labels, answers


def tiny_audit():
    stats = Counter()
    rng = rng_for("rank", "tiny", 1, "oracle")
    p = 5
    for kind in ("clean", "edit"):
        for _ in range(128):
            alphabet = sorted(rng.sample(range(p), rng.randint(2, 4)))
            true_ranks = dict(zip(alphabet, rng.sample(range(p), len(alphabet))))
            slope, offset = rng.randrange(2, p), rng.randrange(p)
            size = rng.randint(5, 15)
            symbols = alphabet + rng.choices(alphabet, k=size)
            rng.shuffle(symbols)
            state = rng.randrange(p)
            rows = []
            for symbol in symbols:
                target = (state + slope * (true_ranks[symbol] - state) + offset) % p
                rows.append((state, symbol, target))
                state = target
            if kind == "edit":
                site = rng.randrange(len(rows))
                s, b, t = rows[site]
                rows[site] = (s, rng.choice([candidate for candidate in alphabet if candidate != b]), t)
            labels, reference = brute_tiny(rows, p)
            report = seek_ranks(rows, p, 1000, NODES, float("inf"))
            assert report["closed"]
            solutions = {tuple(rank[b] for b in labels) for rank in report["solutions"]}
            assert solutions == reference and len(solutions) == len(report["solutions"])
            stats[f"{kind}_cases"] += 1
            stats[f"{kind}_feasible"] += bool(reference)
            stats[f"{kind}_assignments"] += len(reference)
    return stats


def validate_rename(rows, ranks):
    labels = sorted(ranks)
    rename = dict(zip(labels, reversed(labels)))
    chart = {rename[label]: rank for label, rank in ranks.items()}
    gauge = chart[min(chart)]
    chart = {label: (rank - gauge) % ORDER for label, rank in chart.items()}
    assert difference_witness([(s, rename[b], t) for s, b, t in rows], chart, ORDER)


def screen_candidate(rows, deadline):
    results = {}
    for dose in DOSES:
        data = rows[:dose]
        report = seek_ranks(
            data, ORDER, 1000 if dose == DISCLOSED else 1, NODES, min(deadline, process_time() + CANDIDATE_CPU)
        )
        solutions = report.pop("solutions")
        status = "SAT_LOCAL" if solutions else "UNSAT_LOCAL" if report["closed"] else "UNKNOWN"
        for ranks in solutions:
            validate_rename(data, ranks)
        ordered = [tuple(sorted(mapping.items())) for mapping in solutions]
        results[dose] = {
            **report, "status": status, "witness": solutions[0] if solutions else None,
            "count": len(solutions), "witnesses_sha256": digest(ordered),
            "rename_replays": len(solutions),
        }
    return results


def main():
    before, cpu = perf_counter(), process_time()
    tiny = tiny_audit()
    packet = read_json(GENERATED / "rank_packets.json")
    reports = {}
    for pid, row in packet["packets"].items():
        reports[pid] = {
            candidate: screen_candidate(field_rows(transitions(row["glyphs"], seq), row["chart"]), cpu + TOTAL_CPU)
            for candidate, seq in row["candidates"].items()
        }
    receipt = {"input_sha256": digest(packet), "reports": reports, "tiny": tiny}
    path = RESULTS / "rank_sealed.json"
    write_json(path, receipt)
    print(f"sealed {len(reports)} rank packets in {perf_counter() - before:.3f}s")
    print(f"seal file SHA-256 {sha256(path.read_bytes()).hexdigest()}")
    print(dict(tiny))


if __name__ == "__main__":
    main()
