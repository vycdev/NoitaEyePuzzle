// Maximum witnessed offset agreements for the Noita copy panel.
#include <algorithm>
#include <array>
#include <cstdint>
#include <map>
#include <numeric>
#include <random>
#include <tuple>
#include <vector>

namespace {
constexpr int max_cards = 83;
using Positions = std::array<int, max_cards>;
using Table = std::array<Positions, max_cards>;

int mod(int value, int n) {
    return value < 0 ? value + n : (value >= n ? value - n : value);
}

struct Edge {
    int from;
    int to;
    int delta;
    int weight;
};

struct Component {
    std::vector<int> labels;
    std::array<bool, max_cards> occupied{};
};

Positions forest(int n, const std::vector<Edge>& edges, std::mt19937_64& rng) {
    Positions relative{}, owner{}, labels{}, shifts{};
    std::array<Component, max_cards> parts;
    for (int g = 0; g < n; ++g) {
        owner[g] = g;
        parts[g].labels.push_back(g);
        parts[g].occupied[0] = true;
    }
    for (const auto& [from, to, delta, weight] : edges) {
        int left = owner[from], right = owner[to];
        if (left == right) continue;
        int shift = mod(mod(relative[from] + delta, n) - relative[to], n);
        if (parts[left].labels.size() < parts[right].labels.size()) {
            std::swap(left, right);
            shift = mod(-shift, n);
        }
        auto& base = parts[left];
        auto& moving = parts[right];
        if (std::any_of(moving.labels.begin(), moving.labels.end(), [&](int g) {
                return base.occupied[mod(relative[g] + shift, n)];
            })) continue;
        for (int g : moving.labels) {
            relative[g] = mod(relative[g] + shift, n);
            base.occupied[relative[g]] = true;
            owner[g] = left;
            base.labels.push_back(g);
        }
        moving.labels.clear();
    }

    std::iota(labels.begin(), labels.begin() + n, 0);
    std::iota(shifts.begin(), shifts.begin() + n, 0);
    std::shuffle(labels.begin(), labels.begin() + n, rng);
    std::shuffle(shifts.begin(), shifts.begin() + n, rng);
    std::stable_sort(labels.begin(), labels.begin() + n, [&](int a, int b) {
        return parts[a].labels.size() > parts[b].labels.size();
    });
    Positions pos;
    pos.fill(-1);
    std::array<bool, max_cards> used{};
    for (int r = 0; r < n && !parts[labels[r]].labels.empty(); ++r) {
        const auto& group = parts[labels[r]].labels;
        int best_shift = 0, best_count = -1;
        for (int k = 0; k < n; ++k) {
            int shift = shifts[(k + r) % n];
            int available = 0;
            for (int g : group) available += !used[mod(relative[g] + shift, n)];
            if (available > best_count) {
                best_shift = shift;
                best_count = available;
                if (available == static_cast<int>(group.size())) break;
            }
        }
        for (int g : group) {
            int site = mod(relative[g] + best_shift, n);
            if (!used[site]) {
                used[site] = true;
                pos[g] = site;
            }
        }
    }
    int spare = 0;
    for (int r = 0; r < n; ++r) {
        int g = labels[r];
        if (pos[g] >= 0) continue;
        while (used[shifts[spare]]) ++spare;
        pos[g] = shifts[spare++];
    }
    return pos;
}

// Weighted version of step 1854's best label swap, with incident vote updates.
int improve(Positions& pos, int n, const std::vector<Edge>& edges,
            const std::array<std::vector<int>, max_cards>& incident,
            const std::vector<Positions>& direct, int swap_passes) {
    Table counts{};
    int score = 0;
    auto update = [&](const Edge& edge, int sign) {
        const auto& [a, b, d, w] = edge;
        counts[a][mod(pos[b] - d, n)] += sign * w;
        counts[b][mod(pos[a] + d, n)] += sign * w;
    };
    for (const auto& edge : edges) {
        update(edge, 1);
        score += edge.weight * (mod(pos[edge.to] - pos[edge.from], n) == edge.delta);
    }
    for (int pass = 0; pass < swap_passes; ++pass) {
        int gain = 0, a = -1, b = -1;
        for (int i = 0; i < n; ++i) {
            const int src = pos[i];
            for (int j = i + 1; j < n; ++j) {
                const int dst = pos[j];
                const int delta = mod(dst - src, n);
                // Moving one endpoint alone puts the two on the same site.
                // Restore the old/new vote of edges directly joining the pair.
                const int correction = direct[i*n+j][delta];
                const int value = counts[i][dst] - counts[i][src] +
                                  counts[j][src] - counts[j][dst] + correction;
                if (value > gain) {
                    gain = value;
                    a = i;
                    b = j;
                }
            }
        }
        if (gain == 0) break;
        auto update_pair = [&](int sign) {
            for (int k : incident[a]) update(edges[k], sign);
            for (int k : incident[b]) {
                if (edges[k].from != a && edges[k].to != a) update(edges[k], sign);
            }
        };
        update_pair(-1);
        std::swap(pos[a], pos[b]);
        update_pair(1);
        score += gain;
    }
    return score;
}
}  // namespace

extern "C" int sc2042_fit(int n, int count, const int* arrows, uint64_t seed,
                          int restarts, int swap_passes, int* answer) {
    std::map<std::tuple<int, int, int>, int> weights;
    for (int k = 0; k < count; ++k) {
        int a = arrows[3*k], b = arrows[3*k+1], d = arrows[3*k+2];
        if (a == b) continue;
        if (a > b) {
            std::swap(a, b);
            d = n - d;
        }
        ++weights[{a, b, d}];
    }
    std::vector<Edge> edges;
    std::array<std::vector<int>, max_cards> incident;
    std::vector<Positions> direct(n*n);
    for (const auto& [key, weight] : weights) {
        const auto [a, b, d] = key;
        incident[a].push_back(static_cast<int>(edges.size()));
        incident[b].push_back(static_cast<int>(edges.size()));
        edges.push_back({a, b, d, weight});
        direct[a*n+b][d] += weight;
        direct[a*n+b][n-d] += weight;
    }
    std::mt19937_64 rng(seed);
    std::vector<Edge> priority = edges;
    Positions best_pos{};
    int best = -1;
    for (int restart = 0; restart < restarts; ++restart) {
        Positions candidate;
        if (restart % 4 != 3) {
            std::shuffle(priority.begin(), priority.end(), rng);
            if (restart % 4 != 2) {
                std::stable_sort(priority.begin(), priority.end(), [](const Edge& a, const Edge& b) {
                    return a.weight > b.weight;
                });
            }
            candidate = forest(n, priority, rng);
        } else {
            candidate = best_pos;
            for (int jump = 0, jumps = 2 + rng() % 8; jump < jumps; ++jump) {
                int a = rng() % n, b = rng() % n;
                std::swap(candidate[a], candidate[b]);
            }
        }
        int score = improve(candidate, n, edges, incident, direct, swap_passes);
        if (score > best) {
            best = score;
            best_pos = candidate;
        }
    }
    for (int g = 0; g < n; ++g) answer[g] = mod(best_pos[g] - best_pos[0], n);
    return best;
}
