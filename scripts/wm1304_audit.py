"""Archive-only duplicate check for the Noita same-message copy-map task.

Reads named committed contracts and receipts, never ciphertext or plant answers.
Stage 0 requires stopping when the requested map quantities already exist.
"""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/withinmap_1304_20261111"
START = "2026-11-11T06:23:19Z"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
CONTRACT = "results/editcells_1267_20261110/REPAIRED_CONTRACT.json"
PRIOR = "results/mapshape_1269_20261110/"


def read(path):
    return json.loads((ROOT / path).read_text())


def pin(path):
    data = (ROOT / path).read_bytes()
    return dict(path=path, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def write(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    contract = read(CONTRACT)["selections"]
    historical_pin = next(x for x in read(PRIOR + "PINS.json")["pins"]
                          if x["path"] == CONTRACT)
    assert pin(CONTRACT)["sha256"] == historical_pin["sha256"]
    assert read(PRIOR + "STAGE0.json")["passed"]
    paths = [CONTRACT, PRIOR + "PINS.json", PRIOR + "STAGE0.json",
             PRIOR + "LAW.md", "scripts/ms1269_census.py",
             "notes/MAPSHAPE_20261110.md", "notes/RELABELJOIN_20261109.md",
             "notes/REPEAT_MAP_REDTEAM_20261029.md"]
    layouts = {}
    for tag in ("S3", "U"):
        path = PRIOR + f"SELECTED_{tag}.csv"
        paths.append(path)
        with (ROOT / path).open(newline="") as handle:
            prior_rows = list(csv.DictReader(handle))
        rows = [r for r in prior_rows if r["i"] == r["j"]]
        runs = [r for r in contract[tag]["full_closure_runs"] if r["i"] == r["j"]]
        geo = lambda r: tuple(int(r[k]) for k in ("i", "s", "j", "t", "n"))
        lookup = {geo(r): r for r in runs}
        assert len(lookup) == len(runs) == len(rows)
        assert set(lookup) == {geo(r) for r in rows}
        archived = []
        for row in rows:
            source = lookup[geo(row)]
            arrows = source["arrows"]
            # Receipt consistency only: do not re-extract or measure Eye maps.
            assert len(arrows) == int(row["defined_arrows"])
            assert len({x for x, _ in arrows}) == len(arrows)
            assert len({y for _, y in arrows}) == len(arrows)
            assert int(row["product_length"]) == int(row["t"]) - int(row["s"])
            archived.append(dict(body=NAMES[int(row["i"])],
                                 recorded_census=row, recorded_arrows=arrows))
        with (OUT / f"ARCHIVED_{tag}.csv").open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        layouts[tag] = dict(selected_edits=contract[tag]["best_edit_cells"],
                            same_body_maps=len(rows), maps=archived)
    assert layouts["S3"]["same_body_maps"] == 4
    assert layouts["U"]["same_body_maps"] == 35
    for body, lag, chains, floor in (("W1", 30, [1] * 14 + [2, 4], 5),
                                     ("E2", 35, [1] * 14 + [3, 3], 4)):
        motifs = []
        for tag in ("S3", "U"):
            r = next(x for x in layouts[tag]["maps"] if x["body"] == body
                     and int(x["recorded_census"]["n"]) == 25)
            row = r["recorded_census"]
            assert int(row["product_length"]) == lag
            assert int(row["defined_arrows"]) == 20
            assert int(row["fixed_points"]) == 0
            assert json.loads(row["closed_cycles"]) == []
            assert json.loads(row["open_chains"]) == chains
            assert int(row["support_floor"]) == 36
            assert int(row["cycle_length_floor"]) == floor
            motifs.append(r)
        assert motifs[0] == motifs[1]
    write("ARCHIVED_MAPS.json", dict(provenance="Verbatim historical map/census fields; no new extraction",
                                     layouts=layouts))
    write("STAGE0_DUPLICATE.json", dict(
        status="STOP_DUPLICATE_REQUIRED_BY_STAGE0", start_utc=START,
        reason="MAPSHAPE1269 SELECTED_S3/U already record same-body arrow, fixed, cycle, chain and support quantities for this exact repaired contract.",
        contract_historical_commit=historical_pin["commit"],
        searched=[dict(path="notes/IDEAS.md", relevant="RM-graph: lag30/35 span25"),
                  dict(path="data/research-map.json", relevant="same-body graph audit"),
                  dict(path="notes/EYE_FACTS.md", relevant="exact invariant, fact41 MAPSHAPE1269"),
                  dict(path="notes/REPEAT_MAP_REDTEAM_20261029.md", relevant="Stage1 same-body spans"),
                  dict(path="notes/RELABELJOIN_20261109.md", relevant="50 same-body segment constraints"),
                  dict(path="notes/MAPSHAPE_20261110.md", relevant="selected per-run censuses include same-body maps")],
        completed="Archival novelty check and receipt consistency, documentary hand-off",
        new_eye_ciphertext_reads=0, eye_key_fits=0, new_plants=0,
        pilot=dict(status="NOT_RUN_REQUIRED_DUPLICATE_STOP", plants=0, verdict="NO_NEW_VERDICT"),
        stage1="NOT_RUN_REQUIRED_DUPLICATE_STOP",
        main="NOT_RUN_REQUIRED_DUPLICATE_STOP",
        new_known_key_checks="NOT_RUN_REQUIRED_DUPLICATE_STOP; historical controls are not new controls",
        relative_gap_map="NOT_MEASURED; no new A^-1 B domain or gap-only bound",
        workers=1, long_job_access=False,
        checks=dict(contract_matches_historical_pin=True,
                    all_39_same_body_geometries_match_archived_census=True,
                    archived_arrow_counts_and_injectivity=True,
                    two_motif_censuses_identical_in_S3_U=True),
        pins=[pin(p) for p in paths]))
    print("STOP_DUPLICATE: 4 S3 / 35 U archived same-body maps; W1/E2 each 20 arrows; no new plants or ciphertext reads.")


if __name__ == "__main__":
    run()
