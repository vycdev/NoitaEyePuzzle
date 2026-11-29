// Position cycles of A^-1 B. Each parent assigns the same card set on a cycle.
#pragma once

#include <algorithm>
#include <cstdint>
#include <limits>
#include <stdexcept>
#include <tuple>
#include <utility>
#include <vector>

namespace rx2079 {
using Cycles = std::vector<std::vector<int>>;

template<class Deck>
Cycles difference_cycles(const Deck& a, const Deck& b) {
    if (a.size() != b.size()) throw std::runtime_error("parent lengths differ");
    std::vector<int> inverse(a.size());
    std::vector<bool> seen(a.size());
    for (size_t i = 0; i < a.size(); ++i) inverse.at(a.at(i)) = static_cast<int>(i);
    Cycles cycles;
    for (size_t i = 0; i < a.size(); ++i) {
        if (seen.at(i) || a.at(i) == b.at(i)) continue;
        std::vector<int> cycle;
        for (int j = static_cast<int>(i); !seen.at(j); j = inverse.at(b.at(j))) {
            seen.at(j) = true;
            cycle.push_back(j);
        }
        cycles.push_back(std::move(cycle));
    }
    return cycles;
}

template<class Deck>
void use_cycle(Deck& deck, const Deck& parent, const std::vector<int>& cycle) {
    for (int i : cycle) deck.at(i) = parent.at(i);
}

template<class Deck>
Deck combine(const Deck& a, const Deck& b, const Cycles& cycles, uint64_t mask) {
    auto deck = a;
    for (size_t i = 0; i < cycles.size(); ++i)
        if ((mask >> i) & 1) use_cycle(deck, b, cycles[i]);
    return deck;
}

template<class Deck>
struct Cross {
    Deck deck;
    int score, cycles, evaluations = 0;
    bool mixed = false;
};

constexpr int ExactCycles = 10;

template<class Deck, class Score, class Expired>
Cross<Deck> choose(const Deck& a, int sa, const Deck& b, int sb, Score score, Expired expired,
                   int exact_limit = ExactCycles) {
    const auto cycles = difference_cycles(a, b);
    Cross<Deck> result{sa <= sb ? a : b, std::min(sa, sb), static_cast<int>(cycles.size())};
    if (cycles.size() < 2) return result;
    if (cycles.size() >= 64) throw std::runtime_error("cycle mask overflow");
    const uint64_t all = (uint64_t{1} << cycles.size()) - 1;
    const auto assess = [&](const Deck& child) {
        const int value = score(child);
        ++result.evaluations;
        if (!result.mixed || std::tie(value, child) < std::tie(result.score, result.deck)) {
            result.deck = child;
            result.score = value;
            result.mixed = true;
        }
        return value;
    };
    if (result.cycles <= exact_limit) {
        for (uint64_t mask = 1; mask < all && !expired(); ++mask)
            assess(combine(a, b, cycles, mask));
        return result;
    }
    // In each direction start from the best single-cycle change, then keep
    // strictly downhill changes in position order while retaining a mixture.
    for (bool start_from_b : {false, true}) {
        uint64_t base = start_from_b ? all : 0;
        uint64_t best = base;
        int value = std::numeric_limits<int>::max();
        for (size_t j = 0; j < cycles.size() && !expired(); ++j) {
            const uint64_t mask = base ^ (uint64_t{1} << j);
            const int next = assess(combine(a, b, cycles, mask));
            if (next < value) {
                best = mask;
                value = next;
            }
        }
        for (size_t j = 0; j < cycles.size() && !expired(); ++j) {
            const uint64_t mask = best ^ (uint64_t{1} << j);
            if (mask == 0 || mask == all) continue;
            const int next = assess(combine(a, b, cycles, mask));
            if (next < value) {
                best = mask;
                value = next;
            }
        }
    }
    return result;
}
}  // namespace rx2079
