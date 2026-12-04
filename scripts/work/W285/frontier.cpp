// Track attainable populations and all three coordinate costs along a glyph order.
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

using Counts = uint64_t;
using Triple = std::array<int, 3>;
constexpr size_t entry_limit = 96 * 1024 * 1024 / sizeof(Counts);

struct Arrow {
    int a, b, odd, bucket;
};

struct Packet {
    int n, target, bound, alignment;
    double seconds;
    std::vector<Arrow> arrows;
};

struct Order {
    std::vector<int> nodes;
    int peak = 0;
    size_t rows = 1;
};

Order choose_order(const Packet& packet, const std::vector<std::vector<int>>& graph) {
    Order best;
    best.peak = std::numeric_limits<int>::max();
    best.rows = std::numeric_limits<size_t>::max();
    for (int first = 0; first < packet.n; ++first) {
        std::vector<bool> live(packet.n, false);
        std::vector<int> remaining;
        for (const auto& neighbors : graph) {
            remaining.push_back(static_cast<int>(neighbors.size()));
        }
        Order plan;
        int width = 0;
        for (int step = 0; step < packet.n; ++step) {
            auto key = std::make_tuple(packet.n + 1, packet.n + 1, packet.n + 1);
            int chosen = -1;
            for (int i = 0; i < packet.n; ++i) {
                if (live[i] || (step == 0 && i != first)) {
                    continue;
                }
                int clears = 0;
                for (int neighbor : graph[i]) {
                    clears += live[neighbor] && remaining[neighbor] == 1;
                }
                const int next_width = width - clears + (remaining[i] > 0);
                const int degree = static_cast<int>(graph[i].size());
                const auto score = packet.alignment == 0
                    ? std::make_tuple(next_width, degree, i)
                    : std::make_tuple(next_width, packet.n - remaining[i], packet.n - 1 - i);
                if (score < key) {
                    key = score;
                    chosen = i;
                }
            }
            width = std::get<0>(key);
            plan.peak = std::max(plan.peak, width);
            plan.rows += size_t{1} << std::min(width, 31);
            plan.nodes.push_back(chosen);
            live[chosen] = true;
            for (int neighbor : graph[chosen]) {
                --remaining[neighbor];
            }
        }
        if (std::tie(plan.peak, plan.rows) < std::tie(best.peak, best.rows)) {
            best = std::move(plan);
        }
    }
    return best;
}

struct Move {
    size_t next_mask;
    int code;
};

struct Stage {
    int node;
    size_t after_masks;
    std::vector<std::array<Move, 2>> moves;
};

struct Codes {
    int radix;
    std::vector<Triple> all;
    std::vector<std::vector<int>> advance;

    explicit Codes(int quota) : radix(quota + 1) {
        for (int c = 0; c <= quota; ++c) {
            for (int b = 0; b <= quota; ++b) {
                for (int a = 0; a <= quota; ++a) {
                    all.push_back({a, b, c});
                }
            }
        }
        for (const Triple& spent : all) {
            std::vector<int> transitions;
            for (const Triple& extra : all) {
                const Triple together{spent[0] + extra[0], spent[1] + extra[1], spent[2] + extra[2]};
                transitions.push_back(pack(together));
            }
            advance.push_back(std::move(transitions));
        }
    }

    int pack(const Triple& triple) const {
        if (std::any_of(triple.begin(), triple.end(), [&](int x) { return x < 0 || x >= radix; })) {
            return -1;
        }
        return triple[0] + radix * (triple[1] + radix * triple[2]);
    }
};

