"""Classify anonymously registered ciphertext pairs with the W119 menu."""

import sys
import time

from common import CORE, GENERATED, HALO, HERE, OUTER, RESULTS, load, no_doubles, record, save, utc

sys.path.insert(0, str(HERE.parent / "W119"))
from phase_neutral import EXTENT
from boundary import edit_pairings, insert_arrows, menu

assert EXTENT == HALO + OUTER[0]


def classify(packet, width):
    a, b = packet["bodies"]
    a_start, b_start = packet["starts"]
    a_end, b_end = a_start + CORE, b_start + CORE
    chart = insert_arrows(zip(a[a_start:a_end], b[b_start:b_end]))
    assert chart is not None
    outer_a, outer_b = a[a_end:], b[b_end:]
    extent = HALO + width
    assert min(len(outer_a), len(outer_b)) >= extent
    rows = []
    for arm, at in menu():
        pairs = edit_pairings(arm, at, extent)
        inner = [(i, j) for i, j in pairs if max(i, j) < HALO]
        inner_chart = insert_arrows(((outer_a[i], outer_b[j]) for i, j in inner), *chart)
        arrows = []
        if inner_chart is None:
            status = "inner_conflict"
        else:
            remaining = [(i, j) for i, j in pairs if max(i, j) >= HALO]
            full = insert_arrows(((outer_a[i], outer_b[j]) for i, j in remaining), *inner_chart)
            if full is None:
                status = "outer_conflict"
            else:
                arrows = [[a_end + i, b_end + j, outer_a[i], outer_b[j]]
                          for i, j in remaining if min(i, j) >= HALO
                          and chart[0].get(outer_a[i]) == outer_b[j]]
                status = "supported" if len({(x, y) for _, _, x, y in arrows}) >= 2 else "too_few"
        rows.append({"kind": arm, "site": at, "status": status, "arrows": arrows})
    supported = sorted({row["kind"] for row in rows if row["status"] == "supported"})
    return {"types": supported, "call": supported[0] if len(supported) == 1 else None, "rows": rows}


def main():
    start_utc, started = utc(), time.perf_counter()
    packet_path = GENERATED / "packets.json"
    packets = load(packet_path)
    predictions = {}
    for ident, packet in packets.items():
        assert all(no_doubles(body) for body in packet["bodies"])
        predictions[ident] = {str(width): classify(packet, width) for width in OUTER}
    receipt = {
        "predictions": save(GENERATED / "predictions.json", predictions, compact=True),
        "packets": record(packet_path), "start_utc": start_utc, "end_utc": utc(),
        "seconds": time.perf_counter() - started,
    }
    save(RESULTS / "seal.json", receipt)
    print({"cases": len(packets), "candidate_checks": len(packets) * len(OUTER) * 25,
           "wall_seconds": receipt["seconds"]})


if __name__ == "__main__":
    main()
