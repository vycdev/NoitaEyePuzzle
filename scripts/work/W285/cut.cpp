// Exact signed coordinate-cut costs for one fixed cardinality.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <limits>
#include <numeric>
#include <stdexcept>
#include <tuple>
#include <utility>
#include <vector>

namespace {

using Cost = uint16_t;
using Counts = uint64_t;
using Assignment = uint32_t;
constexpr Cost impossible = std::numeric_limits<Cost>::max();
constexpr size_t table_limit = 24 * 1024 * 1024;

struct Arrow {
    int a, b, odd;
    int bucket = 0;
};

struct Packet {
    int size, target, bound;
    double seconds;
    std::vector<Arrow> arrows;
};

struct Limit {
    std::clock_t until;
    void check() const {
        if (std::clock() >= until) {
            throw std::runtime_error("cpu");
        }
    }
};

struct Child {
    int id;
    std::vector<int> positions;
};

struct Bag {
    int node;
    std::vector<int> outer;
    std::vector<Child> children;
    std::vector<std::tuple<int, int, int>> equations;
    int size = 1;
    int count_limit = 0;

    size_t assignments() const {
        if (outer.size() >= 24) {
            throw std::runtime_error("width");
        }
        return size_t{1} << outer.size();
    }
};

struct Decomposition {
    std::vector<Bag> bags;
    std::vector<Child> roots;
    size_t width = 0;
};

Decomposition decompose(const Packet& packet, bool min_degree, Limit limit) {
    const int n = packet.size;
    std::vector<std::vector<bool>> graph(n, std::vector<bool>(n));
    for (const Arrow& edge : packet.arrows) {
        if (edge.a != edge.b) {
            graph[edge.a][edge.b] = graph[edge.b][edge.a] = true;
        }
    }
    std::vector<bool> live(n, true);
    std::vector<int> rank(n);
    Decomposition tree;
    for (int step = 0; step < n; ++step) {
        limit.check();
        auto best = std::make_tuple(n * n, n * n, n);
        std::vector<int> outer;
        int chosen = -1;
        for (int u = 0; u < n; ++u) {
            if (!live[u]) {
                continue;
            }
            std::vector<int> neighbors;
            for (int v = 0; v < n; ++v) {
                if (live[v] && graph[u][v]) {
                    neighbors.push_back(v);
                }
            }
            int fill = 0;
            for (size_t i = 0; i < neighbors.size(); ++i) {
                for (size_t j = 0; j < i; ++j) {
                    fill += !graph[neighbors[i]][neighbors[j]];
                }
            }
            const int degree = static_cast<int>(neighbors.size());
            const auto key = min_degree ? std::make_tuple(degree, fill, n - 1 - u)
                                        : std::make_tuple(fill, degree, u);
            if (key < best) {
                best = key;
                outer = std::move(neighbors);
                chosen = u;
            }
        }
        live[chosen] = false;
        rank[chosen] = step;
        for (int a : outer) {
            for (int b : outer) {
                if (a != b) {
                    graph[a][b] = true;
                }
            }
        }
        tree.width = std::max(tree.width, outer.size());
        tree.bags.push_back({chosen, std::move(outer), {}, {}});
    }
    for (const Arrow& edge : packet.arrows) {
        int a = edge.a, b = edge.b;
        if (rank[a] > rank[b]) {
            std::swap(a, b);
        }
        Bag& bag = tree.bags[rank[a]];
        if (a == b) {
            bag.equations.emplace_back(0, edge.odd, edge.bucket);
        } else {
            const auto loc = std::find(bag.outer.begin(), bag.outer.end(), b);
            if (loc == bag.outer.end()) {
                throw std::logic_error("original equation missing from bag");
            }
            bag.equations.emplace_back(1 + (loc - bag.outer.begin()), edge.odd, edge.bucket);
        }
    }
    for (int i = 0; i < n; ++i) {
        Bag& bag = tree.bags[i];
        bag.count_limit = std::min(bag.size, packet.target);
        if (bag.outer.empty()) {
            tree.roots.push_back({i, {}});
            continue;
        }
        auto earlier = [&](int a, int b) { return rank[a] < rank[b]; };
        const int parent_node = *std::min_element(bag.outer.begin(), bag.outer.end(), earlier);
        Bag& parent = tree.bags[rank[parent_node]];
        Child relative{i, {}};
        for (int vertex : bag.outer) {
            if (vertex == parent_node) {
                relative.positions.push_back(0);
                continue;
            }
            const auto loc = std::find(parent.outer.begin(), parent.outer.end(), vertex);
            if (loc == parent.outer.end()) {
                throw std::logic_error("child separator missing from parent bag");
            }
            relative.positions.push_back(1 + (loc - parent.outer.begin()));
        }
        parent.children.push_back(std::move(relative));
        parent.size += bag.size;
    }
    return tree;
}

Assignment project(Assignment current, const Child& child) {
    Assignment result = 0;
    for (size_t i = 0; i < child.positions.size(); ++i) {
        result |= ((current >> child.positions[i]) & 1U) << i;
    }
    return result;
}

int local_cost(const Bag& bag, Assignment fixed) {
    int cost = 0;
    for (const auto& [neighbor, odd, bucket] : bag.equations) {
        const int discrepancy = (fixed ^ (fixed >> neighbor)) & 1U;
        cost += discrepancy != odd;
    }
    return cost;
}

void check_storage(size_t entries, size_t width) {
    if (entries > table_limit / width) {
        throw std::runtime_error("memory");
    }
}

struct Minimum {
    const Decomposition& tree;
    const Packet& packet;
    Limit limit;
    std::vector<std::vector<Cost>> tables;

