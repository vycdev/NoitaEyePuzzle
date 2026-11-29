#include <algorithm>
#include <cstdint>
#include <functional>

#if defined(__aarch64__)
#include <arm_neon.h>
#endif

namespace {
constexpr int n = 83;
constexpr int sites = 27;
constexpr int maximum_cells = 9 * 48;

// The top-k sum is min_h(k*h + sum(max(bin-h, 0))). At the minimizing
// integer h, at least k bins are >=h and at most k are strictly above h.
int top27(const uint8_t* unfolded, int height) {
#if defined(__aarch64__)
    uint8x16_t bins[6];
    for (int i = 0; i < 6; ++i) {
        bins[i] = vaddq_u8(vld1q_u8(unfolded + 16*i),
                           vld1q_u8(unfolded + n + 16*i));
    }
    bins[5] = vandq_u8(bins[5], vcombine_u8(vcreate_u8(0xFFFFFF), vdup_n_u8(0)));
    for (;;) {
        const auto cutoff = vdupq_n_u8(height);
        auto equal_or_above = vdupq_n_u8(0);
        auto above = vdupq_n_u8(0);
        auto excess = vdupq_n_u16(0);
        for (const auto row : bins) {
            equal_or_above = vsubq_u8(equal_or_above, vcgeq_u8(row, cutoff));
            above = vsubq_u8(above, vcgtq_u8(row, cutoff));
            excess = vpadalq_u8(excess, vqsubq_u8(row, cutoff));
        }
        if (vaddvq_u8(above) > sites) {
            ++height;
        } else if (height && vaddvq_u8(equal_or_above) < sites) {
            --height;
        } else {
            return sites * height + vaddvq_u16(excess);
        }
    }
#else
    uint8_t counts[n];
    for (int i = 0; i < n; ++i) counts[i] = unfolded[i] + unfolded[i+n];
    std::nth_element(counts, counts + sites, counts + n, std::greater<uint8_t>());
    int total = 0;
    for (int i = 0; i < sites; ++i) total += counts[i];
    return total;
#endif
}
}

// Each draw applies one global permutation to all observed glyphs. Counts for
// longer cutoffs extend the same histogram. An optional full identity-score
// table is used for independent checks and the preregistered top-ten display.
extern "C" void kd2086_scan(const uint8_t* glyphs, const uint8_t* clocks,
                           const int* stops, int windows, const uint8_t* ranks,
                           int maps, const uint8_t* permutations, int draws,
                           int* maxima, uint16_t* table) {
    uint8_t shifts[n][maximum_cells];
    int cells = stops[windows-1];
    for (int advance = 1; advance < n; ++advance) {
        for (int i = 0; i < cells; ++i) {
            shifts[advance][i] = ((n - advance) * clocks[i]) % n;
        }
    }
    for (int draw = 0; draw < draws; ++draw) {
        auto* best = maxima + draw * windows;
        std::fill_n(best, windows, 0);
        uint8_t renamed[maximum_cells];
        for (int i = 0; i < cells; ++i) renamed[i] = permutations[draw*n + glyphs[i]];
        for (int m = 0; m < maps; ++m) {
            uint8_t values[maximum_cells];
            for (int i = 0; i < cells; ++i) values[i] = ranks[m*n + renamed[i]];
            for (int d = 1; d < n; ++d) {
                alignas(16) uint8_t unfolded[192] = {};
                int i = 0;
                const auto* shift = shifts[d];
                for (int w = 0; w < windows; ++w) {
                    const int stop = stops[w];
                    for (; i + 3 < stop; i += 4) {
                        ++unfolded[values[i] + shift[i]];
                        ++unfolded[values[i+1] + shift[i+1]];
                        ++unfolded[values[i+2] + shift[i+2]];
                        ++unfolded[values[i+3] + shift[i+3]];
                    }
                    for (; i < stop; ++i) ++unfolded[values[i] + shift[i]];
                    int score = top27(unfolded, stop / n + 1);
                    best[w] = std::max(best[w], score);
                    if (table && !draw) table[((m*82 + d-1)*windows) + w] = score;
                }
            }
        }
    }
}
