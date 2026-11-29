"""Build the refutation race around the archived completion and naming code."""

from pathlib import Path


def instrument(source):
    replacements = [
        ("struct Candidate {", """struct Probe {
    Hypothesis hypothesis;
    int depth = -1;
};

struct Candidate {"""),
        ("    bool exact = false, searching = false;", """    bool exact = false, searching = false, racing = false;
    double slice_end = 1.e100;
    uint64_t race_seed = 0;
    std::array<bool, N> race_rank{};
    std::array<int, N> race_scores{};
    std::vector<std::array<Probe, 2>> probes;"""),
        ("&& awake < deadline;", "&& awake < deadline && elapsed < slice_end;"),
        ("        Candidate& incumbent = pair_best[pair_index];",
         """        if (racing)
            observe_prefix(pair_index, h, prefix(h, pairs[pair_index], path, FullHorizon), FullHorizon);
        Candidate& incumbent = pair_best[pair_index];"""),
        ("            if (path.counts[oriented.sites[1]] < 20 ||",
         """            if ((racing && !race_rank[oriented.sites[1]]) ||
                path.counts[oriented.sites[1]] < 20 ||"""),
        ("                !physical_replay(oriented, path))",
         """                !physical_replay(oriented, path) ||
                (racing && !both_moves_matter(oriented, path)))"""),
        ("        const auto pre = prefix(h, pair, path, horizon);",
         """        const auto pre = prefix(h, pair, path, horizon);
        if (racing) observe_prefix(pair_index, h, pre, horizon);"""),
        ("                const auto next = prefix(trial, pair, trial_path, horizon);",
         """                const auto next = prefix(trial, pair, trial_path, horizon);
                if (racing) observe_prefix(pair_index, trial, next, horizon);"""),
        ("        if (exact) name();\n        tick();\n        if (best.present)",
         """        if (exact) name();
        finish_search();
    }

private:
    void finish_search() {
        tick();
        if (best.present)"""),
        ("    }\n};\n}  // namespace", '    }\n#include "tm2084_race.inc"\n};\n}  // namespace'),
    ]
    for old, new in replacements:
        if source.count(old) != 1:
            raise ValueError(f"Expected one archived source anchor: {old}")
        source = source.replace(old, new)
    begin = source.index("        // Retain the archived size-16 entry path")
    end = source.index("    } catch (const std::exception& e)", begin)
    return source[:begin] + (
        '        std::cout << "search refutation race\\ntwo-mover\\n";\n'
        '        reader.race(seed);\n'
    ) + source[end:]


def build_source(archived: Path, target: Path):
    target.write_text(instrument(archived.read_text()))
