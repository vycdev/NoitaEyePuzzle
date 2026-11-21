"""Build new Eye-geometry practice puzzles and retain their sealed answers."""
from collections import Counter
from dataclasses import replace
from pathlib import Path
from random import Random
import secrets

from cr1413_common import opening, recipe
from cr1413_prepare import matched_null, source_corpus
from ds1484_packets import replay
from lf1458_family import make_context
from sc1409_replay_io import Case, text_hash
from ug1560_run import GEOMETRY, NULL, PLANTS, frame, keyed_job, prefixes, root_job, root_pin
from ug1560_runtime import OUT, WORK, batch, checked, pin, read, utc, verify, write
from ug1560_worker import READERS

CONTRACT = Path("results/editcells_1267_20261110/REPAIRED_CONTRACT.json")
TIE_CORE = Path("results/tiecore_1310_20261111")
SEED = WORK / "sealed/master-seed.json"


def prepare():
    assert not SEED.exists() and not (OUT / "PREFREEZE.json").exists()
    books = read(OUT / "SOURCE_RESERVATION.json")["books"]
    geo = read(GEOMETRY)
    SEED.parent.chmod(0o700)
    root_seed = secrets.randbits(128)
    write(SEED, {"draw_seed": root_seed})
    SEED.chmod(0o600)
    verify(next(row for row in read(TIE_CORE / "PINS.json")["contracts"] if row["path"] == str(CONTRACT)))
    write(OUT / "PREFREEZE.json", dict(
        frozen_at_utc=utc(), plan=pin(OUT / "PLAN.md"), sources=pin(OUT / "SOURCE_RESERVATION.json"),
        books={tag: {field: books[tag][field] for field in ("id", "title", "author", "body")}
               for tag in PLANTS},
        draw_seed_commitment=pin(SEED), generator="1554/P/L1249, no plant redrawing",
        derivation="master + 100000*index(text,key,branch,shuffle) + index(en0,en1,fi1,fi0)",
        geometry=pin(GEOMETRY), contract=pin(CONTRACT), core=pin(TIE_CORE / "TIE_CORE.json"),
        fixed_background_pairs=sum(len(g)*(len(g)-1)//2 for g in
                                   recipe()["partition"](geo["lengths"], geo["S3"]["fixed_background"])),
        prefixes=prefixes(), readers=READERS, law="L1249", packets="One draw per work",
        solver_and_tables=pin(OUT / "PINS.json"), stage0=pin(OUT / "STAGE0.json"),
        wrapper=[pin(p) for p in sorted(Path("scripts").glob("ug1560_*.py"))]))


