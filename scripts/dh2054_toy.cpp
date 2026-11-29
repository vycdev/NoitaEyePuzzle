#include "dh2050_replay.hpp"
#include "dh2054_prefix_replay.hpp"

#include <cassert>
#include <iostream>
#include <random>
#include <set>
#include <utility>

template<int N>
void audit(int trial, int holes, bool corrupt) {
    constexpr int Readers = 4, Bodies = 9;
    using Deck = dh2050::Slots<N>;
    using Engine = dh2050::Replay<N, Readers, Bodies>;
    using Prefix = dh2054::Replay<N, Readers, Bodies>;
    using KeySet = std::set<std::pair<Deck, unsigned>>;
    Deck identity, reset;
    std::iota(identity.begin(), identity.end(), 0);
    reset = identity;
    std::mt19937 rng(205000 + 31 * trial + 7 * N);
    std::shuffle(reset.begin(), reset.end(), rng);
    const int truth_space = 0;
    std::array<int, Readers> readers{2, 4, 6, truth_space};
    Deck move = identity;
    std::swap(move[1], move[4]);
    if (trial % 2) std::swap(move[4], move[7]);

    // Direct physical replay for the planted bodies.
    std::vector<int> glyphs;
    std::array<int, Bodies + 1> bounds{};
    for (int b = 0; b < Bodies; ++b) {
        Deck q = reset;
        for (int i = 0; i < 5 + (b + trial) % 10; ++i) {
            int letter = i < 2 ? i : rng() % Readers;
            glyphs.push_back(q[readers[letter]]);
            std::rotate(q.begin(), q.begin() + 1, q.end());
            if (readers[letter] == truth_space) {
                Deck next;
                for (int p = 0; p < N; ++p) next[move[p]] = q[p];
                q = next;
            }
        }
        bounds[b + 1] = static_cast<int>(glyphs.size());
    }
    if (corrupt) glyphs[glyphs.size() / 2] = (glyphs[glyphs.size() / 2] + 1) % N;
    const auto cells = Engine::chronological(glyphs.data(), bounds.data());
    const auto prefix_cells = Prefix::chronological(glyphs.data(), bounds.data());
    std::array<int, Bodies> shared{};
    for (int b = 0; b < Bodies; ++b)
        for (int other = 0; other < b; ++other) {
            int length = 0;
            while (bounds[b] + length < bounds[b + 1] &&
                   bounds[other] + length < bounds[other + 1] &&
                   glyphs[bounds[b] + length] == glyphs[bounds[other] + length])
                ++length;
            shared[b] = std::max(shared[b], length);
            shared[other] = std::max(shared[other], length);
        }

    Deck partial = reset, cut = identity;
    std::shuffle(cut.begin(), cut.end(), rng);
    for (int i = 0; i < holes; ++i) partial[cut[i]] = -1;
    auto completions = [](Deck deck, auto visit) {
        std::vector<int> empty, missing;
        for (int p = 0; p < N; ++p) {
            if (deck[p] < 0) empty.push_back(p);
            if (std::find(deck.begin(), deck.end(), p) == deck.end()) missing.push_back(p);
        }
        do {
            for (size_t i = 0; i < empty.size(); ++i) deck[empty[i]] = missing[i];
            visit(deck);
        } while (std::next_permutation(missing.begin(), missing.end()));
    };

    uint64_t checks = 0, matches = 0, prefix_matches = 0;
    for (const Deck& push : {move, [&] {
            Deck other = identity;
            std::swap(other[3], other[8]);
            return other;
        }()}) {
        for (int space = 0; space < N; ++space) {
            std::vector<unsigned> banks;
            const int forbidden = push[(space + N - 1) % N];
            for (unsigned bank = 0; bank < (1u << N); ++bank) {
                if (__builtin_popcount(bank) != Readers || !(bank & (1u << space)) ||
                    (bank & (1u << forbidden)) || (bank & (bank << 1)) ||
                    ((bank & 1) && (bank & (1u << (N - 1))))) continue;
                banks.push_back(bank);
            }

            KeySet brute, lazy, prelude_brute, prelude_lazy, prefix_brute, prefix_lazy;
            completions(partial, [&](const Deck& filled) {
                // Compute the required bank by moving real glyph cards.
                // This oracle has no dependence on a search branch or hint.
                unsigned required = 1u << space, opening = required, prefix = required;
                for (int b = 0; b < Bodies; ++b) {
                    Deck q = filled;
                    bool active = true;
                    int first_space = -1;
                    for (int i = bounds[b]; i < bounds[b + 1]; ++i) {
                        const int site = static_cast<int>(std::find(q.begin(), q.end(), glyphs[i]) - q.begin());
                        const int col = i - bounds[b];
                        required |= 1u << site;
                        if (active) opening |= 1u << site;
                        if (first_space < 0 || col < std::max(shared[b], first_space + 2))
                            prefix |= 1u << site;
                        std::rotate(q.begin(), q.begin() + 1, q.end());
                        if (site == space) {
                            if (first_space < 0) first_space = col;
                            active = false;
                            Deck next;
                            for (int p = 0; p < N; ++p) next[push[p]] = q[p];
                            q = next;
                        }
                    }
                }
                for (unsigned bank : banks) {
                    ++checks;
                    if ((required & bank) == required) brute.emplace(filled, bank);
                    if ((opening & bank) == opening) prelude_brute.emplace(filled, bank);
                    if ((prefix & bank) == prefix) prefix_brute.emplace(filled, bank);
                }
            });
            for (bool prelude : {false, true}) {
                auto& target = prelude ? prelude_lazy : lazy;
                Engine solver(cells, partial, push, space, prelude, UINT64_MAX);
                assert(!solver.run(partial, [&](const Deck& assigned, const auto& seen, int) {
                    unsigned required = 0;
                    for (int p = 0; p < N; ++p)
                        if (seen[p]) required |= 1u << p;
                    completions(assigned, [&](const Deck& filled) {
                        for (unsigned bank : banks)
                            if ((required & bank) == required)
                                assert(target.emplace(filled, bank).second);
                    });
                    return false;
                }, [] { return false; }));
                assert(!solver.stats.limited);
            }
            assert(lazy == brute && prelude_lazy == prelude_brute);
            Prefix screen(prefix_cells, partial, push, space, false, UINT64_MAX, {}, &shared);
            assert(!screen.run(partial, [&](const Deck& assigned, const auto& seen, int) {
                unsigned required = 0;
                for (int p = 0; p < N; ++p)
                    if (seen[p]) required |= 1u << p;
                completions(assigned, [&](const Deck& filled) {
                    for (unsigned bank : banks)
                        if ((required & bank) == required)
                            assert(prefix_lazy.emplace(filled, bank).second);
                });
                return false;
            }, [] { return false; }));
            assert(!screen.stats.limited && prefix_lazy == prefix_brute);
            assert(std::includes(prefix_lazy.begin(), prefix_lazy.end(), lazy.begin(), lazy.end()));
            if (!corrupt && push == move && space == truth_space) {
                unsigned actual = 0;
                for (int p : readers) actual |= 1u << p;
                assert(lazy.contains({reset, actual}));
            }
            matches += lazy.size();
            prefix_matches += prefix_lazy.size();
        }
    }
    std::cout << N << ' ' << trial << ' ' << holes << ' ' << corrupt << ' ' << checks << ' '
              << matches << ' ' << prefix_matches << '\n';
}

int main() {
    for (int h = 0; h <= 6; ++h) {
        audit<13>(h, h, h % 3 == 2);
        audit<14>(h, h, h % 3 == 2);
        audit<15>(h, h, h % 3 == 2);
        audit<16>(h, h, h % 3 == 2);
        audit<17>(h, h, h % 3 == 2);
    }
}
