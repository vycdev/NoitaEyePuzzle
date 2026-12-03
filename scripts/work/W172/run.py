"""Freeze and run W172's synthetic qualification, then the structural Eye comparison."""

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter

from edge_plants import ALIASES, ARMS, ATLAS, GUARDS, LAYOUTS, PREFIX, coverage, generate, geometry, positions
from conditional import Score, clock_statistics, flatten, tiny_law
import native_null
from phase import LENGTHS, ROOT, SPLIT, TRAIN, TEST, at_least, ratio
from primary import digest, rows, utc, write, write_row
from replay import eye_packet
from replay_edges import LiteralPairs, ShuffleAudit, check_plant, exact_rank, fraction_stats, masks_from_physical_indices
from source import BOOK


NOTE = ROOT / "notes/work/WORK_W172.md"
OUT = ROOT / "results/work/W172"
BULK = ROOT / "generated/work_W172"
HERE = Path(__file__).resolve().parent
KERNEL = HERE.parent / "W151/conditioned_shuffle.cpp"
native_null.LIBRARY = BULK / "conditioned_shuffle.dylib"
LAWS = ("uniform", "harmonic")
REFERENCES = 399
RANK_CUTOFF = 20
LITERAL_SAMPLE = (0, 198, 398)
EXPECTED = {"clock17_copies": 17, "clock34_copies": 34}
EYES = (ROOT / "data/derived/messages.json", ROOT / "data/derived/trigrams.csv")


def frozen_inputs():
    policy = NOTE.read_text().split("## Test as fixed before running", 1)[1].split("## What was run", 1)[0].strip()
    files = [HERE / name for name in ("run.py", "edge_plants.py", "replay_edges.py")]
    files += [HERE.parent / "W151" / name for name in
              ("source.py", "experiment.py", "conditional.py", "native_null.py", "transfer.py",
               "primary.py", "audit.py", "expanded.py", KERNEL.name)]
    files += [HERE.parent / "W129" / name for name in
              ("phase.py", "replay.py", "observable17.py", "run.py", "no_double.py")]
    return {"protocol_sha256": sha256(policy.encode()).hexdigest(),
            "files_sha256": {str(path.relative_to(ROOT)): digest(path) for path in [*files, BOOK, ATLAS]},
            "python": sys.version.split()[0], "scope": "coordinate-only controls; derived labels unopened"}


def build_kernel():
    command = ["clang++", "-O3", "-std=c++17", "-dynamiclib", str(KERNEL), "-o", str(native_null.LIBRARY)]
    subprocess.run(command, check=True, env={**os.environ, "TMPDIR": str(BULK)})
    return {"compiler": subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0],
            "arguments": command[1:4], "library_sha256": digest(native_null.LIBRARY)}


def groups_for(cells, law):
    partitions = defaultdict(lambda: defaultdict(list))
    base = 0
    for b, (length, row) in enumerate(zip(LENGTHS, cells)):
        for t in row:
            block, group = (b, int(t >= SPLIT)) if law == "uniform" else (int(b in TEST), t % 17)
            partitions[block][group].append(base + t)
        base += length
    return [list(groups.values()) for groups in partitions.values()]


def regional_cells(cells, late):
    return tuple(tuple(t for t in row if (t >= SPLIT) == late) for row in cells)


class Compare:
    def __init__(self, cells):
        self.cells = cells
        self.score = Score(cells)
        self.literal = LiteralPairs(cells)
        self.regions = {name: LiteralPairs(regional_cells(cells, late))
                        for name, late in (("early", False), ("late", True))}
        self.partitions = {law: groups_for(cells, law) for law in LAWS}
        self.body_ids = [i for i, size in enumerate(LENGTHS) for _ in range(size)]
        for late, literal in zip((False, True), self.regions.values()):
            region = Score(regional_cells(cells, late))
            assert (literal.n17, literal.n34, len(literal.pairs)) == (
                region.edges[17], region.edges[34], region.total)

    def score_packet(self, packet, seed, references_file, *, all_literal=False, raw_file=None,
                     check_margins=True):
        content = bytes(flatten(packet))
        observed = self.score.counts(content)
        assert observed == self.literal.counts(content)
        result = {"observed": observed, "total_eligible": sum(map(len, self.cells)), "call": None}
        if not self.score.usable:
            return dict(result, unknown="degenerate pooled pair support")
        observed_stats = clock_statistics(observed)
        exact = fraction_stats(observed)
        assert tuple(Fraction(*value) for value in observed_stats) == exact
        references = {}
        for law_index, law in enumerate(LAWS):
            rng = random.Random(f"{seed}|null|{law}")
            try:
                draws, attempts = native_null.batch(content, self.body_ids, self.partitions[law], REFERENCES, rng)
            except TimeoutError as error:
                return dict(result, unknown=str(error))
            audit = ShuffleAudit(self.cells, content, law)
            saved_counts = []
            seen = set()
            seen_stats = set()
            rank = 1
            literal_replays = 0
            for index, drawn in enumerate(draws):
                counts = self.score.counts(drawn)
                if check_margins or all_literal or index in LITERAL_SAMPLE:
                    audit.check(drawn)
                if all_literal or index in LITERAL_SAMPLE:
                    assert counts == self.literal.counts(drawn)
                    literal_replays += 1
                if law == "harmonic":
                    assert counts[17] == observed[17]
                stat = clock_statistics(counts)[law_index]
                rank += at_least(stat, observed_stats[law_index])
                saved_counts.append(counts)
                seen.add(sha256(drawn).digest())
                seen_stats.add(Fraction(*stat))
                if raw_file is not None:
                    raw_file.write(drawn)
            assert len(saved_counts) == REFERENCES
            assert rank == exact_rank(saved_counts, observed, law_index)
            write_row(references_file, {"seed": seed, "law": law, "counts": saved_counts,
                                        "observed": observed, "rank": rank})
            references[law] = {"rank": rank, "unique_patterns": len(seen), "unique_statistics": len(seen_stats),
                               "attempts": attempts, "literal_replays": literal_replays,
                               "margin_replays": REFERENCES if check_margins or all_literal else len(LITERAL_SAMPLE)}
        phase = references["uniform"]["rank"] <= RANK_CUTOFF
        harmonic = references["harmonic"]["rank"] <= RANK_CUTOFF
        regional = {name: literal.counts(content) for name, literal in self.regions.items()}
        return dict(result, call=(34 if harmonic else 17) if phase else None, references=references,
                    regional_counts=regional, max_excess=float(exact[0]), harmonic=float(exact[1]))


