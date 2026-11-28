"""Price smaller schedule cuts under the unmodified step 2027 prior."""
from itertools import product
from statistics import median

from ft1578_runtime import ROOT, read, verify
from sp2027_model import Schedule, clock_cut, edges, fork_cells, prefix_edges, transition_table
from sp2027_run import DRAWS, OUT, RUNGS, check, geometry, pin, rank, receipt

RUNGS_SHORT = tuple(range(1, min(k for k in RUNGS if k)))
ALPHA_SHORT = .05 / (len(RUNGS_SHORT) * 8)


def main():
    check()
    full = read(OUT / "STAGE3.json")
    assert full["status"] == "PASS"
    freeze = verify(full["frozen"])
    prior = read(ROOT / freeze["path"])
    original, trimmed = geometry()
    copies = edges(trimmed["windows"])
    receipt("SHORT_START", status="STARTED", rungs=RUNGS_SHORT, alpha=ALPHA_SHORT, frozen=freeze,
            source=pin(ROOT / "scripts/sp2027_short.py"))
    rows = []
    for row in full["rows"]:
        check()
        language = row["language"]
        heldout = read(ROOT / verify(row["sheet"])["path"])
        actual = heldout["source"]["group"]["depths"]
        depths = dict(zip((2, 5, 9, 20, 24), actual, strict=True))
        opening = prefix_edges([(i, j, depths[d]) for i, j, d in original["opening_pairs"]])
        forks = fork_cells([(depths[d], sub) for d, sub in original["opening_tree"]])
        glyphs, plain = heldout["packet"]["ciphertext"], heldout["answer"]["plaintext"]
        model = prior["by_language"][language]
        table = transition_table(model["hazard"], model["fork_likelihood_ratio"])
        results = {}
        for k in RUNGS_SHORT:
            check()
            ends, _ = clock_cut(glyphs, row["cuts"], plain, k)
            case = Schedule(glyphs, ends, opening, copies, forks)
            truth = case.truth(plain)
            assert case.legal(truth)
            results[str(k)] = rank(case, truth, table, DRAWS, f'{row["label"]}/short/{k}',
                                   alpha=ALPHA_SHORT)
        rows.append(dict(case=row["label"], language=language, rungs=results))

    by_language = {}
    for language, k in product(("en", "fi"), RUNGS_SHORT):
        values = [row["rungs"][str(k)] for row in rows if row["language"] == language]
        by_language.setdefault(language, {})[str(k)] = dict(
            median=median(v["log2_position"] for v in values),
            n_at_most_17=sum(v["band"][1] <= 17 for v in values),
            n_over_17=sum(v["band"][0] > 17 for v in values))
    receipt("SHORT", status="PASS", rows=rows, by_language=by_language,
            exact=sum("exact" in arm for row in rows for arm in row["rungs"].values()))


if __name__ == "__main__":
    main()
