// Count disagreements between supplied copy-window cells during forced replay.
#pragma once

#include <algorithm>
#include <cstdint>
#include <istream>
#include <stdexcept>
#include <utility>
#include <vector>

namespace tq2094 {

using Pair = std::pair<int, int>;

inline std::vector<Pair> read_pairs(std::istream& source, int cells, int& weight) {
    int count = -1;
    if (!(source >> weight >> count) || weight < 0 || weight > 8 || count < 0 || count > 4096)
        throw std::runtime_error("invalid copy-tie header");
    std::vector<Pair> pairs(count);
    for (auto& [a, b] : pairs)
        if (!(source >> a >> b) || a < 0 || a >= b || b >= cells)
            throw std::runtime_error("invalid copy-tie cells");
    return pairs;
}

class Ties {
    int weight = 0;
    std::vector<Pair> endpoints;
    mutable std::vector<uint8_t> trial;

public:
    void configure(int cells, int w, const std::vector<Pair>& pairs) {
        weight = w;
        endpoints = pairs;
        trial.resize(cells);
    }

    void read(int cell, int site) const {
        if (weight) trial[cell] = site;
    }

    void restart(const std::vector<int>& base) const {
        if (weight) std::copy(base.begin(), base.end(), trial.begin());
    }

    int penalty() const {
        if (!weight) return 0;
        int violations = 0;
        for (const auto& [a, b] : endpoints) violations += trial[a] != trial[b];
        return weight * violations;
    }
};

}  // namespace tq2094
