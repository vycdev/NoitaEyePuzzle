// Literal claim-independent tape motion for the complete fixed-pair census.
#include <array>
#include <bitset>
#include <cstring>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>

namespace {
constexpr int cards = 83;
constexpr int inventory = 30;
constexpr int pair_count = 4;
constexpr int bodies = 8;
constexpr int crib_size = 24;
using Tape = std::array<unsigned char, cards>;
using Ranks = std::array<int, inventory>;
using Crib = std::array<int, crib_size>;
using Support = std::bitset<cards>;

Tape fresh_tape() {
    Tape deck{};
    std::iota(deck.begin(), deck.end(), 0);
    return deck;
}

int advance(Tape& tape, int rank, int depth) {
    const auto glyph = tape[rank];
    if (rank < depth) {
        std::memmove(tape.data() + rank, tape.data() + rank + 1, depth - rank);
    } else if (rank > depth) {
        std::memmove(tape.data() + depth + 1, tape.data() + depth, rank - depth);
    }
    tape[depth] = glyph;
    return glyph;
}

struct Pair {
    std::vector<int> actual;
    std::vector<int> wrong;
};

int same_wire(const Pair& pair, const Ranks& ranks, int depth, Support& moved) {
    auto actual = fresh_tape();
    auto wrong = actual;
    std::array<int, cards> forward{}, inverse{};
    forward.fill(-1);
    inverse.fill(-1);
    for (std::size_t i = 0; i < pair.actual.size(); ++i) {
        const int a = advance(actual, ranks[pair.actual[i]], depth);
        const int b = advance(wrong, ranks[pair.wrong[i]], depth);
        if ((forward[b] >= 0 && forward[b] != a) || (inverse[a] >= 0 && inverse[a] != b)) {
            return -1;
        }
        forward[b] = a;
        inverse[a] = b;
        if (a != b) {
            moved.set(a);
            moved.set(b);
        }
    }
    return static_cast<int>(moved.count());
}

std::array<int, pair_count> count_pool(const std::vector<Crib>& choices, const Ranks& ranks, int depth,
                                     const std::array<Support, pair_count>& support, unsigned active) {
    std::array<int, pair_count> retained{};
    for (const Crib& text : choices) {
        unsigned preserved = active;
        auto tape = fresh_tape();
        for (int token : text) {
            const int slot = advance(tape, ranks[token], depth);
            for (int pair = 0; pair < pair_count; ++pair) {
                if (support[pair][slot]) {
                    preserved &= ~(1u << pair);
                }
            }
            if (!preserved) {
                break;
            }
        }
        for (int pair = 0; pair < pair_count; ++pair) {
            retained[pair] += static_cast<bool>(preserved & (1u << pair));
        }
    }
    return retained;
}
}

int main() {
    const std::clock_t start = std::clock();
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int menu_size;
    if (!(std::cin >> menu_size)) {
        return 2;
    }
    std::array<Pair, pair_count> pairs;
    for (auto& pair : pairs) {
        int width;
        std::cin >> width;
        pair.actual.resize(width);
        pair.wrong.resize(width);
        for (auto& token : pair.actual) std::cin >> token;
        for (auto& token : pair.wrong) std::cin >> token;
    }
    std::array<std::vector<Crib>, bodies> contexts;
    for (auto& pool : contexts) {
        int size;
        std::cin >> size;
        pool.resize(size);
        for (auto& row : pool) {
            for (auto& token : row) std::cin >> token;
        }
    }
    for (int index = 0; index < menu_size; ++index) {
        if (static_cast<double>(std::clock() - start) / CLOCKS_PER_SEC >= 418.0) {
            return 0;
        }
        int a, b, depth;
        if (!(std::cin >> a >> b >> depth)) {
            return 2;
        }
        Ranks ranks{};
        for (int token = 0; token < inventory; ++token) {
            ranks[token] = (a * token + b) % cards;
        }
        std::array<Support, pair_count> support;
        std::array<int, pair_count> intrinsic{};
        unsigned active = 0;
        for (int i = 0; i < pair_count; ++i) {
            intrinsic[i] = same_wire(pairs[i], ranks, depth, support[i]);
            if (intrinsic[i] >= 0) {
                active |= 1u << i;
            }
        }
        std::array<std::array<int, pair_count>, bodies> counts{};
        for (int body = 0; body < bodies && active; ++body) {
            counts[body] = count_pool(contexts[body], ranks, depth, support, active);
            for (int pair = 0; pair < pair_count; ++pair) {
                if (!counts[body][pair]) {
                    active &= ~(1u << pair);
                }
            }
        }
        std::cout << index;
        for (int i = 0; i < pair_count; ++i) {
            std::cout << ' ' << intrinsic[i];
            for (const auto& row : counts) std::cout << ' ' << row[i];
        }
        std::cout << '\n';
    }
    return 0;
}
