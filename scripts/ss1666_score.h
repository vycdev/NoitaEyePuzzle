// Exact binary64 path scoring and order statistics for the frozen selector.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstring>
#include <iomanip>
#include <limits>
#include <sstream>
#include <string>

struct Slot {
    unsigned column, prefix;
    bool reset;
};

struct ScoreEdge {
    double sum = 0.0;
    NodeId child = 0;
    uint32_t start = 0, length = 0, weight_start = 0, weights = 0;
};

struct Weighted {
    double low, high;
    uint64_t count;
    uint32_t start, size;
};

class Score {
    static constexpr unsigned context_mod = 27*27*27*27;
    static constexpr double inf = std::numeric_limits<double>::infinity();
    const Language& graph;
    const NodeId root;
    const std::vector<Slot>& slots;
    const double* table;
    double deadline;
    std::function<void(const char*, const char*)> publish;
    std::vector<uint32_t> labels;
    std::vector<bool> visited, scored, context_needed;
    std::vector<uint8_t> indegree, runs;
    std::vector<uint32_t> weight_codes;
    std::unordered_map<uint64_t, NodeId> contexts;
    std::vector<Weighted> states = {{0.0, 0.0, 1, 0, 0}};
    std::vector<ScoreEdge> edges;
    size_t language_nodes = 0, language_edges = 0, variable = 0, scoring = 0;
    uint64_t ticks = 0, rank_calls = 0;
    uint64_t all_count = 0;
    double max_weight = 0.0, error = 0.0;
    double best = -inf, second = -inf;
    bool stopped = false;

    void report(const char* phase) const {
        std::ostringstream details;
        details << ",\"reachable_nodes\":" << language_nodes << ",\"reachable_edges\":" << language_edges
                << ",\"weighted_nodes\":" << states.size() << ",\"weighted_edges\":" << edges.size()
                << ",\"pool_size\":" << all_count << ",\"variable_letters\":" << variable
                << ",\"scored_letters\":" << scoring << ",\"scoring_visits\":" << ticks
                << ",\"rank_calls\":" << rank_calls
                << ",\"weighted_run_letters\":" << runs.size()
                << ",\"weighted_run_terms\":" << weight_codes.size();
        publish(phase, details.str().c_str());
    }

    bool live() {
        if ((++ticks & 2047) == 0 && awake() >= deadline) stopped = true;
        if ((ticks & 0xffffff) == 0) report("scoring_progress");
        return !stopped;
    }

    void letters(NodeId id) {
        if (!id || visited[id] || !live()) return;
        visited[id] = true;
        ++language_nodes;
        const auto node = graph.nodes[id];
        language_edges += node.size;
        if (!node.size) return;
        const auto pos = slots.size()-node.depth;
        for (unsigned i = 0; i < node.size; ++i) {
            const Edge e = graph.transition(node, i);
            const auto child = child_of(e);
            labels[pos] |= uint32_t{1} << letter_of(e);
            if (indegree[child] < 2) ++indegree[child];
            letters(child);
        }
    }

    bool future_context(size_t pos) const {
        // Keep context only if a scored window in this body can still read it.
        for (size_t end = pos; end < std::min(pos+4, slots.size()); ++end) {
            if (end > pos && slots[end].reset) break;
            if (scored[end]) return true;
        }
        return false;
    }

    ScoreEdge segment(Edge e, size_t pos, unsigned context) {
        if (runs.size()+slots.size() >= std::numeric_limits<uint32_t>::max() ||
            weight_codes.size()+slots.size() >= std::numeric_limits<uint32_t>::max()) {
            throw std::overflow_error("Scoring graph run index space exhausted");
        }
        ScoreEdge result;
        result.start = static_cast<uint32_t>(runs.size());
        result.weight_start = static_cast<uint32_t>(weight_codes.size());
        NodeId child;
        while (true) {
            if (slots[pos].reset) context = slots[pos].prefix;
            const unsigned letter = letter_of(e);
            const unsigned code = context * 27 + letter;
            if (scored[pos]) {
                const double weight = table[code];
                max_weight = std::max(max_weight, std::abs(weight));
                result.sum += weight;
                weight_codes.push_back(code);
            }
            runs.push_back(static_cast<uint8_t>(letter));
            context = code % context_mod;
            child = child_of(e);
            if (child == 1 || indegree[child] > 1 || graph.nodes[child].size != 1) break;
            e = graph.transition(graph.nodes[child], 0);
            ++pos;
        }
        result.length = static_cast<uint32_t>(runs.size())-result.start;
        result.weights = static_cast<uint32_t>(weight_codes.size())-result.weight_start;
        result.child = expand(child, context);
        return result;
    }

