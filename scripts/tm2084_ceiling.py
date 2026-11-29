"""Expose tm2077-v1's unchanged search to a single pair of supplied sites."""

from pathlib import Path


def instrument(source):
    replacements = [
        ("bool exact = false, searching = false;",
         "bool exact = false, searching = false;\n    int supplied_space = -1;"),
        ("            if (path.counts[oriented.sites[1]] < 20 ||",
         """            if ((supplied_space >= 0 && oriented.sites[0] != supplied_space) ||
                path.counts[oriented.sites[1]] < 20 ||"""),
        ("    void run(const std::optional<std::pair<int, Move>>& single) {\n        screen();",
         """    void run(const std::optional<std::pair<int, Move>>& single,
             std::optional<std::array<int, 2>> supplied = {}) {
        screen();
        if (supplied) {
            supplied_space = (*supplied)[0];
            auto sites = *supplied;
            std::sort(sites.begin(), sites.end());
            active_pairs.clear();
            for (int i = 0; i < static_cast<int>(pairs.size()); ++i)
                if (pairs[i].sites == sites) active_pairs.push_back(i);
            if (active_pairs.size() != 1)
                throw std::runtime_error("supplied pair failed opening screen");
        }"""),
        ("(mode < 1 || mode > 4)", "(mode < 1 || mode > 5)"),
        ("        // Retain the archived size-16 entry path", """        if (mode == 5) {
            std::array<int, 2> supplied{};
            for (int& p : supplied) std::cin >> p;
            if (!std::cin || supplied[0] == supplied[1] ||
                std::any_of(supplied.begin(), supplied.end(), [](int p) { return p < 0 || p >= N; }))
                throw std::runtime_error("supplied mover sites");
            std::cout << "search supplied sites\\ntwo-mover\\n";
            reader.run({}, supplied);
            return 0;
        }

        // Retain the archived size-16 entry path"""),
    ]
    for old, new in replacements:
        if source.count(old) != 1:
            raise ValueError(f"Expected one archived source anchor: {old}")
        source = source.replace(old, new)
    return source


def build_source(archived: Path, target: Path):
    target.write_text(instrument(archived.read_text()))
