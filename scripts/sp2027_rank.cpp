// A tilted forest proposal for measuring space-schedule rank on practice sheets.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <limits>
#include <random>
#include <vector>

struct State {
    int age;
    std::array<int, 2> next;
    std::array<std::array<int, 2>, 2> cost;
};

struct Node {
    int parent, cap, fork;
    std::vector<int> kids;
};

struct Value {
    double log_weight, mean;
    int minimum;
    double chance_space;
};

using Clauses = std::vector<std::vector<int>>;

class Rank {
    static constexpr double inf = std::numeric_limits<double>::infinity();
    const int max_word, scale;
    const std::vector<State>& states;
    const std::vector<Node>& nodes;
    const Clauses& adjacency;
    const Clauses& long_runs;
    std::vector<std::vector<Value>> values;
    std::vector<int> roots;

    bool allowed(int node, const State& state, int bit) const {
        return bit ? state.age != 0 : !nodes[node].cap || state.age < max_word;
    }

    Value alternative(int node, int id, int bit, double tilt) const {
        const auto& st = states[id];
        int cost = st.cost[nodes[node].fork][bit];
        Value v{-tilt * cost / scale, double(cost), cost, 0};
        for (int child : nodes[node].kids) {
            const auto& child_value = values[child][st.next[bit]];
            v.log_weight += child_value.log_weight;
            v.mean += child_value.mean;
            v.minimum += child_value.minimum;
        }
        return v;
    }

    bool legal(const std::vector<int>& bits) const {
        for (const auto& clause : adjacency) {
            if (std::all_of(clause.begin(), clause.end(), [&](int v) { return bits[v] == 1; }))
                return false;
        }
        for (const auto& clause : long_runs) {
            if (std::none_of(clause.begin(), clause.end(), [&](int v) { return bits[v] == 1; }))
                return false;
        }
        return true;
    }

public:
    Rank(int max_word, int scale, const std::vector<State>& states,
         const std::vector<Node>& nodes, const Clauses& adjacency, const Clauses& long_runs)
        : max_word(max_word), scale(scale), states(states), nodes(nodes), adjacency(adjacency),
          long_runs(long_runs), values(nodes.size(), std::vector<Value>(states.size())) {
        for (int v = 0; v < int(nodes.size()); ++v)
            if (nodes[v].parent < 0)
                roots.push_back(v);
    }

    Value weigh(double tilt) {
        for (int v = int(nodes.size()) - 1; v >= 0; --v) {
            for (int id = 0; id < int(states.size()); ++id) {
                bool a = allowed(v, states[id], 0);
                bool b = allowed(v, states[id], 1);
                Value left = a ? alternative(v, id, 0, tilt) : Value{-inf, 0, 0, 0};
                Value right = b ? alternative(v, id, 1, tilt) : Value{-inf, 0, 0, 1};
                if (!a || !b) {
                    left.chance_space = 0;
                    right.chance_space = 1;
                    values[v][id] = a ? left : right;
                    continue;
                }
                double peak = std::max(left.log_weight, right.log_weight);
                double x = std::exp2(left.log_weight - peak);
                double y = std::exp2(right.log_weight - peak);
                double p = y / (x + y);
                values[v][id] = {peak + std::log2(x + y),
                                 (1 - p) * left.mean + p * right.mean,
                                 std::min(left.minimum, right.minimum), p};
            }
        }
        Value sum{0, 0, 0, 0};
        for (int root : roots) {
            sum.log_weight += values[root][0].log_weight;
            sum.mean += values[root][0].mean;
            sum.minimum += values[root][0].minimum;
        }
        return sum;
    }

