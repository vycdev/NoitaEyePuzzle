// Check whether any constant base makes every rank in each body legal.
#include <array>
#include <bitset>
#include <iostream>
#include <stdexcept>
#include <vector>

namespace {
constexpr int ring = 83;
constexpr int palette_size = 30;
constexpr std::array<int, 3> drifts{1, -1, 3};
using Ranks = std::vector<int>;
using Chart = std::array<int, ring>;
using Masks = std::array<std::bitset<ring>, ring>;

Ranks read_ranks() {
    int length;
    if (!(std::cin >> length) || length < 1) {
        throw std::runtime_error("Invalid rank-string size");
    }
    Ranks row(length);
    for (int& value : row) {
        if (!(std::cin >> value) || value < 0 || value >= ring) {
            throw std::runtime_error("Invalid rank");
        }
    }
    return row;
}

Masks masks() {
    Masks compatible{};
    for (int q = 0; q < ring; ++q) {
        for (int p = 0; p < palette_size; ++p) {
            compatible[q].set((p - q + ring) % ring);
        }
    }
    return compatible;
}

bool legal(const Ranks& body, const Chart& chart, int drift, const Masks& compatible) {
    std::bitset<ring> bases;
    bases.set();
    int phase = 0;
    for (int label : body) {
        const int coordinate = (chart[label] + phase) % ring;
        bases &= compatible[coordinate];
        if (bases.none()) {
            return false;
        }
        phase = (phase - drift + ring) % ring;
    }
    return true;
}
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int runes;
    if (!(std::cin >> runes) || runes != 25) {
        return 2;
    }
    for (int i = 0; i < runes; ++i) {
        read_ranks();
    }
    const auto compatible = masks();
    int cases;
    if (!(std::cin >> cases) || cases < 1) {
        return 2;
    }
    for (int packet = 0; packet < cases; ++packet) {
        int charts, bodies;
        if (!(std::cin >> charts >> bodies) || charts < 1 || bodies != 6) {
            return 2;
        }
        std::vector<Chart> permutations(charts);
        for (auto& chart : permutations) {
            for (int& value : chart) {
                if (!(std::cin >> value) || value < 0 || value >= ring) {
                    return 2;
                }
            }
        }
        std::vector<Ranks> heldout;
        for (int i = 0; i < bodies; ++i) {
            heldout.push_back(read_ranks());
        }
        for (const auto& chart : permutations) {
            for (int drift : drifts) {
                int status = 0;
                if (legal(heldout[3], chart, drift, compatible)
                    && legal(heldout[4], chart, drift, compatible)
                    && legal(heldout[5], chart, drift, compatible)) {
                    status = 1;
                    if (legal(heldout[0], chart, drift, compatible)
                        && legal(heldout[1], chart, drift, compatible)
                        && legal(heldout[2], chart, drift, compatible)) {
                        status = 3;
                    }
                }
                std::cout << status;
            }
        }
        std::cout << '\n';
    }
}
