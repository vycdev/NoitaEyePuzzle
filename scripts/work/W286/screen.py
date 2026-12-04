"""Run the frozen W286 comparison and serialize independently replayable evidence."""

import argparse
import json
import math
import os
import subprocess
from time import monotonic

from reset_graph import Fold, GENERATED, LAWS, RECIPES, RESULTS, Unfolded, catalogue_inputs
from reset_graph import eye_inputs, match_fold, reset_groups, trie_from_csv
from replay_reset import eye_proof, replay_witness
from control_reset import exact_controls, modified_controls
from graph import CSV_NAMES, RESULTS as ARCHIVE, eye_graph, replay_eye
from lift import compare_to_original_paths
from run import screen, total_cpu
import native

native.BINARY = GENERATED / "w286_color"
ARM_SECONDS = 270
CATALOGUE_SECONDS = 600
SEEDS = {"common": 28601, "side": 28602}


def build_solver():
    GENERATED.mkdir(parents=True, exist_ok=True)
    subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", str(native.SOURCE),
                    "-o", str(native.BINARY)], check=True,
                   env={**os.environ, "TMPDIR": str(GENERATED)})


def save(name, value):
    encoded = json.dumps(value, separators=(",", ":"), allow_nan=False) + "\n"
    assert len(encoded.encode()) < 2 ** 20
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / name).write_text(encoded, encoding="utf-8")


def run_controls():
    wall, cpu = monotonic(), total_cpu()
    build_solver()
    data = {"full_four_card_oracle": exact_controls(), "paired_one_glyph": modified_controls()}
    data.update({"seconds": monotonic() - wall, "cpu_seconds": total_cpu() - cpu})
    save("controls.json", data)
    print(data["full_four_card_oracle"], flush=True)


def csv_groups(law):
    return {"common": (0,) * len(CSV_NAMES),
            "side": tuple(int(name.startswith("west")) for name in CSV_NAMES),
            "independent": tuple(range(len(CSV_NAMES)))}[law]


def replay_archived(name, framed, csv, graph, fold, raw):
    original, words, rows, prior_fold, trie, prior_map, prior_meta = eye_graph(framed, csv, RECIPES[name])
    archive = json.loads((ARCHIVE / f"{name}.json").read_text(encoding="utf-8"))
    assert archive["status"] == "SAT"
    given = archive["witnesses"]["full"]
    assert len(given) == len(original.vertices)
    stored = dict(zip(original.vertices, given))
    edges, paths = replay_eye(original, stored, trie, prior_map)
    assert paths == compare_to_original_paths(original, stored, trie, prior_map, words, rows)
    assert paths == prior_meta["original_edges"] == len(raw.arcs)

    equivalence = {graph.top: original.top}
    for (_, _, target), ref, old in zip(raw.arcs, raw.refs, prior_fold.edges):
        assert ref == old.ref
        assert equivalence.setdefault(fold.root(target), prior_fold.root(old.target)) == prior_fold.root(old.target)
    assert len(equivalence) == len(set(equivalence.values())) == len(graph.vertices) == len(original.vertices)
    assert {(equivalence[a], label, equivalence[b]) for a, label, b in graph.edges} == set(original.edges)
    assert tuple(equivalence[v] for v in graph.glyphs) == original.glyphs
    colors = {vertex: stored[previous] for vertex, previous in equivalence.items()}
    return colors, {"archive_folded_edges": edges, "archive_original_edges": paths}


def run_catalogue(name):
    wall, cpu = monotonic(), total_cpu()
    control = json.loads((RESULTS / "controls.json").read_text(encoding="utf-8"))
    assert all(record["queries"] == 11968 for record in control["full_four_card_oracle"]["arms"].values())
    assert control["paired_one_glyph"]["common_one_change"]["corruptions_rejected"] == 3
    framed, csv = eye_inputs()
    words, alt_words, origins, alt_patterns, stats = catalogue_inputs(framed, csv, name)
    rows = tuple(row[1:] for row in framed)
    alt_rows = tuple(row[1:] for row in csv)
    arms = {}
    for law in LAWS:
        start = total_cpu()
        groups = reset_groups(law, len(words))
        assert groups == csv_groups(law)
        raw = Unfolded(words, rows, groups)
        fold = Fold(raw)
        trie = trie_from_csv(alt_words, alt_rows, csv_groups(law))
        graph, crosswalk = match_fold(raw, fold, trie)
        arm = {"reset_groups": groups, "original_edges": len(raw.arcs), "folded_vertices": len(crosswalk),
               "folded_positive_edges": len(fold.edges), "rebuild_rounds": trie.rounds,
               "merged_glyph_pairs": len(fold.collisions)}
        if fold.collisions:
            assert law != "independent", "archived independent feasibility disagrees with fold"
            arm["status"] = "COLLISION"
            arm["proof"] = eye_proof(fold.proof(), alt_rows, groups, csv, alt_patterns, origins)
        else:
            if law == "independent":
                colors, arm["archive"] = replay_archived(name, framed, csv, graph, fold, raw)
            else:
                allowance = min(ARM_SECONDS, math.floor(CATALOGUE_SECONDS - (total_cpu() - cpu) - 25))
                seconds = max(0, allowance - 2)
                colors, arm["coupled"] = screen(graph, 83, seconds, 216, SEEDS[law],
                                                hard_limit=max(1, allowance))
            arm["status"] = "UNKNOWN" if colors is None else "SAT"
            if colors is not None:
                arm["replay"] = replay_witness(graph, colors, trie, crosswalk, alt_words, alt_rows, groups, 83)
                if law != "independent":
                    arm["witness"] = [colors[v] for v in graph.vertices]
        arm["cpu_seconds"] = total_cpu() - start
        arms[law] = arm
        print(name, law, arm["status"], arm["merged_glyph_pairs"], arm["cpu_seconds"], flush=True)
    data = {"catalogue": name, "patterns": stats["patterns"], "instances": stats["instances"],
            "operation_classes": len(set().union(*words)), "observations": sum(map(len, rows)),
            "arms": arms, "seconds": monotonic() - wall, "cpu_seconds": total_cpu() - cpu}
    assert data["cpu_seconds"] < CATALOGUE_SECONDS
    save(f"{name}.json", data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", *RECIPES))
    stage = parser.parse_args().stage
    if stage == "controls":
        run_controls()
    else:
        run_catalogue(stage)


if __name__ == "__main__":
    main()
