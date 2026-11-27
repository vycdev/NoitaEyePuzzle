// Weighted modular agreements for the Noita copy-window statistic.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <map>
#include <numeric>
#include <tuple>
#include <utility>
#include <vector>

namespace {
constexpr int MaxCards = 83;
using Mask = std::bitset<MaxCards>;

int mod(int x, int n) {
    return (x % n + n) % n;
}

struct Edge {
    int a, b, window, weight;
};

class RelativePositions {
    int n;
    Mask full;
    std::vector<int> parent, difference;
    std::vector<Mask> used;

public:
    explicit RelativePositions(int cards)
        : n(cards), parent(n), difference(n), used(n) {
        std::iota(parent.begin(), parent.end(), 0);
        full.set();
        full >>= MaxCards - n;
        for (Mask& shape : used)
            shape.set(0);
    }

    std::pair<int, int> find(int glyph) {
        if (parent[glyph] != glyph) {
            auto [root, offset] = find(parent[glyph]);
            difference[glyph] = mod(difference[glyph] + offset, n);
            parent[glyph] = root;
        }
        return {parent[glyph], difference[glyph]};
    }

    Mask rotate(Mask shape, int shift) const {
        return ((shape << shift) | (shape >> (n - shift))) & full;
    }

    bool join(int a, int b, int shift) {
        auto [left, da] = find(a);
        auto [right, db] = find(b);
        int offset = mod(shift + da - db, n);
        if (left == right)
            return offset == 0;
        if (used[left].count() < used[right].count()) {
            std::swap(left, right);
            offset = mod(-offset, n);
        }
        Mask translated = rotate(used[right], offset);
        if ((used[left] & translated).any())
            return false;
        parent[right] = left;
        difference[right] = offset;
        used[left] |= translated;
        return true;
    }

    std::vector<int> pack() {
        // A component may be internally consistent yet collide with another
        // component at every rotation. Keep the larger packed groups and
        // place unassigned glyphs in the unused slots as singletons.
        std::vector<std::vector<std::pair<int, int>>> groups(n);
        for (int glyph = 0; glyph < n; ++glyph) {
            auto [root, offset] = find(glyph);
            groups[root].emplace_back(glyph, offset);
        }
        std::vector<int> order(n), pos(n, -1);
        std::iota(order.begin(), order.end(), 0);
        std::stable_sort(order.begin(), order.end(), [&](int a, int b) {
            return groups[a].size() > groups[b].size();
        });
        Mask occupied;
        for (int root : order) {
            if (groups[root].size() < 2)
                break;
            for (int offset = 0; offset < n; ++offset) {
                const Mask translated = rotate(used[root], offset);
                if ((translated & occupied).any())
                    continue;
                occupied |= translated;
                for (const auto& [glyph, local] : groups[root])
                    pos[glyph] = mod(offset + local, n);
                break;
            }
        }
        int slot = 0;
        for (int& p : pos) {
            if (p >= 0)
                continue;
            while (occupied.test(slot))
                ++slot;
            p = slot++;
        }
        return pos;
    }
};

struct Solution {
    int score = -1;
    std::vector<int> positions;
    std::vector<int> shifts;
};

class Optimizer {
    int n;
    std::vector<Edge> edges;
    std::vector<std::vector<int>> incident;
    std::vector<int> fixed;

    int edge_delta(const std::vector<int>& positions, const Edge& e) const {
        return mod(positions[e.b] - positions[e.a], n);
    }

    int score(const std::vector<int>& positions, const std::vector<int>& shifts) const {
        int result = 0;
        for (const Edge& edge : edges)
            if (edge_delta(positions, edge) == shifts[edge.window])
                result += edge.weight;
        return result;
    }

    Solution free_shifts(std::vector<int> positions) const {
        std::vector<std::array<int, MaxCards>> histogram(fixed.size());
        for (const Edge& edge : edges)
            histogram[edge.window][edge_delta(positions, edge)] += edge.weight;
        std::vector<int> shifts = fixed;
        int result = 0;
        for (size_t w = 0; w < fixed.size(); ++w) {
            for (int d = 0; d < n; ++d)
                if (histogram[w][d] > histogram[w][shifts[w]])
                    shifts[w] = d;
            result += histogram[w][shifts[w]];
        }
        return {result, std::move(positions), std::move(shifts)};
    }

    std::vector<int> greedy(const std::vector<int>& shifts, uint64_t state) const {
        std::map<std::tuple<int, int, int>, int> weights;
        for (const Edge& edge : edges) {
            if (edge.a == edge.b)
                continue;
            if (edge.a < edge.b)
                weights[{edge.a, edge.b, shifts[edge.window]}] += edge.weight;
            else
                weights[{edge.b, edge.a, mod(-shifts[edge.window], n)}] += edge.weight;
        }
        std::vector<std::tuple<int, int, int, int>> order;
        for (const auto& [arrow, weight] : weights) {
            const auto [a, b, d] = arrow;
            int jitter = 0;
            if (state) {
                state ^= state << 13;
                state ^= state >> 7;
                state ^= state << 17;
                jitter = static_cast<int>(state % 801) - 400;
            }
            order.emplace_back(-weight * (1000 + jitter), a, b, d);
        }
        std::sort(order.begin(), order.end());
        RelativePositions chart(n);
        for (const auto& [weight, a, b, d] : order)
            chart.join(a, b, d);
        return chart.pack();
    }