    void sample(int threshold, int draws, uint64_t seed, double tilt) {
        const int last = threshold - 1;
        const auto proposal = weigh(tilt);
        std::mt19937_64 rng(seed);
        auto uniform = [&]() { return std::generate_canonical<double, 53>(rng); };
        std::vector<int> bits(nodes.size()), outgoing(nodes.size());
        long long qualified = 0, accepted = 0, score_ties = 0;
        double weights = 0, squares = 0;
        for (int draw = 0; draw < draws; ++draw) {
            int score = 0;
            for (int v = 0; v < int(nodes.size()); ++v) {
                const auto& node = nodes[v];
                int id = node.parent < 0 ? 0 : outgoing[node.parent];
                double p = values[v][id].chance_space;
                int bit = p == 1 || (p > 0 && uniform() < p);
                bits[v] = bit;
                outgoing[v] = states[id].next[bit];
                score += states[id].cost[node.fork][bit];
            }
            if (score == threshold && legal(bits))
                ++score_ties;
            if (score > last || !legal(bits))
                continue;
            ++qualified;
            double weight = std::exp2(tilt * (score - last) / scale);
            weights += weight;
            squares += weight * weight;
            accepted += weight == 1 || uniform() < weight;
        }
        std::cout << "{\"draws\":" << draws << ",\"accepted\":" << accepted
                  << ",\"legal_outrank_proposals\":" << qualified
                  << ",\"legal_score_tie_proposals\":" << score_ties
                  << ",\"sum_weights\":" << weights << ",\"sum_squared_weights\":" << squares
                  << ",\"tilt\":" << tilt << ",\"forest_mean_cost_units\":" << proposal.mean
                  << ",\"log2_envelope\":" << proposal.log_weight + tilt * last / scale << "}\n";
    }

    // A small-rank exact shortcut. Frontier minima are additive along the forest.
    bool enumerate(int threshold, long& result, long visit_limit) {
        const auto sum = weigh(0);
        std::vector<int> bits(nodes.size()), outgoing(nodes.size());
        long visited = 0;
        auto visit = [&](auto&& self, int v, int cost, int pending) -> bool {
            if (cost + pending >= threshold)
                return true;
            if (++visited > visit_limit)
                return false;
            if (v == int(nodes.size())) {
                result += legal(bits);
                return true;
            }
            const auto& node = nodes[v];
            int state = node.parent < 0 ? 0 : outgoing[node.parent];
            int rest = pending - values[v][state].minimum;
            for (int bit = 0; bit <= 1; ++bit) {
                if (!allowed(v, states[state], bit))
                    continue;
                bits[v] = bit;
                int next = states[state].next[bit];
                outgoing[v] = next;
                int next_pending = rest;
                for (int child : node.kids)
                    next_pending += values[child][next].minimum;
                if (!self(self, v + 1, cost + states[state].cost[node.fork][bit], next_pending))
                    return false;
            }
            return true;
        };
        return visit(visit, 0, 0, sum.minimum);
    }
};

int main(int argc, char** argv) {
    int n, maximum, scale, state_count, threshold, draws, adjacent, runs;
    uint64_t seed;
    if (!(std::cin >> n >> maximum >> scale >> state_count >> threshold >> draws >> seed >> adjacent >> runs))
        return 2;
    std::vector<State> states(state_count);
    for (auto& state : states)
        std::cin >> state.age >> state.next[0] >> state.next[1] >> state.cost[0][0] >> state.cost[0][1]
                 >> state.cost[1][0] >> state.cost[1][1];
    std::vector<Node> nodes(n);
    for (int v = 0; v < n; ++v) {
        auto& node = nodes[v];
        std::cin >> node.parent >> node.cap >> node.fork;
        if (node.parent >= 0)
            nodes[node.parent].kids.push_back(v);
    }
    auto read_clauses = [](int count) {
        Clauses clauses(count);
        for (auto& clause : clauses) {
            int size;
            std::cin >> size;
            clause.resize(size);
            for (int& v : clause)
                std::cin >> v;
        }
        return clauses;
    };
    auto adjacency = read_clauses(adjacent);
    auto long_runs = read_clauses(runs);
    if (!std::cin)
        return 2;
    Rank rank(maximum, scale, states, nodes, adjacency, long_runs);
    std::cout << std::setprecision(16);
    long exact = 0;
    bool force_sample = argc > 1 && std::string(argv[1]) == "sample";
    auto unweighted = rank.weigh(0);
    if ((unweighted.minimum >= threshold || !force_sample)
        && rank.enumerate(threshold, exact, 500000)) {
        std::cout << "{\"exact\":" << exact << "}\n";
        return 0;
    }
    // The cutoff sets the tilt before drawing. A small inward shift improves
    // efficiency around the terminal score without looking at sampled outcomes.
    const double target = threshold - 1 - 0.5 * scale;
    double lo = 0, hi = 0;
    if (unweighted.mean > target && unweighted.minimum < threshold) {
        hi = 32;
        for (int i = 0; i < 24; ++i) {
            double mid = (lo + hi) / 2;
            if (rank.weigh(mid).mean > target)
                lo = mid;
            else
                hi = mid;
        }
    }
    rank.sample(threshold, draws, seed, (lo + hi) / 2);
}
