// Exhaust small coordinate-deletion sets without panel quotas.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

namespace {

constexpr int capacity = 128;
struct Edge {
    int a, b, odd;
};

struct Closure {
    int n;
    std::array<int, capacity> parent{}, size{}, delta{};

    explicit Closure(int n) : n(n) {
        std::iota(parent.begin(), parent.begin() + n, 0);
        std::fill_n(size.begin(), n, 1);
        std::fill_n(delta.begin(), n, 0);
    }

    std::pair<int, int> root(int node) {
        if (parent[node] == node) {
            return {node, 0};
        }
        const auto [base, parity] = root(parent[node]);
        parent[node] = base;
        delta[node] ^= parity;
        return {base, delta[node]};
    }

    bool add(Edge edge) {
        auto [a, a_side] = root(edge.a);
        auto [b, b_side] = root(edge.b);
        const int difference = a_side ^ b_side ^ edge.odd;
        if (a == b) {
            return difference == 0;
        }
        if (size[a] > size[b]) {
            std::swap(a, b);
        }
        parent[a] = b;
        delta[a] = difference;
        size[b] += size[a];
        return true;
    }

    bool can_fit(int target) {
        std::array<std::array<int, 2>, capacity> classes{};
        for (int i = 0; i < n; ++i) {
            const auto [base, side] = root(i);
            ++classes[base][side];
        }
        std::bitset<capacity + 1> weights(1);
        for (int i = 0; i < n; ++i) {
            if (parent[i] == i) {
                weights = (weights << classes[i][0]) | (weights << classes[i][1]);
            }
        }
        return weights[target];
    }
};

struct Search {
    std::vector<Edge> edges;
    int n, target;
    std::clock_t deadline;
    std::array<int, 3> removed{};
    std::array<uint64_t, 3> status{};
    uint64_t checked = 0;
    bool complete = true;

    void test(int drops) {
        Closure state(n);
        int next = 0;
        for (int i = 0; i < static_cast<int>(edges.size()); ++i) {
            if (next < drops && i == removed[next]) {
                ++next;
            } else if (!state.add(edges[i])) {
                ++status[0];
                return;
            }
        }
        ++status[state.can_fit(target) ? 2 : 1];
    }

    void visit(int drops, int selected, int first) {
        if (selected == drops) {
            if ((checked & 255U) == 0 && std::clock() >= deadline) {
                complete = false;
                return;
            }
            ++checked;
            test(drops);
            return;
        }
        const int limit = static_cast<int>(edges.size()) - (drops - selected);
        for (int i = first; i <= limit && complete; ++i) {
            removed[selected] = i;
            visit(drops, selected + 1, i + 1);
        }
    }
};

struct QuotaSearch {
    std::array<std::vector<Edge>, 3> optional;
    std::array<int, 3> equivalent_to_no_drop{1, 1, 1};
    int target;
    std::clock_t deadline;
    bool complete = true;

    uint64_t visit(int bucket, const Closure& state) {
        if (std::clock() >= deadline) {
            complete = false;
            return 0;
        }
        uint64_t count = 0;
        const auto& edges = optional[bucket];
        for (int omitted = -1; omitted < static_cast<int>(edges.size()) && complete; ++omitted) {
            Closure next = state;
            bool consistent = true;
            for (int i = 0; i < static_cast<int>(edges.size()); ++i) {
                if (i != omitted && !next.add(edges[i])) {
                    consistent = false;
                    break;
                }
            }
            if (!consistent || !next.can_fit(target)) {
                continue;
            }
            // After fixing a bucket's surviving edges, further buckets only add constraints.
            const uint64_t fits = bucket == 2 ? 1 : visit(bucket + 1, next);
            count += fits * (omitted == -1 ? equivalent_to_no_drop[bucket] : 1);
        }
        return count;
    }
};

int quotas() {
    const std::clock_t start = std::clock();
    int n, target;
    double seconds;
    std::array<int, 3> lengths;
    if (!(std::cin >> n >> target >> lengths[0] >> lengths[1] >> lengths[2] >> seconds) ||
        n < 1 || n > capacity || target < 0 || target > n || seconds <= 0 ||
        std::any_of(lengths.begin(), lengths.end(), [](int k) { return k < 0; })) {
        return 2;
    }
    QuotaSearch solver;
    solver.target = target;
    solver.deadline = start + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC);
    Closure common(n);
    bool consistent = true;
    for (int bucket = 0; bucket < 3; ++bucket) {
        std::map<std::tuple<int, int, int>, int> multiplicity;
        for (int j = 0; j < lengths[bucket]; ++j) {
            Edge edge;
            if (!(std::cin >> edge.a >> edge.b >> edge.odd) || edge.a < 0 || edge.b < 0 ||
                edge.a >= n || edge.b >= n || edge.odd < 0 || edge.odd > 1) {
                return 2;
            }
            if (edge.a > edge.b) {
                std::swap(edge.a, edge.b);
            }
            ++multiplicity[{edge.a, edge.b, edge.odd}];
        }
        for (const auto& [key, count] : multiplicity) {
            const auto [a, b, odd] = key;
            if (count > 1 || (a == b && odd == 0)) {
                // Removing one such coordinate leaves the same equation in force.
                consistent = common.add({a, b, odd}) && consistent;
                solver.equivalent_to_no_drop[bucket] += count;
            } else {
                solver.optional[bucket].push_back({a, b, odd});
            }
        }
    }
    const auto fit = consistent && common.can_fit(target) ? solver.visit(0, common) : 0;
    const std::clock_t ended = std::clock();
    const bool complete = solver.complete && ended < solver.deadline;
    std::cout << "{\"fit\":" << fit << ",\"cpu_seconds\":" << double(ended - start) / CLOCKS_PER_SEC
              << ",\"complete\":" << (complete ? "true" : "false") << "}\n";
    return 0;
}

}  // namespace

int main(int argc, char** argv) {
    if (argc == 2 && std::string(argv[1]) == "quotas") {
        return quotas();
    }
    if (argc != 1) {
        return 2;
    }
    const std::clock_t start = std::clock();
    int m, max_drops;
    double seconds;
    Search search;
    if (!(std::cin >> search.n >> m >> search.target >> max_drops >> seconds) ||
        search.n < 1 || search.n > capacity || m < 0 ||
        search.target < 0 || search.target > search.n ||
        max_drops < 0 || max_drops > 3 || seconds <= 0) {
        return 2;
    }
    search.deadline = start + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC);
    for (int i = 0; i < m; ++i) {
        Edge edge;
        if (!(std::cin >> edge.a >> edge.b >> edge.odd) || edge.a < 0 || edge.b < 0 ||
            edge.a >= search.n || edge.b >= search.n || edge.odd < 0 || edge.odd > 1) {
            return 2;
        }
        search.edges.push_back(edge);
    }
    std::cout << "{\"levels\":[";
    for (int drops = 0; drops <= max_drops && search.complete; ++drops) {
        if (drops) {
            std::cout << ',';
        }
        search.status = {};
        search.visit(drops, 0, 0);
        const auto [parity, capacity, fit] = search.status;
        std::cout << '[' << parity << ',' << capacity << ',' << fit << ']';
    }
    std::cout << "],\"cpu_seconds\":" << double(std::clock() - start) / CLOCKS_PER_SEC
              << ",\"complete\":" << (search.complete ? "true" : "false") << "}\n";
}
