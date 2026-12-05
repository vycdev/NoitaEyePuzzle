// Literal binary reachability, independent of the native sign-link census.
#include <array>
#include <cstddef>
#include <iostream>
#include <vector>

namespace {
using Glyph = unsigned int;
using Triple = std::array<Glyph, 3>;
using Tape = std::vector<Triple>;
using Panels = std::vector<std::vector<Tape>>;

bool feasible(const Tape& tape, const std::vector<bool>& membership) {
    unsigned int continuous = 3;
    unsigned int reset_used = 0;
    for (std::size_t i = 0; i < tape.size(); ++i) {
        if (i != 0 && continuous != 0) {
            reset_used = 3;
        }
        const auto& triple = tape[i];
        const int count = membership[triple[0]] + membership[triple[1]] + membership[triple[2]];
        if (count == 0) {
            continuous = (continuous << 1) & 3;
            reset_used = (reset_used << 1) & 3;
        } else if (count == 2) {
            continuous >>= 1;
            reset_used >>= 1;
        } else if (count == 3) {
            return false;
        }
        if ((continuous | reset_used) == 0) {
            return false;
        }
    }
    return true;
}

void report(const Panels& panels, const std::vector<bool>& chart,
            const std::array<Glyph, 3>& flips, std::size_t distance, unsigned int& visited) {
    ++visited;
    std::array<unsigned int, 32> masks{};
    for (std::size_t i = 0; i < panels.size(); ++i) {
        for (std::size_t phase = 0; phase < panels[i].size(); ++phase) {
            if (feasible(panels[i][phase], chart)) {
                masks[i] |= 1U << phase;
            }
        }
        if (masks[i] == 0) {
            return;
        }
    }
    std::cout << "S " << distance;
    for (std::size_t i = 0; i < distance; ++i) {
        std::cout << ' ' << flips[i];
    }
    for (std::size_t i = 0; i < panels.size(); ++i) {
        std::cout << ' ' << masks[i];
    }
    std::cout << '\n';
}

void explore(const Panels& panels, const std::vector<Glyph>& movable, std::vector<bool>& chart,
             std::array<Glyph, 3>& flips, std::size_t next, std::size_t depth, std::size_t distance,
             unsigned int& visited) {
    if (depth == distance) {
        report(panels, chart, flips, distance, visited);
        return;
    }
    for (auto i = next; i + distance - depth <= movable.size(); ++i) {
        const auto glyph = movable[i];
        flips[depth] = glyph;
        chart[glyph].flip();
        explore(panels, movable, chart, flips, i + 1, depth + 1, distance, visited);
        chart[glyph].flip();
    }
}
} // namespace

int main() {
    unsigned int inventory, panel_count, anchor, centers;
    if (!(std::cin >> inventory >> panel_count >> anchor >> centers) || anchor >= inventory || panel_count > 32) {
        return 2;
    }
    Panels panels(panel_count);
    for (auto& panel : panels) {
        std::size_t phases;
        if (!(std::cin >> phases) || phases == 0 || phases > 3) {
            return 3;
        }
        panel.resize(phases);
        for (auto& tape : panel) {
            std::size_t length;
            if (!(std::cin >> length)) {
                return 4;
            }
            tape.resize(length);
            for (auto& triple : tape) {
                for (auto& glyph : triple) {
                    if (!(std::cin >> glyph) || glyph >= inventory) {
                        return 4;
                    }
                }
            }
        }
    }
    std::vector<Glyph> movable;
    for (Glyph glyph = 0; glyph < inventory; ++glyph) {
        if (glyph != anchor) {
            movable.push_back(glyph);
        }
    }
    for (unsigned int i = 0; i < centers; ++i) {
        std::vector<bool> chart(inventory, false);
        std::size_t size;
        if (!(std::cin >> size) || size > inventory) {
            return 5;
        }
        for (std::size_t j = 0; j < size; ++j) {
            Glyph glyph;
            if (!(std::cin >> glyph) || glyph >= inventory || chart[glyph]) {
                return 5;
            }
            chart[glyph] = true;
        }
        if (!chart[anchor]) {
            return 6;
        }
        std::array<Glyph, 3> flips{};
        unsigned int visited = 0;
        for (std::size_t distance = 0; distance <= 3; ++distance) {
            explore(panels, movable, chart, flips, 0, 0, distance, visited);
        }
        std::cout << "N " << visited << '\n';
    }
}