def enumerate_opportunities(cells):
    return {
        "body_eligible": list(map(len, cells)),
        "train": sum(len(cells[b]) for b in TRAIN),
        "holdout": sum(len(cells[b]) for b in TEST),
        "pairs": {name: {"all": len(groups.pairs), "same17": groups.n17, "same34": groups.n34,
                         "17_only": groups.n17 - groups.n34}
                  for name, subset in (("pooled", cells), ("early", regional_cells(cells, False)),
                                       ("late", regional_cells(cells, True)))
                  for groups in (LiteralPairs(subset),)},
    }


def summarize(joined, case_count):
    summary = {}
    for alias in ALIASES:
        summary[alias] = {}
        for width in GUARDS:
            report = {}
            for arm in ARMS:
                cases = [row["tests"][str(width)] for row in joined if row["alias"] == alias and row["arm"] == arm]
                outcomes = Counter(case["call"] for case in cases)
                unknown = sum("unknown" in case for case in cases)
                passes = outcomes[EXPECTED[arm]] >= 24 if arm in EXPECTED else outcomes[None] >= 30
                report[arm] = {"calls_17_34_abstain": [outcomes[key] for key in (17, 34, None)],
                               "unknown": unknown, "passes": len(cases) == case_count and not unknown and passes}
            summary[alias][width] = {"arms": report, "qualifies": all(x["passes"] for x in report.values())}
    return summary


def stage_files(prefix):
    return {key: BULK / f"{prefix}_{key}.jsonl" for key in
            ("packets", "truth", "predictions", "integer_references")}


def generate_cases(stem, paths, base_runs, edges, masks, **settings):
    keys, support = generate(base_runs, edges, **settings)
    receipts = []
    with paths["packets"].open("x") as packets_file, paths["truth"].open("x") as truth_file:
        for alias, index, layout, donor, packets, attempts, edit in keys:
            protected = coverage(layout, masks, edit)
            check_plant(layout, donor, edit, packets, masks, protected, alias, positions(base_runs))
            width, anchor, receiver, left_edge, right_edge, _ = layout
            order = list(ARMS)
            random.Random(f"{stem}{alias}|{index}|order").shuffle(order)
            for arm in order:
                case = sha256(f"{stem}{alias}|{index}|{arm}".encode()).hexdigest()[:20]
                write_row(packets_file, {"case": case, "packet": packets[arm]})
                write_row(truth_file, {"case": case, "alias": alias, "index": index, "arm": arm})
            receipts.append({"alias": alias, "index": index, "width": width,
                             "anchor": asdict(anchor), "receiver": asdict(receiver),
                             "nominated_atlas_edges": [asdict(left_edge), asdict(right_edge)],
                             "source": asdict(donor.source), "raw_offset": donor.registration.raw_offset,
                             "edit": edit, "attempts": attempts, "coverage": protected})
    return receipts, support


def blind_scores(stem, paths, comparisons, *, audit_every_draw=True):
    count = 0
    with paths["predictions"].open("x") as out, paths["integer_references"].open("x") as refs:
        for row in rows(paths["packets"]):
            tests = {}
            for width, comparison in comparisons.items():
                tests[width] = comparison.score_packet(row["packet"], f"{stem}{row['case']}|guard{width}", refs,
                                                       check_margins=audit_every_draw)
            write_row(out, {"case": row["case"], "tests": tests})
            count += 1
            if count % 32 == 0:
                print(f"Completed {count} matched-arm comparisons on {len(comparisons)} masks", flush=True)
    return count