std::vector<Stage> stages_for(const Packet& packet, const Order& order,
                              const std::vector<std::vector<int>>& graph, const Codes& codes) {
    std::vector<int> rank(packet.n);
    for (int i = 0; i < packet.n; ++i) {
        rank[order.nodes[i]] = i;
    }
    std::vector<int> active;
    std::vector<Stage> stages;
    for (int pos = 0; pos < packet.n; ++pos) {
        const int node = order.nodes[pos];
        auto later = [&](int v) { return rank[v] > pos; };
        auto has_later_edge = [&](int v) {
            return std::any_of(graph[v].begin(), graph[v].end(), later);
        };
        std::vector<int> retained;
        for (size_t i = 0; i < active.size(); ++i) {
            if (has_later_edge(active[i])) {
                retained.push_back(static_cast<int>(i));
            }
        }
        const bool keep_current = has_later_edge(node);
        Stage stage{node, size_t{1} << (retained.size() + keep_current), {}};
        std::vector<std::tuple<int, int, int>> scored;
        for (const Arrow& arrow : packet.arrows) {
            if (std::max(rank[arrow.a], rank[arrow.b]) != pos) {
                continue;
            }
            const int other = arrow.a == node ? arrow.b : arrow.a;
            int previous = -1;
            if (other != node) {
                const auto found = std::find(active.begin(), active.end(), other);
                if (found == active.end()) {
                    throw std::logic_error("closed glyph still required");
                }
                previous = static_cast<int>(found - active.begin());
            }
            scored.emplace_back(previous, arrow.odd, arrow.bucket);
        }
        for (size_t mask = 0; mask < (size_t{1} << active.size()); ++mask) {
            size_t projected = 0;
            for (size_t i = 0; i < retained.size(); ++i) {
                projected |= ((mask >> retained[i]) & 1) << i;
            }
            std::array<Move, 2> choices;
            for (int bit = 0; bit <= 1; ++bit) {
                Triple increment{};
                for (const auto& [previous, odd, bucket] : scored) {
                    const int value = previous < 0 ? bit : (mask >> previous) & 1;
                    increment[bucket] += (value ^ bit) != odd;
                }
                choices[bit] = {projected | (size_t(keep_current && bit) << retained.size()), codes.pack(increment)};
            }
            stage.moves.push_back(choices);
        }
        std::vector<int> next;
        for (int previous : retained) {
            next.push_back(active[previous]);
        }
        if (keep_current) {
            next.push_back(node);
        }
        active = std::move(next);
        stages.push_back(std::move(stage));
    }
    return stages;
}

int sum(const Triple& value) {
    return value[0] + value[1] + value[2];
}

int maximum(const Triple& value) {
    return *std::max_element(value.begin(), value.end());
}

std::vector<int> recover(const std::vector<Stage>& stages, const auto& load_layer,
                         const Codes& codes, int cost, int target) {
    const size_t stride = codes.all.size();
    std::vector<int> witness(stages.size(), -1);
    size_t after = 0;
    for (size_t pos = stages.size(); pos-- > 0;) {
        const Stage& stage = stages[pos];
        const auto layer = load_layer(pos);
        bool found = false;
        for (size_t before = 0; before < stage.moves.size() && !found; ++before) {
            for (int bit = 0; bit <= std::min(target, 1); ++bit) {
                const Move move = stage.moves[before][bit];
                if (move.next_mask != after || move.code < 0) {
                    continue;
                }
                Triple part = codes.all[cost];
                for (int g = 0; g < 3; ++g) {
                    part[g] -= codes.all[move.code][g];
                }
                const int predecessor = codes.pack(part);
                if (predecessor >= 0 && (layer[before * stride + predecessor] >> (target - bit) & 1)) {
                    witness[stage.node] = bit;
                    cost = predecessor;
                    target -= bit;
                    after = before;
                    found = true;
                    break;
                }
            }
        }
        if (!found) {
            throw std::logic_error("missing predecessor");
        }
    }
    return witness;
}

std::vector<Counts> advance(const Stage& stage, const Codes& codes, Counts pop_mask,
                            const std::vector<Counts>& prior, const auto& expired) {
    const size_t stride = codes.all.size();
    std::vector<Counts> updated(stage.after_masks * stride);
    for (size_t mask = 0; mask < stage.moves.size(); ++mask) {
        if ((mask & 255U) == 0 && expired()) {
            throw std::runtime_error("cpu");
        }
        const Counts* row = prior.data() + mask * stride;
        for (int bit = 0; bit <= 1; ++bit) {
            const auto [next_mask, extra] = stage.moves[mask][bit];
            if (extra < 0) {
                continue;
            }
            Counts* into = updated.data() + next_mask * stride;
            for (size_t c = 0; c < stride; ++c) {
                const int term = codes.advance[c][extra];
                if (row[c] && term >= 0) {
                    into[term] |= (row[c] << bit) & pop_mask;
                }
            }
        }
    }
    return updated;
}

int checkpoint_interval(const std::vector<Stage>& stages, size_t stride) {
    size_t rolling = 0;
    for (const Stage& stage : stages) {
        rolling = std::max(rolling, (stage.moves.size() + stage.after_masks) * stride);
    }
    for (size_t interval = 1; interval <= 2 * stages.size(); interval *= 2) {
        size_t stored = stride;
        for (size_t pos = interval; pos < stages.size(); pos += interval) {
            stored += stages[pos - 1].after_masks * stride;
        }
        if (rolling + stored <= entry_limit) {
            return static_cast<int>(interval);
        }
    }
    throw std::runtime_error("memory");
}