    const Cost* row(const Child& child, Assignment fixed) const {
        const Bag& bag = tree.bags[child.id];
        return tables[child.id].data() + project(fixed, child) * (bag.count_limit + 1);
    }

    void combine(const std::vector<Cost>& prior, std::vector<Cost>& next, int prefix_limit,
                 const Child& child, Assignment fixed) const {
        const Cost* data = row(child, fixed);
        const int right_limit = tree.bags[child.id].count_limit;
        std::fill(next.begin(), next.end(), impossible);
        for (int i = 0; i <= prefix_limit; ++i) {
            if (prior[i] == impossible) {
                continue;
            }
            for (int j = 0; j <= std::min(right_limit, packet.target - i); ++j) {
                if (data[j] != impossible) {
                    next[i + j] = std::min(next[i + j], Cost(prior[i] + data[j]));
                }
            }
        }
    }

    std::vector<Cost> run() {
        tables.resize(tree.bags.size());
        size_t used = 0;
        std::vector<Cost> current(packet.target + 1), updated(packet.target + 1);
        for (size_t i = 0; i < tree.bags.size(); ++i) {
            const Bag& bag = tree.bags[i];
            const size_t stride = bag.count_limit + 1;
            const size_t states = bag.assignments();
            used += states * stride;
            check_storage(used, sizeof(Cost));
            auto& data = tables[i];
            data.assign(states * stride, impossible);
            for (Assignment outer = 0; outer < states; ++outer) {
                if ((outer & 255U) == 0) {
                    limit.check();
                }
                for (int bit = 0; bit <= std::min(1, packet.target); ++bit) {
                    const Assignment fixed = (outer << 1) | bit;
                    std::fill(current.begin(), current.end(), impossible);
                    current[bit] = Cost(local_cost(bag, fixed));
                    int prefix = bit;
                    for (const Child& child : bag.children) {
                        combine(current, updated, prefix, child, fixed);
                        current.swap(updated);
                        prefix = std::min(packet.target, prefix + tree.bags[child.id].size);
                    }
                    for (size_t k = 0; k < stride; ++k) {
                        auto& entry = data[outer * stride + k];
                        entry = std::min(entry, current[k]);
                    }
                }
            }
        }
        std::fill(current.begin(), current.end(), impossible);
        current[0] = 0;
        int prefix = 0;
        for (const Child& root : tree.roots) {
            combine(current, updated, prefix, root, 0);
            current.swap(updated);
            prefix = std::min(packet.target, prefix + tree.bags[root.id].size);
        }
        return current;
    }

    bool split(const std::vector<Child>& children, Assignment fixed, int initial_count,
               Cost initial_cost, int target, Cost total, std::vector<int>& chosen) const {
        std::vector<std::vector<Cost>> prefix(children.size() + 1,
                                             std::vector<Cost>(packet.target + 1, impossible));
        prefix[0][initial_count] = initial_cost;
        int hi = initial_count;
        for (size_t i = 0; i < children.size(); ++i) {
            combine(prefix[i], prefix[i + 1], hi, children[i], fixed);
            hi = std::min(packet.target, hi + tree.bags[children[i].id].size);
        }
        if (prefix.back()[target] != total) {
            return false;
        }
        chosen.resize(children.size());
        for (size_t i = children.size(); i-- > 0;) {
            const Child& child = children[i];
            const Cost* data = row(child, fixed);
            const int hi_child = std::min(target, tree.bags[child.id].count_limit);
            int choice = 0;
            while (choice <= hi_child) {
                const Cost other = prefix[i][target - choice];
                if (data[choice] != impossible && other != impossible && data[choice] + other == total) {
                    break;
                }
                ++choice;
            }
            if (choice > hi_child) {
                throw std::logic_error("no minimizing child count");
            }
            chosen[i] = choice;
            target -= choice;
            total -= data[choice];
        }
        return true;
    }

