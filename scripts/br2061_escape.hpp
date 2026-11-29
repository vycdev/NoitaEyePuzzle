// Two escapes for whole-message puzzle-deck descent.
#pragma once

#include "nd2059_descent.hpp"

namespace br2061 {

template<int Cards>
struct Look {
    dh2050::Slots<Cards> deck;
    int score, evaluations = 0;
    bool capped = false;
};

template<int Cards, class Evaluate, class Expired>
Look<Cards> look(const dh2050::Slots<Cards>& base, int value, const dh2050::Slots<Cards>& order,
                 int top, Evaluate evaluate, Expired expired) {
    Look<Cards> best{base, value};
    const auto consider = [&](const auto& deck) {
        const int score = evaluate(deck);
        ++best.evaluations;
        if (score < best.score || (score == best.score && score < value && deck < best.deck)) {
            best.deck = deck;
            best.score = score;
        }
    };

    std::vector<pr2058::Pair> swaps;
    for (int a = 0; a < top; ++a)
        for (int b = a + 1; b < top; ++b) swaps.emplace_back(order[a], order[b]);
    // Repeating a swap is identity. Reversing a pair of disjoint swaps
    // gives the same deck. For overlapping swaps both 3-cycles follow below.
    for (size_t i = 0; i < swaps.size(); ++i) {
        if (expired()) {
            best.capped = true;
            return best;
        }
        const auto [a, b] = swaps[i];
        auto middle = base;
        std::swap(middle[a], middle[b]);
        for (size_t j = i + 1; j < swaps.size(); ++j) {
            const auto [c, d] = swaps[j];
            auto trial = middle;
            std::swap(trial[c], trial[d]);
            consider(trial);
        }
    }
    for (int i = 0; i < top - 2; ++i) {
        if (expired()) {
            best.capped = true;
            return best;
        }
        const int a = order[i];
        for (int j = i + 1; j < top - 1; ++j) {
            const int b = order[j];
            for (int k = j + 1; k < top; ++k) {
                const int c = order[k];
                auto trial = base;
                trial[a] = base[b];
                trial[b] = base[c];
                trial[c] = base[a];
                consider(trial);
                trial[a] = base[c];
                trial[b] = base[a];
                trial[c] = base[b];
                consider(trial);
            }
        }
    }
    best.capped = expired();
    return best;
}

}  // namespace br2061
