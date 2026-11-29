// Compact each puzzle body independently, leaving clocks and reset points intact.
#pragma once

#include <algorithm>
#include <vector>

namespace hd2069 {

struct Prefix {
    std::vector<int> bounds{0};
    std::vector<int> glyphs;

    Prefix(const int* borders, const int* text, int bodies, int horizon) {
        for (int b = 0; b < bodies; ++b) {
            const int end = borders[b] + std::min(horizon, borders[b + 1] - borders[b]);
            glyphs.insert(glyphs.end(), text + borders[b], text + end);
            bounds.push_back(static_cast<int>(glyphs.size()));
        }
    }
};

}  // namespace hd2069
