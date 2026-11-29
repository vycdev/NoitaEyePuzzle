#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
#include <numeric>
#include <random>
#include <utility>
#include <vector>

#include "dh2050_replay.hpp"
#include "ew2057_probe.hpp"
#include "pr2058_peel.hpp"

template<int Cards>
void check() {
    constexpr int Readers = 4, Bodies = 3, Length = 24, Swaps = Cards * (Cards - 1) / 2;
    constexpr int Cells = Bodies * Length;
    using Replay = dh2050::Replay<Cards, Readers, Bodies>;
    using Deck = dh2050::Slots<Cards>;
    using Peel = pr2058::Peel<Cards, Readers, Bodies>;
    std::mt19937 rng(2058 + Cards);
    int checked = 0, accepted = 0, complete = 0, replays = 0;
    for (int toy = 0; toy < 36; ++toy) {
        const int space = rng() % Cards;
        Deck reset, push, pull, order;
        std::iota(reset.begin(), reset.end(), 0);
        std::iota(push.begin(), push.end(), 0);
        order = push;
        std::shuffle(reset.begin(), reset.end(), rng);
        std::shuffle(order.begin(), order.end(), rng);
        std::swap(push[order[0]], push[order[1]]);
        if (push[(space + Cards - 1) % Cards] == space) std::swap(push[order[0]], push[order[1]]);
        for (int p = 0; p < Cards; ++p) pull[push[p]] = p;
        const int forbidden = push[(space + Cards - 1) % Cards];
        const unsigned all = (1U << Cards) - 1;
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
            if (site == space) {
                const auto moved = deck;
                for (int p = 0; p < Cards; ++p) deck[p] = moved[pull[p]];
            }
        };
        std::array<int, Cells> glyphs{};
        for (int b = 0; b < Bodies; ++b) {
            Deck deck = reset;
            for (int t = 0; t < Length; ++t) {
                const int site = sites[rng() % Readers];
                glyphs[b * Length + t] = deck[site];
                advance(deck, site);
            }
        }
        constexpr std::array<int, Bodies + 1> bounds{0, Length, 2 * Length, Cells};
        const auto cells = Replay::chronological(glyphs.data(), bounds.data());
        const auto depth = [&](const Deck& start) {
            auto viable = banks;
            std::array<Deck, Bodies> decks{start, start, start};
            int cells_read = 0;
            for (int t = 0; t < Length; ++t) {
                for (int b = 0; b < Bodies; ++b) {
                    auto& deck = decks[b];
                    const int g = glyphs[b * Length + t];
                    const int site = static_cast<int>(std::find(deck.begin(), deck.end(), g) - deck.begin());
                    std::erase_if(viable, [&](unsigned mask) { return !(mask & (1U << site)); });
                    if (viable.empty()) return cells_read;
                    ++cells_read;
                    advance(deck, site);
                }
            }
            return cells_read;
        };
        for (int count = 0; count < 4; ++count) {
            const int limit = 6 * count + 4;
            Deck altered = reset;
            for (int i = 0; i < 2 * count; i += 2) std::swap(altered[order[i]], altered[order[i + 1]]);
            const auto result = Peel{cells, push, space}.run(altered, Swaps, 1, limit, [] { return false; });
            int before = depth(altered);
            std::vector<std::pair<pr2058::Pair, int>> expected;
            while (before < Cells && static_cast<int>(expected.size()) < limit) {
                auto best = before;
                pr2058::Pair swap{-1, -1};
                for (int a = 0; a < Cards; ++a)
                    for (int b = a + 1; b < Cards; ++b) {
                        std::swap(altered[a], altered[b]);
                        const int trial = depth(altered);
                        std::swap(altered[a], altered[b]);
                        ++replays;
                        if (trial > best) {
                            best = trial;
                            swap = {a, b};
                        }
                    }
                if (best == before) break;
                std::swap(altered[swap.first], altered[swap.second]);
                expected.emplace_back(swap, best);
                before = best;
            }
            assert(result.state.deck == altered && result.state.depth == before);
            assert(result.state.path.size() == expected.size());
            for (size_t i = 0; i < expected.size(); ++i)
                assert(std::make_pair(result.state.path[i].positions, result.state.path[i].depth) == expected[i]);
            accepted += static_cast<int>(expected.size());
            complete += before == Cells;
            ++checked;
        }
    }
    std::cout << Cards << ' ' << checked << ' ' << accepted << ' ' << complete << ' ' << replays << '\n';
}

int main() {
    check<13>();
    check<17>();
}
