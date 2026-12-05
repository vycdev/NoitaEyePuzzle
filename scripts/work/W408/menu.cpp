// Exact fixed-chart agreement and Carlitz-rank completion over prime fields.
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <utility>
#include <vector>

namespace {
constexpr int capacity = 84;
using Action = std::array<std::uint8_t, capacity>;
using Edges = std::vector<std::pair<int, int>>;

std::vector<Action> projectivities(int q) {
    std::vector<Action> maps;
    maps.reserve(q * (q * q - 1));
    for (int a = 1; a < q; ++a) {
        for (int b = 0; b < q; ++b) {
            Action map{};
            for (int x = 0; x < q; ++x) map[x] = (a * x + b) % q;
            map[q] = q;
            maps.push_back(map);
        }
    }
    std::array<int, capacity> inv{};
    for (int x = 1; x < q; ++x) {
        for (int y = 1; y < q; ++y) {
            if (x * y % q == 1) inv[x] = y;
        }
        if (!inv[x]) throw std::runtime_error("modulus must be prime");
    }
    for (int h = 0; h < q; ++h) {
        for (int k = 1; k < q; ++k) {
            for (int b = 0; b < q; ++b) {
                Action map{};
                for (int x = 0; x < q; ++x) {
                    map[x] = x == h ? q : (b + k * inv[(x - h + q) % q]) % q;
                }
                map[q] = b;
                maps.push_back(map);
            }
        }
    }
    return maps;
}

// Closed cycles are forced. All nontrivial open paths can share one cycle.
int rank_completion(const Action& map, const Edges& edges, int q) {
    std::array<std::int8_t, capacity> next;
    next.fill(-1);
    std::array<bool, capacity> incoming{};
    for (auto [x, y] : edges) {
        int u = map[x];
        if (u != y) {
            next[u] = y;
            incoming[y] = true;
        }
    }
    if (map[q] != q) {
        next[map[q]] = q;
        incoming[q] = true;
    }

    int path_vertices = 0;
    bool center_on_path = false;
    std::array<bool, capacity> visited{};
    for (int u = 0; u <= q; ++u) {
        if (incoming[u] || next[u] < 0) continue;
        for (int v = u; v >= 0; v = next[v]) {
            visited[v] = true;
            ++path_vertices;
            center_on_path |= v == q;
        }
    }
    int rank = path_vertices ? path_vertices + (center_on_path ? -1 : 1) : 0;
    for (int u = 0; u <= q; ++u) {
        if (visited[u] || next[u] < 0) continue;
        int size = 0;
        bool center = false;
        for (int v = u; !visited[v]; v = next[v]) {
            visited[v] = true;
            ++size;
            center |= v == q;
        }
        rank += size + (center ? -1 : 1);
    }
    return rank;
}

struct Best {
    int value;
    int chart = -1;
    int ties = 0;

    void offer(int candidate, int index, bool minimize = false) {
        if (minimize ? candidate < value : candidate > value) {
            value = candidate;
            chart = index;
            ties = 1;
        } else if (candidate == value) {
            ++ties;
        }
    }

    void print() const { std::cout << ' ' << value << ' ' << chart << ' ' << ties; }
};

struct Summary {
    Best observed{-1};
    Best permutation_ceiling{-1};
    Best complete_ceiling{-2};
    Best rank{3 * capacity};

    void print(bool rank_only) const {
        if (!rank_only) {
            observed.print();
            permutation_ceiling.print();
            complete_ceiling.print();
        }
        rank.print();
    }
};

void analyze(int q, const std::vector<Action>& menu, const Edges& edges, bool rank_only) {
    const int d = static_cast<int>(edges.size());
    const int affine_count = q * (q - 1);
    std::array<bool, capacity> domain{}, image{}, used_sums{};
    bool sum_conflict = false;
    for (auto [x, y] : edges) {
        if (x < 0 || x >= q || y < 0 || y >= q || domain[x] || image[y]) {
            throw std::runtime_error("expected a partial injection on the finite field");
        }
        domain[x] = image[y] = true;
        int sum = (x + y) % q;
        sum_conflict |= used_sums[sum];
        used_sums[sum] = true;
    }
    std::vector<int> free_inputs;
    for (int x = 0; x < q; ++x) {
        if (!domain[x]) free_inputs.push_back(x);
    }
    Summary affine, projective;
    for (int index = 0; index < static_cast<int>(menu.size()); ++index) {
        bool is_affine = index < affine_count;
        const Action& map = menu[index];
        int observed = 0;
        for (auto [x, y] : edges) observed += map[x] == y;
        if (!rank_only) {
            int free = 0;
            int complete_free = 0;
            auto sums = used_sums;
            for (int x : free_inputs) {
                int y = map[x];
                if (y == q || image[y]) continue;
                ++free;
                int sum = (x + y) % q;
                complete_free += !sums[sum];
                sums[sum] = true;
            }
            int ceiling = observed + free;
            int complete = sum_conflict ? -1 : observed + complete_free;
            projective.observed.offer(observed, index);
            projective.permutation_ceiling.offer(ceiling, index);
            projective.complete_ceiling.offer(complete, index);
            if (is_affine) {
                affine.observed.offer(observed, index);
                affine.permutation_ceiling.offer(ceiling, index);
                affine.complete_ceiling.offer(complete, index);
            }
        }
        const int known_changes = d - observed;
        // If infinity moves it supplies one further moved point and one discount.
        const int lower = is_affine && known_changes ? known_changes + 1 : known_changes;
        if (lower > projective.rank.value && (!is_affine || lower > affine.rank.value)) continue;
        int rank = rank_completion(map, edges, q);
        projective.rank.offer(rank, index, true);
        if (is_affine) affine.rank.offer(rank, index, true);
    }
    affine.print(rank_only);
    projective.print(rank_only);
    std::cout << '\n';
}
}  // namespace

int main() {
    int q, count, rank_only;
    if (!(std::cin >> q >> count >> rank_only) || q < 5 || q >= capacity || count < 0) return 2;
    auto menu = projectivities(q);
    for (int row = 0; row < count; ++row) {
        int d;
        if (!(std::cin >> d) || d < 0 || d > q) return 2;
        Edges edges(d);
        for (auto& [x, y] : edges) {
            if (!(std::cin >> x >> y)) return 2;
        }
        analyze(q, menu, edges, rank_only);
    }
    return 0;
}
