// Independent literal trace, exhaustive reader-bank and escape checks on small decks.
#include <bit>
#include <cassert>
#include <iostream>
#include <set>
#include <stdexcept>
#include <tuple>
#include <utility>

#include "nd2059_fixed_scorer.hpp"
#include "dh2050_replay.hpp"
#include "ew2057_probe.hpp"
#include "pr2058_peel.hpp"
#include "br2061_escape.hpp"

template<int Cards>
void test() {
    constexpr int Readers = 4, Bodies = 3, Length = 28, Word = 7, Cells = Bodies * Length;
    constexpr unsigned all = (1U << Cards) - 1;
    using Deck = dh2050::Slots<Cards>;
    using Peel = pr2058::Peel<Cards, Readers, Bodies>;
    using Pair = pr2058::Pair;
    const auto active = [] { return false; };
    std::mt19937 rng(2059 + Cards);
    int plants = 0, menus = 0, endpoints = 0, trials = 0, improvements = 0, ties = 0;
    for (int toy = 0; toy < 24; ++toy) {
        Deck truth, pull, push;
        std::iota(truth.begin(), truth.end(), 0);
        pull = truth;
        std::shuffle(truth.begin(), truth.end(), rng);
        std::swap(pull[toy % Cards], pull[(toy + 3) % Cards]);
        for (int p = 0; p < Cards; ++p) push[pull[p]] = p;
        int space = rng() % Cards;
        while (push[(space + Cards - 1) % Cards] == space) space = (space + 1) % Cards;
        const int forbidden = push[(space + Cards - 1) % Cards];
        std::vector<unsigned> banks;
        for (unsigned mask = 1; mask <= all; ++mask) {
            if (std::popcount(mask) != Readers || !(mask & (1U << space)) ||
                (mask & (1U << forbidden))) continue;
            if (!(mask & (((mask << 1) & all) | (mask >> (Cards - 1))))) banks.push_back(mask);
        }
        std::vector<int> sites;
        const auto bank = banks[rng() % banks.size()];
        for (int p = 0; p < Cards; ++p) if (bank & (1U << p)) sites.push_back(p);
        const auto advance = [&](Deck& deck, int site) {
            std::rotate(deck.begin(), deck.begin() + 1, deck.end());
            if (site != space) return;
            const Deck prior = deck;
            for (int p = 0; p < Cards; ++p) deck[p] = prior[pull[p]];
        };
        std::array<int, Cells> glyphs{};
        for (int b = 0; b < Bodies; ++b) {
            Deck deck = truth;
            int previous = -1;
            for (int t = 0; t < Length; ++t) {
                int site = sites[rng() % Readers];
                if (t % 5 == 0) site = space;
                if (site == space && previous == space)
                    site = *std::find_if(sites.begin(), sites.end(), [&](int p) { return p != space; });
                glyphs[b * Length + t] = deck[site];
                advance(deck, site);
                previous = site;
            }
        }
        const auto literal = [&](const Deck& start) {
            std::array<int, Cards> counts{};
            int grammar = 0;
            for (int b = 0; b < Bodies; ++b) {
                Deck deck = start;
                int run = 0;
                bool prior_space = false;
                for (int t = 0; t < Length; ++t) {
                    const int site = static_cast<int>(
                        std::find(deck.begin(), deck.end(), glyphs[b * Length + t]) - deck.begin());
                    ++counts[site];
                    if (site == space) {
                        grammar += prior_space;
                        run = 0;
                    } else {
                        grammar += ++run > Word;
                    }
                    prior_space = site == space;
                    advance(deck, site);
                }
            }
            int coverage = 0;
            for (unsigned mask : banks) {
                int covered = 0;
                for (int site = 0; site < Cards; ++site)
                    if (mask & (1U << site)) covered += counts[site];
                coverage = std::max(coverage, covered);
            }
            return Cells - coverage + grammar;
        };
        constexpr std::array<int, Bodies + 1> bounds{0, Length, 2 * Length, Cells};
        const auto cells = dh2050::Replay<Cards, Readers, Bodies>::chronological(glyphs.data(), bounds.data());
        const Peel peel{cells, push, space};
        nd2059::FixedScore<Cards> score(Readers, Bodies, Word, bounds.data(), glyphs.data(), pull.data(), space);
        assert(score(truth) == 0 && literal(truth) == 0);
        ++plants;
        Deck start = truth;
        for (int i = 0; i <= 1 + toy % 5; ++i) std::swap(start[rng() % Cards], start[rng() % Cards]);
        const auto terminal = nd2059::descend(peel, score, start, 20, active).deck;
        for (const Deck& base : {start, terminal}) {
            const auto order = peel.rank(base, active).order;
            const int top = 5 + toy % 5;
            const int initial = literal(base);
            assert(score(base, 1) == initial);
            const auto native = br2061::look<Cards>(base, initial, order, top, [&](const Deck& other) {
                const int value = score(other, 2);
                assert(value == literal(other));
                return value;
            }, active);

            // Enumerate both swap orders, including repeats, then deduplicate.
            // This independently generates both orientations of every 3-cycle.
            std::vector<Pair> pairs;
            for (int a = 0; a < top; ++a)
                for (int b = 0; b < a; ++b) pairs.emplace_back(order[b], order[a]);
            std::set<Deck> alternatives;
            for (auto [a, b] : pairs) {
                for (auto [c, d] : pairs) {
                    auto other = base;
                    std::swap(other[a], other[b]);
                    std::swap(other[c], other[d]);
                    alternatives.insert(other);
                }
            }
            int optimum = initial, equally_best = 0;
            Deck chosen = base;
            // The set sorts by deck, so the first minimum is the tie winner.
            for (const auto& other : alternatives) {
                const int value = literal(other);
                if (value < optimum) {
                    chosen = other;
                    optimum = value;
                    equally_best = 0;
                } else if (value == optimum) {
                    ++equally_best;
                }
            }
            assert(!native.capped && native.score == optimum && native.deck == chosen);
            ++menus;
            endpoints += alternatives.size();
            trials += native.evaluations;
            improvements += optimum < initial;
            ties += optimum < initial && equally_best > 0;
        }
    }
    std::cout << Cards << ' ' << plants << ' ' << menus << ' ' << endpoints << ' '
              << trials << ' ' << improvements << ' ' << ties << '\n';
}

int main() {
    test<13>();
    test<17>();
}
