"""Resume only the declared controls left incomplete by the pairwise cap."""

import argparse
import json
import time

import pair_bounds
import support
import trial


ARM_CAP = 1_500


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=("histogram", "euler"))
    parser.add_argument("replicates", type=int, nargs="+", choices=range(1, 5))
    args = parser.parse_args()
    start = time.perf_counter()
    deadline = start + ARM_CAP
    eyes, chart, messages, physical, _ = trial.load_eyes()
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    native = tuple(tuple(item["row_pair"] for item in message["trigrams"][2:]) for message in messages)
    physical_native = tuple(tuple(site[0][0] // 2 for site in panel.sites[2:]) for panel in physical)
    layouts = pair_bounds.all_layouts(native, physical_native)
    controls, diagnostics = trial.sample_controls(eyes)
    rows = {}
    receipt = {"arm": args.arm, "arm_cap_seconds": ARM_CAP,
               "per_ticket_cap_seconds": pair_bounds.CAP, "replicates": rows}
    path = trial.RESULTS / f"pair_controls_{args.arm}.json"
    for index in args.replicates:
        before = time.perf_counter()
        try:
            row = pair_bounds.pair_scan(support.flatten(controls[args.arm][index - 1], ranks),
                                        layouts, min(deadline, before + pair_bounds.CAP))
        except TimeoutError:
            status, row = "UNKNOWN", None
        else:
            status = "complete"
        rows[index] = {
            "status": status, "seed": diagnostics[args.arm][index - 1]["seed"],
            "elapsed_seconds": time.perf_counter() - before, "result": row,
        }
        receipt["elapsed_seconds"] = time.perf_counter() - start
        path.write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
        print(f"{args.arm} control {index}: {status}, {rows[index]['elapsed_seconds']:.2f}s", flush=True)


if __name__ == "__main__":
    main()
