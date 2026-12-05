"""Show sealed selected continuations in full, with no numerical scores."""

import argparse

from screen import BULK, OUT, ROOT, pin, read


def primary(first, last):
    path = BULK / "primary_review.json.gz"
    receipt = read(OUT / "primary_replay.json")
    assert pin(path) == receipt["bulk"][str(path.relative_to(ROOT))]
    for row in read(path)[first - 1:last]:
        flags = "".join(mode[0].upper() if accept else mode[0]
                        for mode, accept in row["methods"].items())
        arm = row["arm"][0]
        print(f"{row['id']} {arm}{flags} {row['opening']} | {row['continuation']}")


def seam(first, last):
    path = BULK / "seam_review.json.gz"
    receipt = read(OUT / "seam_replay.json")
    assert pin(path) == receipt["bulk"][str(path.relative_to(ROOT))]
    for row in read(path)[first - 1:last]:
        print(f"{row['id']} {row['cell']}")
        for opening, tail in row["halves"]:
            print(f"  {opening} | {tail}")


def support(first, last):
    path = BULK / "support_review.json.gz"
    receipt = read(OUT / "support_replay.json")
    assert pin(path) == receipt["bulk"][str(path.relative_to(ROOT))]
    for row in read(path)[first - 1:last]:
        print(f"{row['id']} {row['root']} {row['opening']} | {row['continuation']}")


def trios(first, last):
    path = BULK / "trios_review.json.gz"
    receipt = read(OUT / "trios_replay.json")
    assert pin(path) == receipt["bulk"][str(path.relative_to(ROOT))]
    for row in read(path)[first - 1:last]:
        print(f"{row['id']} {row['root'][0]}/{row['root'][1]:02d}")
        for opening, tail in row["segments"]:
            print(f"  {opening} | {tail}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    stages = {"primary": primary, "seam": seam, "support": support, "trios": trios}
    parser.add_argument("stage", choices=stages)
    parser.add_argument("first", type=int)
    parser.add_argument("last", type=int)
    args = parser.parse_args()
    stages[args.stage](args.first, args.last)