void print_vector(const auto& values) {
    const char* comma = "";
    std::cout << '[';
    for (int value : values) {
        std::cout << comma << value;
        comma = ",";
    }
    std::cout << ']';
}

}  // namespace

int main() {
    Packet packet;
    int m;
    if (!(std::cin >> packet.n >> m >> packet.target >> packet.bound >> packet.alignment >> packet.seconds) ||
        packet.n < 1 || packet.n > 128 || m < 0 || packet.target < 0 || packet.target >= 63 ||
        packet.target > packet.n || packet.bound < 0 || packet.bound > 5 || packet.alignment < 0 ||
        packet.alignment > 1 || packet.seconds <= 0) {
        return 2;
    }
    std::vector<std::vector<int>> graph(packet.n);
    for (int i = 0; i < m; ++i) {
        Arrow edge;
        if (!(std::cin >> edge.a >> edge.b >> edge.odd >> edge.bucket) ||
            edge.a < 0 || edge.b < 0 || edge.a >= packet.n || edge.b >= packet.n ||
            edge.odd < 0 || edge.odd > 1 || edge.bucket < 0 || edge.bucket > 2) {
            return 2;
        }
        packet.arrows.push_back(edge);
        if (edge.a != edge.b && std::find(graph[edge.a].begin(), graph[edge.a].end(), edge.b) == graph[edge.a].end()) {
            graph[edge.a].push_back(edge.b);
            graph[edge.b].push_back(edge.a);
        }
    }
    const auto start = std::clock();
    auto expired = [&] { return double(std::clock() - start) / CLOCKS_PER_SEC >= packet.seconds; };
    try {
        const Codes codes(packet.bound);
        const size_t stride = codes.all.size();
        const auto order = choose_order(packet, graph);
        if ((size_t{1} << std::min(order.peak, 31)) > entry_limit / stride) {
            throw std::runtime_error("memory");
        }
        const auto stages = stages_for(packet, order, graph, codes);
        const int interval = checkpoint_interval(stages, stride);
        const Counts pop_mask = (Counts{1} << (packet.target + 1)) - 1;
        std::vector<std::vector<Counts>> checkpoints(stages.size());
        std::vector<Counts> state(stride);
        state[0] = 1;
        checkpoints[0] = state;
        for (size_t i = 0; i < stages.size(); ++i) {
            state = advance(stages[i], codes, pop_mask, state, expired);
            if (i + 1 < stages.size() && (i + 1) % interval == 0) {
                checkpoints[i + 1] = state;
            }
        }
        int best = -1;
        std::vector<int> feasible;
        for (size_t cost = 0; cost < stride; ++cost) {
            if ((state[cost] >> packet.target & 1) == 0) {
                continue;
            }
            feasible.push_back(static_cast<int>(cost));
            const auto triple = codes.all[cost];
            if (best < 0 || std::make_pair(maximum(triple), sum(triple)) <
                            std::make_pair(maximum(codes.all[best]), sum(codes.all[best]))) {
                best = static_cast<int>(cost);
            }
        }
        std::vector<Counts>().swap(state);
        std::vector<int> witness;
        if (best >= 0) {
            auto load_layer = [&](size_t layer) {
                const size_t nearest = layer - layer % interval;
                auto saved = checkpoints[nearest];
                for (size_t step = nearest; step < layer; ++step) {
                    saved = advance(stages[step], codes, pop_mask, saved, expired);
                }
                return saved;
            };
            witness = recover(stages, load_layer, codes, best, packet.target);
        }
        if (expired()) {
            throw std::runtime_error("cpu");
        }
        std::cout << "{\"complete\":true,\"peak\":" << order.peak << ",\"checkpoint_interval\":" << interval
                  << ",\"order\":";
        print_vector(order.nodes);
        std::cout << ",\"codes\":";
        print_vector(feasible);
        std::cout << ",\"selected_code\":" << best << ",\"witness\":";
        print_vector(witness);
    } catch (const std::runtime_error& error) {
        std::cout << "{\"complete\":false,\"reason\":\"" << error.what() << "\"";
    }
    std::cout << ",\"cpu_seconds\":" << double(std::clock() - start) / CLOCKS_PER_SEC << "}\n";
}
