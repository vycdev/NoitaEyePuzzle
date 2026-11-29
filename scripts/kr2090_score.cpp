#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <thread>
#include <vector>
#include <limits>
#include <pthread.h>

#define KR2090_LIBRARY
#include "kr2090_pool.cpp"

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
namespace {
struct PoolIndex {
    Recipes recipes;
    std::vector<uint32_t> ids;
    explicit PoolIndex(const char* folder, const char* replay_path) : recipes(folder) {
        std::ofstream replay(replay_path, std::ios::binary);
        ids.reserve(34'561'994);
        stream_pool(recipes, [&](uint32_t id, const Deck&) { ids.push_back(id); }, replay);
        if (!replay) throw std::runtime_error("Short replay write");
    }
};

struct Draw {
    alignas(16) uint8_t renamed[192]{};
};

struct Hit {
    int score, index, advance;
};

bool better(const Hit& a, const Hit& b) {
    if (a.score != b.score) return a.score > b.score;
    if (a.index != b.index) return a.index < b.index;
    return a.advance < b.advance;
}

class Leaderboard {
public:
    explicit Leaderboard(int count) : count(count) {
        best.fill({0, std::numeric_limits<int>::max(), advances+1});
    }

    int floor() const { return count ? best[count-1].score : 0; }

    void insert(Hit hit) {
        if (!count || !better(hit, best[count-1])) return;
        auto stop = best.begin()+count;
        auto at = std::lower_bound(best.begin(), stop, hit, better);
        std::move_backward(at, stop-1, stop);
        *at = hit;
    }

    std::array<Hit, 10> best;
private:
    int count;
};

void lookup(const Deck& rank, const Draw& draw, uint8_t* values) {
#if defined(__aarch64__)
    uint8x16x4_t first;
    for (int i = 0; i < 4; ++i) first.val[i] = vld1q_u8(rank.data()+16*i);
    uint8x16x2_t last;
    last.val[0] = vld1q_u8(rank.data()+64);
    uint8_t tail[16] = {rank[80], rank[81], rank[82]};
    last.val[1] = vld1q_u8(tail);
    for (int i = 0; i < 192; i += 16) {
        auto letters = vld1q_u8(draw.renamed+i);
        auto a = vqtbl4q_u8(first, letters);
        auto b = vqtbl2q_u8(last, vsubq_u8(letters, vdupq_n_u8(64)));
        vst1q_u8(values+i, vorrq_u8(a, b));
    }
#else
    for (int i = 0; i < cells; ++i) values[i] = rank[draw.renamed[i]];
#endif
}

template<int First, int Last>
void add_counts(uint8_t* bins, const uint8_t* values, const uint8_t* shift) {
    for (int i = First; i < Last; ++i) ++bins[values[i]+shift[i]];
}

int upper_at_three(const uint8_t* bins) {
#if defined(__aarch64__)
    auto total = vdupq_n_u16(0);
    for (int row = 0; row < 6; ++row) {
        auto folded = vaddq_u8(vld1q_u8(bins+16*row), vld1q_u8(bins+cards+16*row));
        if (row == 5) folded = vandq_u8(folded, vcombine_u8(vcreate_u8(0xFFFFFF), vdup_n_u8(0)));
        total = vpadalq_u8(total, vqsubq_u8(folded, vdupq_n_u8(3)));
    }
    return 3*sites+vaddvq_u16(total);
#else
    int total = 3*sites;
    for (int i = 0; i < cards; ++i) total += std::max(0, int(bins[i])+bins[i+cards]-3);
    return total;
#endif
}

// With 152 observations, their top-27 score plus the 27 unprocessed
// observations is an upper bound. Any histogram height gives an upper
// bound on the partial top-27 sum, including the cheap fixed height three.
int score_setting(const uint8_t* values, const uint8_t* shift, int floor) {
    alignas(16) uint8_t bins[192] = {};
    if (floor >= 127) {
        add_counts<0, 152>(bins, values, shift);
        if (upper_at_three(bins)+27 < floor) return 0;
        add_counts<152, cells>(bins, values, shift);
    } else {
        add_counts<0, cells>(bins, values, shift);
    }
    return top_sites(bins);
}

template<class GetRank>
void batch(const uint8_t* design, const uint8_t* clocks, int draws,
           int rows, int base, int workers, GetRank get, uint8_t* maxima,
           uint8_t* tables, Hit* hits, const int* source_indices, const int* cutoffs) {
    alignas(16) uint8_t shifts[advances][192]{};
    for (int d = 0; d < advances; ++d)
        for (int i = 0; i < cells; ++i) shifts[d][i] = ((cards-d-1)*clocks[i]) % cards;
    std::vector<Draw> inputs(draws);
    for (int draw = 0; draw < draws; ++draw)
        std::copy_n(design+draw*cells, cells, inputs[draw].renamed);

    const int keep = hits ? 10 : 0;
    std::array<Leaderboard, 2> leaders{Leaderboard(keep), Leaderboard(keep)};
    std::array<std::vector<uint8_t>, 2> local{std::vector<uint8_t>(draws), std::vector<uint8_t>(draws)};
    for (auto& best : local) std::copy_n(maxima, draws, best.begin());

    auto work = [&](int worker) {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        auto& max = local[worker];
        for (int i = worker; i < rows; i += workers) {
            const auto rank = get(i);
            for (int draw = 0; draw < draws; ++draw) {
                if (cutoffs && cutoffs[draw] && max[draw] >= cutoffs[draw]) continue;
                alignas(16) uint8_t values[192];
                lookup(rank, inputs[draw], values);
                const bool recording = keep && draw == 0;
                const int floor = tables ? 0 : recording ? leaders[worker].floor() :
                    std::max<int>(max[draw]+1, cutoffs ? cutoffs[draw] : 0);
                for (int d = 0; d < advances; ++d) {
                    const int score = score_setting(values, shifts[d], floor);
                    if (tables) tables[(size_t(draw)*rows+i)*advances+d] = score;
                    max[draw] = std::max<int>(max[draw], score);
                    if (recording && score >= leaders[worker].floor()) {
                        const int index = source_indices ? source_indices[i] : base+i;
                        leaders[worker].insert({score, index, d+1});
                    }
                }
            }
        }
    };
    if (workers == 2) {
        std::thread helper(work, 1);
        work(0);
        helper.join();
    } else {
        work(0);
    }
    for (int draw = 0; draw < draws; ++draw)
        maxima[draw] = std::max(local[0][draw], local[1][draw]);
    if (hits) {
        Leaderboard merged(keep);
        for (const auto& leader : leaders)
            for (const auto& hit : leader.best) merged.insert(hit);
        std::copy(merged.best.begin(), merged.best.end(), hits);
    }
}
}

