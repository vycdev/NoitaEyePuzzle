// Count position-constrained trails on a directed graph of unique weighted edges.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string_view>
#include <unordered_map>
#include <vector>

namespace {

using Mask = std::uint64_t;
using Count = std::uint64_t;
using Integer = __int128_t;

struct Edge {
    int from;
    int to;
    int length;
};

struct Trace {
    std::uint32_t previous;
    int edge;
};

struct Paths {
    Count count = 0;
    std::uint32_t trace = 0;
};

struct Result {
    Count complete = 0;
    std::uint32_t trace = 0;
};

constexpr std::size_t state_limit = 24'000'000;
constexpr int vertex_limit = 63;

int pop_index(Mask& mask) {
    const int index = __builtin_ctzll(mask);
    mask &= mask - 1;
    return index;
}

void add(Count& target, Count value) {
    if (std::numeric_limits<Count>::max() - target < value) {
        throw std::runtime_error("count exceeds unsigned 64-bit range");
    }
    target += value;
}

Count multiply(Count a, Count b) {
    if (b && a > std::numeric_limits<Count>::max() / b) {
        throw std::runtime_error("count exceeds unsigned 64-bit range");
    }
    return a * b;
}

class Enumerator {
public:
    Enumerator(int vertices, int end, int entry, int exit, double seconds, bool prune, std::vector<Edge> residual)
        : size(vertices), root(end), motif_first(entry), motif_last(exit), budget(seconds),
          prune_departures(prune), edges(std::move(residual)), macro(Mask{1} << edges.size()) {
        for (std::size_t id = 0; id < edges.size(); ++id) {
            const auto& edge = edges[id];
            const Mask bit = Mask{1} << id;
            incident[edge.from] |= bit;
            incident[edge.to] |= bit;
            outgoing[edge.from] |= bit;
            other[id] = edge.from ^ edge.to;
        }
        incident[motif_first] |= macro;
        incident[motif_last] |= macro;
        other[edges.size()] = motif_first ^ motif_last;
    }

    std::vector<Result> run(int start, const std::vector<bool>& wanted) {
        using Row = std::vector<std::unordered_map<Mask, Paths>>;
        const int max_offset = static_cast<int>(wanted.size()) - 1;
        std::vector<Row> buckets(wanted.size(), Row(size));
        std::vector<Result> results(wanted.size());
        const Mask initial = macro - 1;
        auto distance = distances();
        buckets[0][start].emplace(initial, Paths{1, 0});
        traces.push_back({0, -1});
        for (int position = 0; position <= max_offset; ++position) {
            for (int current = 0; current < size; ++current) {
                for (const auto& [unused, paths] : buckets[position][current]) {
                    if (++visited % 4096 == 0) {
                        check_budget();
                    }
                    if (!connected(current, unused | macro)) {
                        continue;
                    }
                    if (current == motif_first && wanted[position]) {
                        const Count suffix = completions(unused);
                        if (suffix > 0) {
                            auto& result = results[position];
                            if (!result.complete) {
                                result.trace = paths.trace;
                            }
                            add(result.complete, multiply(paths.count, suffix));
                        }
                    }
                    Mask available = outgoing[current] & unused;
                    while (available) {
                        const int id = pop_index(available);
                        const auto& edge = edges[id];
                        const int after = position + edge.length;
                        if (after + distance[edge.to] > max_offset) {
                            continue;
                        }
                        const Mask remainder = unused ^ (Mask{1} << id);
                        auto [state, inserted] = buckets[after][edge.to].try_emplace(remainder);
                        if (inserted) {
                            state->second.trace = static_cast<std::uint32_t>(traces.size());
                            traces.push_back({paths.trace, id});
                        }
                        add(state->second.count, paths.count);
                    }
                }
                buckets[position][current].clear();
            }
        }
        check_budget();
        return results;
    }

    std::vector<int> prefix(std::uint32_t trace) const {
        std::vector<int> ids;
        while (trace) {
            ids.push_back(traces[trace].edge);
            trace = traces[trace].previous;
        }
        std::reverse(ids.begin(), ids.end());
        return ids;
    }

    std::size_t visits() const { return visited; }

private:
    int size;
    int root;
    int motif_first;
    int motif_last;
    double budget;
    bool prune_departures;
    std::vector<Edge> edges;
    Mask macro;
    std::array<Mask, vertex_limit> incident{};
    std::array<Mask, vertex_limit> outgoing{};
    std::array<int, 64> other{};
    std::vector<Trace> traces;
    std::size_t visited = 0;
    const std::clock_t started = std::clock();

    void check_budget() const {
        const auto elapsed = static_cast<double>(std::clock() - started) / CLOCKS_PER_SEC;
        if (elapsed > budget || traces.size() > state_limit) {
            throw std::runtime_error("packed enumeration capped");
        }
    }

    std::array<int, vertex_limit> distances() const {
        std::array<int, vertex_limit> distance;
        distance.fill(1'000'000);
        distance[motif_first] = 0;
        for (int i = 0; i < size; ++i) {
            for (const auto& edge : edges) {
                distance[edge.from] = std::min(distance[edge.from], edge.length + distance[edge.to]);
            }
        }
        return distance;
    }