    void descend(const Child& branch, Assignment parent, int count, std::vector<int>& bits) const {
        const Bag& bag = tree.bags[branch.id];
        const Cost total = row(branch, parent)[count];
        const Assignment outer = project(parent, branch);
        std::vector<int> assigned;
        for (int bit = 0; bit <= std::min(1, count); ++bit) {
            const Assignment fixed = (outer << 1) | bit;
            if (split(bag.children, fixed, bit, Cost(local_cost(bag, fixed)), count, total, assigned)) {
                bits[bag.node] = bit;
                for (size_t i = 0; i < assigned.size(); ++i) {
                    descend(bag.children[i], fixed, assigned[i], bits);
                }
                return;
            }
        }
        throw std::logic_error("cannot replay minimum row");
    }

    std::vector<int> witness(Cost total) const {
        std::vector<int> chosen, bits(packet.size, -1);
        if (!split(tree.roots, 0, 0, 0, packet.target, total, chosen)) {
            throw std::logic_error("cannot replay minimum root");
        }
        for (size_t i = 0; i < chosen.size(); ++i) {
            descend(tree.roots[i], 0, chosen[i], bits);
        }
        return bits;
    }
};

Counts sum_choices(Counts a, Counts b, Counts mask) {
    Counts result = 0;
    while (a) {
        result |= b << __builtin_ctzll(a);
        a &= a - 1;
    }
    return result & mask;
}

// For each cost, store a bit set of attainable populations rather than a minimum.
// The verifier uses the alternate bag order and never uses the optimizer's tables.
std::vector<Counts> bounded(const Packet& packet, const Decomposition& tree, Limit limit) {
    const int stride = packet.bound + 1;
    const Counts clip = (Counts{1} << (packet.target + 1)) - 1;
    std::vector<std::vector<Counts>> tables(tree.bags.size());
    std::vector<Counts> current(stride), next(stride);
    size_t used = 0;
    auto add_child = [&](const Child& child, Assignment fixed) {
        const Counts* data = tables[child.id].data() + project(fixed, child) * stride;
        std::fill(next.begin(), next.end(), 0);
        for (int left = 0; left < stride; ++left) {
            if (!current[left]) {
                continue;
            }
            for (int right = 0; right < stride - left; ++right) {
                next[left + right] |= sum_choices(current[left], data[right], clip);
            }
        }
        current.swap(next);
    };
    for (size_t i = 0; i < tree.bags.size(); ++i) {
        const Bag& bag = tree.bags[i];
        const size_t states = bag.assignments();
        used += states * stride;
        check_storage(used, sizeof(Counts));
        tables[i].assign(states * stride, 0);
        for (Assignment outer = 0; outer < states; ++outer) {
            if ((outer & 255U) == 0) {
                limit.check();
            }
            for (int bit = 0; bit <= 1; ++bit) {
                const Assignment fixed = (outer << 1) | bit;
                const int cost = local_cost(bag, fixed);
                if (cost > packet.bound) {
                    continue;
                }
                std::fill(current.begin(), current.end(), 0);
                current[cost] = (Counts{1} << bit) & clip;
                for (const Child& child : bag.children) {
                    add_child(child, fixed);
                }
                for (int price = 0; price < stride; ++price) {
                    tables[i][outer * stride + price] |= current[price];
                }
            }
        }
    }
    std::fill(current.begin(), current.end(), 0);
    current[0] = 1;
    for (const Child& root : tree.roots) {
        add_child(root, 0);
    }
    return current;
}

using Triple = std::array<int, 3>;

std::vector<int> vector_reach(const Packet& packet, const Decomposition& tree, Limit limit) {
    const int base = packet.bound + 1;
    const int stride = base * base * base;
    const Counts clip = (Counts{1} << (packet.target + 1)) - 1;
    auto code = [&](Triple x) {
        return *std::max_element(x.begin(), x.end()) < base ? x[0] + base * x[1] + base * base * x[2] : -1;
    };
    std::vector<std::vector<std::pair<int, int>>> joins(stride);
    for (int a = 0; a < stride; ++a) {
        for (int b = 0; b < stride; ++b) {
            const int c = code({a % base + b % base, a / base % base + b / base % base,
                                a / (base * base) + b / (base * base)});
            if (c >= 0) {
                joins[a].emplace_back(b, c);
            }
        }
    }

    std::vector<std::vector<Counts>> tables(tree.bags.size());
    std::vector<Counts> current(stride), next(stride);
    auto attach = [&](const Child& child, Assignment fixed) {
        const Counts* data = tables[child.id].data() + project(fixed, child) * stride;
        std::fill(next.begin(), next.end(), 0);
        for (int left = 0; left < stride; ++left) {
            if (!current[left]) {
                continue;
            }
            for (const auto& [right, combined] : joins[left]) {
                if (data[right]) {
                    next[combined] |= sum_choices(current[left], data[right], clip);
                }
            }
        }
        current.swap(next);
    };

    size_t entries = 0;
    for (size_t i = 0; i < tree.bags.size(); ++i) {
        const Bag& bag = tree.bags[i];
        const size_t states = bag.assignments();
        entries += states * stride;
        if (entries > (96 * 1024 * 1024) / sizeof(Counts)) {
            throw std::runtime_error("memory");
        }
        tables[i].assign(states * stride, 0);
        for (Assignment outer = 0; outer < states; ++outer) {
            if ((outer & 255U) == 0) {
                limit.check();
            }
            for (int bit = 0; bit <= 1; ++bit) {
                const Assignment fixed = (outer << 1) | bit;
                Triple local{};
                for (const auto& [neighbor, odd, bucket] : bag.equations) {
                    local[bucket] += static_cast<int>((fixed ^ (fixed >> neighbor)) & 1U) != odd;
                }
                const int price = code(local);
                if (price < 0) {
                    continue;
                }
                std::fill(current.begin(), current.end(), 0);
                current[price] = (Counts{1} << bit) & clip;
                for (const Child& child : bag.children) {
                    attach(child, fixed);
                }
                for (int c = 0; c < stride; ++c) {
                    tables[i][outer * stride + c] |= current[c];
                }
            }
        }
    }
    std::fill(current.begin(), current.end(), 0);
    current[0] = 1;
    for (const Child& root : tree.roots) {
        attach(root, 0);
    }
    std::vector<int> attained;
    for (int c = 0; c < stride; ++c) {
        if ((current[c] >> packet.target) & 1) {
            attained.push_back(c);
        }
    }
    return attained;
}

void print_list(const auto& values) {
    std::cout << '[';
    const char* comma = "";
    for (const auto value : values) {
        std::cout << comma << value;
        comma = ",";
    }
    std::cout << ']';
}

}  // namespace

