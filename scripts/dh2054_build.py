"""Build step 2054 reader variants from the source frozen for step 2050."""

from pathlib import Path
import subprocess

from dh2050_build import FLAGS, build


def replace_once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new, 1)


def diagnostic(source):
    """Add a given-move entry point and split process CPU accounting."""
    prefix, search = source.split("class Search {", 1)
    search, suffix = search.split("}  // namespace\n", 1)
    search = search.replace("score(packet, ", "scored(")
    search = replace_once(search, "    int pick(int n)", """    double score_cpu = 0;

    Score scored(const Key& key, const Trace& path, int horizon, int language) {
        const double start = seconds(CLOCK_PROCESS_CPUTIME_ID);
        const auto result = score(packet, key, path, horizon, language);
        score_cpu += seconds(CLOCK_PROCESS_CPUTIME_ID) - start;
        return result;
    }

    int pick(int n)""")
    search = replace_once(search, "double start, double budget_, double deadline)",
                          "double start, double budget_, double deadline, int supplied_space = -1)")
    search = replace_once(search, "            if (holes.count && holes.expired()) break;",
                          "            if (supplied_space >= 0 && s != supplied_space) continue;\n"
                          "            if (holes.count && holes.expired()) break;")
    search = replace_once(search, """    void run(const Key& initial) {
        tick();""", """    void run(const Key& initial, bool given = false) {
        tick();
        if (given) {
            if (!spaces.empty()) exact_probe(initial, width(initial.push), UINT64_MAX);
            finish();
            return;
        }""")
    search = replace_once(search, "        if (exact.present && time_left(budget)) name_exact();",
                          "        finish();\n    }\n\n    void finish() {\n        tick();\n"
                          "        if (exact.present && time_left(budget)) name_exact();")
    search = replace_once(search, "        else if (covered.present) print(\"coverage\", covered);",
                          "        else if (covered.present) print(\"coverage\", covered);\n"
                          "        std::cerr << \"profile \" << std::setprecision(12) << score_cpu << '\\n';")
    search = replace_once(search, "    double score_cpu = 0;", "    double score_cpu = 0, overlap = 0;")
    search = replace_once(search, "        return holes.exact(key,", "        const bool found = holes.exact(key,")
    search = replace_once(search, "            const auto value = scored(witness, path, Cells, model);",
                          "            const double prior = score_cpu;\n"
                          "            const auto value = scored(witness, path, Cells, model);\n"
                          "            overlap += score_cpu - prior;")
    search = replace_once(search, "        });\n    }\n\n    void record",
                          "        });\n        return found;\n    }\n\n    void record")
    search = replace_once(search, "<< score_cpu << '\\n';", "<< score_cpu << ' ' << overlap << '\\n';")
    suffix = suffix.replace("if (mode == 1 &&", "if ((mode == 1 || mode == 2) &&")
    suffix = suffix.replace("mode != 0 && mode != 1)", "mode != 0 && mode != 1 && mode != 2)")
    suffix = replace_once(suffix, "            Search(packet, key, seed, start, budget, deadline).run(key);",
                          """            if (mode == 2) {
                int space = -1;
                Deck row;
                std::cin >> space;
                for (int& site : row) std::cin >> site;
                if (!std::cin || space < 0 || space >= N || !permutation(row) || !allowed(width(row)))
                    throw std::runtime_error("supplied move");
                key.readers[Space] = space;
                key.push = inverse(row);
                if (key.push[mod(space - 1)] == space) throw std::runtime_error("illegal supplied move");
                Search(packet, key, seed, start, budget, deadline, space).run(key, true);
            } else {
                Search(packet, key, seed, start, budget, deadline).run(key);
            }""")
    return prefix + "class Search {" + search + "}  // namespace\n" + suffix