    void improve(std::vector<int>& pos, const std::vector<int>& shifts, int sweeps) const {
        std::vector<int> inverse(n);
        for (int a = 0; a < n; ++a)
            inverse[pos[a]] = a;
        auto benefit = [&](int a, int b) {
            if (a == b)
                return 0;
            int change = 0;
            auto inspect = [&](int index) {
                const Edge& e = edges[index];
                const int before = edge_delta(pos, e);
                int left = e.a == a ? pos[b] : e.a == b ? pos[a] : pos[e.a];
                int right = e.b == a ? pos[b] : e.b == b ? pos[a] : pos[e.b];
                const int shift = shifts[e.window];
                change += e.weight * ((mod(right - left, n) == shift) - (before == shift));
            };
            for (int id : incident[a])
                inspect(id);
            for (int id : incident[b])
                if (edges[id].a != a && edges[id].b != a)
                    inspect(id);
            return change;
        };
        auto swap_glyphs = [&](int a, int b) {
            std::swap(inverse[pos[a]], inverse[pos[b]]);
            std::swap(pos[a], pos[b]);
        };
        for (int sweep = 0; sweep < sweeps; ++sweep) {
            bool moved = false;
            for (const Edge& e : edges) {
                const int shift = shifts[e.window];
                if (e.a == e.b || shift == 0 || edge_delta(pos, e) == shift)
                    continue;
                const int target_b = inverse[mod(pos[e.a] + shift, n)];
                const int target_a = inverse[mod(pos[e.b] - shift, n)];
                const int right = benefit(e.b, target_b);
                const int left = benefit(e.a, target_a);
                if (std::max(left, right) <= 0)
                    continue;
                if (right >= left)
                    swap_glyphs(e.b, target_b);
                else
                    swap_glyphs(e.a, target_a);
                moved = true;
            }
            if (!moved)
                break;
        }
    }

public:
    Optimizer(int cards, std::vector<Edge> entries, std::vector<int> shifts)
        : n(cards), edges(std::move(entries)), incident(n), fixed(std::move(shifts)) {
        std::stable_sort(edges.begin(), edges.end(),
                         [](const Edge& a, const Edge& b) { return a.weight > b.weight; });
        for (int i = 0; i < static_cast<int>(edges.size()); ++i) {
            incident[edges[i].a].push_back(i);
            if (edges[i].a != edges[i].b)
                incident[edges[i].b].push_back(i);
        }
    }

    std::pair<Solution, Solution> run() const {
        Solution best_fixed, best_free;
        auto keep = [&](const std::vector<int>& pos) {
            int points = score(pos, fixed);
            if (points > best_fixed.score)
                best_fixed = {points, pos, fixed};
            auto candidate = free_shifts(pos);
            if (candidate.score > best_free.score)
                best_free = std::move(candidate);
        };
        if (n <= 7) {
            std::vector<int> pos(n);
            std::iota(pos.begin(), pos.end(), 0);
            // Rotational symmetry permits p[0] = 0.
            do {
                keep(pos);
            } while (std::next_permutation(pos.begin() + 1, pos.end()));
            return {best_fixed, best_free};
        }
        for (uint64_t i = 0; i < 6; ++i) {
            auto pos = greedy(fixed, 0x9e3779b97f4a7c15ULL * i);
            improve(pos, fixed, 3);
            keep(pos);
        }
        for (uint64_t i = 1; i <= 4; ++i) {
            auto shifts = best_free.shifts;
            auto pos = i == 1 ? best_free.positions : greedy(shifts, 0xd1b54a32d192ed03ULL * i);
            for (int pass = 0; pass < 3; ++pass) {
                improve(pos, shifts, 3);
                auto candidate = free_shifts(pos);
                shifts = candidate.shifts;
                if (candidate.score > best_free.score)
                    best_free = std::move(candidate);
            }
        }
        return {best_fixed, best_free};
    }
};
}

extern "C" void cycle_fit(int n, int windows, int count, const int* inputs,
                          const int* offsets, int* scores, int* charts, int* shifts) {
    std::vector<Edge> edges;
    for (int i = 0; i < count; ++i)
        edges.push_back({inputs[4*i], inputs[4*i+1], inputs[4*i+2], inputs[4*i+3]});
    Optimizer engine(n, std::move(edges), std::vector<int>(offsets, offsets + windows));
    const auto [fixed, free] = engine.run();
    scores[0] = fixed.score;
    scores[1] = free.score;
    std::copy(fixed.positions.begin(), fixed.positions.end(), charts);
    std::copy(free.positions.begin(), free.positions.end(), charts + n);
    std::copy(free.shifts.begin(), free.shifts.end(), shifts);
}
