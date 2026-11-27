// Rank legal W4 rows under the necessary constraints of supplied glyph routes.
#include <algorithm>
#include <cstdint>
#include <queue>
#include <vector>

namespace {
using Mask = unsigned __int128;

Mask bit(int at) {
    return Mask{1} << at;
}

struct Rectangle {
    Mask old_slots;
    Mask next_slots;
};

struct Candidate {
    double score;
    uint64_t order;
    int size;
    int dest[4];
    int source[4];

    // The least desirable retained row is at the head of the heap.
    bool operator<(const Candidate& other) const {
        if (score != other.score) return score > other.score;
        return order < other.order;
    }
};

struct Ranking {
    int n;
    int cap;
    const uint8_t* permitted;
    const double* weight;
    std::vector<Rectangle> needs;
    std::priority_queue<Candidate> heap;
    Mask must_move = 0;
    uint64_t order = 0;

    void offer(const int* dest, const int* source, int size) {
        Candidate candidate{};
        candidate.order = order++;
        candidate.size = size;
        Mask changed = 0;
        for (int i = 0; i < size; ++i) {
            int d = dest[i];
            int s = source[i];
            if (!permitted[s * n + d]) return;
            changed |= bit(d);
            candidate.score += weight[s * n + d] - weight[d * n + d];
            candidate.dest[i] = d;
            candidate.source[i] = s;
        }
        if ((must_move & changed) != must_move) return;
        if (static_cast<int>(heap.size()) == cap && !(candidate < heap.top())) return;
        for (const auto& [old_slots, next_slots] : needs) {
            if (old_slots & next_slots & ~changed) continue;
            bool crosses = false;
            for (int i = 0; i < size; ++i) {
                if ((old_slots & bit(source[i])) && (next_slots & bit(dest[i]))) {
                    crosses = true;
                    break;
                }
            }
            if (!crosses) return;
        }
        if (static_cast<int>(heap.size()) == cap) heap.pop();
        heap.push(candidate);
    }

    void enumerate(int max_width) {
        offer(nullptr, nullptr, 0);
        int sites[4];
        if (max_width < 2) return;
        for (int i = 0; i < n; ++i) {
            sites[0] = i;
            for (int j = i + 1; j < n; ++j) {
                sites[1] = j;
                int pair[] = {j, i};
                offer(sites, pair, 2);
                for (int k = j + 1; k < n; ++k) {
                    sites[2] = k;
                    int triples[][3] = {{j, k, i}, {k, i, j}};
                    for (const auto& cycle : triples) offer(sites, cycle, 3);
                    for (int l = k + 1; l < n; ++l) {
                        sites[3] = l;
                        int derangements[][4] = {
                            {j, i, l, k}, {j, k, l, i}, {j, l, i, k},
                            {k, i, l, j}, {k, l, i, j}, {k, l, j, i},
                            {l, i, j, k}, {l, k, i, j}, {l, k, j, i}
                        };
                        for (const auto& cycle : derangements) offer(sites, cycle, 4);
                    }
                }
            }
        }
    }

    int export_rows(int32_t* output) {
        int count = static_cast<int>(heap.size());
        for (int r = count - 1; r >= 0; --r) {
            auto row = output + r * n;
            for (int i = 0; i < n; ++i) row[i] = i;
            const auto& candidate = heap.top();
            for (int i = 0; i < candidate.size; ++i) {
                row[candidate.dest[i]] = candidate.source[i];
            }
            heap.pop();
        }
        return count;
    }
};
}  // namespace

extern "C" int rp1912_rank(int n, int cap, int max_width, const uint8_t* permitted,
                           const double* weight, int rectangles,
                           const uint64_t* masks, int32_t* output) {
    Ranking ranking{n, cap, permitted, weight, {}, {}};
    for (int d = 0; d < n; ++d) {
        if (!permitted[n * d + d]) ranking.must_move |= bit(d);
    }
    for (int i = 0; i < rectangles; ++i) {
        auto pair = masks + 4 * i;
        ranking.needs.push_back({
            Mask{pair[0]} | (Mask{pair[1]} << 64),
            Mask{pair[2]} | (Mask{pair[3]} << 64)
        });
    }
    ranking.enumerate(max_width);
    return ranking.export_rows(output);
}
