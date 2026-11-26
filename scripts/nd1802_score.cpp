#include <algorithm>
#include <cstdint>

namespace {
constexpr int deck_size = 83;
constexpr int site_count = 27;
constexpr int last_clock = 32;
constexpr int side = 256;

int coverage(const uint8_t* at_least, int largest) {
    int result = 0;
    for (int k = 1; k <= largest; ++k) {
        result += std::min(site_count, static_cast<int>(at_least[k]));
    }
    return result;
}
}

// Glyphs are ordered by clock and contain one representative per opening node.
// The same permutation is applied to the whole sample before ranking its labels.
extern "C" void nd1802_scan(const uint8_t* glyphs, const uint8_t* clocks,
                            int count16, int count32, const uint8_t* ranks,
                            int maps, const uint8_t* permutations, int draws,
                            int* scores) {
    uint8_t shifts[deck_size][last_clock] = {};
    for (int d = 1; d < deck_size; ++d) {
        for (int t = 0; t < last_clock; ++t) {
            shifts[d][t] = ((deck_size - d) * t) % deck_size;
        }
    }

    for (int draw = 0; draw < draws; ++draw) {
        int* best = scores + draw * 6;
        std::fill_n(best, 6, 0);
        uint8_t renamed[side];
        const auto* permutation = permutations + draw * deck_size;
        for (int i = 0; i < count32; ++i) {
            renamed[i] = permutation[glyphs[i]];
        }

        for (int m = 0; m < maps; ++m) {
            uint8_t values[side];
            const uint8_t* rank = ranks + m * deck_size;
            for (int i = 0; i < count32; ++i) {
                values[i] = rank[renamed[i]];
            }
            for (int d = 1; d < deck_size; ++d) {
                uint8_t bins[deck_size] = {};
                uint8_t at_least[side] = {};
                const uint8_t* shift = shifts[d];
                int largest = 0;
                auto add = [&](int i) {
                    int residue = values[i] + shift[clocks[i]];
                    residue -= residue >= deck_size ? deck_size : 0;
                    int count = ++bins[residue];
                    ++at_least[count];
                    largest = std::max(largest, count);
                };

                for (int i = 0; i < count16; ++i) {
                    add(i);
                }
                int first = coverage(at_least, largest);
                if (first > best[0]) {
                    best[0] = first;
                    best[1] = m;
                    best[2] = d;
                }
                for (int i = count16; i < count32; ++i) {
                    add(i);
                }
                if (count32 > count16) {
                    int second = coverage(at_least, largest);
                    if (second > best[3]) {
                        best[3] = second;
                        best[4] = m;
                        best[5] = d;
                    }
                }
            }
        }
    }
}
