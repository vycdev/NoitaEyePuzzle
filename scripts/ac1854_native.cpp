// Bounded permutation witness and fixed-graph null for Noita copy windows.
#include <algorithm>
#include <array>
#include <cstdint>
#include <numeric>
#include <random>
#include <vector>

namespace {
constexpr int max_cards = 83;

int mod(int value, int n) {
    return value < 0 ? value + n : (value >= n ? value - n : value);
}

struct Edge {
    int from;
    int to;
    int window;
};

struct Constraint {
    int from;
    int to;
    int delta;
};

using Positions = std::array<int, max_cards>;
using Table = std::array<std::array<int, max_cards>, max_cards>;

Positions grow_forest(int n, const std::vector<Constraint>& edges,
                      std::mt19937_64& rng) {
    Positions pos, inverse, roots, sites;
    pos.fill(-1);
    inverse.fill(-1);
    std::iota(roots.begin(), roots.begin() + n, 0);
    std::iota(sites.begin(), sites.begin() + n, 0);
    std::shuffle(roots.begin(), roots.begin() + n, rng);
    std::shuffle(sites.begin(), sites.begin() + n, rng);
    int root = 0, site = 0, placed = 0;
    while (placed < n) {
        while (pos[roots[root]] >= 0) ++root;
        while (inverse[sites[site]] >= 0) ++site;
        pos[roots[root]] = sites[site];
        inverse[sites[site]] = roots[root];
        ++placed;
        int previous;
        do {
            previous = placed;
            for (const auto& [from, to, delta] : edges) {
                if ((pos[from] < 0) == (pos[to] < 0)) continue;
                const bool forward = pos[from] >= 0;
                const int other = forward ? to : from;
                const int target = forward ? mod(pos[from] + delta, n)
                                           : mod(pos[to] - delta, n);
                if (inverse[target] >= 0) continue;
                pos[other] = target;
                inverse[target] = other;
                ++placed;
            }
        } while (previous < placed && placed < n);
    }
    return pos;
}

int improve(Positions& pos, int n, const std::vector<Constraint>& edges,
            int swap_passes) {
    Table counts, correction;
    int score = 0;
    for (const auto& [from, to, delta] : edges)
        score += mod(pos[to] - pos[from], n) == delta;
    for (int pass = 0; pass < swap_passes; ++pass) {
        for (int i = 0; i < n; ++i) {
            std::fill_n(counts[i].begin(), n, 0);
            std::fill_n(correction[i].begin(), n, 0);
        }
        for (const auto& [from, to, delta] : edges) {
            ++counts[from][mod(pos[to] - delta, n)];
            ++counts[to][mod(pos[from] + delta, n)];
            // Moving only one endpoint gives equal positions, which
            // satisfies no nonzero difference. Restore the true pair term.
            const int diff = mod(pos[to] - pos[from], n);
            correction[std::min(from, to)][std::max(from, to)] +=
                (diff == delta) + (n - diff == delta);
        }
        int best = 0, a = -1, b = -1;
        for (int i = 0; i < n; ++i) {
            for (int j = i + 1; j < n; ++j) {
                const int gain = counts[i][pos[j]] - counts[i][pos[i]] +
                                 counts[j][pos[i]] - counts[j][pos[j]] + correction[i][j];
                if (gain > best) {
                    best = gain;
                    a = i;
                    b = j;
                }
            }
        }
        if (!best) break;
        std::swap(pos[a], pos[b]);
        score += best;
    }
    return score;
}
}

extern "C" int ac1854_potential(int n, int edge_count, const int* raw_edges,
                                const int* offsets, uint64_t seed, int restarts,
                                int swap_passes, int* result) {
    std::vector<Constraint> edges;
    for (int k = 0; k < edge_count; ++k) {
        const Edge edge{raw_edges[3*k], raw_edges[3*k+1], raw_edges[3*k+2]};
        if (edge.from != edge.to) edges.push_back({edge.from, edge.to, offsets[edge.window]});
    }
    std::mt19937_64 rng(seed);
    int best = -1;
    for (int i = 0; i < restarts; ++i) {
        std::shuffle(edges.begin(), edges.end(), rng);
        Positions pos = grow_forest(n, edges, rng);
        const int score = improve(pos, n, edges, swap_passes);
        if (score <= best) continue;
        best = score;
        for (int g = 0; g < n; ++g) result[g] = mod(pos[g] - pos[0], n);
    }
    return best;
}

extern "C" void ac1854_cycle_counts(int n, int n_signatures, const int* signatures,
                                    int window_count, int n_draws, const int* offsets,
                                    int* scores) {
    for (int j = 0; j < n_draws; ++j) {
        const int* values = offsets + j * window_count;
        int oriented[2*max_cards+1] = {};
        for (int w = 0; w < window_count; ++w) {
            oriented[max_cards + w + 1] = values[w];
            oriented[max_cards - w - 1] = -values[w];
        }
        int three = 0, four = 0;
        for (int i = 0; i < n_signatures; ++i) {
            const int* row = signatures + 6*i;
            const int sum = oriented[max_cards+row[0]] + oriented[max_cards+row[1]] +
                            oriented[max_cards+row[2]] + oriented[max_cards+row[3]];
            if (sum % n == 0) {
                three += row[4];
                four += row[5];
            }
        }
        scores[2*j] = three;
        scores[2*j+1] = four;
    }
}