extern "C" void kr2090_scan(const uint8_t* design, const uint8_t* clocks, int draws,
                            const uint8_t* ranks, int rows, int workers,
                            uint8_t* maxima, uint8_t* tables, const int* cutoffs) {
    batch(design, clocks, draws, rows, 0, workers, [&](int i) {
        Deck rank;
        std::copy_n(ranks+i*cards, cards, rank.begin());
        return rank;
    }, maxima, tables, nullptr, nullptr, cutoffs);
}

extern "C" PoolIndex* kr2090_open(const char* folder, const char* replay) {
    try { return new PoolIndex(folder, replay); }
    catch (const std::exception& error) {
        std::cerr << error.what() << std::endl;
        return nullptr;
    }
}

extern "C" void kr2090_close(PoolIndex* pool) { delete pool; }
extern "C" size_t kr2090_size(const PoolIndex* pool) { return pool->ids.size(); }

extern "C" void kr2090_ranks(const PoolIndex* pool, const int* indices, int count,
                             uint8_t* ranks, uint32_t* orders) {
    for (int i = 0; i < count; ++i) {
        const auto id = pool->ids.at(indices[i]);
        const auto rank = pool->recipes.rank(id);
        std::copy(rank.begin(), rank.end(), ranks+i*cards);
        if (orders) orders[i] = id;
    }
}

extern "C" void kr2090_block(const PoolIndex* pool, const uint8_t* design,
                             const uint8_t* clocks, int draws, int first, int rows,
                             int workers, uint8_t* maxima, Hit* hits, const int* cutoffs) {
    batch(design, clocks, draws, rows, first, workers, [&](int i) {
        return pool->recipes.rank(pool->ids[first+i]);
    }, maxima, nullptr, hits, nullptr, cutoffs);
}