int main(int argc, char** argv) {
    if (argc != 2) {
        return 2;
    }
    const std::string mode(argv[1]);
    Packet packet;
    int count;
    if (!(std::cin >> packet.size >> count >> packet.target >> packet.bound >> packet.seconds)) {
        return 2;
    }
    if (packet.size <= 0 || count < 0 || count >= 20000 || packet.target < 0 ||
        packet.target >= 63 || packet.target > packet.size || packet.bound < 0 ||
        (mode == "vectors" ? packet.bound > 5 : packet.bound > count) ||
        packet.seconds <= 0 || (mode != "min" && mode != "bounded" && mode != "vectors")) {
        return 2;
    }
    for (int i = 0; i < count; ++i) {
        Arrow edge;
        if (!(std::cin >> edge.a >> edge.b >> edge.odd) || edge.a < 0 || edge.b < 0 ||
            edge.a >= packet.size || edge.b >= packet.size || edge.odd < 0 || edge.odd > 1) {
            return 2;
        }
        if (mode == "vectors" && (!(std::cin >> edge.bucket) || edge.bucket < 0 || edge.bucket > 2)) {
            return 2;
        }
        packet.arrows.push_back(edge);
    }
    const std::clock_t start = std::clock();
    const Limit limit{start + static_cast<std::clock_t>(packet.seconds * CLOCKS_PER_SEC)};
    try {
        const auto tree = decompose(packet, mode != "min", limit);
        if (mode == "min") {
            Minimum solver{tree, packet, limit, {}};
            const auto costs = solver.run();
            const auto bits = solver.witness(costs[packet.target]);
            int mismatch = 0;
            for (const Arrow& arrow : packet.arrows) {
                mismatch += (bits[arrow.a] ^ bits[arrow.b]) != arrow.odd;
            }
            if (mismatch != costs[packet.target] ||
                std::accumulate(bits.begin(), bits.end(), 0) != packet.target) {
                throw std::logic_error("invalid witness");
            }
            limit.check();
            std::cout << "{\"costs\":";
            print_list(costs);
            std::cout << ",\"witness\":";
            print_list(bits);
        } else if (mode == "bounded") {
            const auto reach = bounded(packet, tree, limit);
            limit.check();
            std::cout << "{\"reach\":";
            print_list(reach);
        } else {
            const auto reach = vector_reach(packet, tree, limit);
            limit.check();
            std::cout << "{\"codes\":";
            print_list(reach);
        }
        std::cout << ",\"width\":" << tree.width << ",\"complete\":true";
    } catch (const std::runtime_error& error) {
        std::cout << "{\"complete\":false,\"reason\":\"" << error.what() << "\"";
    }
    std::cout << ",\"cpu_seconds\":" << double(std::clock() - start) / CLOCKS_PER_SEC << "}\n";
}
