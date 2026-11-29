// Exercise the same crossover and score the same way as the 83-card reader.
#include <array>
#include <iostream>
#include <random>
#include "nd2059_fixed_scorer.hpp"
#include "rx2079_cycles.hpp"

template<class Deck, class Score>
void audit(const Deck& a, const Deck& b, Score score, uint64_t seed) {
    const auto cycles = rx2079::difference_cycles(a, b);
    const uint64_t masks = uint64_t{1} << cycles.size();
    std::cout << "cycles " << cycles.size() << '\n';
    for (const auto& cycle : cycles) {
        for (int p : cycle) std::cout << p << ' ';
        std::cout << '\n';
    }
    const auto emit = [](char kind, uint64_t label, const Deck& deck, int value) {
        std::cout << kind << ' ' << label << ' ' << value;
        for (int card : deck) std::cout << ' ' << card;
        std::cout << '\n';
    };
    const auto child = [&](uint64_t mask) {
        const auto deck = rx2079::combine(a, b, cycles, mask);
        emit('M', mask, deck, score(deck));
    };
    if (cycles.size() <= rx2079::ExactCycles) {
        for (uint64_t mask = 0; mask < masks; ++mask) child(mask);
    } else {
        child(0);
        child(masks - 1);
        for (size_t i = 0; i < cycles.size(); ++i) child(uint64_t{1} << i);
        std::mt19937_64 rng(seed);
        for (int i = 0; i < 32; ++i) child(rng() & (masks - 1));
    }
    for (int limit : {rx2079::ExactCycles, 2}) {
        const auto traced = [&](const Deck& deck) {
            const int value = score(deck);
            emit('E', limit, deck, value);
            return value;
        };
        const auto best = rx2079::choose(a, score(a), b, score(b), traced, [] { return false; }, limit);
        emit('R', best.mixed, best.deck, best.score);
    }
}

int main() {
    int n, readers, site, word, bodies;
    uint64_t seed;
    if (!(std::cin >> n >> readers >> site >> word >> bodies >> seed)) return 1;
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
    if (!std::cin) return 1;
    nd_score::Scorer scorer(n, readers, bodies, word, 1, bounds.data(), glyphs.data(),
                            move.data(), site);
    const auto score = [&](const auto& deck) {
        nd_score::Chart chart{};
        std::copy(deck.begin(), deck.end(), chart.begin());
        return scorer.cold(chart.data()).score;
    };
    if (n == 83) {
        std::array<int, 83> full_a{}, full_b{};
        std::copy(a.begin(), a.end(), full_a.begin());
        std::copy(b.begin(), b.end(), full_b.begin());
        audit(full_a, full_b, score, seed);
    } else {
        audit(a, b, score, seed);
    }
}
