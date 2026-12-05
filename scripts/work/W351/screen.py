"""Run and store the six repaired split-start screens."""

import argparse
from itertools import combinations
import json
from time import monotonic, process_time
import resource

from split_start import ROOT, decide, overlap
from reset_graph import RECIPES, TARGET, action_words, build_graph, catalogue, eye_inputs
from reset_graph import independent_catalogue, replay_incidence

RESULTS = ROOT / "results/work/W351"
CPU_SECONDS = 500


def save(name, value):
    encoded = json.dumps(value, separators=(",", ":"), allow_nan=False) + "\n"
    assert len(encoded.encode()) < 2 ** 20
    (RESULTS / f"{name}.json").write_text(encoded, encoding="utf-8")


def graph_inputs(name, scope):
    framed, csv = eye_inputs()
    patterns, stats = catalogue(framed, RECIPES[name])
    other_patterns, _, _ = independent_catalogue(csv, RECIPES[name])
    assert patterns == other_patterns
    primary = build_graph(framed, patterns, scope, TARGET, False)
    incidence = replay_incidence(csv, other_patterns, scope, TARGET, False)
    assert primary.labels == incidence.labels and primary.components[TARGET] == (TARGET,)
    assert all(TARGET not in column for column in incidence.columns.values())
    independent_edges = {pair for cells in incidence.columns.values()
                         for pair in combinations(sorted(cells), 2)}
    assert set(primary.edges) == independent_edges
    assert all(sources == incidence.origins(*cells) for cells, sources in primary.edges.items())
    words, other_words = action_words(framed, primary.labels), action_words(csv, incidence.labels)
    rows, other_rows = tuple(row[1:] for row in framed), tuple(row[1:] for row in csv)
    assert words == other_words and len(rows) == 9
    assert sum(map(len, rows)) == 1027 and sum(map(len, framed)) == 1036
    topology = overlap(rows)
    return words, rows, other_words, other_rows, {
        "framed_values": sum(map(len, framed)), "observations": sum(map(len, rows)),
        "patterns": stats["patterns"], "instances": stats["instances"],
        "direct_links": len(primary.edges),
        "incidences": sum(map(len, primary.edges.values())),
        "unlinked_cell": TARGET, "overlap": topology,
    }


def run(name, scope):
    cpu_start, wall_start = process_time(), monotonic()
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_SECONDS, CPU_SECONDS))
    words, rows, other_words, other_rows, graph = graph_inputs(name, scope)
    result = decide(words, rows, other_words, other_rows, 83, cpu_start + CPU_SECONDS - 10,
                    graph["overlap"])
    data = {"catalogue": name, "scope": scope, "cpu_limit": CPU_SECONDS, **graph, **result,
            "cpu_seconds": process_time() - cpu_start, "wall_seconds": monotonic() - wall_start}
    save(f"{name}_{scope}", data)
    print(name, scope, {key: data.get(key) for key in ("status", "difference_rank", "cpu_seconds")},
          [(domain, data[domain]["forced_pairs"]) for domain in ("field", "integers") if domain in data])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", *RECIPES))
    parser.add_argument("scope", nargs="?", choices=("all", "anchor"))
    args = parser.parse_args()
    if args.stage == "controls":
        from qualify_split import controls

        cpu_start, wall_start = process_time(), monotonic()
        result = controls()
        result.update(cpu_seconds=process_time() - cpu_start, wall_seconds=monotonic() - wall_start)
        save("controls", result)
        print({p: {k: v for k, v in data.items() if k != "examples"}
               for p, data in result["physical_oracles"].items()}, result["cpu_seconds"])
    else:
        assert args.scope is not None
        run(args.stage, args.scope)


if __name__ == "__main__":
    main()