def join_truth(paths, seal):
    assert all(digest(path) == seal["files_sha256"][name] for name, path in paths.items())
    truth = {row["case"]: row for row in rows(paths["truth"])}
    joined = [dict(row, **truth[row["case"]]) for row in rows(paths["predictions"])]
    assert len(joined) == len(truth) == seal["packets_scored"]
    return joined


def calibrate():
    start, clock = utc(), perf_counter()
    write(OUT / "freeze.json", {"utc": start, **frozen_inputs(), "draws_per_law_and_mask": REFERENCES,
                               "rank_cutoff": RANK_CUTOFF})
    compiler = build_kernel()
    base, edges, masks = geometry()
    masks_receipt = masks_from_physical_indices(base, masks)
    controls = {"latent_law": tiny_law(), "native_uniformity": native_null.replay_native()}
    opportunities = {width: enumerate_opportunities(cells) for width, cells in masks.items()}
    paths = stage_files("main")
    layout_receipts, menu = generate_cases(PREFIX, paths, base, edges, masks)
    writer_hashes = {name: digest(paths[name]) for name in ("packets", "truth")}
    write(OUT / "layouts.json", {"utc": utc(), "rows": layout_receipts, "menu": menu})
    comparisons = {width: Compare(cells) for width, cells in masks.items()}
    complete = blind_scores(PREFIX, paths, comparisons)
    seal = {"utc": utc(), "packets_scored": complete,
            "files_sha256": {name: digest(path) for name, path in paths.items()},
            "files_bytes": {name: path.stat().st_size for name, path in paths.items()}}
    assert all(seal["files_sha256"][name] == digest_value for name, digest_value in writer_hashes.items())
    write(OUT / "synthetic_seal.json", seal)
    joined = join_truth(paths, seal)
    summary = summarize(joined, LAYOUTS)
    qualifies = all(summary[alias][8]["qualifies"] for alias in ALIASES)
    write(OUT / "synthetic.json", {"utc_start": start, "utc_end": utc(), "seconds": perf_counter() - clock,
                                 "compiler": compiler, "controls": controls, "geometry_audit": masks_receipt,
                                 "opportunities": opportunities, "qualifies": qualifies, "summary": summary,
                                 "rows": joined})
    print(json.dumps({"qualifies": qualifies, "summary": summary, "opportunities": opportunities}, indent=2))


def grade_eyes(results, qualifies):
    if not qualifies or any("unknown" in case for case in results.values()):
        return "UNCLEAR"
    declaration = results[8]["call"]
    if declaration is None or results[4]["call"] != declaration:
        return "NOTHING"
    regional = [ratio(counts[declaration]) for counts in results[8]["regional_counts"].values()]
    if None in regional:
        return "UNCLEAR"
    return "SIGNAL" if all(value[0] > 0 for value in regional) else "NOTHING"


def open_eyes():
    start, clock = utc(), perf_counter()
    freeze = json.loads((OUT / "freeze.json").read_text())
    assert all(freeze[key] == value for key, value in frozen_inputs().items())
    prediction = json.loads((OUT / "synthetic.json").read_text())
    assert len(prediction["rows"]) == len(ALIASES) * len(ARMS) * LAYOUTS
    seal_path = OUT / "synthetic_seal.json"
    assert digest(stage_files("main")["predictions"]) == json.loads(seal_path.read_text())["files_sha256"]["predictions"]
    assert digest(native_null.LIBRARY) == prediction["compiler"]["library_sha256"]
    base, _, masks = geometry()
    write(OUT / "eye_access.json", {"utc": start, "qualifies": prediction["qualifies"],
                                  "pre_eye_synthetic_seal_sha256": digest(seal_path)})
    packet, physical = eye_packet(base, *EYES)
    masks_from_physical_indices(base, masks)
    results = {}
    int_receipt = BULK / "eye_integer_references.jsonl"
    raw_receipt = BULK / "eye_shuffled_packets.bin"
    with int_receipt.open("x") as refs, raw_receipt.open("xb") as raw:
        for width, cells in masks.items():
            comparison = Compare(cells)
            results[width] = comparison.score_packet(packet, f"{PREFIX}Eye|guard{width}", refs,
                                                     all_literal=True, raw_file=raw)
    verdict = grade_eyes(results, prediction["qualifies"])
    write(OUT / "eye.json", {"utc_start": start, "utc_end": utc(), "seconds": perf_counter() - clock,
                           "verdict": verdict, "source_sha256": {path.name: digest(path) for path in EYES},
                           "physical_replay": physical, "tests": results,
                           "bulk": {path.name: {"sha256": digest(path), "bytes": path.stat().st_size}
                                    for path in (int_receipt, raw_receipt)}})
    print(json.dumps({"verdict": verdict, "tests": results}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("calibrate", "eye"))
    {"calibrate": calibrate, "eye": open_eyes}[parser.parse_args().stage]()
