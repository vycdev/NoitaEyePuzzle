"""Generate a supplied-move entry point around the pinned deck-hole reader."""

from pathlib import Path
import subprocess

from dh2050_build import FLAGS

HERE = Path(__file__).resolve().parent


def build_supplied(directory):
    text = (directory / "dh2050_v1.cpp").read_text()
    edits = {
        '#include "dh2050_search.hpp"': (
            '#include "dh2050_search.hpp"\n#include "ew2057_probe.hpp"'),
        '    void run(const Key& initial) {': (
            '#include "ew2057_reader.hpp"\n\n    void run(const Key& initial) {'),
        'double start, double budget_, double deadline)': (
            'double start, double budget_, double deadline, bool supplied = false)'),
        '        std::vector<std::pair<int, int>> order;': (
            '        if (supplied) return;\n        std::vector<std::pair<int, int>> order;'),
        'if (mode == 1 && glyph == -1)': 'if (mode >= 1 && glyph == -1)',
        '(mode != -1 && mode != 0 && mode != 1)': '(mode < -1 || mode > 2)',
        '        if (mode >= 0) {': """        if (mode == 2) {
            Deck row;
            double rank_cpu = 0;
            std::cin >> key.readers[Space] >> rank_cpu;
            for (int& p : row) std::cin >> p;
            if (!std::cin || !permutation(row) || !(budget > 0) || !(rank_cpu >= 0))
                throw std::runtime_error("supplied move packet");
            key.push = inverse(row);
            packet.read_model(argv[2], 1);
            Search(packet, key, seed, start, budget, deadline, true).run_supplied(key, rank_cpu);
        } else if (mode >= 0) {""",
    }
    for old, new in edits.items():
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    source = directory / "ew2057_reader.cpp"
    source.write_text("#include <limits>\n" + text)
    binary = directory / "ew2057-reader"
    toy = directory / "ew2057-toy"
    for src, target in ((source, binary), (HERE / "ew2057_toy.cpp", toy)):
        subprocess.run([*FLAGS, str(src), "-o", str(target)], check=True, timeout=60)
    return source, binary, toy
