"""Find changes if the final printed marker is removed from the source corpus."""
from random import Random

from model import LENGTHS, RESULTS, WIDTH, put, read_runes, utc

COUNTS = dict(main=64, phase=128, alias=256, dose=256 * 128)


def read_coordinates(runes, namespace, draw):
    rng = Random(f"W210/{namespace}/source/{draw}")
    order = rng.sample(range(len(runes)), 10)
    windows = []
    for rune, width in zip(order, (*LENGTHS, WIDTH)):
        text = runes[rune][1]
        start = rng.randrange(len(text) - width + 1)
        windows.append((rune, start, text[start:start + width]))
    return windows


def main():
    runes = read_runes()
    name, text = runes[-1]
    assert name == "L" and text.endswith("THEEND")
    clean = [*runes[:-1], (name, text[:-6])]
    results = {}
    for namespace, n in COUNTS.items():
        changes = []
        print_marker_draws = []
        for i in range(n):
            frozen = read_coordinates(runes, namespace, i)
            amended = read_coordinates(clean, namespace, i)
            slots = [j for j, (old, new) in enumerate(zip(frozen, amended)) if old[2] != new[2]]
            if slots:
                changes.append({"source_draw": i, "changed_tracts": slots})
            if any(rune == 49 and start + len(sample) > len(text) - 6
                   for rune, start, sample in frozen):
                print_marker_draws.append(i)
        results[namespace] = {"n": n, "changes": changes, "marker_draws": print_marker_draws}
    put(RESULTS / "source_audit.json", {"utc": utc(), "normalized_ending": "THEEND", "panels": results})
    print({name: (len(row["changes"]), len(row["marker_draws"])) for name, row in results.items()})


if __name__ == "__main__":
    main()
