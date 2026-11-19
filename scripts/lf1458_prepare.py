"""Freeze the layout list, executable source lineage, and finite checks."""
from importlib.metadata import version

from lf1458_common import OUT, ROOT, checkpoint, load, pin, setup, write
from lf1458_family import SEEDS, family, new_replants
from lf1458_refute import CLAUSE_CAP, FRACTIONS, PROP_CAP
from lf1458_toys import toys


def main():
    setup()
    assert load(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START")
    layouts = {str(n): family(n, a) for n, a in ((7, 5), (29, 27), (83, 27))}
    write(OUT / "FAMILY.json", layouts)
    fixtures = new_replants()
    write(OUT / "TOYS.json", toys())
    checkpoint("STAGE1", status="PASS", family=pin(OUT/"FAMILY.json"), toys=pin(OUT/"TOYS.json"),
               replants=fixtures,
               family_counts={n: dict(unique=len(rows), legal=sum(row["row_zero_legal"] for row in rows))
                              for n, rows in layouts.items()})


def freeze():
    setup()
    assert load(OUT / "STAGE1.json")["status"] == "PASS"
    paths = sorted((ROOT/"scripts").glob("lf1458_*.py"))
    checkpoint("PROTOCOL",
               scope="Opened synthetic practice only. Structured layouts are an assumption with no Eye evidence.",
               family="Both index orders, all nonzero strides and floor offsets, normalize r0=0 at advance +1. Physical hole n-1 is checked after deduplication.",
               order="FAMILY.json order. Rank retained layouts by deepest completed/attempted layer, break depth ties by family order.",
               refuter=dict(identity="Reject reader at site n-1 by row zero.",
                            prop="Frozen 1454 PROP with all readers assigned before its root pass.",
                            clauses="Frozen READSAT clamped adaptive encoding, truncated to observed prefixes, zero search decisions.",
                            clause_search=False, exact_rejection="Only a proved contradiction. Keep caps.",
                            PROP_seconds=PROP_CAP, clause_seconds=CLAUSE_CAP),
               plants=dict(seeds=SEEDS, law="Uniform draw from distinct row-zero-legal F excluding floor-00; independent fresh legal key and fixed source per case."),
               pilot="Continue only when both true layouts survive and each case has at most 12 survivors or 10% of F.",
               panel=dict(order=["en0", "en1", "fi0", "fi1", "family_en0", "family_fi0",
                                 "random_en0", "random_fi0", "null_en0"],
                          drop_order=["random_fi0", "fi1"], max_layouts=10,
                          native_seconds="floor(1200 / number actually run) for each layout; at least 120, total at most 1200 per case.",
                          C1="Pool distinct texts. Rank by global S, encounter order on ties. Frozen R2 top 20, 98% agreement and −2.46 floor, then unchanged guarded R0.",
                          grade="At least 1007/1027 and independently replay both legal keys on all nine messages. 3/4 opened and 1/2 in-family. Out-of-family abstention or a passing text. Null abstains with zero readable certificates.",
                          native="Frozen 1393 search and 1394 tables, with supplied layout input and passive all-certificate logging. Archive full witness streams.",
                          worker_limit=2, RSS_bytes=4*(1<<30), minimum_free_bytes=6*(1<<30)),
               curve=dict(fractions=FRACTIONS, rounding="Frozen 449-position mask at 7/16. At the other positive cuts, round each message length times the fraction to the nearest integer, ties to even.", zero="Anonymous shared ciphertext openings and each first reset emission; no letter names. Same root-only layers."),
               dependencies={name: version(name) for name in ("python-sat", "numpy")},
               files=[pin(path) for path in (*paths, *(OUT/name for name in
                      ("START.json", "STAGE0_PINS.json", "STAGE0_REPLAY.json", "STAGE0.json",
                       "STAGE1.json", "FAMILY.json", "TOYS.json")))])


if __name__ == "__main__":
    import sys

    (freeze if sys.argv[1:] == ["freeze"] else main)()