    NodeId expand(NodeId id, unsigned context) {
        if (id == 1 || !live()) return 0;
        const auto node = graph.nodes[id];
        const size_t pos = slots.size()-node.depth;
        if (slots[pos].reset) context = slots[pos].prefix;
        if (!context_needed[pos]) context = 0;
        const uint64_t key = (uint64_t{id} << 32) | context;
        auto hit = contexts.find(key);
        if (hit != contexts.end()) return hit->second;
        Weighted state{inf, -inf, 0, 0, node.size};
        std::array<ScoreEdge, 27> transitions{};
        for (unsigned i = 0; i < node.size; ++i) {
            const auto e = segment(graph.transition(node, i), pos, context);
            if (stopped) return 0;
            const auto tail = states[e.child];
            state.low = std::min(state.low, e.sum + tail.low);
            state.high = std::max(state.high, e.sum + tail.high);
            state.count += tail.count;
            transitions[i] = e;
        }
        if (states.size() >= std::numeric_limits<NodeId>::max() ||
            edges.size()+node.size >= std::numeric_limits<uint32_t>::max()) {
            throw std::overflow_error("Scoring graph index space exhausted");
        }
        const auto result = static_cast<NodeId>(states.size());
        state.start = static_cast<uint32_t>(edges.size());
        states.push_back(state);
        edges.insert(edges.end(), transitions.begin(), transitions.begin()+node.size);
        contexts.emplace(key, result);
        return result;
    }

    double apply(double prefix, const ScoreEdge& e) const {
        for (uint32_t i = 0; i < e.weights; ++i) prefix += table[weight_codes[e.weight_start+i]];
        return prefix;
    }

    double mean(double total) const { return total / static_cast<double>(scoring ? scoring : 1); }

    double upper(const Weighted& state, double prefix) const {
        return state.size ? mean(prefix + state.high + error) : mean(prefix);
    }

    double lower(const Weighted& state, double prefix) const {
        return state.size ? mean(prefix + state.low - error) : mean(prefix);
    }

    void top(NodeId id, double prefix) {
        if (!live()) return;
        const auto& state = states[id];
        if (upper(state, prefix) <= second) return;
        if (!state.size) {
            const double value = mean(prefix);
            if (value > best) {
                second = best;
                best = value;
            } else if (value > second) {
                second = value;
            }
            return;
        }
        std::array<unsigned, 27> order{};
        for (unsigned i = 0; i < state.size; ++i) order[i] = i;
        auto bound = [&](unsigned i) {
            const auto& e = edges[state.start+i];
            return e.sum + states[e.child].high;
        };
        if (state.size > 1) {
            std::sort(order.begin(), order.begin()+state.size, [&](unsigned i, unsigned j) {
                return bound(i) > bound(j);
            });
        }
        for (unsigned i = 0; i < state.size && !stopped; ++i) {
            const auto& e = edges[state.start+order[i]];
            top(e.child, apply(prefix, e));
        }
    }

    uint64_t count_at_most(NodeId id, double prefix, double bound) {
        if (!live()) return 0;
        const auto& state = states[id];
        if (upper(state, prefix) <= bound) return state.count;
        if (lower(state, prefix) > bound) return 0;
        uint64_t count = 0;
        for (unsigned i = 0; i < state.size && !stopped; ++i) {
            const auto& e = edges[state.start+i];
            // Classify the whole run with its envelope before applying its
            // terms. The envelope includes both orders of addition.
            const auto& tail = states[e.child];
            if (mean(prefix + e.sum + tail.high + error) <= bound) count += tail.count;
            else if (mean(prefix + e.sum + tail.low - error) <= bound) {
                count += count_at_most(e.child, apply(prefix, e), bound);
            }
        }
        return count;
    }

    static uint64_t ordered(double value) {
        uint64_t bits;
        std::memcpy(&bits, &value, sizeof bits);
        return bits >> 63 ? ~bits : bits ^ (uint64_t{1} << 63);
    }

    static double unordered(uint64_t code) {
        uint64_t bits = code >> 63 ? code ^ (uint64_t{1} << 63) : ~code;
        double value;
        std::memcpy(&value, &bits, sizeof value);
        return value;
    }