def prefix_engine(source):
    """Stop each body after its shared prefix and the first space's next read."""
    source = source.replace("namespace dh2050", "namespace dh2054")
    source = replace_once(source, "int body, phase, glyph;", "int body, phase, glyph, column;")
    source = replace_once(source, "glyphs[bounds[b] + column]}", "glyphs[bounds[b] + column], column}")
    source = replace_once(source, "int depth = 0,", "int enforced = 0, depth = 0,")
    source = replace_once(source, "const Seen& forced = {})",
                          "const Seen& forced = {}, const std::array<int, Bodies>* shared_ = nullptr)")
    source = replace_once(source, "binding_cap(binding_cap_) {",
                          "binding_cap(binding_cap_), shared(shared_) {\n        first_space.fill(-1);")
    source = replace_once(source, "    uint64_t binding_cap;",
                          """    uint64_t binding_cap;
    const std::array<int, Bodies>* shared;
    std::array<int, Bodies> first_space;
    int finished = 0, enforced = 0;""")
    source = replace_once(source, "if (index == static_cast<int>(cells.size()))",
                          "if (index == static_cast<int>(cells.size()) || finished == Bodies)")
    source = replace_once(source, "            // Prune when newly required sites can no longer fit in any bank.",
                          """            const int b = cell.body;
            const bool first = shared && is_space && first_space[b] < 0;
            if (first) first_space[b] = cell.column;
            const bool done = shared && cell.column + 1 >= (*shared)[b] &&
                              first_space[b] >= 0 && cell.column > first_space[b];
            if (done) {
                ended[b] = true;
                ++finished;
            }
            stats.enforced = std::max(stats.enforced, ++enforced);
            // Prune when newly required sites can no longer fit in any bank.""")
    source = replace_once(source, "                            visit(index + 1, preference, visitor, expired);",
                          """                            visit(index + 1, preference, visitor, expired);
            --enforced;
            if (done) {
                ended[b] = false;
                --finished;
            }
            if (first) first_space[b] = -1;""")
    return source


def move_first(source):
    source = replace_once(source, '#include "dh2050_replay.hpp"',
                          '#include "dh2050_replay.hpp"\n#include "dh2054_prefix_replay.hpp"')
    source = replace_once(source, '#include "dh2050_search.hpp"',
                          '#include "dh2054_search.hpp"\n#include "dh2054_move.hpp"')
    source = replace_once(source, "    int bound = 0;\n};",
                          "    int bound = 0, prefix_quality = -1;\n};")
    source = replace_once(source, "    HoleSearch holes;",
                          """    HoleSearch holes;
    MoveScreen screen;
    std::array<int, MaxWidth + 1> best_prefix{};
    std::array<std::array<int, MaxWidth + 1>, N> starter_quality{};
    std::vector<std::array<Winner, MaxWidth + 1>> by_space;""")
    source = replace_once(source, "        : packet(packet_), holes(packet_, seed.reset, start + budget_, deadline),",
                          """        : packet(packet_), holes(packet_, seed.reset, start + budget_, deadline),
          screen(packet_, seed.reset), by_space(holes.count ? N : 0),""")
    source = replace_once(source, "        std::vector<std::pair<int, int>> order;",
                          "        best_prefix.fill(-1);\n        for (auto& row : starter_quality) row.fill(-1);\n"
                          "        std::vector<std::pair<int, int>> order;")
    source = replace_once(source, "        return holes.count ? holes.project(key, horizon) : trace(packet, key, horizon);",
                          """        if (!holes.count) return trace(packet, key, horizon);
        const int s = key.readers[Space];
        const auto& prefix = screen.check(key, forces[s], holes.preference[s], holes);
        auto path = holes.project(key, horizon, &prefix.hint);
        path.prefix_quality = prefix.rank;
        return path;""")
    source = replace_once(source, """        if (holes.count) {
            if (may_probe""", """        if (holes.count) {
            const int s = key.readers[Space];
            auto& seen = by_space[s][size];
            int& quality = starter_quality[s][size];
            if (path.prefix_quality > quality ||
                (path.prefix_quality == quality && better_coverage(value, seen))) {
                seen.save(key, value);
                quality = path.prefix_quality;
            }
            if (may_probe""")
    source = replace_once(source, "        move_row(key, flexible);\n        const int moves",
                          """        if (holes.count) {
            if (!screened_move(key, size, flexible)) return false;
        } else {
            move_row(key, flexible);
        }
        const int moves""")
    source = replace_once(source, "        Key result = initial;\n        result.readers[Space] = space;",
                          "        Key result = initial;\n        int attempts = 0;\n        result.readers[Space] = space;")
    source = replace_once(source, "        do {\n            result.push = identity();",
                          """        do {
            if (holes.count && (++attempts > 128 || holes.expired())) {
                result.advance = 0;
                return result;
            }
            result.push = identity();""")
    source = replace_once(source, """            images = support;
            do {
                std::shuffle(images.begin(), images.begin() + size, rng);""",
                          """            // With exactly these two slots the only derangement is forbidden.
            const auto pair_has = [&](int p) { return support[0] == p || support[1] == p; };
            if (size == 2 && pair_has(mod(space - 1)) && pair_has(space)) continue;
            images = support;
            int row_tries = 0;
            do {
                std::shuffle(images.begin(), images.begin() + size, rng);""")
    source = replace_once(source, """            } while (result.push[mod(space - 1)] == space ||
                     std::inner_product(support.begin(), support.begin() + size, images.begin(),
                                        0, std::plus<>(), std::equal_to<>()));""",
                          """            } while ((result.push[mod(space - 1)] == space ||
                       std::inner_product(support.begin(), support.begin() + size, images.begin(),
                                          0, std::plus<>(), std::equal_to<>())) && ++row_tries < 128);
            if (row_tries == 128) continue;""")
    source = replace_once(source, "            if (refit(result, search_trace(result, Cells), false)) return result;",
                          """            if (holes.count && prefix_rank(result) < 0) continue;
            if (refit(result, search_trace(result, Cells), false)) return result;""")
    source = replace_once(source, "    bool exact_probe(const Key& key, int size, uint64_t cap) {",
                          """    bool exact_probe(const Key& key, int size, uint64_t cap) {
        if (prefix_rank(key) < 0) return false;
        const int s = key.readers[Space];
        const auto& entry = screen.check(key, forces[s], holes.preference[s], holes);""")
    source = replace_once(source, "        });\n    }\n\n    void record",
                          "        }, &entry.hint);\n    }\n\n    void record")
    source = replace_once(source, "public:\n    Search(", '#include "dh2054_schedule.hpp"\n\npublic:\n    Search(')
    source = replace_once(source, "    void run(const Key& initial) {\n        tick();",
                          r"""    void run(const Key& initial) {
        tick();
        if (holes.count) {
            run_holes(initial);
            finish();
            std::cerr << "prefix " << screen.tests << ' ' << screen.hits << ' ' << screen.refuted
                      << ' ' << screen.limited << ' ' << screen.cpu << '\n';
            return;
        }""")
    source = replace_once(source, "        if (exact.present && time_left(budget)) name_exact();",
                          """        finish();
    }

    void finish() {
        if (exact.present && time_left(budget)) name_exact();""")
    return source


