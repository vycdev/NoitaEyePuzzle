"""Instrument a digest-checked copy of cd1917-v1 without altering its search rules."""

from pathlib import Path

from cd1917_intake import pin, read

ROOT = Path(__file__).resolve().parents[1]
FREEZE = ROOT / "results/clampdfs_1917_20261127/cd1917_FREEZE.json"
SOURCE = ROOT / "scripts/cd1917_search.cpp"
WORK = ROOT / "generated/posinfer_1920"


def main():
    expected, *_ = read(FREEZE)["sources"]
    assert pin(SOURCE) == expected
    source = SOURCE.read_text()
    instruments = (
        ("namespace {\nconstexpr int MaxCards",
         "namespace {\n"
         "uint64_t pi_node_limit = 0;\n"
         "uint64_t pi_trace_rows = 0;\n"
         "uint64_t pi_failed_corridors = 0;\n"
         "constexpr int MaxCards"),
        ("private:\n    std::ostream& keys;", "private:\n    friend class PositionSearch;\n    std::ostream& keys;"),
        ("    bool stop() {\n", "    bool stop() {\n"
         "        if (pi_node_limit && nodes >= pi_node_limit) capped = true;\n"),
        ("        for (auto& route : routes) if (!corridor(route)) invalid = true;",
         "        for (auto& route : routes) if (!corridor(route)) {\n"
         "            for (int row : route.actions) pi_failed_corridors |= uint64_t{1} << row;\n"
         "            invalid = true;\n        }"),
        ("            Row& row = rows[x];\n            const int source = row.pull[pos];",
         "            pi_trace_rows |= uint64_t{1} << x;\n"
         "            Row& row = rows[x];\n            const int source = row.pull[pos];"),
    )
    for old, new in instruments:
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    (WORK / "pi1920_inner.inc").write_text(source)


if __name__ == "__main__":
    main()