def draw():
    frozen = read(OUT / "PREFREEZE.json")
    for field in ("plan", "sources", "draw_seed_commitment", "geometry", "contract", "core",
                  "solver_and_tables", "stage0"):
        verify(frozen[field])
    for row in frozen["wrapper"]:
        verify(row)
    assert not (OUT / "COHORT.json").exists() and frozen["fixed_background_pairs"] == 257
    root_seed = read(SEED)["draw_seed"]
    books = read(OUT / "SOURCE_RESERVATION.json")["books"]
    assert [tag[:2] for tag in PLANTS] == ["en", "en", "fi", "fi"]
    assert len({books[tag]["id"] for tag in PLANTS}) == 4
    geo = read(GEOMETRY)
    s3 = geo["S3"]
    contract = read(CONTRACT)["selections"]["S3"]
    shape = lambda windows: [tuple(w[k] for k in ("id", "i", "s", "j", "t", "n")) for w in windows]
    assert shape(contract["original_windows"]) == shape(s3["windows"])
    assert contract["background"] == s3["fixed_background"]
    assert contract["enumeration_status"] == "COMPLETE" and contract["minimum_physical_edits"] == 2
    branches = contract["optimal_edit_sets"]
    assert len(branches) == len({tuple(sorted(map(tuple, branch))) for branch in branches}) == 940
    pairs = [((w["i"], w["s"]+k), (w["j"], w["t"]+k)) for w in s3["windows"] for k in range(w["n"])]
    protected = {tuple(c) for pair in s3["fixed_background"] for c in pair}
    core = read(TIE_CORE / "TIE_CORE.json")["classes"]
    env = recipe()
    ring = make_context(READERS)
    rows, roots, keys = {}, [], {}
    shuffle_info = None
    for i, tag in enumerate(PLANTS):
        seeds = {kind: root_seed + 100000*j+i for j, kind in enumerate(("text", "key", "branch", "shuffle"))}
        branch = Random(seeds["branch"]).randrange(len(branches))
        edits = set(map(tuple, branches[branch]))
        retained = [edge for edge in pairs if not edits.intersection(edge)]
        layout = dict(geo, S3=dict(s3, edit_cells=branches[branch], retained_copy_equalities=retained))
        env["geometry"] = lambda: layout
        text, trace = env["source"](source_corpus(books[tag]), seeds["text"], "P")
        assert all(len({text[b][t] for b, t in group}) == 1 for group in core)
        key, rejects = ring["keygen"](seeds["key"], 29)
        key["plaintext"] = text
        ct = ring["encrypt"](text, key, 29)
        assert opening(ct, geo["opening_pairs"], env["lcp"])
        assert all(a != b for row in ct for a, b in zip(row, row[1:]))
        crib = [row[:n]+[None]*(len(row)-n) for row, n in zip(text, frozen["prefixes"], strict=True)]
        lang = tag[:2]
        case = Case(29, 27, {}, {0: list(range(29))}, ct, crib,
                    str((WORK / "assets" / f"lm_{lang}.bin").resolve()),
                    str((WORK / "assets" / f"S_{lang}.bin").resolve()))
        assert case.readers == READERS and len(replay(case.packet(), key)) == 1027
        packet, prefix, root = frame(tag, case)
        answer = WORK / "sealed" / f"{tag}.json"
        private = WORK / "sealed" / f"{tag}-provenance.json"
        write(answer, key)
        write(private, dict(seeds=seeds, branch=branch, edits=branches[branch], trace=trace,
                            row_rejections=rejects))
        for p in (answer, private):
            p.chmod(0o600)
        roots.append(root_job(tag, prefix, root))
        keys[tag] = keyed_job(tag, packet, root, answer, "admit")
        rows[tag] = dict(source=books[tag]["id"], packet=pin(packet), prefix=pin(prefix),
                         root_path=root, answer_commitment=pin(answer),
                         provenance_commitment=pin(private), ciphertext_sha256=text_hash(ct))
        if tag == "en0":
            shuffled, checks = matched_null(ct, [[-1 if x is None else x for x in body] for body in crib],
                                             protected, seeds["shuffle"])
            assert opening(shuffled, geo["opening_pairs"], env["lcp"])
            assert all(Counter(a) == Counter(b) and a != b for a, b in zip(ct, shuffled, strict=True))
            null, null_prefix, _ = frame(NULL, replace(case, ciphertext=shuffled))
            assert prefix.read_bytes() == null_prefix.read_bytes()
            shuffle_info = dict(packet=pin(null), prefix=pin(null_prefix), matches=tag, checks=checks,
                                ciphertext_sha256=text_hash(shuffled), prefix_packets_identical=True)
    assert len({row["ciphertext_sha256"] for row in rows.values()}) == 4 and shuffle_info is not None
    root_timings = {}
    for i in range(0, len(roots), 2):
        root_timings.update(checked(roots[i:i+2]))
    for tag, row in rows.items():
        row["root"] = root_pin(row.pop("root_path"))
    shuffle_info["root"] = rows["en0"]["root"]
    admission_timings = {}
    for i in range(0, len(PLANTS), 2):
        tags = PLANTS[i:i+2]
        admission_timings.update(batch([keys[tag][1] for tag in tags]))
        for tag in tags:
            path, job = keys[tag]
            timing = admission_timings[job.label]
            result = read(path) if path.exists() else {}
            rows[tag]["planted_key_sat"] = (
                timing["returncode"] == 0 and timing["watchdog"] is None and result.get("planted_key") == "SAT")
            timing["solver_conflicts"] = result.get("solver_conflicts")
    assert all(row["planted_key_sat"] for row in rows.values()), admission_timings
    write(OUT / "COHORT.json", dict(plant_order=PLANTS, plants=rows, null=shuffle_info,
                                      root_timings=root_timings, admission_timings=admission_timings))