    double quantile_rank(NodeId id, uint64_t rank, double low, double high) {
        uint64_t lo = ordered(low), hi = ordered(high);
        while (lo < hi && !stopped) {
            const auto middle = lo + (hi-lo)/2;
            ++rank_calls;
            if (count_at_most(id, 0.0, unordered(middle)) > rank) hi = middle;
            else lo = middle+1;
        }
        return unordered(lo);
    }

    unsigned find(NodeId id, double prefix, double target, unsigned limit,
                  std::vector<uint8_t>& path, std::vector<std::vector<uint8_t>>& hits) {
        if (!live()) return 0;
        const auto& state = states[id];
        if (upper(state, prefix) < target || lower(state, prefix) > target) return 0;
        if (!state.size) {
            hits.push_back(path);
            return 1;
        }
        unsigned found = 0;
        for (unsigned i = 0; i < state.size && found < limit && !stopped; ++i) {
            const auto& e = edges[state.start+i];
            const auto old = path.size();
            path.insert(path.end(), runs.begin()+e.start, runs.begin()+e.start+e.length);
            found += find(e.child, apply(prefix, e), target, limit-found, path, hits);
            path.resize(old);
        }
        return found;
    }

public:
    Score(const Language& graph_, NodeId root_, const std::vector<Slot>& slots_,
          const double* table_, double deadline_, std::function<void(const char*, const char*)> publish_)
        : graph(graph_), root(root_), slots(slots_), table(table_), deadline(deadline_), publish(std::move(publish_)),
          labels(slots.size()), visited(graph.nodes.size()), scored(slots.size()), context_needed(slots.size()),
          indegree(graph.nodes.size()) {}

    int run(double* summary, uint8_t* texts) {
        if (!root) return 0;
        letters(root);
        for (size_t i = 0; i < slots.size(); ++i) {
            if (__builtin_popcount(labels[i]) < 2) continue;
            ++variable;
            for (size_t j = i; j < std::min(i+5, slots.size()); ++j) {
                if (j > i && slots[j].reset) break;
                if (slots[j].column >= 4) scored[j] = true;
            }
        }
        scoring = std::count(scored.begin(), scored.end(), true);
        for (size_t i = 0; i < slots.size(); ++i) context_needed[i] = future_context(i);
        const NodeId start = expand(root, 0);
        if (stopped || awake() >= deadline) {
            report("weighting_cap");
            return 2;
        }
        all_count = states[start].count;
        decltype(contexts)().swap(contexts);
        // For at most m additions with |term| <= W, rounding error is bounded
        // by gamma_m * m * W. Bound both associations, including the incoming
        // prefix and interval arithmetic, by a deliberately larger factor.
        const double m = slots.size()+1;
        error = 16 * std::numeric_limits<double>::epsilon() * m*m * (max_weight+1);
        report("weighted_complete");
        top(start, 0.0);
        if (stopped || awake() >= deadline) {
            report("top_cap");
            return 2;
        }
        std::vector<uint8_t> path;
        std::vector<std::vector<uint8_t>> hits;
        const bool two = all_count >= 2;
        find(start, 0.0, best, two && best == second ? 2 : 1, path, hits);
        if (two && best != second) find(start, 0.0, second, 1, path, hits);
        if (stopped || awake() >= deadline) {
            report("witness_path_cap");
            return 2;
        }
        if (hits.size() != (two ? 2 : 1)) throw std::logic_error("Missing top score path");
        for (size_t i = 0; i < hits.size(); ++i) {
            std::copy(hits[i].begin(), hits[i].end(), texts+i*slots.size());
        }
        uint64_t ties = two && best == second ? all_count-count_at_most(start, 0.0, std::nextafter(best, -inf)) : 1;
        double q_low = 0.0, q_high = 0.0;
        if (two && scoring) {
            const double index = (all_count-1) * 0.95;
            const auto base = static_cast<uint64_t>(index);
            const double low = lower(states[start], 0.0);
            q_low = quantile_rank(start, base, low, best);
            q_high = q_low;
            if (index > base && count_at_most(start, 0.0, q_low) == base+1) {
                q_high = quantile_rank(start, base+1, q_low, best);
            }
        }
        if (stopped || awake() >= deadline) {
            report("percentile_cap");
            return 2;
        }
        summary[0] = static_cast<double>(all_count);
        summary[1] = static_cast<double>(variable);
        summary[2] = static_cast<double>(scoring);
        summary[3] = best;
        summary[4] = second;
        summary[5] = static_cast<double>(ties);
        summary[6] = q_low;
        summary[7] = q_high;
        report("score_complete");
        return 0;
    }
};
