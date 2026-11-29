#include "dh2050_replay.hpp"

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

    uint64_t checks = 0, matches = 0;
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

            KeySet brute, lazy, prelude_brute, prelude_lazy;
            completions(partial, [&](const Deck& filled) {
                for (unsigned bank : banks) {
                    bool all = true, prelude = true;
                    for (int b = 0; b < Bodies; ++b) {
                        Deck q = filled;
                        bool active = true;
                        for (int i = bounds[b]; i < bounds[b + 1]; ++i) {
                            const int site = static_cast<int>(std::find(q.begin(), q.end(), glyphs[i]) - q.begin());
                            if (!(bank & (1u << site))) {
                                all = false;
                                if (active) prelude = false;
                            }
                            std::rotate(q.begin(), q.begin() + 1, q.end());
                            if (site == space) {
                                active = false;
                                Deck next;
                                for (int p = 0; p < N; ++p) next[push[p]] = q[p];
                                q = next;
                            }
                        }
                    }
                    ++checks;
                    if (all) brute.emplace(filled, bank);
                    if (prelude) prelude_brute.emplace(filled, bank);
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
            if (!corrupt && push == move && space == truth_space) {
                unsigned actual = 0;
                for (int p : readers) actual |= 1u << p;
                assert(lazy.contains({reset, actual}));
            }
            matches += lazy.size();
        }
    }
    std::cout << N << ' ' << trial << ' ' << holes << ' ' << corrupt << ' ' << checks << ' '
              << matches << '\n';
}

int main() {
    for (int i = 0; i < 6; ++i) {
        constexpr std::array<int, 6> holes{0, 1, 2, 3, 4, 5};
        audit<13>(i, holes[i], i % 3 == 2);
        audit<17>(i, holes[i], i % 3 == 2);
    }
}
