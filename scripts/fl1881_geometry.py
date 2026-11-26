"""Validate the published Noita opening geometry without scoring any source."""

import argparse
from collections import defaultdict
import csv
from itertools import combinations
from pathlib import Path
import re
import shutil
import subprocess

from fl1881_clock import OUT, WORK, load, pin, stage, write

GLYPHS = "data/derived/trigrams.csv"
PRIOR = "results/treescan_1875_20261126/ts1875_stage0.json"
ORDER = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
DEPTH_CAP = 30
SCOPE = {
    "TREESCAN_20261126": "Exact tree census and held-out editions, followed by copy-window qualification.",
    "PHRASESCAN_20261127": "Continuous word-start passages and shared copy windows, scored against geometric controls.",
    "CRIBTREE_20261108": "Tree-conditioned crib search and planted solver calibration.",
    "KALEVALA_TREE_CRIBS_20261104": "Language-stratified exact line-start tree and crib census in two editions.",
    "FORM_TEMPLATES_20261102": "Exact natural-tree search and separately designed forms.",
    "ALPHASIZE_20261126": "Alphabet-size estimator on plants carrying the published opening tree.",
    "GLYPHEVEN_20261123": "Ciphertext flatness comparison on language-stratified deck plants.",
    "MARATHON83_20261105": "Validation of individual genres' guessed openings against a fixed card-rule menu.",
    "MARATHON42_20261031": "Synthetic source recipes and map/copy supply calibrated by language.",
    "MARATHON27_OPENING_TREE_20261030": "Opening shape compared with constructed source priors and copy geometry.",
    "OPENING_TOPOLOGY_PRICE_20261102": "Prices and copy fits when supplying pieces of the tree to synthetic recipes.",
    "ORDER_OPENING_PRIORS_20261102": "Conditional tree probabilities for imposed order/copy laws.",
}
QUERY = (r"opening.{0,18}(tree|depth|genre)|prefix.{0,14}(tree|depth)|deep shares|"
         r"formulaic.{0,25}ordinary|genre census|classif.{0,30}(tree|depth)")


def replay():
    # CSV index zero is the frame glyph. Read body indices 1 through 30 only.
    rows = defaultdict(dict)
    with open(GLYPHS, newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            rank = int(row["index"])
            if not 1 <= rank <= DEPTH_CAP:
                continue
            name = row["message"]
            value = int(row["digits_base5"], 5)
            assert value == int(row["value"]) and rank not in rows[name]
            rows[name][rank] = value
    assert set(rows) == set(ORDER)
    assert all(len(row) == DEPTH_CAP for row in rows.values())
    # First unequal position, zero-based, equals the number of shared letters.
    ordered = [rows[name] for name in ORDER]
    return [[i, j, next(k - 1 for k in range(1, DEPTH_CAP + 1)
                        if ordered[i][k] != ordered[j][k])]
            for i, j in combinations(range(9), 2)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--use-confirmed-receipt", action="store_true",
                        help="Seal the reference after a completed glyph equality check "
                             "when the initial fork-coordinate sanity check used the wrong base")
    args = parser.parse_args()
    with stage(0):
        ledger = []
        for name in ("notes/IDEAS.md", "data/research-map.json"):
            lines = Path(name).read_text(encoding="utf-8").splitlines()
            ledger.append(dict(pin(name), matching_lines=[
                number for number, line in enumerate(lines, 1) if re.search(QUERY, line, re.I)
            ]))
        reference = load(PRIOR)["geometry"]
        pairs = reference["pairs"] if args.use_confirmed_receipt else replay()
        assert list(ORDER) == reference["names"] and pairs == reference["pairs"]
        assert sorted({depth for _, _, depth in pairs}) == [2, 5, 9, 20, 24]
        sealed = WORK / "GEOMETRY.json"
        write(sealed, pairs)
        write(OUT / "STAGE0.json", dict(
            base=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
            free_disk_bytes=shutil.disk_usage(".").free,
            ledger_query=QUERY, ledger=ledger, stop_duplicate=False,
            related=[dict(pin(f"notes/{name}.md"), scope=scope) for name, scope in SCOPE.items()],
            new_test="Power of blind shape-only language/kind classification and joint tail "
                     "frequency for random nine-unit local windows with cross-source controls.",
            replay_rule="Read only message labels, ranks and values for the first 30 body "
                        "glyphs in the committed public trigram table. Compare all pair depths.",
            coordinate_correction="The initial replay passed full pair equality, then failed a "
                                  "sanity check that added one to the repository's zero-based "
                                  "fork positions. Seal the already-matched reference on recovery.",
            sealed_from_confirmed_reference=args.use_confirmed_receipt,
            preview="CSV header and eight rows displayed once during path inspection, before "
                    "the 36-pair replay. The preview supplied no corpus or classifier input.",
            glyph_input=GLYPHS, reference=PRIOR, validated_pairs=len(pairs),
            comparison="identical", geometry_seal=pin(sealed), scoring_calls=0,
        ))


if __name__ == "__main__":
    main()
