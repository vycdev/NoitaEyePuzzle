"""Extend W375's checked long-bank join with required short-cycle origin rows."""

from pathlib import Path


# The archived long-bank generator and its independent verifier are compiled as is.
# Only this generated copy of the joint match has an extended row array and parity rows.
PATCHES = (
    ('#include "../W315/matching.hpp"', '#include "matching396.hpp"'),
    ('bool audit, double seconds, int* solution)',
     'bool audit, double seconds, int* solution, int singles, const Word* ticks_short)'),
    ('assignment(solution) {}', '''assignment(solution), singles(singles), origin_count(p + q + 2 * singles) {
        for (int label = 0; label < labels; ++label) {
            if (ticks_short[label] == 1) even |= bit(label);
            if (ticks_short[label] == 2) odd |= bit(label);
        }
    }'''),
    ('if (width(pool) < p + q) {', '''if (width(pool) < p + q || width(pool | even) < p + q + singles
            || width(pool | odd) < p + q + singles || width(pool | even | odd) < origin_count) {'''),
    ('Graph graph{};\n        for (std::size_t i', '''Graph graph{};
        for (int site = 0; site < singles; ++site) {
            graph[p + q + 2 * site] = even;
            graph[p + q + 2 * site + 1] = odd;
        }
        for (std::size_t i'''),
    ('breadth_match(graph, p + q, labels, assignment)', 'breadth_match(graph, origin_count, labels, assignment)'),
    ('capacity_failure(graph, p + q)', 'capacity_failure(graph, origin_count)'),
    ('match.repair(graph, p + q)', 'match.repair(graph, origin_count)'),
    ('std::copy_n(match.slot.begin(), p + q, assignment)',
     'std::copy_n(match.slot.begin(), origin_count, assignment)'),
    ('    int* assignment;\n};', '''    int* assignment;
    int singles;
    int origin_count;
    Mask even = 0;
    Mask odd = 0;
};'''),
    ('extern "C" int join_banks(', 'extern "C" int join_banks_with_short('),
    ('std::uint64_t* stats, int* assignment) {',
     'std::uint64_t* stats, int* assignment, int singles, const std::uint64_t* ticks_short) {'),
    ('|| p + q > labels || labels > w315::max_labels || seconds <= 0)',
     '|| singles < 0 || p + q + 2 * singles > labels || labels > w315::max_labels || seconds <= 0)'),
    ('audit != 0, seconds, assignment);', 'audit != 0, seconds, assignment, singles, ticks_short);'),
)


def render(work: Path, bulk: Path) -> Path:
    header = (work / "W315/matching.hpp").read_text()
    assert header.count("max_rows = 72") == 1
    (bulk / "matching396.hpp").write_text(header.replace("max_rows = 72", "max_rows = 82"))
    join = (work / "W375/join.cpp").read_text()
    for before, after in PATCHES:
        assert join.count(before) == 1, before
        join = join.replace(before, after)
    generated = bulk / "join396.cpp"
    generated.write_text(join)
    return generated
