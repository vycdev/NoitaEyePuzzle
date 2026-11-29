#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <thread>

#if defined(__aarch64__)
#include <arm_neon.h>
#endif

namespace {
constexpr int cards = 83;
constexpr int cells = 179;
constexpr int advances = cards - 1;
constexpr int sites = 27;

int top_sites(const uint8_t* counts) {
#if defined(__aarch64__)
    uint8x16_t bins[6];
    for (int row = 0; row < 6; ++row) {
        bins[row] = vaddq_u8(vld1q_u8(counts + 16 * row),
                             vld1q_u8(counts + cards + 16 * row));
    }
    bins[5] = vandq_u8(bins[5], vcombine_u8(vcreate_u8(0xFFFFFF), vdup_n_u8(0)));

    // f(h+1)-f(h) = 27 - number of bins strictly above h.
    // Most null histograms attain their minimum at 3.
    int h = 3;
    auto above = [&](int height) {
        const auto cutoff = vdupq_n_u8(height);
        auto count = vdupq_n_u8(0);
        for (auto row : bins) count = vsubq_u8(count, vcgtq_u8(row, cutoff));
        return vaddvq_u8(count);
    };
    auto excess = vdupq_n_u16(0);
    auto gt3 = vdupq_n_u8(0);
    auto ge3 = vdupq_n_u8(0);
    for (auto row : bins) {
        gt3 = vsubq_u8(gt3, vcgtq_u8(row, vdupq_n_u8(3)));
        ge3 = vsubq_u8(ge3, vcgeq_u8(row, vdupq_n_u8(3)));
        excess = vpadalq_u8(excess, vqsubq_u8(row, vdupq_n_u8(3)));
    }
    int total = sites * h + vaddvq_u16(excess);
    int greater = vaddvq_u8(gt3);
    while (greater > sites) {
        total += sites - greater;
        greater = above(++h);
    }
    int at_least = vaddvq_u8(ge3);
    while (at_least < sites) {
        total += at_least - sites;
        at_least = above(--h - 1);
    }
    return total;
#else
    uint8_t folded[cards];
    for (int i = 0; i < cards; ++i) folded[i] = counts[i] + counts[i + cards];
    std::nth_element(folded, folded + sites, folded + cards, std::greater<uint8_t>());
    int total = 0;
    for (int i = 0; i < sites; ++i) total += folded[i];
    return total;
#endif
}
}

extern "C" void kf2088_scan(const uint8_t* glyphs, const uint8_t* clocks,
                            const uint8_t* ranks, int decks,
                            const uint8_t* renames, int draws, int workers,
                            const int* stops, int prefixes,
                            uint8_t* maxima, uint8_t* table) {
    uint8_t shifts[advances][cells];
    for (int d = 0; d < advances; ++d) {
        for (int i = 0; i < cells; ++i) shifts[d][i] = ((cards - d - 1) * clocks[i]) % cards;
    }
    std::atomic<int> next{0};
    auto work = [&] {
        for (int draw; (draw = next.fetch_add(1, std::memory_order_relaxed)) < draws;) {
            const auto* permutation = renames + draw * cards;
            uint8_t renamed[cells];
            for (int i = 0; i < cells; ++i) renamed[i] = permutation[glyphs[i]];
            int best = 0, prefix = 0;
            for (int m = 0; m < decks; ++m) {
                const auto* rank = ranks + m * cards;
                uint8_t values[cells];
                for (int i = 0; i < cells; ++i) values[i] = rank[renamed[i]];
                for (int d = 0; d < advances; ++d) {
                    alignas(16) uint8_t counts[192] = {};
                    const auto* shift = shifts[d];
                    int i = 0;
                    for (; i + 7 < cells; i += 8) {
                        ++counts[values[i] + shift[i]];
                        ++counts[values[i+1] + shift[i+1]];
                        ++counts[values[i+2] + shift[i+2]];
                        ++counts[values[i+3] + shift[i+3]];
                        ++counts[values[i+4] + shift[i+4]];
                        ++counts[values[i+5] + shift[i+5]];
                        ++counts[values[i+6] + shift[i+6]];
                        ++counts[values[i+7] + shift[i+7]];
                    }
                    for (; i < cells; ++i) ++counts[values[i] + shift[i]];
                    const int score = top_sites(counts);
                    best = std::max(best, score);
                    if (table && draw == 0) table[m * advances + d] = score;
                }
                if (m + 1 == stops[prefix]) maxima[draw * prefixes + prefix++] = best;
            }
        }
    };
    if (workers == 2 && draws > 1) {
        std::thread other(work);
        work();
        other.join();
    } else {
        work();
    }
}
