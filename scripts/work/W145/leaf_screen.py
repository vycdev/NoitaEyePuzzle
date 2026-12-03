"""Apply the ordinary chart candidate test to the constructed common disclosures."""

from collections import Counter
from hashlib import sha256
from time import process_time

from screen import JOIN_LIMITS, decision
from settings import GENERATED, chart_rows, corrected_chart, digest, menu, read_json, write_json

CPU_LIMIT = 100


def main():
    start = process_time()
    public = read_json(GENERATED / "leaf_public.json")
    reports = {}
    counts = Counter()
    for label, packet in sorted(public["packets"].items()):
        p = len(packet["chart"])
        trials = menu(packet)
        decisions = [
            decision(chart_rows(packet["windows"], corrected_chart(packet["chart"], change)),
                     p, start + CPU_LIMIT, JOIN_LIMITS)
            for change in trials
        ]
        counts.update(t["status"] for t in decisions)
        reports[label] = {"menu": trials, "joined": decisions}
    sealed = {"public_sha256": digest(public), "packets": reports, "counts": dict(counts),
              "cpu_seconds": process_time() - start}
    path = GENERATED / "leaf_seal.json"
    write_json(path, sealed)
    print(f"{sealed['counts']} in {sealed['cpu_seconds']:.3f} CPU s")
    print(f"sealed leaf {sha256(path.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
