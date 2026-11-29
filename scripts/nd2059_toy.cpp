// Independent literal trace, exhaustive bank and neighbor checks on small decks.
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
#include "nd2059_descent.hpp"

template<int Cards>
void test() {
    constexpr int Readers = 4, Bodies = 3, Length = 28, Word = 7, Cells = Bodies * Length;
    constexpr unsigned all = (1U << Cards) - 1;
    using Deck = dh2050::Slots<Cards>;
    using Peel = pr2058::Peel<Cards, Readers, Bodies>;
    using Pair = pr2058::Pair;
    const auto active = [] { return false; };
    std::mt19937 rng(2059 + Cards);
    int checks = 0, sweeps = 0, neighbors = 0, tied = 0, sideways = 0, zero = 0;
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
        assert(score(truth) == literal(truth));
        const int max_sideways = toy % 3 ? 20 : 0;
        Deck start = truth;
        for (int i = 0; i <= toy % 5; ++i) std::swap(start[rng() % Cards], start[rng() % Cards]);
        const auto result = nd2059::descend(peel, score, start, max_sideways, active);
        int value = literal(start), flat = 0;
        std::set<Deck> plateau{start};
        size_t step = 0;
        const char* stop = "score-zero";
        assert(result.initial_score == value);
        while (value > 0) {
            ++sweeps;
            std::vector<std::pair<int, Pair>> eligible;
            score(start, 1);
            for (int a = 0; a < Cards; ++a) {
                for (int b = a + 1; b < Cards; ++b) {
                    auto other = start;
                    std::swap(other[a], other[b]);
                    const int trial = literal(other);
                    assert(trial == score(other, 2));
                    ++neighbors;
                    if (trial < value || (trial == value && flat < max_sideways && !plateau.contains(other)))
                        eligible.push_back({trial, {a, b}});
                }
            }
            if (eligible.empty()) {
                stop = flat == max_sideways ? "sideways-cap" : "local-minimum";
                break;
            }
            const auto min_value = std::min_element(eligible.begin(), eligible.end())->first;
            std::erase_if(eligible, [&](const auto& row) { return row.first != min_value; });
            const auto menu = peel.ordered_swaps(peel.rank(start, active));
            std::sort(eligible.begin(), eligible.end(), [&](const auto& a, const auto& b) {
                return std::find(menu.begin(), menu.end(), a.second) <
                       std::find(menu.begin(), menu.end(), b.second);
            });
            const auto pair = eligible.front().second;
            if (min_value < value) {
                flat = 0;
                plateau.clear();
            } else {
                ++flat;
                ++sideways;
            }
            tied += eligible.size() > 1;
            value = min_value;
            assert(step < result.path.size() && result.path[step].pair == pair &&
                   result.path[step].score == value);
            ++step;
            std::swap(start[pair.first], start[pair.second]);
            plateau.insert(start);
        }
        assert(start == result.deck && step == result.path.size() && std::string(stop) == result.stop);
        zero += value == 0;
        ++checks;
    }
    std::cout << Cards << ' ' << checks << ' ' << sweeps << ' ' << neighbors << ' '
              << tied << ' ' << sideways << ' ' << zero << '\n';
}

int main() {
    test<13>();
    test<17>();
}