def build_successor(directory):
    here = Path(__file__).resolve().parent
    replay = prefix_engine((here / "dh2050_replay.hpp").read_text())
    (directory / "dh2054_prefix_replay.hpp").write_text(replay)
    search = (here / "dh2050_search.hpp").read_text()
    search = replace_once(search, "Trace project(const Key& key, int horizon)",
                          "Trace project(const Key& key, int horizon, const Deck* prefix = nullptr)")
    search = replace_once(search, "const auto& hint = preference[space];",
                          "const auto& hint = prefix ? *prefix : preference[space];")
    search = replace_once(search, "uint64_t cap, Visitor&& visitor)",
                          "uint64_t cap, Visitor&& visitor, const Deck* hint = nullptr)")
    search = replace_once(search, "search.run(preference[space],",
                          "search.run(hint ? *hint : preference[space],")
    (directory / "dh2054_search.hpp").write_text(search)
    compile_reader(directory, "dh2054-v1", move_first((directory / "dh2050_v1.cpp").read_text()))
    subprocess.run([*FLAGS, "-I", str(directory), str(here / "dh2054_toy.cpp"),
                    "-o", str(directory / "dh2054-toy")], check=True, timeout=60)


def compile_reader(directory, name, source):
    target = directory / (name + ".cpp")
    target.write_text(source)
    subprocess.run([*FLAGS, str(target), "-o", str(directory / name)], check=True, timeout=60)


if __name__ == "__main__":
    import sys

    target = Path(sys.argv[1]).resolve()
    if not (target / "dh2050_v1.cpp").exists():
        build(target)
    if sys.argv[2:] == ["successor"]:
        build_successor(target)
    else:
        compile_reader(target, "dh2054-diagnostic", diagnostic((target / "dh2050_v1.cpp").read_text()))