    bool connected(int start, Mask remaining) const {
        Mask pending = Mask{1} << start;
        while (pending) {
            const int v = pop_index(pending);
            Mask walk = incident[v] & remaining;
            remaining ^= walk;
            while (walk) {
                const int id = pop_index(walk);
                pending |= Mask{1} << (v ^ other[id]);
            }
        }
        return remaining == 0;
    }

    Count completions(Mask unused) const {
        if (!connected(motif_last, unused)) {
            return 0;
        }
        std::array<int, vertex_limit> out{}, in{}, index{};
        std::array<std::array<unsigned char, vertex_limit>, vertex_limit> adjacency{};
        std::array<Mask, vertex_limit> successors{};
        Mask remaining = unused;
        while (remaining) {
            const auto& edge = edges[pop_index(remaining)];
            ++out[edge.from];
            ++in[edge.to];
            if (edge.from != root && edge.from != edge.to) {
                ++adjacency[edge.from][edge.to];
                successors[edge.from] |= Mask{1} << edge.to;
            }
        }
        Count orders = 1;
        Mask active = 0;
        for (int v = 0; v < size; ++v) {
            assert(out[v] - in[v] == (v == motif_last) - (v == root));
            if (v != root && out[v]) {
                active |= Mask{1} << v;
            }
            const int degree = out[v] - (v != root);
            for (int i = 2; i <= degree; ++i) {
                orders = multiply(orders, i);
            }
        }
        Count tree_factor = 1;
        if (prune_departures) {
            Mask agenda = active;
            while (agenda) {
                const int v = pop_index(agenda);
                Mask departures = successors[v];
                assert(departures);
                if (departures & (departures - 1)) {
                    continue;
                }
                const int destination = pop_index(departures);
                tree_factor = multiply(tree_factor, adjacency[v][destination]);
                active ^= Mask{1} << v;
                Mask remaining_vertices = active;
                while (remaining_vertices) {
                    const int u = pop_index(remaining_vertices);
                    const int incoming = adjacency[u][v];
                    if (incoming) {
                        adjacency[u][v] = 0;
                        successors[u] ^= Mask{1} << v;
                        if (u != destination) {
                            adjacency[u][destination] += incoming;
                            successors[u] |= Mask{1} << destination;
                        }
                        agenda |= Mask{1} << u;
                    }
                }
            }
        }
        int dimension = 0;
        Mask vertices = active;
        while (vertices) {
            index[pop_index(vertices)] = dimension++;
        }
        if (!dimension) {
            return multiply(orders, tree_factor);
        }
        std::array<std::array<Integer, vertex_limit>, vertex_limit> matrix;
        for (int i = 0; i < dimension; ++i) {
            std::fill_n(matrix[i].begin(), dimension, 0);
        }
        vertices = active;
        while (vertices) {
            const int v = pop_index(vertices);
            const int row = index[v];
            Mask remains = successors[v];
            while (remains) {
                const int to = pop_index(remains);
                const int count = adjacency[v][to];
                matrix[row][row] += count;
                if (to != root) {
                    matrix[row][index[to]] -= count;
                }
            }
        }
        Integer previous = 1;
        for (int pivot_index = 0; pivot_index + 1 < dimension; ++pivot_index) {
            const Integer pivot = matrix[pivot_index][pivot_index];
            assert(pivot > 0);
            for (int i = pivot_index + 1; i < dimension; ++i) {
                for (int j = pivot_index + 1; j < dimension; ++j) {
                    const Integer numerator = pivot * matrix[i][j]
                                            - matrix[i][pivot_index] * matrix[pivot_index][j];
                    assert(numerator % previous == 0);
                    matrix[i][j] = numerator / previous;
                }
            }
            previous = pivot;
        }
        const Integer trees = matrix[dimension - 1][dimension - 1];
        assert(trees > 0 && trees <= std::numeric_limits<Count>::max());
        return multiply(multiply(orders, tree_factor), static_cast<Count>(trees));
    }
};

}  // namespace

int main(int argc, char** argv) {
    const bool prune = argc == 2 && std::string_view(argv[1]) == "--prune";
    int size, edge_count, start, end, entry, exit, cases;
    double budget;
    if (!(std::cin >> size >> edge_count >> start >> end >> entry >> exit >> cases >> budget)
        || size < 1 || size > vertex_limit || edge_count < 0 || edge_count > 63 || cases < 1) {
        return 2;
    }
    std::vector<int> offsets(cases);
    for (int& offset : offsets) {
        std::cin >> offset;
    }
    std::vector<Edge> edges(edge_count);
    for (auto& edge : edges) {
        std::cin >> edge.from >> edge.to >> edge.length;
    }
    std::vector<bool> wanted(*std::max_element(offsets.begin(), offsets.end()) + 1);
    for (int offset : offsets) {
        wanted[offset] = true;
    }
    try {
        Enumerator counter(size, end, entry, exit, budget, prune, std::move(edges));
        const auto results = counter.run(start, wanted);
        std::cout << counter.visits() << '\n';
        for (int offset : offsets) {
            const auto& result = results[offset];
            std::cout << offset << ' ' << result.complete;
            for (int id : counter.prefix(result.trace)) {
                std::cout << ' ' << id;
            }
            std::cout << '\n';
        }
    } catch (const std::runtime_error& error) {
        std::cerr << error.what() << '\n';
        return 3;
    }
}
