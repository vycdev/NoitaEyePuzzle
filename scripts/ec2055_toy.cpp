#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
#include "dh2050_replay.hpp"

#define EC2055_TOY
#include "ec2055_probe.hpp"

template<int N>
void check() {
    constexpr int R = 4, B = 2, L = 14;
    using Slots = dh2050::Slots<N>;
    using Replay = dh2050::Replay<N, R, B>;
    int checked = 0, positives = 0;
    std::array<int, B + 1> bounds{0, L, 2 * L};
    Slots original, identity;
    std::iota(identity.begin(), identity.end(), 0);
    for (int i = 0; i < N; ++i) original[i] = (3 * i + 2) % N;
    for (int trial = 0; trial < 4; ++trial) {
        const int space = 0;
        const std::array<int, R> planted_bank{space, 2, 4, 6};
        auto push = identity;
        std::swap(push[3 + trial], push[8 + trial]);
        std::array<int, 2 * L> glyphs{};
        for (int body = 0; body < B; ++body) {
            auto deck = original;
            for (int time = 0; time < L; ++time) {
                const int site = planted_bank[(3 * time + (time / 4) + trial + body) % R];
                glyphs[body * L + time] = deck[site];
                std::rotate(deck.begin(), deck.begin() + 1, deck.end());
                if (site == space) {
                    auto stepped = deck;
                    for (int s = 0; s < N; ++s) stepped[push[s]] = deck[s];
                    deck = stepped;
                }
            }
        }
        const auto cells = Replay::chronological(glyphs.data(), bounds.data());
        for (int a = 0; a < N; ++a) {
            for (int b = a; b < N; ++b) {
                auto reset = original;
                std::swap(reset[a], reset[b]);
                Slots at{};
                for (int p = 0; p < N; ++p) at[reset[p]] = p;
                for (bool prelude : {false, true}) {
                    const auto miss = ec2055::replay<N, R, B>(cells, at, push, space, prelude);
                    int deepest = -1;
                    // Literal physical decks and exhaustive bank combinations.
                    for (int i = 1; i < N; ++i)
                    for (int j = i + 1; j < N; ++j)
                    for (int k = j + 1; k < N; ++k) {
                        const std::array<int, R> bank{0, i, j, k};
                        if (i == 1 || j == i + 1 || k == j + 1 || k == N - 1 ||
                            (!prelude && std::ranges::find(bank, push[N - 1]) != bank.end())) continue;
                        std::array<Slots, B> decks{reset, reset};
                        std::array<bool, B> ended{};
                        int depth = 0;
                        for (const auto& cell : cells) {
                            if (!ended[cell.body]) {
                                auto& deck = decks[cell.body];
                                int p = int(std::ranges::find(deck, cell.glyph) - deck.begin());
                                if (std::ranges::find(bank, p) == bank.end()) break;
                                std::rotate(deck.begin(), deck.begin() + 1, deck.end());
                                if (p == space) {
                                    if (prelude) ended[cell.body] = true;
                                    else {
                                        auto stepped = deck;
                                        for (int s = 0; s < N; ++s) stepped[push[s]] = deck[s];
                                        deck = stepped;
                                    }
                                }
                            }
                            ++depth;
                        }
                        deepest = std::max(deepest, depth);
                    }
                    assert(deepest >= 0 && miss.depth == deepest);
                    Replay frozen(cells, reset, push, space, prelude, 0);
                    const bool solved = frozen.run(reset, [](auto&, auto&, int){ return true; },
                                                   []{ return false; });
                    assert(solved == miss.complete && frozen.stats.depth == miss.depth);
                    if (a == b) assert(solved);
                    positives += solved;
                    ++checked;
                }
            }
        }
    }
    std::cout << N << ' ' << checked << ' ' << positives << '\n';
}

int main() {
    check<13>();
    check<17>();
}
