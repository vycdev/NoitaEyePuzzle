#include <iostream>
#include <limits>
#include <tuple>
#include "nd2059_fixed_scorer.hpp"
#include "rx2078_cycles.hpp"

int main() {
    int n, readers, site, word, bodies;
    while (std::cin >> n >> readers >> site >> word >> bodies) {
        std::vector<int> a(n), b(n), move(n), bounds(bodies + 1), glyphs;
        for (auto* row : {&a, &b, &move})
            for (int& item : *row) std::cin >> item;
        for (int j = 0, length; j < bodies; ++j) {
            std::cin >> length;
            for (int i = 0, item; i < length; ++i) {
                std::cin >> item;
                glyphs.push_back(item);
            }
            bounds[j + 1] = static_cast<int>(glyphs.size());
        }
        nd_score::Scorer scorer(n, readers, bodies, word, 1, bounds.data(), glyphs.data(),
                                move.data(), site);
        const auto score = [&](const std::vector<int>& deck) {
            nd_score::Chart native{};
            std::copy(deck.begin(), deck.end(), native.begin());
            return scorer.cold(native.data()).score;
        };
        const auto cycles = rx2078::difference_cycles(a, b);
        const uint64_t masks = uint64_t{1} << cycles.size();
        std::cout << "cycles " << cycles.size() << '\n';
        for (const auto& cycle : cycles) {
            std::cout << cycle.size();
            for (int p : cycle) std::cout << ' ' << p;
            std::cout << '\n';
        }
        for (uint64_t mask = 0; mask < masks; ++mask) {
            const auto child = rx2078::combine(a, b, cycles, mask);
            std::cout << score(child);
            for (int card : child) std::cout << ' ' << card;
            std::cout << '\n';
        }
        for (int exact_limit : {rx2078::ExactCycles, 2}) {
            const auto chosen = rx2078::choose(a, score(a), b, score(b), score, [] { return false; },
                                              exact_limit);
            std::cout << chosen.score << ' ' << chosen.mixed;
            for (int card : chosen.deck) std::cout << ' ' << card;
            std::cout << '\n';
        }
    }
}
